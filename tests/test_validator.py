"""Tests for scripts/validate_fiches.py and scripts/install.py, run as CI runs them.

Rule-level tests (trust levels, YAML and Python rules, second review) are in test_rules.py.

Each test builds a throwaway git repository with a copy of the validator and the
schema, then runs the validator exactly as CI does. Run: python -m pytest -q tests
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
# Built in two parts so this file itself does not look networked to the validator.
NETWORK_CALL = "fet" + "ch("
SHELL_CALL = "child" + "_process"

CODE = "export const total = (items) => items.reduce((s, i) => s + i.price, 0);\n"


def card(**over) -> str:
    v = {
        "files": "[src/cart.js]", "type": "ai", "network": "false", "shell": "false",
        "risks": "[Rounding of prices]", "by": "samir", "date": '"2026-12-11"', "depth": "full",
        "extra": "",
    }
    v.update(over)
    return f"""spec: "0.1"
id: 2026-12-11-cart-total
scope:
  files: {v['files']}
origin:
  type: {v['type']}
  model: unknown
  captured: false
purpose: Cart total
why: The checkout page shows the total
capabilities:
  network: {v['network']}
  shell: {v['shell']}
risks: {v['risks']}
not_checked: [Discounts]
review:
  by: {v['by']}
  date: {v['date']}
  depth: {v['depth']}
{v['extra']}"""


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
        cwd=cwd, check=True, capture_output=True,
    )


@pytest.fixture
def project(tmp_path: Path) -> Path:
    (tmp_path / "scripts").mkdir()
    shutil.copy(REPO / "scripts" / "validate_fiches.py", tmp_path / "scripts")
    shutil.copytree(REPO / "scripts" / "aivibes", tmp_path / "scripts" / "aivibes",
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(REPO / "schema", tmp_path / "schema")
    (tmp_path / "README.md").write_text("demo\n")
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "base")
    git(tmp_path, "checkout", "-q", "-b", "feature")
    return tmp_path


def change(root: Path, code: str = CODE, card_text: str | None = None, name: str = "src/cart.js") -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code, encoding="utf-8")
    if card_text is not None:
        cards = root / ".aivibes" / "fiches"
        cards.mkdir(parents=True, exist_ok=True)
        (cards / "2026-12-11-cart-total.yaml").write_text(card_text, encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "change")


def run(root: Path, *args: str) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, "scripts/validate_fiches.py", *args],
        cwd=root, capture_output=True, text=True,
    )
    return proc.returncode, proc.stdout + proc.stderr


def test_reviewed_honest_card_passes(project):
    change(project, card_text=card())
    code, out = run(project, "--base", "main")
    assert code == 0, out
    assert "1 card(s) checked, 0 error(s), 0 warning(s)" in out


def test_code_without_card_is_refused(project):
    change(project)
    code, out = run(project, "--base", "main")
    assert code == 1
    assert "src/cart.js: changed but not covered by any card" in out


def test_non_ascii_file_name_is_still_checked(project):
    change(project, name="src/café.js")
    code, out = run(project, "--base", "main")
    assert code == 1
    assert "src/café.js: changed but not covered" in out


def test_card_that_hides_network_is_refused(project):
    change(project, code=f"await {NETWORK_CALL}'/api/cart');\n", card_text=card())
    code, out = run(project)
    assert code == 1
    assert "declares network: false but code looks networked" in out


def test_declared_network_is_accepted(project):
    change(project, code=f"await {NETWORK_CALL}'/api/cart');\n", card_text=card(network="true"))
    assert run(project)[0] == 0


def test_documentation_mentioning_network_calls_is_not_networked(project):
    (project / "docs").mkdir()
    (project / "docs" / "guide.md").write_text(f"Never call {NETWORK_CALL} without a card.\n")
    change(project, card_text=card(files="[src/cart.js, docs/guide.md]"))
    code, out = run(project)
    assert code == 0, out


def test_html_with_a_network_call_is_networked(project):
    (project / "src").mkdir(exist_ok=True)
    (project / "src" / "widget.html").write_text(f"<script>{NETWORK_CALL}'/api')</script>\n")
    change(project, card_text=card(files="[src/cart.js, src/widget.html]"))
    code, out = run(project)
    assert code == 1
    assert "src/widget.html" in out


def test_code_file_with_a_nul_byte_is_still_scanned(project):
    change(project, code=f"// \0 hidden\nawait {NETWORK_CALL}'/api');\n", card_text=card())
    code, out = run(project)
    assert code == 1
    assert "looks networked" in out


def test_upper_case_and_mts_extensions_are_covered(project):
    change(project, name="src/Client.MTS")
    code, out = run(project, "--base", "main")
    assert code == 1
    assert "src/Client.MTS: changed but not covered" in out


@pytest.mark.skipif(sys.platform == "win32", reason="Windows forbids CR in file names")
def test_file_name_with_carriage_return_is_matched_exactly(project):
    name = "src/line\rbreak.js"
    change(project, name=name, card_text=card(files='["src/line\\rbreak.js"]'))
    code, out = run(project, "--base", "main")
    assert code == 0, out


def test_empty_review_is_refused(project):
    change(project, card_text=card(by='""', date='" "'))
    code, out = run(project)
    assert code == 1
    assert "review" in out


def test_yaml_alias_bomb_and_cycle_do_not_hang(project):
    bomb = "checks:\n  a0: &a0 [x, x]\n" + "".join(
        f"  a{i}: &a{i} [*a{i-1}, *a{i-1}]\n" for i in range(1, 30))
    change(project, card_text=card(extra=bomb))
    code, out = run(project)
    assert code == 0, out
    cards = project / ".aivibes" / "fiches" / "2026-12-11-cart-total.yaml"
    cards.write_text(card(extra="checks: &loop {self: *loop}\n"), encoding="utf-8")
    code, out = run(project)
    assert "Traceback" not in out


def test_card_that_hides_shell_is_refused(project):
    change(project, code=f"const cp = require('{SHELL_CALL}');\n", card_text=card())
    code, out = run(project)
    assert code == 1
    assert "declares shell: false but code runs commands" in out


def test_pending_review_fails_strict_and_warns_otherwise(project):
    change(project, card_text=card(by="TODO", date="TODO", depth="none"))
    code, out = run(project)
    assert code == 1 and "human review not filled in" in out
    code, out = run(project, "--allow-pending-review")
    assert code == 0 and "WARNING" in out


def test_review_depth_none_is_shown_as_warning(project):
    change(project, card_text=card(depth="none"))
    code, out = run(project)
    assert code == 0
    assert "validated without reading the code" in out


def test_secret_in_covered_file_is_refused(project):
    change(project, code='const key = "sk-' + "a" * 30 + '";\n', card_text=card())
    code, out = run(project)
    assert code == 1
    assert "a covered file looks like it contains a secret" in out


def test_secret_in_card_is_refused(project):
    change(project, card_text=card(extra="how: uses sk-" + "b" * 30 + "\n"))
    code, out = run(project)
    assert code == 1
    assert "looks like it contains a secret" in out


def test_ai_card_needs_at_least_one_risk(project):
    change(project, card_text=card(risks="[]"))
    code, out = run(project)
    assert code == 1
    assert "risks" in out


def test_unknown_field_is_refused(project):
    change(project, card_text=card(extra="capabilites: {}\n"))
    code, out = run(project)
    assert code == 1
    assert "Additional properties" in out


def test_unquoted_yaml_date_is_accepted(project):
    change(project, card_text=card(date="2026-12-11"))
    assert run(project)[0] == 0


def test_missing_scope_file_is_reported(project):
    change(project, card_text=card(files="[src/cart.js, src/gone.js]"))
    code, out = run(project)
    assert code == 1
    assert "not an existing file: src/gone.js" in out


def test_stale_card_is_refused(project):
    change(project, card_text=card(extra=""))
    path = project / ".aivibes" / "fiches" / "2026-12-11-cart-total.yaml"
    text = path.read_text().replace("  files: [src/cart.js]", "  files: [src/cart.js]\n  hash: sha256:0000")
    path.write_text(text)
    code, out = run(project)
    assert code == 1
    assert "stale card" in out


def test_installer_copies_files_and_never_overwrites(tmp_path):
    target = tmp_path / "app"
    target.mkdir()
    (target / "AGENTS.md").write_text("mine\n")
    proc = subprocess.run([sys.executable, str(REPO / "scripts" / "install.py"), str(target)],
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    assert (target / "AGENTS.md").read_text() == "mine\n"
    for rel in ["scripts/validate_fiches.py", "schema/fiche.schema.json",
                ".github/workflows/ai-vibes.yml", ".aivibes/fiches/.gitkeep"]:
        assert (target / rel).exists(), rel
    assert list((target / ".aivibes" / "fiches").glob("*-install-ai-vibes.yaml"))
    # The copied validator gets its own card, so the first pull request is covered;
    # it stays refused until a human signs that card.
    git(target, "init", "-q", "-b", "main")
    git(target, "commit", "-q", "--allow-empty", "-m", "base")
    git(target, "checkout", "-q", "-b", "install")
    git(target, "add", ".")
    git(target, "commit", "-q", "-m", "install ai-vibes")
    strict = subprocess.run([sys.executable, "scripts/validate_fiches.py", "--base", "main"],
                            cwd=target, capture_output=True, text=True)
    assert strict.returncode == 1 and "human review not filled in" in strict.stdout, strict.stdout
    assert "not covered" not in strict.stdout
    pending = subprocess.run([sys.executable, "scripts/validate_fiches.py", "--base", "main",
                              "--allow-pending-review"], cwd=target, capture_output=True, text=True)
    assert pending.returncode == 0, pending.stdout


@pytest.mark.skipif(sys.platform == "win32", reason="symlinks need extra rights on Windows")
def test_installer_never_writes_through_a_dangling_symlink(tmp_path):
    target = tmp_path / "app"
    target.mkdir()
    outside = tmp_path / "outside.md"
    (target / "AGENTS.md").symlink_to(outside)
    subprocess.run([sys.executable, str(REPO / "scripts" / "install.py"), str(target), "--force"],
                   capture_output=True, text=True, check=True)
    assert not outside.exists()


def test_installer_dry_run_changes_nothing(tmp_path):
    proc = subprocess.run([sys.executable, str(REPO / "scripts" / "install.py"), str(tmp_path), "--dry-run"],
                          capture_output=True, text=True)
    assert proc.returncode == 0
    assert "[dry run] copy" in proc.stdout
    assert "[dry run] create" in proc.stdout
    assert list(tmp_path.iterdir()) == []
