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

CARDS_DIR = Path(".aivibes") / "fiches"
REVIEW_KEYS = ("by", "date", "depth")


def review_block(review: dict) -> list[str]:
    lines = ["review:"]
    for key in REVIEW_KEYS:
        value = review.get(key, "TODO")
        lines.append(f'  {key}: "{value}"' if key == "date" and value != "TODO" else f"  {key}: {value}")
    second = review.get("second")
    if second:
        lines.append("  second:")
        for key in REVIEW_KEYS:
            value = second.get(key, "TODO")
            lines.append(f'    {key}: "{value}"' if key == "date" else f"    {key}: {value}")
    return lines


def split_review(text: str) -> tuple[list[str], list[str], int]:
    """Return (lines without the review block, review block lines, index where it was)."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"^review:\s*(#.*)?$|^review:\s*\{", l)), None)
    if start is None:
        # Repair: indented by/date/depth lines left behind without their `review:` key.
        # Only the exact trio by / date / depth counts: origin.date alone is not a review.
        for i in range(len(lines) - 2):
            trio = [re.match(r"^\s+(by|date|depth):", lines[i + k]) for k in range(3)]
            if all(trio) and [m.group(1) for m in trio] == ["by", "date", "depth"]:
                block = ["review:"] + ["  " + l.strip() for l in lines[i:i + 3]]
                return lines[:i] + lines[i + 3:], block, i
        return lines, [], len(lines)
    end = start + 1
    while end < len(lines) and (lines[end].startswith((" ", "\t")) or not lines[end].strip()):
        end += 1
    return lines[:start] + lines[end:], lines[start:end], start


def sign(path: Path, by: str, depth: str, date: str, second: bool) -> str:
    text = path.read_text(encoding="utf-8")
    rest, block, at = split_review(text)
    review = (yaml.safe_load("\n".join(block)) or {}).get("review") or {} if block else {}
    review = {k: (v.isoformat() if isinstance(v, datetime.date) else v) for k, v in review.items()}
    if second:
        if str(review.get("by", "TODO")) in ("TODO", by):
            raise SystemExit(f"{path}: a counter-review needs a first review by another person")
        review["second"] = {"by": by, "date": date, "depth": depth}
    else:
        review.update(by=by, date=date, depth=depth)
    new_lines = rest[:at] + review_block(review) + rest[at:]
    new_text = "\n".join(new_lines) + "\n"
    card = yaml.safe_load(new_text)  # never write a card that no longer parses
    target = card["review"]["second"] if second else card["review"]
    assert target["by"] == by and str(target["date"]) == date and target["depth"] == depth
    return new_text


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
