"""ai-vibes validator core: rule registry, findings, config, trust levels.

A rule is a function `check(card, ctx)` that yields Findings. Rules come from
three places, all run the same way:
  - built-in rules (aivibes/builtin.py)
  - declarative rules in .aivibes/rules.yaml (no code executed)
  - Python plugins in .aivibes/rules/*.py (run with the same rights as CI tests)
"""
from __future__ import annotations

import hashlib
import importlib.util
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Iterator

import yaml

SEVERITIES = ("error", "warning", "info")

CODE_SUFFIXES = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte",
    ".py", ".go", ".php", ".rb", ".rs", ".java", ".kt", ".cs", ".swift", ".sh", ".sql",
}
# Prose only: a page that quotes a network call does not make a network call.
# Everything else covered by a card (HTML, YAML, config...) is scanned for capabilities.
DOC_SUFFIXES = {".md", ".markdown", ".rst", ".txt", ".adoc"}


def suffix(path: str) -> str:
    return Path(path).suffix.lower()

# Trust levels, weakest first. A level says which checks happened, never that code is safe.
TRUST_LEVELS = ("unverified", "declared", "tool-checked", "human-reviewed")
TRUST_LABELS = {
    "unverified": "🔴 Non vérifié",
    "declared": "🟠 Déclaré",
    "tool-checked": "🟡 Vérifié par outils",
    "human-reviewed": "🟢 Relu par un humain",
}
ORIGIN_LABELS = {
    "human": "Humain", "ai": "IA", "mixed": "Mixte", "copied": "Copié",
    "unknown": "Inconnue", None: "Aucune fiche",
}


# --------------------------------------------------------------------------- findings


@dataclass
class Finding:
    severity: str
    message: str
    rule: str = ""
    card: str = ""          # card file name, or "" for repository-level findings
    file: str = ""          # code file concerned, when there is one

    @classmethod
    def error(cls, message: str, file: str = "") -> "Finding":
        return cls("error", message, file=file)

    @classmethod
    def warning(cls, message: str, file: str = "") -> "Finding":
        return cls("warning", message, file=file)

    @classmethod
    def info(cls, message: str, file: str = "") -> "Finding":
        return cls("info", message, file=file)


@dataclass
class Rule:
    id: str
    description: str
    check: Callable[[dict, "Context"], Iterable[Finding]]
    severity: str | None = None   # None: keep the severity each finding sets
    source: str = "builtin"


_REGISTRY: list[Rule] = []


def rule(rule_id: str, description: str = "", severity: str | None = None):
    """Decorator to register a rule. Used by built-in rules and Python plugins."""
    def wrap(fn):
        _REGISTRY.append(Rule(rule_id, description or (fn.__doc__ or "").strip(), fn, severity))
        return fn
    return wrap


# --------------------------------------------------------------------------- context


@dataclass
class Context:
    root: Path
    config: dict = field(default_factory=dict)
    allow_pending_review: bool = False
    team: dict | None = None      # .aivibes/team.yaml, None when the project has none

    def path(self, rel: str) -> Path:
        return self.root / rel

    def read(self, rel: str) -> str | None:
        """Text of a file, or None if it is missing or binary (image, font...)."""
        p = self.root / rel
        if not p.is_file():
            return None
        data = p.read_bytes()
        if b"\0" in data[:8192] and suffix(rel) not in CODE_SUFFIXES:
            return None  # patterns would match random bytes
        return data.decode("utf-8", errors="ignore")

    def files_hash(self, paths: list[str]) -> str:
        digest = hashlib.sha256()
        for rel in sorted(paths):
            p = self.root / rel
            digest.update(rel.encode())
            digest.update(p.read_bytes() if p.is_file() else b"<missing>")
        return "sha256:" + digest.hexdigest()

    @property
    def solo(self) -> bool:
        """No team file: one person owns the project and is their own Senior Approver.

        Their signature is enough, even on critical cards, if they read everything
        (builtin/solo-critical). A second opinion is a choice: anyone with access may add their
        signature. A team file, even a broken one, or `second_review.critical_cards: two`, asks for
        two different people; `critical_cards: solo` says one is enough whatever the files.
        """
        choice = str((self.config.get("second_review") or {}).get("critical_cards", ""))
        if choice in ("solo", "two"):
            return choice == "solo"
        return self.team is None and not (self.root / ".aivibes" / "team.yaml").exists()

    def second_review_required(self, card: dict) -> str | None:
        """Why a counter-review by a second developer is required, or None.

        Only for cards in spec 0.2 or later: v0.1 cards were signed under rules
        that did not ask for a second reviewer, so they are not failed after the fact.
        """
        if str(card.get("spec", "0.1")) == "0.1":
            return None
        cfg = self.config.get("second_review") or {}
        if str(cfg.get("project_criticality", "standard")) == "critical":
            return "project declared critical"
        if card.get("criticality") == "critical" and not self.solo:
            return "critical card"
        limit = cfg.get("large_change_files", "off" if self.solo else 10)
        if limit in (None, False, "off"):
            return None  # no size threshold in this project: only critical cards need two
        limit = int(limit)
        code = [f for f in card.get("scope", {}).get("files", []) if suffix(f) in CODE_SUFFIXES]
        if len(code) > limit:
            return f"large change, more than {limit} code files"
        return None


