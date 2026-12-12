#!/usr/bin/env python3
"""Sign ai-vibes cards without editing YAML by hand.

    python scripts/sign_fiches.py --by your-github-login --pending
    python scripts/sign_fiches.py --by your-github-login .aivibes/fiches/2026-12-12-x.yaml --depth skimmed
    python scripts/sign_fiches.py --by another-login --second .aivibes/fiches/2026-12-12-x.yaml

Only the review block changes; every other line of the card stays as it is. A
review block that lost its `review:` line (a common slip when editing on GitHub)
is repaired. Signing means you read the code to the depth you state: the
validator can check who committed the signature, not what you read.

Requires: pip install pyyaml
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aivibes.signing import sign_text  # noqa: E402

CARDS_DIR = Path(".aivibes") / "fiches"


def sign(path: Path, by: str, depth: str, date: str, second: bool) -> str:
    return sign_text(path.read_text(encoding="utf-8"), by, depth, date, second, str(path))


def pending_cards() -> list[Path]:
    out = []
    for p in sorted(CARDS_DIR.glob("*.y*ml")):
        try:
            review = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("review") or {}
        except yaml.YAMLError:
            review = {}
        if not review or "TODO" in (str(review.get("by")), str(review.get("date"))):
            out.append(p)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sign ai-vibes cards (fills the review block)")
    parser.add_argument("cards", nargs="*", type=Path, help="card files to sign")
    parser.add_argument("--by", required=True, help="your GitHub login, as it appears on your commits")
    parser.add_argument("--depth", default="full", choices=["full", "skimmed", "none"],
                        help="how much of the code you actually read (default: full)")
    parser.add_argument("--date", default=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                        help="default: now, to the minute, so signing again the same day is a real change")
    parser.add_argument("--pending", action="store_true", help="sign every card whose review is still TODO")
    parser.add_argument("--second", action="store_true", help="sign as the second reviewer (review.second)")
    parser.add_argument("--dry-run", action="store_true", help="show what would change, write nothing")
    args = parser.parse_args(argv)

    cards = list(args.cards) + (pending_cards() if args.pending else [])
    if not cards:
        parser.error("no card to sign: give card files or --pending")
    for path in dict.fromkeys(cards):
        new_text = sign(path, args.by, args.depth, args.date, args.second)
        if args.dry_run:
            print(f"[dry run] sign {path} as {args.by} ({args.depth})")
        else:
            path.write_text(new_text, encoding="utf-8")
            print(f"signed  {path} as {args.by} ({args.depth}{', second reviewer' if args.second else ''})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
