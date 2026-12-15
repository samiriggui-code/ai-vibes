"""Signing by comment ("J'ai tout lu" on the pull request). GitHub is faked."""
import base64
import json
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "tests"))

from aivibes import proofs  # noqa: E402
from aivibes.comment_sign import comment_id, depth_of  # noqa: E402
from aivibes.proofs import GitHub, signed_by_comment  # noqa: E402
import sign_by_comment  # noqa: E402
from test_suggest import project  # noqa: E402
from test_v03 import CARD_TEXT  # noqa: E402

HEAD = "c" * 40
PARENT = "d" * 40
LINK = "https://github.com/o/r/pull/7#issuecomment-555"


# --------------------------------------------------------------------------- the phrase

@pytest.mark.parametrize("text, depth", [
    ("J'ai tout lu", "full"), ("j’ai tout lu", "full"), ("  J'ai tout lu ✅ ", "full"), ("Tout lu.", "full"),
    ("I read all of it", "full"), ("J'ai survolé", "skimmed"), ("j'ai survole!", "skimmed"),
    ("I skimmed it", "skimmed"),
    ("Je n'ai pas tout lu", None), ("J'ai tout lu sauf le CSS", None), ("pas survolé", None), ("", None),
])
def test_only_the_phrase_alone_signs(text, depth):
    assert depth_of(text) == depth


def test_comment_id_from_the_commit_message():
    assert comment_id(f"sign: 1 card\n\nSigned-by-comment: {LINK}\nSigner: s") == 555
    assert comment_id("sign: by hand") is None


# --------------------------------------------------------------------------- the proof

class Fake:
    def __init__(self, answers):
        self.answers = answers

    def get(self, path):
        if path not in self.answers:
            raise RuntimeError(f"404 {path}")
        return self.answers[path]


def gh_with(answers):
    g = GitHub("o/r", 7, HEAD, "samiriggui-code", "t")
    g.get = Fake(answers).get
    return g


SIGNED = {"review": {"by": "samiriggui-code", "date": "2026-12-15 09:30", "depth": "full"}}


def bot_commit(verified=True):
    return {"sha": HEAD, "html_url": "https://github.com/o/r/commit/c",
            "author": {"login": "github-actions[bot]"},
            "parents": [{"sha": PARENT}],
            "commit": {"message": f"sign: 1 card(s), full, by samiriggui-code\n\nSigned-by-comment: {LINK}",
                       "verification": {"verified": verified}}}


def answers(**comment):
    c = {"user": {"login": "samiriggui-code"}, "body": "J'ai tout lu", "html_url": LINK,
         "issue_url": "https://api.github.com/repos/o/r/issues/7", "created_at": "2026-12-15T09:29:00Z"}
    c.update(comment)
    return {"issues/comments/555": c,
            f"commits/{PARENT}": {"commit": {"committer": {"date": "2026-12-15T09:20:00Z"}}}}


def test_comment_by_the_signer_after_the_code_proves_the_signature():
    p = signed_by_comment(gh_with(answers()), "x.yaml", SIGNED, bot_commit(), True)
    assert p.status == "ok" and "in a comment" in p.detail and p.url == LINK


@pytest.mark.parametrize("change, why", [
    ({"user": {"login": "someone-else"}}, "signing comment is by someone-else"),
    ({"issue_url": "https://api.github.com/repos/o/r/issues/8"}, "not on pull request #7"),
    ({"body": "J'ai survolé"}, "does not say the card's depth"),
    ({"created_at": "2026-12-15T09:10:00Z"}, "posted before the code"),
])
def test_a_comment_that_does_not_match_fails(change, why):
    p = signed_by_comment(gh_with(answers(**change)), "x.yaml", SIGNED, bot_commit(), True)
    assert p.status == "failed" and why in p.detail


def test_unverified_or_deleted_comment_fails():
    assert "not verified" in signed_by_comment(gh_with(answers()), "x.yaml", SIGNED, bot_commit(False), False).detail
    assert "cannot be read" in signed_by_comment(gh_with({}), "x.yaml", SIGNED, bot_commit(), True).detail


def test_approval_solo_takes_the_comment_path_for_a_ci_commit(monkeypatch):
    g = gh_with({f"commits/{HEAD}": bot_commit(), **answers()})
    monkeypatch.setattr(proofs, "signature_commit", lambda root, rel, skip=0: HEAD)
    assert proofs.approval_solo(g, Path("."), "x.yaml", SIGNED).status == "ok"


def test_a_ci_commit_without_comment_link_is_not_the_signer(monkeypatch):
    c = bot_commit()
    c["commit"]["message"] = "sign: by the bot"
    monkeypatch.setattr(proofs, "signature_commit", lambda root, rel, skip=0: HEAD)
    p = proofs.approval_solo(gh_with({f"commits/{HEAD}": c}), Path("."), "x.yaml", SIGNED)
    assert p.status == "failed" and "github-actions[bot]" in p.detail


