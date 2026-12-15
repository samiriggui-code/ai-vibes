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
    all_files, apply_config, commits_after, signature_commit, builtin_rules, card_trust, code_files, expand_scope, load_config,
    python_rules,
    yaml_rules,
)
from .proofs import GitHub, run_proofs
from .team import LEVEL_LABELS, level_of, load_team, plan as team_plan

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "schema" / "fiche.schema.json"
TEAM_SCHEMA_PATH = SCHEMA_PATH.with_name("team.schema.json")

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
    proof: str = ""      # what GitHub proves about the signature, when checked


@dataclass
class Result:
    cards: int = 0
    findings: list[Finding] = field(default_factory=list)
    files: list[FileStatus] = field(default_factory=list)
    rules: list[str] = field(default_factory=list)
    proofs: list = field(default_factory=list)   # proofs.Proof, filled when proofs run
    team: dict = field(default_factory=dict)     # card name -> escalation plan (team mode only)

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


def changed_paths(root: Path, base: str, prefix: str = "") -> list[str]:
    """Paths added or modified since base (raw names, NUL-separated)."""
    proc = subprocess.run(
        ["git", "diff", "--name-only", "-z", "--diff-filter=ACMR", f"{base}...HEAD", "--", prefix or "."],
        cwd=root, capture_output=True,
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise SystemExit(f"ERROR    cannot compare with '{base}': {err}")
    return [f for f in proc.stdout.decode("utf-8", errors="surrogateescape").split("\0") if f]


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
        load_python_rules: bool = True, github: "GitHub | None" = None) -> Result:
    """github: pull request context for the github/* proofs (None: not checked)."""
    root = root.resolve()
    config = load_config(root)
    team_findings: list[Finding] = []
    try:
        team = load_team(root)
    except (ValueError, yaml.YAMLError) as exc:
        team, team_findings = None, [Finding("error", f"invalid team file ({exc})", "team/schema", "team.yaml")]
    if team is not None:
        team_schema = Draft202012Validator(json.loads(TEAM_SCHEMA_PATH.read_text(encoding="utf-8")))
        for err in team_schema.iter_errors(team):
            where = "/".join(str(x) for x in err.path) or "(root)"
            team_findings.append(Finding("error", f"{where}: {err.message}", "team/schema", "team.yaml"))
        if team_findings:
            team = None   # a broken team file never lowers or raises a level silently
    ctx = Context(root, config, allow_pending_review, team)
    rules = builtin_rules() + yaml_rules(root) + (python_rules(root) if load_python_rules else [])
    rules = apply_config(rules, config)
    validator = Draft202012Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))
    result = Result(rules=[r.id for r in rules])
    result.findings.extend(team_findings)

    repo_files = all_files(root)
    cards_dir = root / ".aivibes" / "fiches"
    card_paths = sorted(cards_dir.glob("*.y*ml")) if cards_dir.exists() else []
    result.cards = len(card_paths)
    # latest card per file wins for the trust level (ids start with the date)
    latest: dict[str, tuple[str, dict, list[Finding]]] = {}
    invalid: dict[str, str] = {}  # file -> card that covers it but breaks the schema
    valid_cards: dict[str, dict] = {}
    card_findings: dict[str, list[Finding]] = {}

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
            # Patterns in scope.files become real paths before any rule runs, so every
            # rule (and plugin) sees the files themselves; the hash covers them too.
            entries = card["scope"]["files"]
            card["scope"]["patterns"] = [e for e in entries if any(c in e for c in "*?{")]
            card["scope"]["files"], empty = expand_scope(entries, repo_files)
            for pat in empty:
                findings.append(Finding("error", f"scope pattern matches no file: {pat}",
                                        "builtin/scope-files-exist", name))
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
        valid_cards[name] = card
        card_findings[name] = findings
        if team is not None:
            p = team_plan(card, team, ctx.second_review_required(card))
            result.team[name] = {
                "level_required": p.level, "level_reached": level_of(card, p),
                "seats": [{"seat": s.id, "level": s.level, "reason": s.reason,
                           "candidates": s.candidates, "signed_by": s.filled_by} for s in p.seats],
            }
        # tests listed by a card are covered by that card too
        for rel in card["scope"]["files"] + list(card.get("tests") or []):
            if rel not in latest or card["id"] >= latest[rel][1]["id"]:
                latest[rel] = (name, card, findings)

    changed_cards = set(changed_paths(root, base, ".aivibes/fiches/")) if base else None
    if base:
        # A change is covered by a card added or updated in the same pull request.
        # An older card (a "legacy" card with scope ** for instance) describes the
        # past; it does not cover new changes.
        covered: set[str] = set()
        for card_name, card in valid_cards.items():
            if f".aivibes/fiches/{card_name}" in changed_cards:
                covered.update(card["scope"]["files"])
                covered.update(card.get("tests") or [])
        for f in changed_files(root, base):
            if f not in covered:
                result.findings.append(Finding("error", "changed but not covered by any card",
                                               "builtin/uncovered", "", f))

    if base and (config.get("rules") or {}).get("builtin/changed-after-signature") not in ("off", False):
        # A signature is worth what was read: code changed after it needs a new one.
        # One signature per pull request, at the end, is the normal rhythm.
        for card_name, card in valid_cards.items():
            rel = f".aivibes/fiches/{card_name}"
            review = card["review"]
            if rel not in changed_cards or "TODO" in (str(review["by"]), str(review["date"])):
                continue
            sig = signature_commit(root, rel)
            if not sig:
                continue
            later = commits_after(root, sig, base, card["scope"]["files"] + list(card.get("tests") or []))
            if later:
                sha, author, subject = later[0]
                f = Finding("error",
                            f"code changed after the signature ({len(later)} commit(s), latest {sha[:7]} by "
                            f"{author}: {subject}). Re-read, then sign again: click Commit suggestion on the pull request, "
                            f"or python scripts/sign_fiches.py "
                            f"--by {review['by']} {rel} (or on GitHub, put the current date and time in "
                            f"review.date, e.g. \"{datetime.datetime.now():%Y-%m-%d %H:%M}\")",
                            "builtin/changed-after-signature", card_name)
                result.findings.append(f)
                card_findings[card_name].append(f)

    # Proofs: what GitHub says happened on this pull request (checks, Vercel, CodeRabbit,
    # who signed). Only the cards of this pull request are checked for a signature.
    in_pr = {n: c for n, c in valid_cards.items()
             if changed_cards is None or f".aivibes/fiches/{n}" in changed_cards}
    proofs = run_proofs(root, config, github, in_pr)
    result.proofs = proofs.proofs
    for f in proofs.findings:
        result.findings.append(f)
        if f.card in card_findings:
            card_findings[f.card].append(f)   # an unproven signature lowers the card's level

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
        result.files.append(FileStatus(rel, origin, trust, reason, name, proofs.signed.get(name, "")))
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


