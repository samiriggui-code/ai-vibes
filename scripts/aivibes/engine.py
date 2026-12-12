"""Runs every rule on every card, then computes the trust level of each code file."""
from __future__ import annotations

import datetime
import json
import re
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from .core import (
    CODE_SUFFIXES, ORIGIN_LABELS, suffix, TRUST_LABELS, TRUST_LEVELS, Context, Finding,
    apply_config, builtin_rules, card_trust, code_files, load_config, python_rules,
    yaml_rules,
)

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "schema" / "fiche.schema.json"

SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9_-]{20,}", r"ghp_[A-Za-z0-9]{30,}", r"AKIA[0-9A-Z]{16}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"xox[baprs]-[A-Za-z0-9-]{10,}",
]


@dataclass
class FileStatus:
    file: str
    origin: str | None
    trust: str
    reason: str
    card: str = ""


@dataclass
class Result:
    cards: int = 0
    findings: list[Finding] = field(default_factory=list)
    files: list[FileStatus] = field(default_factory=list)
    rules: list[str] = field(default_factory=list)

    @property
    def errors(self):
        return [f for f in self.findings if f.severity == "error"]

    @property
    def warnings(self):
        return [f for f in self.findings if f.severity == "warning"]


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


def changed_files(root: Path, base: str) -> list[str]:
    proc = subprocess.run(
        # -z: paths come raw, NUL-separated (non-ASCII names are not quoted).
        ["git", "diff", "--name-only", "-z", "--diff-filter=ACMR", f"{base}...HEAD"],
        cwd=root, capture_output=True,  # bytes: text mode would turn a CR in a file name into LF
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise SystemExit(f"ERROR    cannot compare with '{base}': {err}")
    out = proc.stdout.decode("utf-8", errors="surrogateescape")
    return [f for f in out.split("\0") if f and suffix(f) in CODE_SUFFIXES]


def run(root: Path, base: str | None = None, allow_pending_review: bool = False,
        load_python_rules: bool = True) -> Result:
    root = root.resolve()
    config = load_config(root)
    ctx = Context(root, config, allow_pending_review)
    rules = builtin_rules() + yaml_rules(root) + (python_rules(root) if load_python_rules else [])
    rules = apply_config(rules, config)
    validator = Draft202012Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))
    result = Result(rules=[r.id for r in rules])

    cards_dir = root / ".aivibes" / "fiches"
    card_paths = sorted(cards_dir.glob("*.y*ml")) if cards_dir.exists() else []
    result.cards = len(card_paths)
    # latest card per file wins for the trust level (ids start with the date)
    latest: dict[str, tuple[str, dict, list[Finding]]] = {}
    invalid: dict[str, str] = {}  # file -> card that covers it but breaks the schema

    for card_path in card_paths:
        name = card_path.name
        raw = card_path.read_text(encoding="utf-8")
        findings: list[Finding] = []
        for pat in SECRET_PATTERNS:
            if re.search(pat, raw):
                findings.append(Finding("error", f"looks like it contains a secret ({pat})", "builtin/secrets", name))
        try:
            card = dates_as_text(yaml.safe_load(raw))
        except yaml.YAMLError as exc:
            result.findings.append(Finding("error", f"invalid YAML ({exc})", "builtin/schema", name))
            continue
        schema_errors = list(validator.iter_errors(card))
        for err in schema_errors:
            where = "/".join(str(x) for x in err.path) or "(root)"
            findings.append(Finding("error", f"{where}: {err.message}", "builtin/schema", name))
        if not schema_errors:
            for r in rules:
                for f in r.check(card, ctx) or []:
                    f.rule, f.card = r.id, name
                    if r.severity:
                        f.severity = r.severity
                    findings.append(f)
        result.findings.extend(findings)
        if schema_errors:
            files = (card.get("scope") or {}).get("files") if isinstance(card, dict) else None
            for rel in files if isinstance(files, list) else []:
                invalid.setdefault(str(rel), name)
            continue
        # tests listed by a card are covered by that card too
        for rel in card["scope"]["files"] + list(card.get("tests") or []):
            if rel not in latest or card["id"] >= latest[rel][1]["id"]:
                latest[rel] = (name, card, findings)

    if base:
        for f in changed_files(root, base):
            if f not in latest:
                result.findings.append(Finding("error", "changed but not covered by any card",
                                               "builtin/uncovered", "", f))

    for rel in sorted(set(code_files(root)) | set(latest)):
        if rel not in latest:
            if rel in invalid:
                result.files.append(FileStatus(rel, None, "unverified", "fiche invalide (schéma)", invalid[rel]))
            else:
                result.files.append(FileStatus(rel, None, "unverified", "aucune fiche ne couvre ce fichier"))
            continue
        name, card, findings = latest[rel]
        trust, reason = card_trust(card, findings, ctx)
        origin = card["origin"]["type"]
        if origin == "copied" and card["origin"].get("copied_from", "unknown") == "unknown":
            origin = "copied?"
        result.files.append(FileStatus(rel, origin, trust, reason, name))
    return result


# --------------------------------------------------------------------------- output


def origin_label(origin: str | None) -> str:
    if origin == "copied?":
        return "Copié (source inconnue)"
    return ORIGIN_LABELS.get(origin, origin or "")


def summary_lines(result: Result) -> list[str]:
    counts = {lvl: sum(1 for f in result.files if f.trust == lvl) for lvl in TRUST_LEVELS}
    return [f"{TRUST_LABELS[lvl]:<24} {counts[lvl]:>3}  {'█' * counts[lvl]}"
            for lvl in reversed(TRUST_LEVELS)]


def to_markdown(result: Result) -> str:
    out = [f"# Rapport ai-vibes — {len(result.files)} fichier(s) de code", ""]
    out.append("Ce rapport dit quelles vérifications ont eu lieu. Il ne certifie pas que le code est sûr.")
    out += ["", "```", *summary_lines(result), "```", ""]
    out += ["| Fichier | Origine | Niveau | Pourquoi |", "| --- | --- | --- | --- |"]
    order = {lvl: i for i, lvl in enumerate(TRUST_LEVELS)}
    for f in sorted(result.files, key=lambda f: (-order[f.trust], f.file)):
        out.append(f"| `{f.file}` | {origin_label(f.origin)} | {TRUST_LABELS[f.trust]} | {f.reason} |")
    if result.findings:
        out += ["", "## Constats", "", "| Gravité | Règle | Fiche | Fichier | Message |",
                "| --- | --- | --- | --- | --- |"]
        for f in result.findings:
            out.append(f"| {f.severity} | `{f.rule}` | {f.card} | {f.file} | {f.message} |")
    out += ["", f"{result.cards} fiche(s), {len(result.rules)} règle(s) actives, "
            f"{len(result.errors)} erreur(s), {len(result.warnings)} avertissement(s).", ""]
    return "\n".join(out)


def to_json(result: Result) -> str:
    return json.dumps({
        "cards": result.cards,
        "rules": result.rules,
        "summary": {lvl: sum(1 for f in result.files if f.trust == lvl) for lvl in TRUST_LEVELS},
        "files": [asdict(f) for f in result.files],
        "findings": [asdict(f) for f in result.findings],
    }, ensure_ascii=False, indent=2)
