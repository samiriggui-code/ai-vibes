#!/usr/bin/env python3
"""Sign the cards of a pull request when a maintainer comments "J'ai tout lu" or "J'ai survolé".

Run by .github/workflows/sign-by-comment.yml on every new pull request comment:

    python scripts/sign_by_comment.py --pr-root pr --base origin/main

--pr-root is a checkout of the pull request's head (with history and the base branch
fetched). It is only read as data: nothing from the pull request is executed.

Needs GITHUB_TOKEN (contents: write, pull-requests: write, actions: write),
GITHUB_REPOSITORY and GITHUB_EVENT_PATH (an issue_comment event).

What it does, in order:
1. ignores the comment unless it is only a signing phrase (comment_sign.depth_of);
2. checks the author can write to the repository, or is a member of the team in
   .aivibes/team.yaml on the default branch (an outside reviewer with the Read role),
   and the pull request is not a fork's;
3. refuses if commits arrived after the comment (the signer did not see them);
4. writes the review block of every card that waits for a signature (or, in team
   mode, the second signature a card still needs from this person), in one commit
   made through GitHub's API (verified by GitHub), whose message links the comment;
5. answers on the pull request, and starts the "site" workflow again on the branch
   (a push made with the workflow token starts no pull_request run by itself).
"""
from __future__ import annotations

import argparse
import base64
import datetime
import json
import os
import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aivibes.comment_sign import MARK, depth_of  # noqa: E402
from aivibes.core import Context, load_config  # noqa: E402
from aivibes.engine import changed_paths  # noqa: E402
from aivibes.proofs import http_get  # noqa: E402
from aivibes.signing import sign_text  # noqa: E402
from aivibes.suggest import http_send, needs_signature  # noqa: E402
from aivibes.team import can_fill, load_team, members, plan  # noqa: E402

TRUSTED = Path(__file__).resolve().parents[1]   # the default branch's checkout, never the PR

import yaml  # noqa: E402

LABEL = {"full": "J'ai tout lu", "skimmed": "J'ai survolé"}
WORKFLOW = os.environ.get("AIVIBES_RERUN_WORKFLOW", "site.yml")


class Api:
    def __init__(self, repo: str, token: str, api: str = "https://api.github.com"):
        self.repo, self.token, self.api = repo, token, api

    def get(self, path: str):
        return http_get(f"{self.api}/repos/{self.repo}/{path}", self.token)

    def send(self, method: str, path: str, body: dict | None = None):
        url = path if path.startswith("https://") else f"{self.api}/repos/{self.repo}/{path}"
        return http_send(method, url, self.token, body)

    def say(self, pr: int, text: str):
        self.send("POST", f"issues/{pr}/comments", {"body": text})


def to_sign(root: Path, base: str, who: str | None = None, team: dict | None = None,
            config: dict | None = None) -> tuple[dict[str, str], dict[str, str]]:
    """Cards of the pull request to sign: (first signatures, second signatures), path -> text.

    A card signed by someone else gets `who` as its second signature when it still
    needs one (critical card, or a seat of the team plan `who` can fill).
    """
    out, seconds = {}, {}
    ctx = Context(root, config or {}, team=team)
    for rel in changed_paths(root, base, ".aivibes/fiches/"):
        path = root / rel
        if not rel.endswith((".yaml", ".yml")) or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        try:
            card = yaml.safe_load(text)
        except yaml.YAMLError:
            continue
        if not (isinstance(card, dict) and isinstance(card.get("review"), dict) and "scope" in card):
            continue
        if needs_signature(root, base, path.name, card):
            out[rel] = text
        elif who and not (card["review"].get("second") or {}).get("by"):
            p = plan(card, team, ctx.second_review_required(card))
            # Alone, nobody else has to sign; a senior who was asked for an opinion still can.
            if can_fill(p, who, str(card["review"]["by"])) or (ctx.solo and who != str(card["review"]["by"])):
                seconds[rel] = text
    return out, seconds


def commit(api: Api, branch: str, head: str, files: dict[str, str], headline: str, body: str) -> dict:
    """One commit on `branch` through createCommitOnBranch: GitHub signs it (Verified)."""
    query = """mutation($input: CreateCommitOnBranchInput!) {
      createCommitOnBranch(input: $input) { commit { oid url } } }"""
    additions = [{"path": p, "contents": base64.b64encode(t.encode("utf-8")).decode()} for p, t in files.items()]
    variables = {"input": {
        "branch": {"repositoryNameWithOwner": api.repo, "branchName": branch},
        "expectedHeadOid": head,
        "message": {"headline": headline, "body": body},
        "fileChanges": {"additions": additions},
    }}
    res = api.send("POST", f"{api.api}/graphql", {"query": query, "variables": variables})
    if res.get("errors"):
        raise RuntimeError(res["errors"][0].get("message", "createCommitOnBranch failed"))
    return res["data"]["createCommitOnBranch"]["commit"]