PROOF_LABELS = {"ok": "✅ prouvé", "pending": "⏳ en cours", "failed": "❌ échec",
                "missing": "❔ absent", "not-checked": "➖ non vérifié"}


def to_markdown(result: Result) -> str:
    out = [f"# Rapport ai-vibes — {len(result.files)} fichier(s) de code", ""]
    out.append("Ce rapport dit quelles vérifications ont eu lieu. Il ne certifie pas que le code est sûr.")
    out += ["", "```", *summary_lines(result), "```", ""]
    out += ["| Fichier | Origine | Niveau | Pourquoi | Preuve de signature |",
            "| --- | --- | --- | --- | --- |"]
    order = {lvl: i for i, lvl in enumerate(TRUST_LEVELS)}
    for f in sorted(result.files, key=lambda f: (-order[f.trust], f.file)):
        out.append(f"| `{f.file}` | {origin_label(f.origin)} | {TRUST_LABELS[f.trust]} | {f.reason} "
                   f"| {f.proof or '—'} |")
    if result.proofs:
        out += ["", "## Preuves GitHub", "",
                "Ce que GitHub dit de cette pull request, lu par l'API au moment du contrôle.", "",
                "| Preuve | État | Détail |", "| --- | --- | --- |"]
        for p in result.proofs:
            detail = f"[{p.detail}]({p.url})" if p.url else p.detail
            out.append(f"| `{p.name}` | {PROOF_LABELS.get(p.status, p.status)} | {detail} |")
    if result.team:
        out += ["", "## Qui doit relire (mode équipe)", "",
                "Niveaux : 0 robots, 1 une personne, 2 responsable du territoire, 3 spécialiste, 4 deux personnes.", "",
                "| Fiche | Niveau atteint / requis | Signatures attendues |", "| --- | --- | --- |"]
        for name, t in sorted(result.team.items()):
            seats = "<br>".join(
                f"{'✅' if s['signed_by'] else '⏳'} {s['seat']} : {s['signed_by'] or ', '.join(s['candidates']) or 'une 2e personne'}"
                for s in t["seats"]) or "une signature suffit"
            out.append(f"| {name} | {t['level_reached']} / {LEVEL_LABELS[t['level_required']]} | {seats} |")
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
        "proofs": [asdict(p) for p in result.proofs],
        "team": result.team,
    }, ensure_ascii=False, indent=2)
