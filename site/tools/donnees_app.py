"""Builds the two examples the team app opens with, into site/app-donnees.json.

1. a made-up shop: examples/demo-project with the made-up team below
2. this repository, as it is at build time

Called by cas_validateur.py, so CI, Vercel and a local build all get it.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
REPO = SITE.parent
OUT = SITE / "app-donnees.json"
sys.path.insert(0, str(REPO / "scripts"))

TEAM = """members:
  - login: alice-dev
  - login: bob-dev
  - login: emma-front
  - {login: chloe-secu, specialties: [securite], external: true}
territories:
  - {name: compte, paths: ["app/api/**"], owners: [bob-dev], criticality: critical}
  - {name: boutique, paths: ["lib/cart.ts"], owners: [alice-dev]}
  - {name: front, paths: ["components/**"], owners: [emma-front]}
specialties:
  securite: {paths: ["lib/session.ts", "lib/legacy.js"], capabilities: [network, shell, secrets]}
"""


def main() -> int:
    from aivibes.app_export import export
    with tempfile.TemporaryDirectory() as tmp:
        shop = Path(tmp) / "boutique"
        shutil.copytree(REPO / "examples" / "demo-project", shop)
        (shop / ".aivibes" / "team.yaml").write_text(TEAM, encoding="utf-8")
        demo = export(shop, name="Boutique", code=True)
    owner, slug = os.environ.get("VERCEL_GIT_REPO_OWNER", ""), os.environ.get("VERCEL_GIT_REPO_SLUG", "")
    here = export(REPO, name="ai-vibes", repo=f"{owner}/{slug}" if owner and slug else "samiriggui-code/ai-vibes",
                  pull=os.environ.get("VERCEL_GIT_PULL_REQUEST_ID", ""))  # no code: the page links to GitHub
    OUT.write_text(json.dumps([demo, here], ensure_ascii=False), encoding="utf-8")
    for d in (demo, here):
        print(f"app: {d['name']}, {len(d['cards'])} cards")
    return 0
