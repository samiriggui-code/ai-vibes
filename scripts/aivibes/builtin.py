"""Built-in rules. Same format as plugins: copy one into .aivibes/rules/ to change it.

The schema check runs before these (see engine.py); they only see schema-valid cards.
"""
from __future__ import annotations

import re

from .core import Finding, rule

NETWORK_PATTERNS = [
    r"\bfetch\s*\(", r"\baxios\b", r"\brequests\.(get|post|put|delete|patch)\b",
    r"\burllib\b", r"\bhttpx\b", r"\bhttp\.(Get|Post|NewRequest)\b",
    r"\bcurl_exec\b", r"\bNet::HTTP\b", r"\bWebSocket\s*\(",
]
SHELL_PATTERNS = [
    r"\bchild_process\b", r"\bexecSync\b", r"\bsubprocess\b", r"\bos\.system\b",
    r"\bexec\.Command\b", r"\bshell_exec\b", r"\bproc_open\b", r"`[^`]*\$\(",
]


def _scan(card, ctx, patterns):
    for rel in card["scope"]["files"]:
        text = ctx.read(rel)
        if text is None:
            continue
        for pat in patterns:
            if re.search(pat, text):
                yield rel, pat
                break


def _review_done(review: dict) -> bool:
    return "TODO" not in (str(review.get("by")), str(review.get("date")))


@rule("builtin/pending-review", "La revue humaine doit être remplie (review.by / review.date)")
def pending_review(card, ctx):
    if not _review_done(card["review"]):
        msg = "revue humaine pas encore faite (review.by / review.date à TODO)"
        yield Finding.warning(msg) if ctx.allow_pending_review else Finding.error(msg)


@rule("builtin/review-depth-none", "Signale une validation sans lecture du code")
def review_depth_none(card, ctx):
    if _review_done(card["review"]) and card["review"]["depth"] == "none":
        yield Finding.warning("validé sans lire le code (review.depth: none)")


@rule("builtin/second-review",
      "Contre-expertise par un second développeur pour le code critique ou les gros changements")
def second_review(card, ctx):
    review = card["review"]
    if not _review_done(review):
        return  # the first review is already reported as pending
    reason = ctx.second_review_required(card)
    if not reason:
        return
    second = review.get("second") or {}
    if not second.get("by") or "TODO" in (str(second.get("by")), str(second.get("date"))):
        yield Finding.error(f"contre-expertise par un second développeur requise ({reason})")
    elif second["by"] == review["by"]:
        yield Finding.error("la contre-expertise doit venir d'une autre personne que la première revue")


@rule("builtin/stale", "Les fichiers n'ont pas changé depuis la revue (scope.hash)")
def stale(card, ctx):
    expected = card["scope"].get("hash")
    if expected and expected != ctx.files_hash(card["scope"]["files"]):
        yield Finding.error("fiche périmée : les fichiers ont changé depuis la revue (scope.hash)")


@rule("builtin/network-underdeclared", "network: false alors que le code semble appeler le réseau")
def network_underdeclared(card, ctx):
    if not card["capabilities"]["network"]:
        for rel, pat in _scan(card, ctx, NETWORK_PATTERNS):
            yield Finding.error(f"déclare network: false mais le code semble appeler le réseau ({pat})", rel)


@rule("builtin/shell-underdeclared", "shell: false alors que le code semble lancer des commandes")
def shell_underdeclared(card, ctx):
    if not card["capabilities"]["shell"]:
        for rel, pat in _scan(card, ctx, SHELL_PATTERNS):
            yield Finding.error(f"déclare shell: false mais le code lance des commandes ({pat})", rel)


@rule("builtin/copied-source", "Le code copié doit dire d'où il vient")
def copied_source(card, ctx):
    origin = card["origin"]
    if origin["type"] == "copied":
        if origin.get("copied_from", "unknown") == "unknown":
            yield Finding.warning("code copié dont la source est inconnue")
        if origin.get("license", "unknown") == "unknown":
            yield Finding.info("licence du code copié inconnue")


@rule("builtin/tests-exist", "Les tests listés dans la fiche existent")
def tests_exist(card, ctx):
    for t in card.get("tests") or []:
        if not ctx.path(t).is_file():
            yield Finding.warning(f"test listé introuvable : {t}")