def run(api: Api, event: dict, root: Path, base: str, now: str, trusted: Path = TRUSTED) -> str:
    """Returns what happened, for the log. Every refusal is also said on the pull request."""
    c, issue = event.get("comment") or {}, event.get("issue") or {}
    depth = depth_of(c.get("body", ""))
    if issue.get("pull_request") is None or not depth:
        return "not a signing comment"
    return sign_pr(api, issue["number"], c["user"]["login"], depth, c["created_at"], c["html_url"], MARK,
                   root, base, now, trusted, react_to=c.get("id"))


def sign_pr(api: Api, pr: int, who: str, depth: str, at: str, link: str, mark: str,
            root: Path, base: str, now: str, trusted: Path = TRUSTED, react_to: int | None = None) -> str:
    """Sign the cards of pull request `pr` for `who`, after the gesture at time `at` (comment or button).

    `link` points at the proof of the gesture (the comment, or the button's workflow run) and
    goes in the commit message after `mark`, where the validator finds and checks it.
    """
    team, config = load_team(trusted), load_config(trusted)
    perm = api.get(f"collaborators/{who}/permission").get("permission")
    if perm not in ("admin", "maintain", "write") and who not in members(team):
        api.say(pr, f"@{who} only people who can write to this repository, or members of the team "
                    "in .aivibes/team.yaml, can sign its cards.")
        return f"{who} cannot write and is not in the team: refused"
    pull = api.get(f"pulls/{pr}")
    if pull["state"] != "open" or (pull["head"].get("repo") or {}).get("full_name") != api.repo:
        api.say(pr, "Cette pull request est fermée ou vient d'un fork : signature impossible ici.")
        return "closed or fork: refused"
    head = pull["head"]["sha"]
    pushed = api.get(f"commits/{head}")["commit"]["committer"]["date"]
    if at < pushed:
        api.say(pr, f"Pas signé : de nouveaux commits sont arrivés après [ta signature]({link}). "
                    "Relis-les, puis signe à nouveau.")
        return "commits after the comment: refused"
    cards, seconds = to_sign(root, base, who, team, config)
    if not cards and not seconds:
        api.say(pr, "Rien à signer : toutes les fiches de cette pull request sont déjà signées.")
        return "nothing to sign"
    signed = {p: sign_text(t, who, depth, now, second=False, name=p) for p, t in cards.items()}
    signed.update({p: sign_text(t, who, depth, now, second=True, name=p) for p, t in seconds.items()})
    names = ", ".join(p.rsplit("/", 1)[-1] + (" (2e signature)" if p in seconds else "") for p in signed)
    done = commit(api, pull["head"]["ref"], head, signed,
                  f"sign: {len(signed)} card(s), {depth}, by {who}",
                  f"{LABEL[depth]} : {names}\n\n{mark} {link}\nSigner: {who}")
    if react_to:
        try:
            api.send("POST", f"issues/comments/{react_to}/reactions", {"content": "+1"})
        except urllib.error.HTTPError:
            pass
    api.say(pr, f"✅ Signé par @{who} ({LABEL[depth]}) : {names}. "
                f"[Commit {done['oid'][:7]}]({done['url']}). Les vérifications se relancent.")
    try:
        api.send("POST", f"actions/workflows/{WORKFLOW}/dispatches", {"ref": pull["head"]["ref"]})
    except urllib.error.HTTPError as exc:
        return f"signed {names}; could not restart {WORKFLOW}: {exc}"
    return f"signed {names} ({depth}) for {who}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sign cards from a pull request comment")
    parser.add_argument("--pr-root", required=True, help="checkout of the pull request's head")
    parser.add_argument("--base", required=True, help="git ref of the base branch, e.g. origin/main")
    args = parser.parse_args(argv)
    token, repo, event_path = (os.environ.get(k) for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY", "GITHUB_EVENT_PATH"))
    if not (token and repo and event_path):
        print("no GitHub context: nothing to do")
        return 0
    event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    api = Api(repo, token, os.environ.get("GITHUB_API_URL", "https://api.github.com"))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    print(run(api, event, Path(args.pr_root).resolve(), args.base, now))
    return 0


if __name__ == "__main__":
    sys.exit(main())
