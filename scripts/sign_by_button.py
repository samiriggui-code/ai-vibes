#!/usr/bin/env python3
"""Sign the cards of a pull request with GitHub's green "Run workflow" button.

Two workflows, one per honest answer, each with nothing to fill in:
  .github/workflows/sign-read.yml      "Signer : j'ai tout lu"   (depth full)
  .github/workflows/sign-skimmed.yml   "Signer : j'ai survolé"   (depth skimmed)

The person opens the workflow page (linked from the pull request and from the "Lire et
signer" page), presses "Run workflow" twice, and their cards are signed. GitHub records who
pressed the button (the run's triggering actor): that is the proof. The workflows run from
the default branch only, so a pull request cannot change what the button does.

    python scripts/sign_by_button.py find                 # prints pr=<number> for $GITHUB_OUTPUT
    python scripts/sign_by_button.py sign --pr-root pr --base origin/main

Needs GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_RUN_ID, GITHUB_TRIGGERING_ACTOR, and
SIGN_DEPTH (full or skimmed) for `sign`; PR_INPUT (optional) and PR for the pull request.
Without PR_INPUT, `find` picks the most recently updated open pull request whose cards
wait for a signature (CI posted its signature suggestions on the current head commit).
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aivibes.comment_sign import BUTTON_MARK  # noqa: E402
from sign_by_comment import Api, sign_pr  # noqa: E402


def find(api: Api, wanted: str) -> int | None:
    wanted = (wanted or "").strip().lstrip("#")
    if wanted:
        return int(wanted) if re.fullmatch(r"\d{1,7}", wanted) else None
    pulls = api.get("pulls?state=open&sort=updated&direction=desc&per_page=20")
    for pull in pulls:
        sha = pull["head"]["sha"]
        notes = api.get(f"pulls/{pull['number']}/comments?per_page=100") + \
            api.get(f"issues/{pull['number']}/comments?per_page=100")
        if any(f" {sha} " in (n.get("body") or "") and "ai-vibes-sign" in (n.get("body") or "") for n in notes):
            return pull["number"]
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sign a pull request's cards from the Run workflow button")
    parser.add_argument("step", choices=("find", "sign"))
    parser.add_argument("--pr-root", help="checkout of the pull request's head (sign)")
    parser.add_argument("--base", help="git ref of the base branch, e.g. origin/main (sign)")
    args = parser.parse_args(argv)
    env = os.environ
    api = Api(env["GITHUB_REPOSITORY"], env["GITHUB_TOKEN"], env.get("GITHUB_API_URL", "https://api.github.com"))
    if args.step == "find":
        pr = find(api, env.get("PR_INPUT", ""))
        print(f"pr={pr or ''}")
        if not pr:
            print("no open pull request waits for a signature", file=sys.stderr)
        return 0
    depth = env.get("SIGN_DEPTH", "")
    if depth not in ("full", "skimmed"):
        print("SIGN_DEPTH must be full or skimmed", file=sys.stderr)
        return 1
    now = datetime.datetime.now(datetime.timezone.utc)
    link = f"{env.get('GITHUB_SERVER_URL', 'https://github.com')}/{api.repo}/actions/runs/{env['GITHUB_RUN_ID']}"
    print(sign_pr(api, int(env["PR"]), env["GITHUB_TRIGGERING_ACTOR"], depth,
                  now.strftime("%Y-%m-%dT%H:%M:%SZ"), link, BUTTON_MARK,
                  Path(args.pr_root).resolve(), args.base, now.strftime("%Y-%m-%d %H:%M")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
