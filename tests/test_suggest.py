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
        self.sent, self.existing, self.fail = [], list(existing), fail

    def get(self, url, token):
        return self.existing if "/comments" in url else []

    def send(self, method, url, token, body=None):
        if self.fail and url.endswith("/reviews"):
            raise urllib.error.HTTPError(url, self.fail, "no", {}, io.BytesIO(b""))
        self.sent.append((url.split("/repos/o/r/")[1], body))


def setup(monkeypatch, fake):
    monkeypatch.setattr(proofs, "http_get", fake.get)
    monkeypatch.setattr(suggest, "http_send", fake.send)
    return GitHub("o/r", 9, SHA, "samiriggui-code", "t", head_ref="feature")


def test_two_suggestions_replace_exactly_the_review_block(tmp_path, monkeypatch):
    root = project(tmp_path)
    fake = Fake()
    done = suggest.post(setup(monkeypatch, fake), root, "main", now="2026-12-12 14:00")
    assert len(done) == 2 and len(fake.sent) == 2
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
    again = Fake(existing=[{"body": p["comments"][0]["body"]} for _, p in first.sent])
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
    assert len(done) == 2 and "code changed after the signature" in fake.sent[0][1]["comments"][0]["body"]


def test_block_outside_the_diff_falls_back_to_a_plain_comment(tmp_path, monkeypatch):
    root = project(tmp_path)
    fake = Fake(fail=422)
    done = suggest.post(setup(monkeypatch, fake), root, "main", now="2026-12-12 14:00")
    assert [u for u, _ in fake.sent] == ["issues/9/comments", "issues/9/comments"]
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


def test_sign_page_link_when_the_project_has_one(tmp_path, monkeypatch):
    root = project(tmp_path)
    (root / ".aivibes" / "config.yaml").write_text("sign_page: https://example.org/signer/\n")
    fake = Fake()
    suggest.post(setup(monkeypatch, fake), root, "main", now="2026-12-12 14:00")
    bodies = [payload["comments"][0]["body"] for _, payload in fake.sent]
    assert len(bodies) == 2 and all("](https://example.org/signer/)" in b for b in bodies)
    # the suggestion itself is unchanged: the link sits above it
    assert all(b.split("```suggestion\n")[1].startswith("review:") for b in bodies)


def test_no_sign_page_link_by_default(tmp_path, monkeypatch):
    root = project(tmp_path)
    fake = Fake()
    suggest.post(setup(monkeypatch, fake), root, "main", now="2026-12-12 14:00")
    assert not any("Signer" in payload["comments"][0]["body"] for _, payload in fake.sent)
