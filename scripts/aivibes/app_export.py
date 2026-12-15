"""What the team app shows: one JSON file with the cards, who must still sign, and the team.

The app has no server. It opens this file in the browser, so everything that needs
thinking (levels, seats, who can unblock a card) is computed here and tested here.
"""
from __future__ import annotations

import re
from itertools import combinations
from pathlib import Path

import yaml

from .core import Context, all_files, expand_scope, load_config
from .engine import SECRET_PATTERNS, dates_as_text, run
from .team import Plan, _signed, level_of, load_team, members, plan

FORMAT = "ai-vibes-app"
VERSION = 1
MAX_BYTES = 150_000
MAX_LINES = 1500
# Already told by the seats, or the very reason a card is in the queue.
SAID_ELSEWHERE = {"builtin/pending-review", "builtin/second-review", "team/escalation"}
MAX_SIGNATURES = 2      # review.by and review.second.by


def signers_of(review: dict) -> list[str]:
    """Who signed, in order, counted the same way as the seats in team.py."""
    if not _signed(review):
        return []
    first, second = str(review["by"]), review.get("second") or {}
    return [first, str(second["by"])] if _signed(second) and str(second["by"]) != first else [first]


def waiting(p: Plan, signers: list[str]) -> dict:
    """Who can move a card forward.

    people   logins whose signature is part of a way to finish the card
    anyone   a signature from any other person helps too
    blocked  no way left: a card holds two signatures, and they cannot fill every seat
    """
    if signers and not p.missing:
        return {"state": "done", "people": [], "anyone": False, "blocked": False}
    named = [s for s in p.missing if s.id != "second"]
    second = any(s.id == "second" for s in p.missing)
    slots = MAX_SIGNATURES - len(signers)
    pool = sorted({c for s in named for c in s.candidates} - set(signers))

    def covers(size: int) -> list[tuple]:
        return [g for n in range(size + 1) for g in combinations(pool, n)
                if all(set(g) & set(s.candidates) for s in named)]

    ways = covers(slots) if slots > 0 else []
    # Only the smallest groups: someone who adds nothing to a group is not asked to sign.
    people = {who for g in ways for who in g if not any(set(o) < set(g) for o in ways)}
    anyone = (not named or second) and slots > 0 and bool(covers(slots - 1))
    return {"state": "waiting", "people": sorted(people), "anyone": anyone, "blocked": not ways}


def code_of(root: Path, rel: str) -> dict:
    """A file's lines, or why they are not shown. Never reads outside the project."""
    path = (root / rel).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        return {"path": rel, "skipped": "absent"}
    if path.stat().st_size > MAX_BYTES:
        return {"path": rel, "skipped": "big"}
    data = path.read_bytes()
    if b"\0" in data[:8000]:
        return {"path": rel, "skipped": "binary"}
    text = data.decode("utf-8", errors="replace")
    if any(re.search(pat, text) for pat in SECRET_PATTERNS):
        return {"path": rel, "skipped": "secret"}
    lines = text.splitlines()
    return {"path": rel, "lines": lines[:MAX_LINES], "cut": len(lines) > MAX_LINES}


def export(root: Path, name: str = "", repo: str = "", pull: str = "", code: bool = False) -> dict:
    root = root.resolve()
    # Pending reviews are the point of the app, so they are not errors here. The project's
    # own Python rules are not run: exporting a project must not execute its code.
    result = run(root, allow_pending_review=True, load_python_rules=False)
    team = None if any(f.rule == "team/schema" for f in result.findings) else load_team(root)
    ctx = Context(root, load_config(root), True, team)
    broken = {f.card for f in result.findings if f.rule == "builtin/schema"}
    repo_files = all_files(root)
    cards = []
    for path in sorted((root / ".aivibes" / "fiches").glob("*.y*ml")):
        findings = [{"severity": f.severity, "message": f.message, "rule": f.rule}
                    for f in result.findings if f.card == path.name and f.rule not in SAID_ELSEWHERE]
        if path.name in broken:
            cards.append({"file": path.name, "id": path.stem, "broken": True, "findings": findings})
            continue
        card = dates_as_text(yaml.safe_load(path.read_text(encoding="utf-8")))
        card["scope"]["files"], _ = expand_scope(card["scope"]["files"], repo_files)
        review = card.get("review") or {}
        p = plan(card, team, ctx.second_review_required(card))
        signers = signers_of(review)
        wait = waiting(p, signers)
        depth = {signers[0]: review.get("depth")} if signers else {}
        if len(signers) == 2:
            depth[signers[1]] = review["second"].get("depth")
        files = list(dict.fromkeys(card["scope"]["files"] + list(card.get("tests") or [])))
        cards.append({
            "file": path.name, "id": card["id"], "broken": False,
            "purpose": card.get("purpose", ""), "why": card.get("why", ""), "how": card.get("how", ""),
            "origin": card.get("origin", {}).get("type", "unknown"),
            "criticality": card.get("criticality", "standard"),
            "capabilities": card.get("capabilities") or {},
            "risks": card.get("risks") or [], "not_checked": card.get("not_checked") or [],
            "files": files, "findings": findings,
            "signed_by": [{"login": s, "depth": depth[s]} for s in signers],
            "level": {"required": p.level, "reached": level_of(card, p)},
            "seats": [{"id": s.id, "level": s.level, "reason": s.reason,
                       "candidates": s.candidates, "signed_by": s.filled_by} for s in p.seats],
            "waiting": wait,
            "code": [code_of(root, f) for f in files] if code and wait["state"] == "waiting" else [],
        })
    team = team or {}
    return {
        "format": FORMAT, "version": VERSION, "name": name or root.name, "repo": repo, "pull": pull,
        "team": {
            "on": bool(team),
            "members": [{"login": k, "specialties": m.get("specialties") or [], "external": bool(m.get("external"))}
                        for k, m in members(team).items()],
            "territories": team.get("territories") or [],
            "specialties": {k: v or {} for k, v in (team.get("specialties") or {}).items()},
        },
        "cards": cards,
    }
