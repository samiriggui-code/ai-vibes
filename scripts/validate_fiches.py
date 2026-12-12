#!/usr/bin/env python3
"""ai-vibes card validator v0.3 (cards in spec 0.2, reads 0.1 cards too).

Runs every rule on every card in .aivibes/fiches/:
  - built-in rules (scripts/aivibes/builtin.py)
  - your rules without code in .aivibes/rules.yaml
  - your Python rules in .aivibes/rules/*.py (skip them with --no-python-rules)
Built-in rules can be turned off or softened in .aivibes/config.yaml.

Then gives each code file a trust level (Non vérifié, Déclaré, Vérifié par outils,
Relu par un humain) from evidence it can check. A level says which checks happened;
it never certifies that the code is safe.

With --base <git ref>, also requires a card for every changed code file.
With proofs: in .aivibes/config.yaml and a GitHub pull request context
(GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_EVENT_PATH), also asks GitHub whether the
checks, Vercel and CodeRabbit passed and who really signed each card (--no-proofs
skips it).

With --report rapport.md (or .json), writes the file-by-file report; --summary
prints the count per trust level.

Every rule also runs on cards in spec 0.1: unquoted YAML dates are read as text,
binary files and prose (.md, .txt...) are not scanned for capabilities.

Requires: pip install pyyaml jsonschema
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aivibes.engine import run, summary_lines, to_json, to_markdown  # noqa: E402
from aivibes.proofs import GitHub  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate ai-vibes cards")
    parser.add_argument("--base", help="git ref to compare against, to require cards for changed files")
    parser.add_argument("--allow-pending-review", action="store_true",
                        help="do not fail on cards whose review is still TODO")
    parser.add_argument("--report", action="append", default=[],
                        help="write a report: path ending in .md or .json (repeat for both)")
    parser.add_argument("--summary", action="store_true",
                        help="also print how many code files are at each trust level")
    parser.add_argument("--no-python-rules", action="store_true",
                        help="do not run Python rules from .aivibes/rules/ (YAML rules still run)")
    parser.add_argument("--no-proofs", action="store_true",
                        help="do not ask GitHub for proofs (checks, Vercel, CodeRabbit, signatures)")
    parser.add_argument("--root", default=".", help="project folder (default: current folder)")
    args = parser.parse_args(argv)
    # Keep the console's own encoding (file names print as the shell expects), but never
    # crash on a character it cannot show, such as the level emoji on a Windows console.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")

    github = None if args.no_proofs else GitHub.from_env()
    result = run(Path(args.root), args.base, args.allow_pending_review, not args.no_python_rules, github)

    for f in result.findings:
        if f.severity == "info":
            continue
        where = " ".join(x for x in (f.card, f.file) if x)
        print(f"{f.severity.upper():<8} [{f.rule}] {where}: {f.message}")
    if args.summary or args.report:
        print()
        print("\n".join(summary_lines(result)))
    print(f"\n{result.cards} card(s) checked, {len(result.errors)} error(s), "
          f"{len(result.warnings)} warning(s).")

    for report in args.report:
        text = to_json(result) if report.endswith(".json") else to_markdown(result)
        Path(report).write_text(text, encoding="utf-8")
        print(f"Report written to {report}")
    return 1 if result.errors else 0


if __name__ == "__main__":
    sys.exit(main())
