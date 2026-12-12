#!/usr/bin/env python3
"""Post "Commit suggestion" signatures on a pull request (run by CI after the validator).

For every card of the pull request that waits for a human (review TODO, or code
changed after the signature), posts two GitHub suggestions on its review block:
"I read all of it" (depth: full) and "I skimmed it" (depth: skimmed). The reviewer
clicks one: GitHub commits it under the reviewer's account, verified.

    python scripts/suggest_signatures.py --base origin/main [--signer login]

Needs GITHUB_TOKEN with pull-requests: write, GITHUB_REPOSITORY and GITHUB_EVENT_PATH
(a pull_request event). Without them, or on a fork's read-only token, does nothing.
Never fails the build: signing stays possible by editing the card by hand.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aivibes.proofs import GitHub  # noqa: E402
from aivibes.suggest import post  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Suggest one-click signatures on a pull request")
    parser.add_argument("--base", required=True, help="git ref of the base branch, e.g. origin/main")
    parser.add_argument("--signer", help="GitHub login to sign as (default: the pull request's author)")
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    gh = GitHub.from_env()
    if gh is None:
        print("no GitHub pull request context: no signature suggestion")
        return 0
    try:
        for line in post(gh, Path(args.root).resolve(), args.base, args.signer) or ["nothing to sign"]:
            print(line)
    except Exception as exc:  # noqa: BLE001  never block a pull request for a convenience
        print(f"signature suggestions skipped: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