def load_config(root: Path) -> dict:
    p = root / ".aivibes" / "config.yaml"
    if not p.is_file():
        return {}
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


# --------------------------------------------------------------------------- helpers


def get_path(data: dict, dotted: str):
    """Read 'origin.copied_from' style paths. Returns None when absent."""
    cur = data
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def glob_to_regex(pattern: str) -> re.Pattern:
    """Glob with ** and {a,b}. '**/*.js' also matches 'a.js' at the root."""
    out, i = "", 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
            continue
        if pattern.startswith("**", i):
            out += ".*"
            i += 2
            continue
        if c == "*":
            out += "[^/]*"
        elif c == "?":
            out += "[^/]"
        elif c == "{":
            end = pattern.index("}", i)
            out += "(?:" + "|".join(re.escape(x) for x in pattern[i + 1:end].split(",")) + ")"
            i = end
        else:
            out += re.escape(c)
        i += 1
    return re.compile(out + r"\Z")


def all_files(root: Path) -> list[str]:
    """Every file of the project (tracked or new, .gitignore respected)."""
    proc = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root, capture_output=True,
    )
    if proc.returncode == 0:
        names = [n for n in proc.stdout.decode("utf-8", "surrogateescape").split("\0") if n]
    else:
        names = [p.relative_to(root).as_posix() for p in root.rglob("*")
                 if p.is_file() and ".git" not in p.relative_to(root).parts]
    return sorted(n for n in set(names) if (root / n).is_file())


def code_files(root: Path) -> list[str]:
    """Code files of the project (tracked or new), excluding .aivibes/ itself."""
    return [n for n in all_files(root)
            if suffix(n) in CODE_SUFFIXES and not n.startswith(".aivibes/")]


def is_pattern(entry: str) -> bool:
    return any(c in entry for c in "*?{")


def expand_scope(entries: list[str], files: list[str]) -> tuple[list[str], list[str]]:
    """Literal paths are kept as is; patterns (src/pay/**) become the files they match.

    Returns (files, patterns that matched nothing). Files under .aivibes/ never match a pattern.
    """
    out: list[str] = []
    empty: list[str] = []
    for entry in entries:
        if not is_pattern(entry):
            out.append(entry)
            continue
        rx = glob_to_regex(entry)
        hits = [f for f in files if rx.match(f) and not f.startswith(".aivibes/")]
        if not hits:
            empty.append(entry)
        out.extend(hits)
    return list(dict.fromkeys(out)), empty


# --------------------------------------------------------------------------- loading rules


def builtin_rules() -> list[Rule]:
    from . import builtin  # noqa: F401  (registers on import)
    return [r for r in _REGISTRY if r.source == "builtin"]


def yaml_rules(root: Path) -> list[Rule]:
    p = root / ".aivibes" / "rules.yaml"
    if not p.is_file():
        return []
    spec = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return [_yaml_rule(r) for r in spec.get("rules", [])]


def _yaml_rule(r: dict) -> Rule:
    rid, message = r["id"], r.get("message", r["id"])
    severity = r.get("severity", "error")
    when = r.get("when") or {}
    requires = r.get("require") or []
    requires = [requires] if isinstance(requires, str) else requires
    forbid = re.compile(r["forbid"]) if r.get("forbid") else None
    files = glob_to_regex(r["files"]) if r.get("files") else None

    def check(card: dict, ctx: Context) -> Iterator[Finding]:
        for key, expected in when.items():
            value = get_path(card, key)
            if value != expected and not (isinstance(expected, list) and value in expected):
                return
        for key in requires:
            if get_path(card, key) in (None, "", []):
                yield Finding(severity, f"{message} ({key} manquant)")
        if forbid:
            for rel in card["scope"]["files"]:
                if files and not files.match(rel):
                    continue
                text = ctx.read(rel)
                if text and forbid.search(text):
                    yield Finding(severity, message, file=rel)

    return Rule(rid, message, check, severity, source="yaml")


