"""Signing with GitHub's green "Run workflow" button (sign-read.yml / sign-skimmed.yml)."""
import base64
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "tests"))

from aivibes import proofs  # noqa: E402
from aivibes.comment_sign import BUTTON_MARK, run_id  # noqa: E402
from aivibes.proofs import signed_by_button  # noqa: E402
from aivibes.suggest import summary_comment  # noqa: E402
import sign_by_button  # noqa: E402
from sign_by_comment import sign_pr  # noqa: E402
from test_comment_sign import FakeApi, HEAD, PARENT, gh_with  # noqa: E402
from test_suggest import project  # noqa: E402

RUN = "https://github.com/o/r/actions/runs/99"


def test_run_id_from_the_commit_message():
    assert run_id(f"sign\n\n{BUTTON_MARK} {RUN}\nSigner: s") == 99
    assert run_id("Signed-by-comment: https://github.com/o/r/pull/7#issuecomment-5") is None


def test_the_button_signs_the_waiting_card(tmp_path):
    root = project(tmp_path)
    api = FakeApi()
    out = sign_pr(api, 7, "samiriggui-code", "skimmed", "2026-12-15T09:05:00Z", RUN, BUTTON_MARK,
                  root, "main", "2026-12-15 09:06")
    assert out.startswith("signed 2026-12-12-x.yaml (skimmed)")
    variables = api.sent[0][1]["variables"]["input"]
    assert f"{BUTTON_MARK} {RUN}" in variables["message"]["body"]
    card = yaml.safe_load(base64.b64decode(variables["fileChanges"]["additions"][0]["contents"]))
    assert card["review"] == {"by": "samiriggui-code", "date": "2026-12-15 09:06", "depth": "skimmed"}
    assert not any("reactions" in p for p, _ in api.sent)


def test_the_button_refuses_someone_who_cannot_write(tmp_path):
    api = FakeApi(permission="read")
    sign_pr(api, 7, "visitor", "full", "2026-12-15T09:05:00Z", RUN, BUTTON_MARK, project(tmp_path), "main", "x")
    assert not any(p.endswith("graphql") for p, _ in api.sent)


class Pulls:
    def __init__(self, pulls, notes):
        self.pulls, self.notes = pulls, notes

    def get(self, path):
        if path.startswith("pulls?"):
            return self.pulls
        num = path.split("/")[1]
        return self.notes.get(num, []) if path.startswith(("pulls/", "issues/")) and "comments" in path else []


def test_find_takes_the_number_or_the_latest_pull_request_waiting():
    api = Pulls([{"number": 9, "head": {"sha": "s9"}}, {"number": 8, "head": {"sha": "s8"}}],
                {"8": [{"body": "<!-- ai-vibes-sign x.yaml s8 full -->"}],
                 "9": [{"body": "<!-- ai-vibes-sign x.yaml old full -->"}]})
    assert sign_by_button.find(api, "") == 8          # 9 waits for nothing at its head commit
    assert sign_by_button.find(api, "#12") == 12
    assert sign_by_button.find(api, "12; rm -rf /") is None


def button_commit():
    return {"sha": HEAD, "html_url": "https://github.com/o/r/commit/c", "parents": [{"sha": PARENT}],
            "author": {"login": "github-actions[bot]"},
            "commit": {"message": f"sign\n\n{BUTTON_MARK} {RUN}", "verification": {"verified": True}}}


def answers(**run):
    r = {"event": "workflow_dispatch", "path": ".github/workflows/sign-read.yml", "head_branch": "main",
         "triggering_actor": {"login": "samiriggui-code"}, "created_at": "2026-12-15T09:29:00Z",
         "html_url": RUN}
    r.update(run)
    return {"actions/runs/99": r, f"commits/{PARENT}": {"commit": {"committer": {"date": "2026-12-15T09:20:00Z"}}}}


@pytest.fixture(autouse=True)
def default_branch(monkeypatch):
    monkeypatch.setattr(proofs, "http_get", lambda url, token: {"default_branch": "main"})


def test_a_press_by_the_signer_after_the_code_proves_the_signature():
    p = signed_by_button(gh_with(answers()), "x.yaml", "samiriggui-code", "full", button_commit(), True)
    assert p.status == "ok" and "Sign button" in p.detail and p.url == RUN


@pytest.mark.parametrize("change, depth, why", [
    ({"triggering_actor": {"login": "someone"}}, "full", "pressed by someone"),
    ({"head_branch": "feature"}, "full", "not from the default branch"),
    ({"event": "push"}, "full", "not a press"),
    ({}, "skimmed", "not a press"),                       # the read button cannot sign "skimmed"
    ({"created_at": "2026-12-15T09:10:00Z"}, "full", "before the code"),
])
def test_a_press_that_does_not_match_fails(change, depth, why):
    p = signed_by_button(gh_with(answers(**change)), "x.yaml", "samiriggui-code", depth, button_commit(), True)
    assert p.status == "failed" and why in p.detail


def test_approval_solo_takes_the_button_path(monkeypatch):
    monkeypatch.setattr(proofs, "signature_commit", lambda root, rel, skip=0: HEAD)
    a = answers()
    a[f"commits/{HEAD}"] = button_commit()
    card = {"review": {"by": "samiriggui-code", "date": "2026-12-15 09:30", "depth": "full"}}
    assert proofs.approval_solo(gh_with(a), Path("."), "x.yaml", card).status == "ok"


def test_summary_keeps_everything_on_github():
    rows = {"a.yaml": {"full": "https://github.com/o/r/pull/9#1", "skimmed": "https://github.com/o/r/pull/9#2"}}
    text = summary_comment("o/r", "abc", rows, True)
    assert "https://github.com/o/r/blob/abc/.aivibes/fiches/a.yaml" in text
    assert "pull/9#1" in text and "pull/9#2" in text and "vercel" not in text
    assert "sign-read.yml" not in text, "one card: its own button is enough"
    both = summary_comment("o/r", "abc", {**rows, "b.yaml": rows["a.yaml"]}, True)
    assert "sign-read.yml" in both and "sign-skimmed.yml" in both
    assert "sign-read.yml" not in summary_comment("o/r", "abc", {**rows, "b.yaml": rows["a.yaml"]}, False)


@pytest.mark.parametrize("wf", sorted((REPO / ".github" / "workflows").glob("sign-*.yml"))
                         + sorted((REPO / "templates" / "github" / "workflows").glob("sign-*.yml")),
                         ids=lambda p: f"{p.parent.parent.name}/{p.name}")
def test_signing_workflows_install_what_the_scripts_import(wf):
    # sign_by_comment.py imports the validator engine, which needs jsonschema (missed on 15 Dec:
    # every comment signature failed with ModuleNotFoundError).
    text = wf.read_text(encoding="utf-8")
    assert "pip install pyyaml jsonschema" in text
