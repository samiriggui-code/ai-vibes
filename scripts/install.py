#!/usr/bin/env python3
"""Install ai-vibes into an existing project.

Usage (from a clone of the ai-vibes repository):

    python scripts/install.py /path/to/your/project
    python scripts/install.py /path/to/your/project --dry-run
    python scripts/install.py /path/to/your/project --force   # overwrite existing files

It copies a handful of text files into the project and creates the card folder.
It never runs a command, never touches the network and never overwrites a file
unless --force is given. Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

# (source in the ai-vibes repo, destination in the target project)
FILES = [
    ("AGENTS.md", "AGENTS.md"),
    ("scripts/validate_fiches.py", "scripts/validate_fiches.py"),
    ("scripts/requirements.txt", "scripts/requirements-ai-vibes.txt"),
    ("schema/fiche.schema.json", "schema/fiche.schema.json"),
    ("templates/github/workflows/ai-vibes.yml", ".github/workflows/ai-vibes.yml"),
    (".github/PULL_REQUEST_TEMPLATE.md", ".github/PULL_REQUEST_TEMPLATE.md"),
]
CARDS_DIR = ".aivibes/fiches"


def plan(target: Path, force: bool) -> list[tuple[str, Path, Path]]:
    """Return (action, source, destination) for every file. action: copy | overwrite | skip."""
    steps = []
    for src_rel, dst_rel in FILES:
        src, dst = HERE / src_rel, target / dst_rel
        if not dst.exists():
            steps.append(("copy", src, dst))
        elif force:
            steps.append(("overwrite", src, dst))
        else:
            steps.append(("skip", src, dst))
    return steps


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install ai-vibes into a project")
    parser.add_argument("target", help="root folder of the project to equip")
    parser.add_argument("--dry-run", action="store_true", help="show what would be done, change nothing")
    parser.add_argument("--force", action="store_true", help="overwrite files that already exist")
    args = parser.parse_args(argv)

    target = Path(args.target).resolve()
    if not target.is_dir():
        print(f"ERROR    {target} is not a folder", file=sys.stderr)
        return 2
    if target == HERE:
        print("ERROR    the target is the ai-vibes repository itself", file=sys.stderr)
        return 2

    prefix = "[dry run] " if args.dry_run else ""
    for action, src, dst in plan(target, args.force):
        rel = dst.relative_to(target)
        if action == "skip":
            print(f"{prefix}skip       {rel} (already exists, use --force to overwrite)")
            continue
        print(f"{prefix}{action:<10} {rel}")
        if not args.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)

    keep = target / CARDS_DIR / ".gitkeep"
    if not keep.parent.exists():
        print(f"{prefix}create     {CARDS_DIR}/")
        if not args.dry_run:
            keep.parent.mkdir(parents=True)
            keep.touch()

    if not args.dry_run:
        print(
            "\nDone. Next steps:\n"
            "  1. pip install -r scripts/requirements-ai-vibes.txt\n"
            "  2. python scripts/validate_fiches.py --allow-pending-review\n"
            "  3. Commit the new files on a branch and open a pull request:\n"
            "     the ai-vibes workflow will check every card from now on."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
