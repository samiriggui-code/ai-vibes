"""One-click signatures: the suggestions posted on a pull request. GitHub is faked."""
import io
import subprocess
import sys
import urllib.error
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "tests"))

from aivibes import proofs, suggest  # noqa: E402
from aivibes.proofs import GitHub  # noqa: E402
from test_v03 import CARD_TEXT, git  # noqa: E402

SHA = "b" * 40


def project(tmp_path, card_text=CARD_TEXT):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n")
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "base")
    git(tmp_path, "checkout", "-qb", "feature")
    cards = tmp_path / ".aivibes" / "fiches"
    cards.mkdir(parents=True)
    (cards / "2026-12-12-x.yaml").write_text(card_text)
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "card")
    return tmp_path


class Fake:
    def __init__(self, existing=(), fail=None):
        self.sent, self.methods, self.existing, self.fail = [], [], list(existing), fail

    def get(self, url, token):
        return self.existing if "/comments" in url else []

    def send(self, method, url, token, body=None):
        if self.fail and url.endswith("/reviews"):
            raise urllib.error.HTTPError(url, self.fail, "no", {}, io.BytesIO(b""))
        self.sent.append((url.split("/repos/o/r/")[1], body))
        self.methods.append(method)
        return {"html_url": f"https://github.com/o/r/pull/9#{len(self.sent)}"}


def setup(monkeypatch, fake):
    monkeypatch.setattr(proofs, "http_get", fake.get)
    monkeypatch.setattr(suggest, "http_send", fake.send)
    return GitHub("o/r", 9, SHA, "samiriggui-code", "t", head_ref="feature")


def test_two_suggestions_replace_exactly_the_review_block(tmp_path, monkeypatch):
    root = project(tmp_path)
    fake = Fake()
    done = suggest.post(setup(monkeypatch, fake), root, "main", now="2026-12-12 14:00")
    assert len(done) == 3 and len(fake.sent) == 3   # two buttons, then the list of cards
    assert "#1" in fake.sent[2][1]["body"] and "#2" in fake.sent[2][1]["body"]
    lines = CARD_TEXT.splitlines()
    start = lines.index("review:") + 1
    for (url, payload), depth in zip(fake.sent, ("full", "skimmed")):
        assert url == "pulls/9/reviews" and payload["commit_id"] == SHA
        c = payload["comments"][0]
        assert (c["path"], c["start_line"], c["line"]) == (".aivibes/fiches/2026-12-12-x.yaml", start, start + 3)
        block = c["body"].split("```suggestion\n")[1].split("\n```")[0]
        # what GitHub will commit: the card, with exactly this block in place of the old one
        new = "\n".join(lines[:start - 1] + block.splitlines() + lines[start + 3:]) + "\n"
        assert yaml.safe_load(new)["review"] == {"by": "samiriggui-code", "date": "2026-12-12 14:00", "depth": depth}
        assert block.splitlines()[1] == "  by: samiriggui-code"   # two spaces, never more


def test_no_duplicate_on_the_same_commit(tmp_path, monkeypatch):
    root = project(tmp_path)
    first = Fake()
    gh = setup(monkeypatch, first)
    suggest.post(gh, root, "main", now="2026-12-12 14:00")
    again = Fake(existing=[{"body": p["comments"][0]["body"]} for _, p in first.sent[:2]])
    setup(monkeypatch, again)
    assert suggest.post(gh, root, "main") == [] and again.sent == []


def test_signed_card_gets_nothing_until_code_changes(tmp_path, monkeypatch):
    signed = CARD_TEXT.replace("by: TODO", "by: samiriggui-code").replace("date: TODO", 'date: "2026-12-12"')
    root = project(tmp_path, signed)
    fake = Fake()
    gh = setup(monkeypatch, fake)
    assert suggest.post(gh, root, "main") == []
    (root / "src" / "a.py").write_text("x = 2\n")
    git(root, "commit", "-qam", "late change")
    done = suggest.post(gh, root, "main", now="2026-12-12 15:00")
    assert len(done) == 3 and "code changed after the signature" in fake.sent[0][1]["comments"][0]["body"]


def test_block_outside_the_diff_falls_back_to_a_plain_comment(tmp_path, monkeypatch):
    root = project(tmp_path)
    fake = Fake(fail=422)
    done = suggest.post(setup(monkeypatch, fake), root, "main", now="2026-12-12 14:00")
    assert [u for u, _ in fake.sent] == ["issues/9/comments"] * 3
    assert "edit/feature/.aivibes/fiches/2026-12-12-x.yaml" in fake.sent[0][1]["body"]
    assert done[0].startswith("posted signature instructions")


def test_fork_without_write_permission_is_skipped(tmp_path, monkeypatch):
    root = project(tmp_path)
    fake = Fake(fail=403)
    done = suggest.post(setup(monkeypatch, fake), root, "main")
    assert fake.sent == [] and "fork" in done[-1]


def test_cli_does_nothing_without_pull_request_context(tmp_path, monkeypatch):
    for v in ("GITHUB_TOKEN", "GH_TOKEN", "GITHUB_EVENT_PATH"):
        monkeypatch.delenv(v, raising=False)
    out = subprocess.run([sys.executable, str(REPO / "scripts" / "suggest_signatures.py"), "--base", "main"],
                         capture_output=True, text=True, cwd=tmp_path)
    assert out.returncode == 0 and "no GitHub pull request context" in out.stdout


def test_old_buttons_go_away_and_the_list_is_updated_in_place(tmp_path, monkeypatch):
    root = project(tmp_path)
    old = suggest.MARKER.format(card="2026-12-12-x.yaml", sha="0" * 40, depth="full")
    bot, human = {"login": "github-actions[bot]"}, {"login": "someone"}
    fake = Fake()
    gh = setup(monkeypatch, fake)
    monkeypatch.setattr(proofs, "http_get", lambda url, token: (
        [{"id": 1, "body": old, "user": bot}, {"id": 2, "body": old, "user": human}] if "/pulls/" in url else
        [{"id": 3, "body": suggest.READ_MARK, "user": human}, {"id": 4, "body": suggest.READ_MARK, "user": bot}]))
    suggest.post(gh, root, "main", now="2026-12-12 14:00")
    calls = list(zip(fake.methods, [u for u, _ in fake.sent]))
    assert calls[2:] == [("DELETE", "pulls/comments/1"), ("PATCH", "issues/comments/4")]


def test_the_list_says_when_everything_is_signed(tmp_path, monkeypatch):
    signed = CARD_TEXT.replace("by: TODO", "by: samiriggui-code").replace("date: TODO", 'date: "2026-12-12"')
    root = project(tmp_path, signed)
    fake = Fake(existing=[{"id": 4, "body": suggest.READ_MARK + " old", "user": {"login": "github-actions[bot]"}}])
    gh = setup(monkeypatch, fake)
    assert suggest.post(gh, root, "main") == ["said that every card is signed"]
    assert fake.methods == ["PATCH"] and suggest.ALL_SIGNED in fake.sent[0][1]["body"]
    fake = Fake(existing=[{"id": 4, "body": suggest.READ_MARK + suggest.ALL_SIGNED, "user": {"login": "github-actions[bot]"}}])
    setup(monkeypatch, fake)
    assert suggest.post(gh, root, "main") == [] and fake.sent == []
