#!/usr/bin/env python3
"""Writes the file the team app opens: cards, who must still sign, and the team.

    python scripts/export_app.py path/to/project --out equipe.json --code

Then open the app and choose "Ouvrir mon fichier". The file is read in the browser
and sent nowhere. With --code it holds the source of the files waiting for a review:
keep it as private as the project. Files that look like they hold a secret are left out.

Requires: pip install pyyaml jsonschema
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aivibes.app_export import export  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".", help="the project (default: this folder)")
    ap.add_argument("--out", default="ai-vibes-equipe.json")
    ap.add_argument("--name", default="", help="name shown in the app (default: the folder's name)")
    ap.add_argument("--repo", default="", help="owner/name on GitHub, for the links")
    ap.add_argument("--pull", default="", help="number of the pull request to sign, for the link")
    ap.add_argument("--code", action="store_true", help="include the code of the files waiting for a review")
    a = ap.parse_args(argv)
    root = Path(a.root)
    if not (root / ".aivibes" / "fiches").is_dir():
        print(f"ERROR    no .aivibes/fiches/ folder in {root.resolve()}", file=sys.stderr)
        return 1
    data = export(root, a.name, a.repo, a.pull, a.code)
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(c["broken"] or c["waiting"]["state"] == "waiting" for c in data["cards"])
    print(f"{a.out}: {len(data['cards'])} card(s), {n} waiting")
    return 0


if __name__ == "__main__":
    sys.exit(main())
