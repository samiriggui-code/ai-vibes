"""Rule-level tests: trust levels, YAML and Python rules, second review. Run: python -m pytest -q tests"""
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from aivibes.engine import run, to_json, to_markdown  # noqa: E402


def card(**over):
    base = {
        "spec": "0.2", "id": "2026-12-11-x", "scope": {"files": ["src/a.py"]},
        "origin": {"type": "ai", "model": "m", "captured": False},
        "purpose": "does x", "why": "need x",
        "capabilities": {"network": False, "shell": False},
        "risks": ["r"], "not_checked": ["n"],
        "review": {"by": "TODO", "date": "TODO", "depth": "none"},
    }
    for k, v in over.items():
        base[k] = v
    return base


@pytest.fixture
def project(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n")
    (tmp_path / ".aivibes" / "fiches").mkdir(parents=True)

    return Project(tmp_path)


class Project(type(Path())):
    """tmp_path plus add(card) to write a card file."""
    def add(self, c):
        p = self / ".aivibes" / "fiches" / f"{c['id']}.yaml"
        p.write_text(yaml.safe_dump(c, allow_unicode=True))


def level(result, file="src/a.py"):
    return next(f for f in result.files if f.file == file).trust


def rules_hit(result):
    return {f.rule for f in result.findings}


def test_file_without_card_is_unverified(project):
    r = run(project)
    assert level(r) == "unverified"
    assert r.files[0].reason == "aucune fiche ne couvre ce fichier"


def test_pending_review_is_error_unless_allowed(project):
    project.add(card())
    assert "builtin/pending-review" in {f.rule for f in run(project).errors}
    r = run(project, allow_pending_review=True)
    assert not r.errors and level(r) == "declared"


def test_levels_climb_with_evidence(project):
    (project / "tests").mkdir()
    (project / "tests" / "test_a.py").write_text("def test(): pass\n")
    project.add(card(tests=["tests/test_a.py"], checks={"sast": "0"}))
    assert level(run(project, allow_pending_review=True)) == "tool-checked"
    project.add(card(tests=["tests/test_a.py"], checks={"sast": "0"},
                     review={"by": "alice", "date": "2026-12-11", "depth": "full"}))
    assert level(run(project)) == "human-reviewed"


def test_missing_test_file_stays_declared(project):
    project.add(card(tests=["tests/nope.py"], checks={"sast": "0"}))
    r = run(project, allow_pending_review=True)
    assert level(r) == "declared" and "builtin/tests-exist" in rules_hit(r)


def test_copied_unknown_source_is_unverified(project):
    project.add(card(origin={"type": "copied", "copied_from": "unknown", "captured": False}))
    r = run(project, allow_pending_review=True)
    assert level(r) == "unverified" and "builtin/copied-source" in rules_hit(r)


def test_copied_requires_copied_from(project):
    project.add(card(origin={"type": "copied", "captured": False}))
    assert "builtin/schema" in rules_hit(run(project, allow_pending_review=True))


def test_unknown_origin_needs_not_checked(project):
    project.add(card(origin={"type": "unknown", "captured": False}, not_checked=[]))
    assert "builtin/schema" in rules_hit(run(project, allow_pending_review=True))


def test_critical_card_needs_second_reviewer(project):
    (project / ".aivibes" / "config.yaml").write_text("second_review: {critical_cards: two}\n")
    full = {"by": "alice", "date": "2026-12-11", "depth": "full"}
    project.add(card(criticality="critical", review=full))
    assert "builtin/second-review" in {f.rule for f in run(project).errors}
    project.add(card(criticality="critical", review={**full, "second": {**full}}))
    errs = run(project).errors
    assert any("another person" in f.message for f in errs)
    project.add(card(criticality="critical",
                     review={**full, "second": {"by": "bob", "date": "2026-12-12", "depth": "full"}}))
    assert not run(project).errors


def test_solo_project_signs_critical_cards_alone_but_only_after_a_full_read(project):
    for depth, expected in (("full", set()), ("skimmed", {"builtin/solo-critical"})):
        project.add(card(criticality="critical", review={"by": "alice", "date": "2026-12-11", "depth": depth}))
        assert {f.rule for f in run(project).errors} == expected


def test_a_team_file_even_broken_brings_back_the_two_people_rule(project):
    project.add(card(criticality="critical", review={"by": "alice", "date": "2026-12-11", "depth": "full"}))
    for text in ("members: [{login: alice}, {login: bob}]\n", "members: 3\n"):
        (project / ".aivibes" / "team.yaml").write_text(text)
        assert "builtin/second-review" in {f.rule for f in run(project).errors}


def test_large_change_needs_second_reviewer(project):
    (project / ".aivibes" / "config.yaml").write_text("second_review: {large_change_files: 1}\n")
    (project / "src" / "b.py").write_text("y = 2\n")
    project.add(card(scope={"files": ["src/a.py", "src/b.py"]},
                     review={"by": "alice", "date": "2026-12-11", "depth": "full"}))
    assert "builtin/second-review" in {f.rule for f in run(project).errors}


def test_light_card_one_reviewer_is_enough(project):
    project.add(card(criticality="light", review={"by": "alice", "date": "2026-12-11", "depth": "full"}))
    assert not run(project).errors


def test_network_underdeclared(project):
    (project / "src" / "a.py").write_text("import requests\nrequests.get('https://x')\n")
    project.add(card())
    assert "builtin/network-underdeclared" in rules_hit(run(project, allow_pending_review=True))


def test_stale_card(project):
    project.add(card(scope={"files": ["src/a.py"], "hash": "sha256:old"}))
    assert "builtin/stale" in rules_hit(run(project, allow_pending_review=True))


def test_yaml_rule_forbid_and_require(project):
    (project / "src" / "a.py").write_text("eval(input())\n")
    (project / ".aivibes" / "rules.yaml").write_text(yaml.safe_dump({"rules": [
        {"id": "no-eval", "message": "no eval", "files": "**/*.{py,js}", "forbid": r"\beval\s*\("},
        {"id": "need-how", "message": "explain how", "require": "how", "severity": "warning"},
    ]}))
    project.add(card())
    r = run(project, allow_pending_review=True)
    assert {"no-eval", "need-how"} <= rules_hit(r)
    assert level(r) == "unverified"


def test_python_plugin_and_opt_out(project):
    folder = project / ".aivibes" / "rules"
    folder.mkdir()
    (folder / "mine.py").write_text(
        "from aivibes import rule, Finding\n"
        "@rule('mine/no-ai-without-tool')\n"
        "def check(card, ctx):\n"
        "    if card['origin']['type'] == 'ai' and not card['origin'].get('tool'):\n"
        "        yield Finding.warning('say which tool')\n")
    project.add(card())
    assert "mine/no-ai-without-tool" in rules_hit(run(project, allow_pending_review=True))
    off = run(project, allow_pending_review=True, load_python_rules=False)
    assert "mine/no-ai-without-tool" not in rules_hit(off)


def test_config_turns_rule_off_or_changes_severity(project):
    (project / "src" / "a.py").write_text("import subprocess\n")
    project.add(card())
    cfg = project / ".aivibes" / "config.yaml"
    cfg.write_text("rules: {builtin/shell-underdeclared: 'off'}\n")
    assert "builtin/shell-underdeclared" not in rules_hit(run(project, allow_pending_review=True))
    cfg.write_text("rules: {builtin/shell-underdeclared: warning}\n")
    r = run(project, allow_pending_review=True)
    assert not r.errors and "builtin/shell-underdeclared" in rules_hit(r)


def test_secret_in_card(project):
    project.add(card(how="key sk-" + "a" * 30))
    assert "builtin/secrets" in rules_hit(run(project, allow_pending_review=True))


def test_v01_example_card_still_valid(project):
    example = yaml.safe_load((REPO / "examples" / "fiche-example.yaml").read_text())
    project.add(example)
    assert "builtin/schema" not in rules_hit(run(project))


def test_reports_render(project):
    project.add(card())
    r = run(project, allow_pending_review=True)
    assert "🟠 Déclaré" in to_markdown(r)
    assert '"declared": 1' in to_json(r)


def test_unquoted_yaml_date_is_accepted(project):
    c = card(review={"by": "alice", "date": "DATE", "depth": "full"})
    project.add(c)
    p = project / ".aivibes" / "fiches" / f"{c['id']}.yaml"
    p.write_text(p.read_text().replace("DATE", "2026-12-12"))
    assert "builtin/schema" not in rules_hit(run(project))


def test_v01_card_is_not_failed_for_missing_second_reviewer(project):
    c = card(spec="0.1", review={"by": "alice", "date": "2026-12-11", "depth": "full"})
    c["scope"] = {"files": ["src/a.py"]}
    project.add(c)
    assert "builtin/second-review" not in rules_hit(run(project))


def test_size_threshold_can_be_turned_off(project):
    (project / ".aivibes" / "config.yaml").write_text("second_review: {large_change_files: 'off'}\n")
    (project / "src" / "b.py").write_text("y = 2\n")
    project.add(card(scope={"files": ["src/a.py", "src/b.py"]},
                     review={"by": "alice", "date": "2026-12-11", "depth": "full"}))
    assert not run(project).errors