def python_rules(root: Path) -> list[Rule]:
    folder = root / ".aivibes" / "rules"
    if not folder.is_dir():
        return []
    rules: list[Rule] = []
    for py in sorted(folder.glob("*.py")):
        before = len(_REGISTRY)
        spec = importlib.util.spec_from_file_location(f"aivibes_plugin_{py.stem}", py)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for r in _REGISTRY[before:]:
            r.source = f"python:{py.name}"
            rules.append(r)
    return rules


def apply_config(rules: list[Rule], config: dict) -> list[Rule]:
    """config.rules maps a rule id to off | error | warning | info."""
    overrides = config.get("rules") or {}
    kept = []
    for r in rules:
        level = overrides.get(r.id)
        if level is False or level == "off":
            continue
        if level in SEVERITIES:
            r = Rule(r.id, r.description, r.check, level, r.source)
        kept.append(r)
    return kept


# --------------------------------------------------------------------------- signatures

REVIEW_LINE = re.compile(r"^[+-]\s+(by|date|depth):")


def signature_commit(root: Path, card_path: str, skip: int = 0) -> str | None:
    """The last commit that changed a review line (by, date or depth) of this card.

    skip=1 gives the one before it: with a second signature (review.second), the last
    commit is the second reviewer's and the one before is the first reviewer's.

    Read from the diff, line by line: a commit that only puts back a lost `review:`
    key does not count as a signature, the commit that wrote the values does.
    """
    proc = subprocess.run(["git", "log", "--format=%x00%H", "-p", "-U0", "--", card_path],
                          cwd=root, capture_output=True)
    if proc.returncode != 0:
        return None
    for chunk in proc.stdout.decode("utf-8", "replace").split("\0")[1:]:
        sha, _, diff = chunk.partition("\n")
        if any(REVIEW_LINE.match(line) for line in diff.splitlines()):
            if skip == 0:
                return sha.strip()
            skip -= 1
    return None


def commits_after(root: Path, since: str, base: str, paths: list[str]) -> list[tuple[str, str, str]]:
    """Commits of this branch made after `since` that change one of `paths`.

    (sha, author, subject), newest first. Merges and commits already on `base`
    (other pull requests brought in by a merge) are left out.
    """
    if not paths:
        return []
    proc = subprocess.run(
        ["git", "log", "--no-merges", "--format=%H%x00%an%x00%s", f"{since}..HEAD", f"^{base}", "--", *paths],
        cwd=root, capture_output=True)
    out = []
    for line in proc.stdout.decode("utf-8", "replace").splitlines():
        parts = line.split("\0")
        if len(parts) == 3:
            out.append((parts[0], parts[1], parts[2]))
    return out


# --------------------------------------------------------------------------- trust


def card_trust(card: dict, findings: list[Finding], ctx: Context) -> tuple[str, str]:
    """Trust level of one card, and the reason, from evidence the tool can check."""
    if any(f.severity == "error" for f in findings):
        first = next(f for f in findings if f.severity == "error")
        return "unverified", first.message
    origin = card["origin"]
    if origin["type"] == "unknown":
        return "unverified", "origine inconnue"
    if origin["type"] == "copied" and origin.get("copied_from", "unknown") == "unknown":
        return "unverified", "copié, source inconnue"

    tests = card.get("tests") or []
    missing = [t for t in tests if not ctx.path(t).is_file()]
    if not tests:
        return "declared", "pas de test listé"
    if missing:
        return "declared", f"test introuvable : {missing[0]}"
    if not card.get("checks"):
        return "declared", f"{len(tests)} test(s), mais pas de scan (checks vide)"

    review = card["review"]
    done = "TODO" not in (str(review["by"]), str(review["date"]))
    if not done:
        return "tool-checked", f"{len(tests)} test(s) et scans, revue TODO"
    if review["depth"] != "full":
        return "tool-checked", f"{len(tests)} test(s) et scans, relu ({review['depth']})"
    reason = ctx.second_review_required(card)
    second = review.get("second") or {}
    if reason and not (second.get("by") and second.get("depth") == "full"):
        return "tool-checked", "relu par 1 personne, contre-expertise requise"
    who = "2 personnes" if second.get("by") else review["by"]
    return "human-reviewed", f"relu en entier par {who}, {len(tests)} test(s), à jour"
