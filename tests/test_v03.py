"""v0.3: scope patterns, legacy cards, the sign CLI and GitHub proofs.

GitHub is never called here: proofs.http_get is replaced by a fake API.
Run: python -m pytest -q tests
"""
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from aivibes import proofs  # noqa: E402
from aivibes.engine import run, to_json, to_markdown  # noqa: E402
from aivibes.proofs import GitHub  # noqa: E402
import sign_fiches  # noqa: E402

SHA = "a" * 40


def card(**over):
    base = {
        "spec": "0.2", "id": "2026-12-12-x", "scope": {"files": ["src/a.py"]},
        "origin": {"type": "ai", "model": "m", "captured": False},
        "purpose": "does x", "why": "need x",
        "capabilities": {"network": False, "shell": False},
        "risks": ["r"], "not_checked": ["n"],
        "review": {"by": "TODO", "date": "TODO", "depth": "none"},
    }
    base.update(over)
    return base


def git(cwd, *args, user="t", email="t@example.invalid"):
    return subprocess.run(["git", "-c", f"user.name={user}", "-c", f"user.email={email}", *args],
                          cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def project(tmp_path):
    for rel in ("src/a.py", "src/paiement/carte.py", "src/paiement/virement.py", "lib/old.js"):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x = 1\n")
    (tmp_path / ".aivibes" / "fiches").mkdir(parents=True)
    return tmp_path


def add(root, c):
    (root / ".aivibes" / "fiches" / f"{c['id']}.yaml").write_text(yaml.safe_dump(c, allow_unicode=True))


def status(result, file):
    return next(f for f in result.files if f.file == file)


# --------------------------------------------------------------------------- scope patterns


def test_glob_in_scope_covers_every_matching_file(project):
    add(project, card(scope={"files": ["src/paiement/**"]}))
    r = run(project, allow_pending_review=True)
    assert status(r, "src/paiement/carte.py").trust == "declared"
    assert status(r, "src/paiement/virement.py").trust == "declared"
    assert status(r, "src/a.py").trust == "unverified"


def test_pattern_matching_nothing_is_an_error(project):
    add(project, card(scope={"files": ["src/factures/**"]}))
    r = run(project, allow_pending_review=True)
    assert any(f.rule == "builtin/scope-files-exist" and "src/factures/**" in f.message for f in r.errors)


def test_capabilities_are_scanned_in_files_found_by_a_pattern(project):
    (project / "src" / "paiement" / "carte.py").write_text("import requests\nrequests.get('https://x')\n")
    add(project, card(scope={"files": ["src/paiement/*.py"]}))
    r = run(project, allow_pending_review=True)
    assert any(f.rule == "builtin/network-underdeclared" for f in r.errors)


def test_legacy_card_does_not_cover_a_new_change(project):
    legacy = card(id="2026-12-01-heritage", scope={"files": ["**"]},
                  origin={"type": "unknown", "captured": False}, not_checked=["everything written before ai-vibes"])
    add(project, legacy)
    git(project, "init", "-q", "-b", "main")
    git(project, "add", ".")
    git(project, "commit", "-q", "-m", "base")
    r = run(project, allow_pending_review=True)
    assert status(r, "lib/old.js").trust == "unverified"       # covered, honestly unknown
    assert status(r, "lib/old.js").card == "2026-12-01-heritage.yaml"

    git(project, "checkout", "-q", "-b", "feature")
    (project / "lib" / "old.js").write_text("x = 2\n")
    git(project, "commit", "-qam", "change")
    r = run(project, base="main", allow_pending_review=True)
    assert any(f.rule == "builtin/uncovered" and f.file == "lib/old.js" for f in r.errors)

    add(project, card(id="2026-12-12-old", scope={"files": ["lib/old.js"]}))
    git(project, "add", ".")
    git(project, "commit", "-qm", "card")
    r = run(project, base="main", allow_pending_review=True)
    assert not [f for f in r.errors if f.rule == "builtin/uncovered"]


# --------------------------------------------------------------------------- sign CLI

CARD_TEXT = """spec: "0.2"
id: 2026-12-12-x
scope:
  files:
    - src/a.py
origin:
  type: ai
  model: m
  captured: false
  date: "2026-12-12"
purpose: does x   # a comment that must survive
why: need x
capabilities:
  network: false
  shell: false
risks:
  - r
not_checked:
  - n
review:
  by: TODO
  date: TODO
  depth: none
"""


def test_sign_changes_only_the_review_block(tmp_path):
    p = tmp_path / "c.yaml"
    p.write_text(CARD_TEXT)
    new = sign_fiches.sign(p, "samiriggui-code", "full", "2026-12-12", second=False)
    assert yaml.safe_load(new)["review"] == {"by": "samiriggui-code", "date": "2026-12-12", "depth": "full"}
    assert new.split("review:")[0] == CARD_TEXT.split("review:")[0]   # comment and order kept


def test_sign_repairs_a_lost_review_line(tmp_path):
    p = tmp_path / "c.yaml"
    p.write_text(CARD_TEXT.replace("review:\n", ""))
    with pytest.raises(yaml.YAMLError):
        yaml.safe_load(p.read_text())
    new = sign_fiches.sign(p, "samiriggui-code", "full", "2026-12-12", second=False)
    data = yaml.safe_load(new)
    assert data["review"]["by"] == "samiriggui-code"
    assert data["origin"]["date"] == "2026-12-12"   # origin.date is not mistaken for a review


def test_second_reviewer_must_be_someone_else(tmp_path):
    p = tmp_path / "c.yaml"
    p.write_text(CARD_TEXT)
    with pytest.raises(SystemExit):
        sign_fiches.sign(p, "bob", "full", "2026-12-12", second=True)    # no first review yet
    p.write_text(sign_fiches.sign(p, "alice", "full", "2026-12-12", second=False))
    with pytest.raises(SystemExit):
        sign_fiches.sign(p, "alice", "full", "2026-12-12", second=True)
    new = sign_fiches.sign(p, "bob", "full", "2026-12-13", second=True)
    review = yaml.safe_load(new)["review"]
    assert review["by"] == "alice" and review["second"] == {"by": "bob", "date": "2026-12-13", "depth": "full"}


def test_sign_cli_pending_signs_only_todo_cards(tmp_path, monkeypatch):
    cards = tmp_path / ".aivibes" / "fiches"
    cards.mkdir(parents=True)
    (cards / "todo.yaml").write_text(CARD_TEXT)
    done = CARD_TEXT.replace("by: TODO", "by: alice").replace("date: TODO", 'date: "2026-12-01"')
    (cards / "done.yaml").write_text(done)
    monkeypatch.chdir(tmp_path)
    assert sign_fiches.main(["--by", "samiriggui-code", "--pending", "--date", "2026-12-12"]) == 0
    assert yaml.safe_load((cards / "todo.yaml").read_text())["review"]["by"] == "samiriggui-code"
    assert (cards / "done.yaml").read_text() == done


# --------------------------------------------------------------------------- GitHub proofs


class FakeGitHub:
    """Answers API paths from a dict; records what was asked."""
    def __init__(self, answers):
        self.answers, self.asked = answers, []

    def __call__(self, url, token):
        path = url.split("/repos/o/r/")[1].split("?")[0]
        self.asked.append(path)
        if path not in self.answers:
            raise AssertionError(f"unexpected API call {path}")
        return self.answers[path]


def gh():
    return GitHub("o/r", 7, SHA, "samiriggui-code", "token", job="cards-and-tests")


def runs(*items):
    return {"total_count": len(items), "check_runs": [
        {"name": n, "status": s, "conclusion": c} for n, s, c in items]}


def status_of(*items):
    return {"statuses": [{"context": c, "state": s, "description": d, "target_url": "https://v"}
                         for c, s, d in items]}


def proof_project(tmp_path, config, review=None, author="samiriggui-code"):
    """A git project whose card was signed in its own commit, by `author`."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("def test(): pass\n")
    (tmp_path / ".aivibes" / "fiches").mkdir(parents=True)
    (tmp_path / ".aivibes" / "config.yaml").write_text(yaml.safe_dump({"proofs": config}))
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "base")
    git(tmp_path, "checkout", "-q", "-b", "feature")
    c = card(tests=["tests/test_a.py"], checks={"sast": "0"})
    add(tmp_path, c)
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "code and card")
    if review:
        c["review"] = review
        add(tmp_path, c)
        git(tmp_path, "commit", "-qam", "sign", user=author, email=f"{author}@example.invalid")
    return tmp_path, git(tmp_path, "log", "-1", "--format=%H")


SIGNED = {"by": "samiriggui-code", "date": "2026-12-12", "depth": "full"}


def test_without_github_context_proofs_are_not_checked_not_invented(tmp_path):
    root, _ = proof_project(tmp_path, {"checks": "required", "approval": "solo"}, SIGNED)
    r = run(root, base="main")
    assert not r.errors
    assert {p.status for p in r.proofs} == {"not-checked"}
    assert status(r, "src/a.py").trust == "human-reviewed" and status(r, "src/a.py").proof == ""


def test_green_checks_vercel_and_verified_signature(tmp_path, monkeypatch):
    root, sign_sha = proof_project(tmp_path, {"checks": "required", "vercel": "required",
                                              "coderabbit": "optional", "approval": "solo",
                                              "ignore_checks": ["Vercel Preview Comments"]}, SIGNED)
    api = FakeGitHub({
        f"commits/{SHA}/check-runs": runs(("tests", "completed", "success"),
                                           ("cards-and-tests", "in_progress", None),   # the job itself
                                           ("Vercel Preview Comments", "in_progress", None)),
        f"commits/{SHA}/status": status_of(("Vercel", "success", "Deployment has completed"),
                                           ("CodeRabbit", "success", "Review skipped")),
        "pulls/7/reviews": [],
        f"commits/{sign_sha}": {"author": {"login": "samiriggui-code"}, "html_url": "https://c",
                                "commit": {"verification": {"verified": True}}},
    })
    monkeypatch.setattr(proofs, "http_get", api)
    r = run(root, base="main", github=gh())
    assert not r.errors, r.errors
    got = {p.name: p.status for p in r.proofs}
    assert got == {"checks": "ok", "vercel": "ok", "coderabbit": "missing",
                   "approval:2026-12-12-x.yaml": "ok"}
    assert [f.severity for f in r.findings if f.rule == "github/coderabbit"] == ["warning"]
    a = status(r, "src/a.py")
    assert a.trust == "human-reviewed" and "verified commit" in a.proof
    md = to_markdown(r)
    assert "## Preuves GitHub" in md and "✅ prouvé" in md and "Preuve de signature" in md
    assert '"proofs"' in to_json(r)


def test_failed_check_and_failed_vercel_are_errors(tmp_path, monkeypatch):
    root, _ = proof_project(tmp_path, {"checks": "required", "vercel": "required"})
    monkeypatch.setattr(proofs, "http_get", FakeGitHub({
        f"commits/{SHA}/check-runs": runs(("tests", "completed", "failure")),
        f"commits/{SHA}/status": status_of(("Vercel", "failure", "Build failed")),
    }))
    r = run(root, base="main", allow_pending_review=True, github=gh())
    assert {f.rule for f in r.errors} == {"github/checks", "github/vercel"}


def test_pending_check_is_only_a_warning(tmp_path, monkeypatch):
    root, _ = proof_project(tmp_path, {"checks": "required"})
    monkeypatch.setattr(proofs, "http_get", FakeGitHub({
        f"commits/{SHA}/check-runs": runs(("tests", "queued", None)),
    }))
    r = run(root, base="main", allow_pending_review=True, github=gh())
    assert not r.errors
    assert [f.rule for f in r.warnings if f.rule.startswith("github/")] == ["github/checks"]


def test_signature_written_by_someone_else_lowers_the_card(tmp_path, monkeypatch):
    root, sign_sha = proof_project(tmp_path, {"approval": "solo"}, SIGNED, author="mallory")
    monkeypatch.setattr(proofs, "http_get", FakeGitHub({
        f"commits/{sign_sha}": {"author": {"login": "mallory"}, "commit": {"verification": {"verified": True}}},
    }))
    r = run(root, base="main", github=gh())
    assert [f.rule for f in r.errors] == ["github/approval"]
    assert "by mallory" in r.errors[0].message
    assert status(r, "src/a.py").trust == "unverified"


def test_unverified_signature_commit_is_refused(tmp_path, monkeypatch):
    root, sign_sha = proof_project(tmp_path, {"approval": "solo"}, SIGNED)
    monkeypatch.setattr(proofs, "http_get", FakeGitHub({
        f"commits/{sign_sha}": {"author": {"login": "samiriggui-code"},
                                "commit": {"verification": {"verified": False}}},
    }))
    r = run(root, base="main", github=gh())
    assert [f.rule for f in r.errors] == ["github/approval"] and "not verified" in r.errors[0].message


def test_team_approval_needs_someone_other_than_the_author(tmp_path, monkeypatch):
    review = {"by": "alice", "date": "2026-12-12", "depth": "full"}
    root, _ = proof_project(tmp_path, {"approval": "team"}, review)
    reviews = [{"user": {"login": "alice"}, "state": "APPROVED", "commit_id": "old"}]
    monkeypatch.setattr(proofs, "http_get", FakeGitHub({"pulls/7/reviews": reviews}))
    r = run(root, base="main", github=gh())
    assert [f.rule for f in r.errors] == ["github/approval"]          # approved an older commit

    reviews.append({"user": {"login": "alice"}, "state": "APPROVED", "commit_id": SHA})
    r = run(root, base="main", github=gh())
    assert not r.errors and status(r, "src/a.py").proof.startswith("approved on GitHub by alice")

    review["by"] = "samiriggui-code"   # the PR author
    (tmp_path / "b").mkdir()
    root2, _ = proof_project(tmp_path / "b", {"approval": "team"}, review)
    r = run(root2, base="main", github=gh())
    assert "cannot approve" in r.errors[0].message


def test_cards_outside_the_pull_request_are_not_asked_about(tmp_path, monkeypatch):
    root, _ = proof_project(tmp_path, {"approval": "solo"}, SIGNED)
    git(root, "checkout", "-q", "-b", "next")
    api = FakeGitHub({})
    monkeypatch.setattr(proofs, "http_get", api)
    r = run(root, base="feature", github=gh())
    assert api.asked == [] and not r.errors


def test_bad_proof_level_is_refused(tmp_path):
    root, _ = proof_project(tmp_path, {"checks": "maybe"})
    with pytest.raises(SystemExit):
        run(root, base="main", github=gh())


def test_github_context_is_read_from_the_actions_event(tmp_path, monkeypatch):
    event = tmp_path / "event.json"
    event.write_text('{"pull_request": {"number": 7, "head": {"sha": "%s"}, "user": {"login": "sam"}}}' % SHA)
    monkeypatch.setenv("GITHUB_TOKEN", "t")
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    g = GitHub.from_env()
    assert (g.repo, g.pr, g.sha, g.author) == ("o/r", 7, SHA, "sam")
    monkeypatch.delenv("GITHUB_TOKEN")
    monkeypatch.delenv("GH_TOKEN", raising=False)
    assert GitHub.from_env() is None


# --------------------------------------------------------------------------- changed after signature


def test_code_changed_after_signature_needs_a_new_one(tmp_path):
    root, _ = proof_project(tmp_path, {}, SIGNED)
    assert not run(root, base="main").errors

    (root / "src" / "a.py").write_text("x = 2\n")
    git(root, "commit", "-qam", "tweak after review", user="Claude", email="c@example.invalid")
    r = run(root, base="main")
    err = [f for f in r.errors if f.rule == "builtin/changed-after-signature"]
    assert err and "by Claude: tweak after review" in err[0].message and "sign_fiches.py" in err[0].message
    assert status(r, "src/a.py").trust == "unverified"

    # signing again (same person, new date and time) clears it
    c = yaml.safe_load((root / ".aivibes" / "fiches" / "2026-12-12-x.yaml").read_text())
    c["review"]["date"] = "2026-12-12 14:05"
    add(root, c)
    git(root, "commit", "-qam", "sign again", user="samiriggui-code")
    assert not run(root, base="main").errors


def test_putting_back_a_lost_review_key_is_not_a_signature(tmp_path):
    root, _ = proof_project(tmp_path, {}, SIGNED)
    card_path = root / ".aivibes" / "fiches" / "2026-12-12-x.yaml"
    text = card_path.read_text()
    signed_sha = git(root, "log", "-1", "--format=%H")
    card_path.write_text(text.replace("review:\n", ""))
    git(root, "commit", "-qam", "slip", user="samiriggui-code")
    card_path.write_text(text)
    git(root, "commit", "-qam", "restore review key", user="Claude")
    from aivibes.core import signature_commit
    assert signature_commit(root, ".aivibes/fiches/2026-12-12-x.yaml") != git(root, "log", "-1", "--format=%H")
    assert signature_commit(root, ".aivibes/fiches/2026-12-12-x.yaml") in (signed_sha, git(root, "log", "-2", "--format=%H").splitlines()[1])


def test_other_pull_requests_merged_in_do_not_count(tmp_path):
    root, _ = proof_project(tmp_path, {}, SIGNED)
    git(root, "checkout", "-q", "main")
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / "a.py").write_text("x = 1\n# from another PR\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "other PR")
    git(root, "checkout", "-q", "feature")
    git(root, "merge", "-q", "-X", "theirs", "--no-edit", "main")
    assert not [f for f in run(root, base="main").errors if f.rule == "builtin/changed-after-signature"]


def test_sign_cli_dates_to_the_minute_by_default(tmp_path, monkeypatch):
    cards = tmp_path / ".aivibes" / "fiches"
    cards.mkdir(parents=True)
    (cards / "todo.yaml").write_text(CARD_TEXT)
    monkeypatch.chdir(tmp_path)
    sign_fiches.main(["--by", "samiriggui-code", "--pending"])
    date = yaml.safe_load((cards / "todo.yaml").read_text())["review"]["date"]
    assert len(date) == 16 and date[10] == " "


# --------------------------------------------------------------------------- waiting for checks


def test_validator_waits_for_running_checks_before_judging(tmp_path, monkeypatch):
    root, _ = proof_project(tmp_path, {"checks": "required", "wait_for_checks": 600})
    answers = iter([runs(("tests", "in_progress", None)), runs(("tests", "in_progress", None)),
                    runs(("tests", "completed", "failure"))])
    monkeypatch.setattr(proofs, "http_get", lambda url, token: next(answers))
    slept = []
    monkeypatch.setattr(proofs, "sleep", slept.append)
    r = run(root, base="main", allow_pending_review=True, github=gh())
    assert len(slept) == 2 and [f.rule for f in r.errors] == ["github/checks"]   # the late failure is caught


def test_waiting_gives_up_after_the_limit(tmp_path, monkeypatch):
    root, _ = proof_project(tmp_path, {"checks": "required", "wait_for_checks": 60})
    monkeypatch.setattr(proofs, "http_get", lambda url, token: runs(("tests", "queued", None)))
    now = [0.0]
    monkeypatch.setattr(proofs, "clock", lambda: now[0])
    monkeypatch.setattr(proofs, "sleep", lambda s: now.__setitem__(0, now[0] + s))
    r = run(root, base="main", allow_pending_review=True, github=gh())
    assert not r.errors and [f.rule for f in r.warnings if f.rule.startswith("github/")] == ["github/checks"]
    assert now[0] >= 60
