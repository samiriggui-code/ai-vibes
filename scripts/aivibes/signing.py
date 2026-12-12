"""Writing the review block of a card: shared by sign_fiches.py and the signature suggestions."""
from __future__ import annotations

import datetime
import re

import yaml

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


def sign_text(text: str, by: str, depth: str, date: str, second: bool, name: str = "card") -> str:
    """The card text with its review block signed; every other line stays as it is."""
    rest, block, at = split_review(text)
    review = (yaml.safe_load("\n".join(block)) or {}).get("review") or {} if block else {}
    review = {k: (v.isoformat() if isinstance(v, datetime.date) else v) for k, v in review.items()}
    if second:
        if str(review.get("by", "TODO")) in ("TODO", by):
            raise SystemExit(f"{name}: a counter-review needs a first review by another person")
        review["second"] = {"by": by, "date": date, "depth": depth}
    else:
        review.update(by=by, date=date, depth=depth)
    new_lines = rest[:at] + review_block(review) + rest[at:]
    new_text = "\n".join(new_lines) + "\n"
    card = yaml.safe_load(new_text)  # never write a card that no longer parses
    target = card["review"]["second"] if second else card["review"]
    assert target["by"] == by and str(target["date"]) == date and target["depth"] == depth
    return new_text


