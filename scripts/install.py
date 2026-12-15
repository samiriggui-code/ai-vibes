#!/usr/bin/env python3
"""Install ai-vibes into an existing project.

Usage (from a clone of the ai-vibes repository):

    python scripts/install.py /path/to/your/project
    python scripts/install.py /path/to/your/project --dry-run
    python scripts/install.py /path/to/your/project --force   # overwrite existing files

It copies a handful of text files into the project, creates the card folder and
a first card for the copied validator (code copied from elsewhere gets a card too).
It never runs a command, never touches the network and never overwrites a file
unless --force is given. Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import datetime
import shlex
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

# (source in the ai-vibes repo, destination in the target project)
FILES = [
    ("AGENTS.md", "AGENTS.md"),
    ("scripts/validate_fiches.py", "scripts/validate_fiches.py"),
    ("scripts/aivibes/__init__.py", "scripts/aivibes/__init__.py"),
    ("scripts/aivibes/core.py", "scripts/aivibes/core.py"),
    ("scripts/aivibes/builtin.py", "scripts/aivibes/builtin.py"),
    ("scripts/aivibes/engine.py", "scripts/aivibes/engine.py"),
    ("scripts/aivibes/proofs.py", "scripts/aivibes/proofs.py"),
    ("scripts/aivibes/signing.py", "scripts/aivibes/signing.py"),
    ("scripts/aivibes/suggest.py", "scripts/aivibes/suggest.py"),
    ("scripts/aivibes/comment_sign.py", "scripts/aivibes/comment_sign.py"),
    ("scripts/aivibes/team.py", "scripts/aivibes/team.py"),
    ("scripts/sign_fiches.py", "scripts/sign_fiches.py"),
    ("scripts/suggest_signatures.py", "scripts/suggest_signatures.py"),
    ("scripts/sign_by_comment.py", "scripts/sign_by_comment.py"),
    ("scripts/sign_by_button.py", "scripts/sign_by_button.py"),
    ("scripts/requirements.txt", "scripts/requirements-ai-vibes.txt"),
    ("schema/fiche.schema.json", "schema/fiche.schema.json"),
    ("schema/team.schema.json", "schema/team.schema.json"),
    ("templates/github/workflows/ai-vibes.yml", ".github/workflows/ai-vibes.yml"),
    ("templates/github/workflows/sign-by-comment.yml", ".github/workflows/sign-by-comment.yml"),
    ("templates/github/workflows/sign-read.yml", ".github/workflows/sign-read.yml"),
    ("templates/github/workflows/sign-skimmed.yml", ".github/workflows/sign-skimmed.yml"),
    (".github/PULL_REQUEST_TEMPLATE.md", ".github/PULL_REQUEST_TEMPLATE.md"),
]
CARDS_DIR = ".aivibes/fiches"

INSTALL_CARD = """spec: "0.2"
id: {id}
scope:
  files:
    - scripts/validate_fiches.py
    - scripts/aivibes/__init__.py
    - scripts/aivibes/core.py
    - scripts/aivibes/builtin.py
    - scripts/aivibes/engine.py
    - scripts/aivibes/proofs.py
    - scripts/aivibes/signing.py
    - scripts/aivibes/suggest.py
    - scripts/aivibes/comment_sign.py
    - scripts/aivibes/team.py
    - scripts/sign_fiches.py
    - scripts/suggest_signatures.py
    - scripts/sign_by_comment.py
    - scripts/sign_by_button.py
origin:
  type: copied
  copied_from: https://github.com/samiriggui-code/ai-vibes
  license: MIT
  tool: ai-vibes installer
  captured: false
  date: "{date}"
purpose: Check ai-vibes cards on every pull request
why: The project adopts ai-vibes to keep track of where its code comes from and how it was reviewed
how: >-
  Copied unchanged from the ai-vibes repository (https://github.com/samiriggui-code/ai-vibes)
  by scripts/install.py. Written with an AI assistant and reviewed there; read it before signing.
capabilities:
  network: true
  filesystem: write
  shell: true
risks:
  - Pattern checks catch oversights, not deliberate evasion; a green run does not prove the code is safe
  - proofs.py and suggest.py send the CI's GITHUB_TOKEN to the GitHub API; the workflow lets it comment on pull requests
  - sign_fiches.py rewrites the review block of cards on disk
not_checked:
  - Whether this copy matches the version you reviewed upstream
review:
  by: TODO
  date: TODO
  depth: none
"""


def plan(target: Path, force: bool) -> list[tuple[str, Path, Path]]:
    """Return (action, source, destination) for every file. action: copy | overwrite | skip."""
    steps = []
    for src_rel, dst_rel in FILES:
        src, dst = HERE / src_rel, target / dst_rel
        if dst.is_symlink():
            # Never write through a link, even a dangling one: it may point outside the project.
            steps.append(("skip", src, dst))
        elif not dst.exists():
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
            if dst.exists():
                dst.unlink()
            shutil.copyfile(src, dst)

    cards = target / CARDS_DIR
    if not cards.exists():
        print(f"{prefix}create     {CARDS_DIR}/")
        if not args.dry_run:
            cards.mkdir(parents=True)
            (cards / ".gitkeep").touch()

    today = datetime.date.today().isoformat()
    card_id = f"{today}-install-ai-vibes"
    card = cards / f"{card_id}.yaml"
    if any(cards.glob("*-install-ai-vibes.yaml")) if cards.exists() else False:
        print(f"{prefix}skip       {CARDS_DIR}/ install card (already exists)")
    else:
        print(f"{prefix}create     {CARDS_DIR}/{card.name}")
        if not args.dry_run:
            card.write_text(INSTALL_CARD.format(id=card_id, date=today), encoding="utf-8")

    if not args.dry_run:
        win = sys.platform == "win32"
        venv_python = ".venv\\Scripts\\python" if win else ".venv/bin/python"
        where = f'"{target}"' if win else shlex.quote(str(target))
        print(
            "\nDone. Next steps:\n"
            f"  1. cd {where}\n"
            f"  2. python -m venv .venv && {venv_python} -m pip install -r scripts/requirements-ai-vibes.txt\n"
            f"  3. {venv_python} scripts/validate_fiches.py --allow-pending-review\n"
            f"  4. Read scripts/validate_fiches.py, then sign {CARDS_DIR}/{card.name}\n"
            "     (review.by, review.date, review.depth): CI refuses unsigned cards.\n"
            "  5. Commit on a branch and open a pull request: every change needs a card from now on."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
