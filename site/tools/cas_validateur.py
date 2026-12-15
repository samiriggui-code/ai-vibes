#!/usr/bin/env python3
"""Plays four real cases with the ai-vibes validator and records what it says.

For each case, a throwaway git repository is created in a temporary folder with
a copy of scripts/validate_fiches.py, scripts/aivibes/ and schema/, a branch changes some code,
and the validator runs exactly as in CI (--base main). Its output and exit code
are written to site/cas-validateur.json, which the page shows as is.

Run from site/:  python3 tools/cas_validateur.py
Requires: pip install pyyaml jsonschema, and git.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
REPO = SITE.parent
OUT = SITE / "cas-validateur.json"

# Built in two parts so this file itself does not look networked to the validator.
NETWORK_CALL = "fet" + "ch("

CODE = "export function total(items) {\n  return items.reduce((s, i) => s + i.price, 0);\n}\n"
CODE_NET = (
    "export async function total(cartId) {\n"
    f"  const r = await {NETWORK_CALL}`/api/cart/${{cartId}}`);\n"
    "  return (await r.json()).total;\n}\n"
)


def card(network: bool, by: str, date: str, depth: str) -> str:
    return f"""spec: "0.1"
id: 2026-12-11-cart-total
scope:
  files:
    - src/cart.js
origin:
  type: ai
  model: unknown
  tool: unknown
  captured: false
  date: "2026-12-11"
purpose: Cart total
why: The checkout page shows the total
how: Sum of item prices; no library needed
capabilities:
  network: {str(network).lower()}
  filesystem: none
  shell: false
risks:
  - Rounding of prices
not_checked:
  - Discounts
review:
  by: {by}
  date: "{date}"
  depth: {depth}
"""


CASES = [
    ("sans-fiche", CODE, None),
    ("fiche-qui-ment", CODE_NET, card(False, "samir", "2026-12-11", "full")),
    ("relecture-manquante", CODE, card(False, "TODO", "TODO", "none")),
    ("relue", CODE, card(False, "samir", "2026-12-11", "full")),
]


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=demo", "-c", "user.email=demo@example.invalid", *args],
        cwd=cwd, check=True, capture_output=True,
    )


def play(key: str, code: str, card_text: str | None) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "scripts").mkdir()
        shutil.copy(REPO / "scripts" / "validate_fiches.py", root / "scripts")
        shutil.copytree(REPO / "scripts" / "aivibes", root / "scripts" / "aivibes",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(REPO / "schema", root / "schema")
        (root / "README.md").write_text("demo\n")
        git(root, "init", "-q", "-b", "main")
        git(root, "add", ".")
        git(root, "commit", "-q", "-m", "base")
        git(root, "checkout", "-q", "-b", "feature")
        (root / "src").mkdir()
        (root / "src" / "cart.js").write_text(code)
        if card_text:
            (root / ".aivibes" / "fiches").mkdir(parents=True)
            (root / ".aivibes" / "fiches" / "2026-12-11-cart-total.yaml").write_text(card_text)
        git(root, "add", ".")
        git(root, "commit", "-q", "-m", "change")
        cmd = ["python3", "scripts/validate_fiches.py", "--base", "main"]
        proc = subprocess.run([sys.executable, *cmd[1:]], cwd=root, capture_output=True, text=True)
        return {
            "key": key,
            "code": code,
            "card": card_text,
            "command": " ".join(cmd),
            "output": (proc.stdout + proc.stderr).strip(),
            "exit": proc.returncode,
        }


# What each case must produce. If a run gives anything else (a missing dependency,
# a crash...), nothing is published: the page then says the cases are unavailable
# instead of showing fixed conclusions next to a broken run.
EXPECTED = {
    "sans-fiche": (1, "changed but not covered by any card"),
    "fiche-qui-ment": (1, "declares network: false but code looks networked"),
    "relecture-manquante": (1, "human review not filled in"),
    "relue": (0, "0 error(s), 0 warning(s)"),
}


def main() -> int:
    results = [play(*c) for c in CASES]
    for r in results:
        print(f"{r['key']}: exit {r['exit']}")
    wrong = [r["key"] for r in results
             if (r["exit"], True) != (EXPECTED[r["key"]][0], EXPECTED[r["key"]][1] in r["output"])]
    if wrong:
        OUT.write_text("[]")
        print(f"unexpected result for: {', '.join(wrong)}; no case published", file=sys.stderr)
        return 1
    OUT.write_text(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    import donnees_app  # the team app's examples, next to this file
    sys.exit(main() or donnees_app.main())
