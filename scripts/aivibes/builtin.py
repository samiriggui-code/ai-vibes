"""Built-in rules. Same format as plugins: copy one into .aivibes/rules/ to change it.

The schema check runs before these (see engine.py); they only see schema-valid cards.
"""
from __future__ import annotations

# Messages stay in English so CI logs read the same as in v0.1; the report's
# trust levels and reasons are in French.

import re

from .core import DOC_SUFFIXES, Finding, rule, suffix
from . import team as team_mode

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


def _scan(card, ctx, patterns, skip_docs=True):
    for rel in card["scope"]["files"]:
        if skip_docs and suffix(rel) in DOC_SUFFIXES:
            continue
        text = ctx.read(rel)
        if text is None:
            continue
        for pat in patterns:
            if re.search(pat, text):
                yield rel, pat
                break


def _review_done(review: dict) -> bool:
    return "TODO" not in (str(review.get("by")), str(review.get("date")))


@rule("builtin/scope-files-exist", "Every file listed in scope.files exists")
def scope_files_exist(card, ctx):
    for rel in card["scope"]["files"]:
        if not ctx.path(rel).is_file():
            yield Finding.error(f"scope.files entry is not an existing file: {rel}", rel)


@rule("builtin/secrets-in-files", "Files covered by a card contain nothing that looks like a secret")
def secrets_in_files(card, ctx):
    for rel, pat in _scan(card, ctx, SECRET_PATTERNS, skip_docs=False):
        yield Finding.error(f"a covered file looks like it contains a secret: {rel} ({pat})", rel)


@rule("builtin/pending-review", "The human review is filled in (review.by / review.date)")
def pending_review(card, ctx):
    if not _review_done(card["review"]):
        msg = "human review not filled in (review.by / review.date)"
        yield Finding.warning(msg) if ctx.allow_pending_review else Finding.error(msg)


@rule("builtin/review-depth-none", "Shows a validation made without reading the code")
def review_depth_none(card, ctx):
    if _review_done(card["review"]) and card["review"]["depth"] == "none":
        yield Finding.warning("validated without reading the code (review.depth: none)")


@rule("builtin/second-review",
      "Counter-review by a second developer for critical code or large changes")
def second_review(card, ctx):
    review = card["review"]
    if not _review_done(review):
        return  # the first review is already reported as pending
    reason = ctx.second_review_required(card)
    if not reason:
        return
    second = review.get("second") or {}
    if not second.get("by") or "TODO" in (str(second.get("by")), str(second.get("date"))):
        yield Finding.error(f"counter-review by a second developer required ({reason})")
    elif second["by"] == review["by"]:
        yield Finding.error("the counter-review must come from another person than review.by")


@rule("builtin/solo-critical", "Solo project: a critical card needs a full read, not a skim")
def solo_critical(card, ctx):
    review = card["review"]
    if ctx.solo and card.get("criticality") == "critical" and _review_done(review) and review["depth"] != "full":
        yield Finding.error(f"critical card signed alone: it must be read in full (review.depth is {review['depth']})")


@rule("builtin/stale", "Files have not changed since the review (scope.hash)")
def stale(card, ctx):
    expected = card["scope"].get("hash")
    if expected and expected != ctx.files_hash(card["scope"]["files"]):
        yield Finding.error("stale card, files changed since review (scope.hash mismatch)")


@rule("builtin/network-underdeclared", "network: false while the code looks networked")
def network_underdeclared(card, ctx):
    if not card["capabilities"]["network"]:
        for rel, pat in _scan(card, ctx, NETWORK_PATTERNS):
            yield Finding.error(f"declares network: false but code looks networked: {rel} ({pat})", rel)


@rule("builtin/shell-underdeclared", "shell: false while the code runs commands")
def shell_underdeclared(card, ctx):
    if not card["capabilities"]["shell"]:
        for rel, pat in _scan(card, ctx, SHELL_PATTERNS):
            yield Finding.error(f"declares shell: false but code runs commands: {rel} ({pat})", rel)


@rule("builtin/copied-source", "Copied code says where it comes from")
def copied_source(card, ctx):
    origin = card["origin"]
    if origin["type"] == "copied":
        if origin.get("copied_from", "unknown") == "unknown":
            yield Finding.warning("copied code from an unknown source")
        if origin.get("license", "unknown") == "unknown":
            yield Finding.info("license of the copied code is unknown")


@rule("builtin/tests-exist", "Tests listed in the card exist")
def tests_exist(card, ctx):
    for t in card.get("tests") or []:
        if not ctx.path(t).is_file():
            yield Finding.warning(f"listed test not found: {t}")


@rule("team/escalation",
      "With .aivibes/team.yaml: the territory owners, specialists and second reviewer the card needs have signed")
def escalation(card, ctx):
    if ctx.team is None or str(card.get("spec", "0.1")) == "0.1":
        return
    review = card["review"]
    if not _review_done(review):
        return  # the first review is already reported as pending
    plan = team_mode.plan(card, ctx.team, ctx.second_review_required(card))
    for seat in plan.missing:
        if seat.id == "second" and ctx.second_review_required(card):
            continue  # already reported by builtin/second-review
        who = ", ".join(seat.candidates) if seat.candidates else "another person than " + str(review["by"])
        yield Finding.error(f"level {seat.level} needs a signature for {seat.id} ({seat.reason}): {who}. "
                            "They comment \"J'ai tout lu\" on the pull request.")
