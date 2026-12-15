"""The file the team app opens: who can move a card forward, and what must not leak."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "tests"))

from aivibes.app_export import code_of, export, signers_of, waiting  # noqa: E402
from aivibes.team import plan  # noqa: E402
import export_app  # noqa: E402
from test_team import TEAM, signed  # noqa: E402
from test_v03 import card  # noqa: E402

DEMO = REPO / "examples" / "demo-project"


def wait(c, team=TEAM, second=None):
    return waiting(plan(c, team, second), signers_of(c["review"]))


def test_without_a_team_anyone_can_sign():
    w = wait(card(scope={"files": ["a.py"]}), None)
    assert w == {"state": "waiting", "people": [], "anyone": True, "blocked": False}


def test_signed_card_is_done():
    assert wait(signed(card(scope={"files": ["a.py"]}), "samiriggui-code"), None)["state"] == "done"


def test_owner_is_named_and_nobody_else():
    w = wait(card(scope={"files": ["site/page.tsx"]}))
    assert w["people"] == ["samiriggui-code"] and not w["anyone"]


def test_critical_territory_waits_for_the_owner_and_one_more():
    w = wait(card(scope={"files": ["src/paiement/carte.py"]}))
    assert w["people"] == ["karim"] and w["anyone"] and not w["blocked"]


def test_after_an_outsider_signed_only_the_owner_can_finish():
    w = wait(signed(card(scope={"files": ["src/paiement/carte.py"]}), "lina"))
    assert w["people"] == ["karim"] and not w["anyone"]


def test_two_signatures_cannot_fill_every_seat():
    # Owner karim and specialist lina are both needed, and someone else already signed.
    c = card(scope={"files": ["src/paiement/carte.py"]}, capabilities={"network": True, "shell": False})
    assert wait(c)["people"] == ["karim", "lina"] and not wait(c)["blocked"]
    w = wait(signed(c, "samiriggui-code"))
    assert w["blocked"] and w["people"] == [] and not w["anyone"]


def test_a_seat_without_any_candidate_blocks_the_card():
    team = {**TEAM, "members": []}
    assert wait(card(capabilities={"network": True, "shell": False}), team)["blocked"]


def test_code_never_leaves_the_project_and_hides_secrets(tmp_path):
    root = tmp_path / "p"
    root.mkdir()
    (tmp_path / "outside.txt").write_text("private")
    (root / "key.py").write_text("K = '" + "AKIA" + "A" * 16 + "'\n")
    (root / "link.py").symlink_to(tmp_path / "outside.txt") if sys.platform != "win32" else None
    (root / "ok.py").write_text("x = 1\n")
    assert code_of(root.resolve(), "../outside.txt") == {"path": "../outside.txt", "skipped": "absent"}
    assert code_of(root.resolve(), "link.py")["skipped"] == "absent"
    assert code_of(root.resolve(), "key.py") == {"path": "key.py", "skipped": "secret"}
    assert code_of(root.resolve(), "ok.py")["lines"] == ["x = 1"]


def test_export_of_the_demo_project():
    data = export(DEMO, code=True)
    assert data["format"] == "ai-vibes-app" and not data["team"]["on"] and len(data["cards"]) == 6
    by_id = {c["id"]: c for c in data["cards"]}
    assert by_id["2026-12-01-login"]["waiting"]["state"] == "done"
    assert by_id["2026-12-01-login"]["code"] == [], "signed cards do not carry their code"
    assert by_id["2026-12-04-cart"]["code"][0]["lines"]
    assert all(not c["code"] for c in export(DEMO)["cards"]), "no code unless asked"


def test_project_rules_in_python_are_not_run(tmp_path):
    import shutil
    root = tmp_path / "p"
    shutil.copytree(DEMO, root)
    (root / ".aivibes" / "rules" / "boom.py").write_text("raise SystemExit('project code was run')")
    assert len(export(root)["cards"]) == 6


def test_a_broken_card_is_listed_not_hidden(tmp_path):
    d = tmp_path / ".aivibes" / "fiches"
    d.mkdir(parents=True)
    (d / "bad.yaml").write_text("id: bad\n")
    c, = export(tmp_path)["cards"]
    assert c["broken"] and c["findings"]


def test_command_line(tmp_path, capsys):
    out = tmp_path / "e.json"
    assert export_app.main([str(DEMO), "--out", str(out), "--name", "Démo"]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["name"] == "Démo"
    assert export_app.main([str(tmp_path)]) == 1
