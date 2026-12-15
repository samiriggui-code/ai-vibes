"""The Signer page writes a card exactly like the Python signing used by CI.

site/lib/signing.mjs (run with node) must give, on every card of the repository and
on a few broken shapes, the same text as scripts/aivibes/signing.py.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT / "scripts"))

from aivibes.core import glob_to_regex  # noqa: E402
from aivibes.signing import sign_text  # noqa: E402

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE or not (SITE / "node_modules" / "yaml").is_dir(),
                                reason="needs node and `npm ci` in site/")

DATE = "2026-12-15 09:00"
EXTRA = {
    "pending.yaml": "id: x\nscope:\n  files: [a.py]\nreview:\n  by: TODO\n  date: TODO\n  depth: none\n",
    "orphan-trio.yaml": "id: x\nscope:\n  files: [a.py]\n  by: TODO\n  date: TODO\n  depth: none\n",
    "with-second.yaml": ("id: x\nreview:\n  by: alice\n  date: \"2026-12-01\"\n  depth: full\n"
                         "  second:\n    by: bob\n    date: \"2026-12-02\"\n    depth: skimmed\ntests: []\n"),
}


def node(script: str, payload) -> object:
    proc = subprocess.run([NODE, "--input-type=module", "-e", script], input=json.dumps(payload),
                          capture_output=True, text=True, cwd=SITE, check=True)
    return json.loads(proc.stdout)


def test_same_text_as_python_on_every_card():
    cards = {p.name: p.read_text(encoding="utf-8") for p in sorted((ROOT / ".aivibes" / "fiches").glob("*.y*ml"))}
    cards.update(EXTRA)
    script = """
      import { signText } from "./lib/signing.mjs";
      let s = ""; process.stdin.on("data", (d) => (s += d)).on("end", () => {
        const out = {};
        for (const [name, text] of Object.entries(JSON.parse(s)))
          for (const depth of ["full", "skimmed"]) out[name + ":" + depth] = signText(text, "octocat", depth, "%s");
        console.log(JSON.stringify(out));
      });""" % DATE
    got = node(script, cards)
    for name, text in cards.items():
        for depth in ("full", "skimmed"):
            assert got[f"{name}:{depth}"] == sign_text(text, "octocat", depth, DATE, second=False, name=name), name


def test_refuses_what_is_not_a_login_or_a_depth():
    script = """
      import { signText } from "./lib/signing.mjs";
      const t = "review:\\n  by: TODO\\n  date: TODO\\n  depth: none\\n";
      const out = [];
      for (const [by, depth] of [["a b", "full"], ["x\\ny: 1", "full"], ["ok", "none"]]) {
        try { signText(t, by, depth, "2026-12-15 09:00"); out.push("signed"); } catch { out.push("refused"); }
      }
      console.log(JSON.stringify(out));"""
    assert node(script, None) == ["refused", "refused", "refused"]


def test_same_globs_as_python():
    patterns = ["src/**", "src/**/*.py", "**/*.js", "site/{app,lib}/*.mjs", "a?c.txt", "docs/*.md"]
    files = ["src/a.py", "src/x/y/b.py", "a.js", "x/y/a.js", "site/app/a.mjs", "site/lib/b.mjs",
             "site/tests/c.mjs", "abc.txt", "abbc.txt", "docs/a.md", "docs/fr/a.md", "srcx/a.py"]
    script = """
      import { globToRegex } from "./lib/signing.mjs";
      let s = ""; process.stdin.on("data", (d) => (s += d)).on("end", () => {
        const { patterns, files } = JSON.parse(s);
        console.log(JSON.stringify(patterns.map((p) => files.map((f) => globToRegex(p).test(f)))));
      });"""
    got = node(script, {"patterns": patterns, "files": files})
    want = [[bool(glob_to_regex(p).match(f)) for f in files] for p in patterns]
    assert got == want
