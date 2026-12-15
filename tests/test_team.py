"""v0.5 team mode: escalation levels from .aivibes/team.yaml, second signature by comment."""
import base64
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "tests"))

from aivibes import proofs  # noqa: E402
from aivibes.engine import run, to_json, to_markdown  # noqa: E402
from aivibes.team import can_fill, level_of, plan  # noqa: E402
import sign_by_comment  # noqa: E402
from test_comment_sign import FakeApi, HEAD, LINK, event, gh_with  # noqa: E402
from test_suggest import project as git_project  # noqa: E402
from test_v03 import CARD_TEXT, card, project  # noqa: E402,F401

TEAM = {
    "members": [
        {"login": "karim", "specialties": []},
        {"login": "lina", "specialties": ["securite"]},
        {"login": "samiriggui-code", "specialties": []},
    ],
    "territories": [
        {"name": "paiement", "paths": ["src/paiement/**"], "owners": ["karim"], "criticality": "critical"},
        {"name": "site", "paths": ["site/**"], "owners": ["samiriggui-code"]},
    ],
    "specialties": {"securite": {"paths": ["**/auth/**"], "capabilities": ["network", "shell", "secrets"]}},
}


def signed(c, by, second=None, depth="full"):
    c["review"] = {"by": by, "date": "2026-12-15", "depth": depth}
    if second:
        c["review"]["second"] = {"by": second, "date": "2026-12-15", "depth": "full"}
    return c


# --------------------------------------------------------------------------- the plan

def test_no_team_file_keeps_one_signature():
    p = plan(card(), None)
    assert p.level == 1 and p.seats == []


def test_territory_owner_is_level_2():
    p = plan(card(scope={"files": ["site/page.tsx"]}), TEAM)
    assert p.level == 2 and [(s.id, s.candidates) for s in p.seats] == [("owner:site", ["samiriggui-code"])]


def test_capability_calls_the_specialist_level_3():
    c = card(capabilities={"network": True, "shell": False})
    p = plan(c, TEAM)
    assert p.level == 3 and p.seats[0].id == "specialty:securite" and p.seats[0].candidates == ["lina"]
    assert "network" in p.seats[0].reason


def test_critical_territory_needs_two_people_level_4():
    p = plan(card(scope={"files": ["src/paiement/carte.py"]}), TEAM)
    assert p.level == 4 and [s.id for s in p.seats] == ["owner:paiement", "second"]


def test_seats_fill_from_the_two_signatures():
    c = signed(card(scope={"files": ["src/paiement/carte.py"]}), "samiriggui-code")
    p = plan(c, TEAM)
    assert level_of(c, p) == 1 and [s.id for s in p.missing] == ["owner:paiement", "second"]
    assert can_fill(p, "karim", "samiriggui-code") and not can_fill(p, "samiriggui-code", "samiriggui-code")
    c = signed(c, "samiriggui-code", second="karim")
    p = plan(c, TEAM)
    assert p.missing == [] and level_of(c, p) == 4


def test_skimmed_or_unsigned_card_is_level_0():
    c = card(scope={"files": ["site/page.tsx"]})
    assert level_of(c, plan(c, TEAM)) == 0


# --------------------------------------------------------------------------- the validator

def write(project_root, c, team=TEAM):
    (project_root / ".aivibes" / "team.yaml").write_text(yaml.safe_dump(team))
    (project_root / "tests").mkdir(exist_ok=True)
    (project_root / ".aivibes" / "fiches" / "x.yaml").write_text(yaml.safe_dump(c))


def test_missing_specialist_is_an_error_with_names(project):
    (project / "src" / "auth").mkdir()
    (project / "src" / "auth" / "login.py").write_text("x = 1\n")
    write(project, signed(card(scope={"files": ["src/auth/login.py"]}), "samiriggui-code"))
    res = run(project)
    errs = [f for f in res.errors if f.rule == "team/escalation"]
    assert len(errs) == 1 and "specialty:securite" in errs[0].message and "lina" in errs[0].message
    report = __import__("json").loads(to_json(res))
    assert report["team"]["x.yaml"]["level_required"] == 3
    assert report["team"]["x.yaml"]["seats"][0]["signed_by"] == ""
    assert "Qui doit relire" in to_markdown(res)


def test_specialist_as_second_signature_passes(project):
    (project / "src" / "auth").mkdir()
    (project / "src" / "auth" / "login.py").write_text("x = 1\n")
    write(project, signed(card(scope={"files": ["src/auth/login.py"]}), "samiriggui-code", second="lina"))
    res = run(project)
    assert not [f for f in res.errors if f.rule == "team/escalation"]
    assert res.team["x.yaml"]["level_reached"] == 3


