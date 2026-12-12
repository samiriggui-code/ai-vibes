#!/usr/bin/env python3
"""ai-vibes card validator (spec v0.1).

Checks every card in .aivibes/fiches/:
  1. matches the JSON Schema
  2. has a completed human review (unless --allow-pending-review)
  3. is not stale (scope.hash matches the files, when a hash is given)
  4. does not under-declare network or shell capabilities (simple pattern scan, prose files excluded)
  5. contains nothing that looks like a secret, nor do the files it covers

With --base <git ref>, also checks that every changed code file is covered by a card.

Requires: pip install pyyaml jsonschema
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path.cwd()
CARDS_DIR = ROOT / ".aivibes" / "fiches"
SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema" / "fiche.schema.json"

NETWORK_PATTERNS = [
    r"\bfetch\s*\(", r"\baxios\b", r"\brequests\.(get|post|put|delete|patch)\b",
    r"\burllib\b", r"\bhttpx\b", r"\bhttp\.(Get|Post|NewRequest)\b",
    r"\bcurl_exec\b", r"\bNet::HTTP\b", r"\bWebSocket\s*\(",
]
SHELL_PATTERNS = [
    r"\bchild_process\b", r"\bexecSync\b", r"\bsubprocess\b", r"\bos\.system\b",
    r"\bexec\.Command\b", r"\bshell_exec\b", r"\bproc_open\b", r"`[^`]*\$\(",
]
SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9_-]{20,}", r"ghp_[A-Za-z0-9]{30,}", r"AKIA[0-9A-Z]{16}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"xox[baprs]-[A-Za-z0-9-]{10,}",
]
CODE_SUFFIXES = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte",
    ".py", ".go", ".php", ".rb", ".rs", ".java", ".kt", ".cs", ".swift", ".sh", ".sql",
}
# Prose only: a page that quotes a network call does not make a network call.
# Everything else covered by a card (HTML, YAML, config...) is scanned for capabilities.
DOC_SUFFIXES = {".md", ".markdown", ".rst", ".txt", ".adoc"}


def suffix(path: str) -> str:
    return Path(path).suffix.lower()


def files_hash(paths: list[str]) -> str:
    digest = hashlib.sha256()
    for rel in sorted(paths):
        p = ROOT / rel
        digest.update(rel.encode())
        digest.update(p.read_bytes() if p.is_file() else b"<missing>")
    return "sha256:" + digest.hexdigest()


def dates_as_text(value, _seen=None):
    """YAML reads an unquoted 2026-12-11 as a date; the schema expects text.

    Shared YAML aliases are converted once and stay shared, and a self-referencing
    alias does not recurse forever, so a small card cannot blow up memory or time.
    """
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    if not isinstance(value, (dict, list)):
        return value
    seen = {} if _seen is None else _seen
    if id(value) in seen:
        return seen[id(value)]
    if isinstance(value, dict):
        out = {}
        seen[id(value)] = out
        for k, v in value.items():
            out[k] = dates_as_text(v, seen)
    else:
        out = []
        seen[id(value)] = out
        out.extend(dates_as_text(v, seen) for v in value)
    return out


def scan(paths: list[str], patterns: list[str]) -> list[str]:
    hits = []
    for rel in paths:
        p = ROOT / rel
        if not p.is_file():
            continue
        data = p.read_bytes()
        if b"\0" in data[:8192] and suffix(rel) not in CODE_SUFFIXES:
            continue  # binary file (image, font...): patterns would match random bytes
        text = data.decode(errors="ignore")
        for pat in patterns:
            if re.search(pat, text):
                hits.append(f"{rel} ({pat})")
                break
    return hits


def changed_files(base: str) -> list[str]:
    proc = subprocess.run(
        # -z: paths come raw, NUL-separated (non-ASCII names are not quoted).
        ["git", "diff", "--name-only", "-z", "--diff-filter=ACMR", f"{base}...HEAD"],
        capture_output=True,  # bytes: text mode would turn a CR in a file name into LF
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        sys.exit(f"ERROR    cannot compare with '{base}': {err}")
    out = proc.stdout.decode("utf-8", errors="surrogateescape")
    return [f for f in out.split("\0") if f and suffix(f) in CODE_SUFFIXES]


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate ai-vibes cards")
    parser.add_argument("--base", help="git ref to compare against, to require cards for changed files")
    parser.add_argument("--allow-pending-review", action="store_true",
                        help="do not fail on cards whose review is still TODO")
    args = parser.parse_args()

    validator = Draft202012Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))
    errors: list[str] = []
    warnings: list[str] = []
    covered: set[str] = set()

    cards = sorted(CARDS_DIR.glob("*.y*ml")) if CARDS_DIR.exists() else []
    for card_path in cards:
        name = card_path.name
        raw = card_path.read_text(encoding="utf-8")
        for pat in SECRET_PATTERNS:
            if re.search(pat, raw):
                errors.append(f"{name}: looks like it contains a secret ({pat})")
        try:
            card = yaml.safe_load(raw)
        except yaml.YAMLError as exc:
            errors.append(f"{name}: invalid YAML ({exc})")
            continue
        card = dates_as_text(card)
        schema_errors = list(validator.iter_errors(card))
        for err in schema_errors:
            where = "/".join(str(x) for x in err.path) or "(root)"
            errors.append(f"{name}: {where}: {err.message}")
        if schema_errors:
            continue

        files = card["scope"]["files"]
        covered.update(files)
        for f in files:
            if not (ROOT / f).is_file():
                errors.append(f"{name}: scope.files entry is not an existing file: {f}")
        for hit in scan(files, SECRET_PATTERNS):
            errors.append(f"{name}: a covered file looks like it contains a secret: {hit}")
        review = card["review"]

        if "TODO" in (str(review["by"]), str(review["date"])):
            msg = f"{name}: human review not filled in (review.by / review.date)"
            (warnings if args.allow_pending_review else errors).append(msg)
        elif review["depth"] == "none":
            warnings.append(f"{name}: validated without reading the code (review.depth: none)")

        expected = card["scope"].get("hash")
        if expected and expected != files_hash(files):
            errors.append(f"{name}: stale card, files changed since review (scope.hash mismatch)")

        caps = card["capabilities"]
        capability_files = [f for f in files if suffix(f) not in DOC_SUFFIXES]
        if not caps["network"]:
            for hit in scan(capability_files, NETWORK_PATTERNS):
                errors.append(f"{name}: declares network: false but code looks networked: {hit}")
        if not caps["shell"]:
            for hit in scan(capability_files, SHELL_PATTERNS):
                errors.append(f"{name}: declares shell: false but code runs commands: {hit}")

    if args.base:
        for f in changed_files(args.base):
            if f not in covered:
                errors.append(f"{f}: changed but not covered by any card")

    for w in warnings:
        print(f"WARNING  {w}")
    for e in errors:
        print(f"ERROR    {e}")
    print(f"\n{len(cards)} card(s) checked, {len(errors)} error(s), {len(warnings)} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