def test_dispatched_rerun_finds_the_pull_request_of_its_branch(tmp_path, monkeypatch):
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"ref": "refs/heads/feature"}))
    for k, v in {"GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "o/r", "GITHUB_EVENT_PATH": str(event),
                 "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF_NAME": "feature"}.items():
        monkeypatch.setenv(k, v)
    pr = {"number": 7, "head": {"sha": HEAD, "ref": "feature"}, "user": {"login": "samiriggui-code"}}
    asked = []
    monkeypatch.setattr(proofs, "http_get", lambda url, token: asked.append(url) or [pr])
    g = GitHub.from_env()
    assert (g.pr, g.sha, g.head_ref) == (7, HEAD, "feature")
    assert asked[0].endswith("/repos/o/r/pulls?state=open&head=o:feature")


# --------------------------------------------------------------------------- the workflow script

class FakeApi(sign_by_comment.Api):
    def __init__(self, permission="admin", head_date="2026-12-15T09:00:00Z"):
        super().__init__("o/r", "t")
        self.permission, self.head_date, self.sent = permission, head_date, []

    def get(self, path):
        if path.startswith("collaborators/"):
            return {"permission": self.permission}
        if path == "pulls/7":
            return {"state": "open", "head": {"sha": HEAD, "ref": "feature", "repo": {"full_name": "o/r"}}}
        if path == f"commits/{HEAD}":
            return {"commit": {"committer": {"date": self.head_date}}}
        raise AssertionError(path)

    def send(self, method, path, body=None):
        self.sent.append((path.rsplit("/repos/o/r/", 1)[-1], body))
        if path.endswith("/graphql"):
            return {"data": {"createCommitOnBranch": {"commit": {"oid": "e" * 40, "url": "https://c"}}}}
        return {}


def event(body="J'ai tout lu", who="samiriggui-code", at="2026-12-15T09:05:00Z"):
    return {"issue": {"number": 7, "pull_request": {}},
            "comment": {"id": 555, "body": body, "user": {"login": who}, "html_url": LINK, "created_at": at}}


def test_comment_signs_the_waiting_card_in_one_commit(tmp_path):
    root = project(tmp_path)
    api = FakeApi()
    out = sign_by_comment.run(api, event(), root, "main", "2026-12-15 09:06")
    assert out.startswith("signed 2026-12-12-x.yaml (full)")
    paths = [p for p, _ in api.sent]
    assert paths == ["https://api.github.com/graphql", "issues/comments/555/reactions",
                     "issues/7/comments", "actions/workflows/site.yml/dispatches"]
    variables = api.sent[0][1]["variables"]["input"]
    assert variables["expectedHeadOid"] == HEAD and variables["branch"]["branchName"] == "feature"
    assert f"Signed-by-comment: {LINK}" in variables["message"]["body"]
    added = variables["fileChanges"]["additions"][0]
    card = yaml.safe_load(base64.b64decode(added["contents"]))
    assert added["path"] == ".aivibes/fiches/2026-12-12-x.yaml"
    assert card["review"] == {"by": "samiriggui-code", "date": "2026-12-15 09:06", "depth": "full"}
    assert api.sent[3][1] == {"ref": "feature"}


@pytest.mark.parametrize("ev, api, said", [
    (event(body="Je n'ai pas tout lu"), FakeApi(), None),
    (event(who="visitor"), FakeApi(permission="read"), "only people who can write"),
    (event(at="2026-12-15T08:00:00Z"), FakeApi(), "nouveaux commits sont arrivés après"),
])
def test_refusals(tmp_path, ev, api, said):
    root = project(tmp_path)
    sign_by_comment.run(api, ev, root, "main", "2026-12-15 09:06")
    assert not any(p.endswith("graphql") for p, _ in api.sent)
    texts = [b["body"] for p, b in api.sent if p.endswith("/comments")]
    assert (texts == []) if said is None else (said in texts[0])


def test_nothing_to_sign_when_the_card_is_signed(tmp_path):
    signed = CARD_TEXT.replace("by: TODO", "by: samiriggui-code").replace("date: TODO", 'date: "2026-12-14"') \
        .replace("depth: none", "depth: full")
    root = project(tmp_path, signed)
    api = FakeApi()
    assert sign_by_comment.run(api, event(), root, "main", "2026-12-15 09:06") == "nothing to sign"


def test_suggestions_mention_comments_only_once_the_workflow_is_on_the_base(tmp_path, monkeypatch):
    from aivibes import suggest
    from test_suggest import Fake, setup
    root = project(tmp_path)
    wf = root / ".github" / "workflows" / "sign-by-comment.yml"
    wf.parent.mkdir(parents=True)
    wf.write_text("name: x\n")          # on the pull request only: not yet active
    from test_v03 import git
    git(root, "add", ".")
    git(root, "commit", "-qm", "workflow")
    fake = Fake()
    suggest.post(setup(monkeypatch, fake), root, "main", now="2026-12-15 09:00")
    assert not any("J'ai tout lu** ou" in b["comments"][0]["body"] for _, b in fake.sent)
    git(root, "checkout", "-q", "main")
    git(root, "checkout", "-q", "feature", "--", ".github")
    git(root, "commit", "-qm", "workflow on main")
    git(root, "checkout", "-q", "feature")
    fake = Fake()
    suggest.post(setup(monkeypatch, fake), root, "main", now="2026-12-15 09:00")
    assert all("J'ai tout lu** ou" in b["comments"][0]["body"] for _, b in fake.sent)