def test_without_team_file_nothing_changes(project):
    (project / ".aivibes" / "fiches" / "x.yaml").write_text(yaml.safe_dump(signed(card(), "samiriggui-code")))
    res = run(project)
    assert res.team == {} and "team" in to_json(res) and "Qui doit relire" not in to_markdown(res)


# --------------------------------------------------------------------------- signing by comment

def trusted_with_team(tmp_path):
    t = tmp_path / "trusted"
    (t / ".aivibes").mkdir(parents=True)
    (t / ".aivibes" / "team.yaml").write_text(yaml.safe_dump(TEAM))
    return t


def critical_signed_card():
    return CARD_TEXT.replace("by: TODO", "by: samiriggui-code").replace("date: TODO", 'date: "2026-12-14"') \
        .replace("depth: none", "depth: full").replace('spec: "0.2"', 'spec: "0.2"\ncriticality: critical')


def test_outside_reviewer_in_the_team_signs_second_with_read_role(tmp_path):
    (tmp_path / "p").mkdir()
    root = git_project(tmp_path / "p", critical_signed_card())
    api = FakeApi(permission="read")
    out = sign_by_comment.run(api, event(who="lina"), root, "main", "2026-12-15 09:06",
                              trusted=trusted_with_team(tmp_path))
    assert out.startswith("signed 2026-12-12-x.yaml (2e signature) (full) for lina")
    added = api.sent[0][1]["variables"]["input"]["fileChanges"]["additions"][0]
    review = yaml.safe_load(base64.b64decode(added["contents"]))["review"]
    assert review["by"] == "samiriggui-code" and review["second"]["by"] == "lina"


def test_read_role_outside_the_team_is_still_refused(tmp_path):
    (tmp_path / "p").mkdir()
    root = git_project(tmp_path / "p", critical_signed_card())
    api = FakeApi(permission="read")
    sign_by_comment.run(api, event(who="visitor"), root, "main", "2026-12-15 09:06",
                        trusted=trusted_with_team(tmp_path))
    assert not any(p.endswith("graphql") for p, _ in api.sent)
    assert "members of the team" in [b["body"] for p, b in api.sent if p.endswith("/comments")][0]


def test_first_signer_cannot_also_be_the_second(tmp_path):
    (tmp_path / "p").mkdir()
    root = git_project(tmp_path / "p", critical_signed_card())
    out = sign_by_comment.run(FakeApi(), event(), root, "main", "2026-12-15 09:06",
                              trusted=trusted_with_team(tmp_path))
    assert out == "nothing to sign"


def test_alone_a_senior_invited_on_github_adds_a_second_opinion(tmp_path):
    (tmp_path / "p").mkdir()
    (tmp_path / "trusted").mkdir()
    root = git_project(tmp_path / "p", critical_signed_card())
    api = FakeApi(permission="write")
    out = sign_by_comment.run(api, event(who="senior"), root, "main", "2026-12-15 09:06", trusted=tmp_path / "trusted")
    assert "(2e signature) (full) for senior" in out
    added = api.sent[0][1]["variables"]["input"]["fileChanges"]["additions"][0]
    review = yaml.safe_load(base64.b64decode(added["contents"]))["review"]
    assert review["by"] == "samiriggui-code" and review["second"]["by"] == "senior"
    out = sign_by_comment.run(FakeApi(permission="write"), event(), root, "main", "2026-12-15 09:07", trusted=tmp_path / "trusted")
    assert out == "nothing to sign"


# --------------------------------------------------------------------------- proofs of both signatures

def test_both_signatures_are_proven(monkeypatch):
    first, second = "1" * 40, "2" * 40
    monkeypatch.setattr(proofs, "signature_commit", lambda root, rel, skip=0: [second, first][skip])
    c = signed(card(), "samiriggui-code", second="lina")
    answers = {
        f"commits/{second}": {"sha": second, "author": {"login": "lina"},
                              "commit": {"verification": {"verified": True}, "message": "sign"}},
        f"commits/{first}": {"sha": first, "author": {"login": "samiriggui-code"},
                             "commit": {"verification": {"verified": True}, "message": "sign"}},
    }
    p = proofs.approval_solo(gh_with(answers), Path("."), "x.yaml", c)
    assert p.status == "ok" and "samiriggui-code" in p.detail and "lina" in p.detail
    answers[f"commits/{first}"]["author"]["login"] = "someone"
    p = proofs.approval_solo(gh_with(answers), Path("."), "x.yaml", c)
    assert p.status == "failed" and "review.by is samiriggui-code" in p.detail


def test_broken_team_file_is_an_error_and_ignored(project):
    write(project, signed(card(), "samiriggui-code"), team={"members": [{"name": "no login"}]})
    res = run(project)
    assert {f.rule for f in res.errors} == {"team/schema"} and res.team == {}
