"""Team mode (v0.5): who must read what, from an optional .aivibes/team.yaml.

Without team.yaml nothing changes: one signature, plus a second one for critical
cards (builtin/second-review). With it, ai-vibes computes an escalation level for
each card and the "seats" that must be filled by a signature:

  level 0  robots only        nobody has signed yet (tests, scans, checks)
  level 1  one person         the author or any maintainer reads and signs
  level 2  territory owner    the card touches a territory: one of its owners signs
  level 3  specialist         the card touches what a specialty watches (paths or
                              capabilities such as network, shell, secrets)
  level 4  two people         critical card or critical territory: two different people

A card holds two signatures at most (review.by and review.second.by). One person
can fill several seats (an owner who is also the security specialist).

team.yaml is read from the default branch when signing by comment, never from the
pull request: a pull request cannot add its author to the team.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .core import glob_to_regex

LEVEL_LABELS = {
    0: "0 · robots",
    1: "1 · une personne",
    2: "2 · responsable du territoire",
    3: "3 · spécialiste",
    4: "4 · deux personnes",
}
CAPABILITIES = ("network", "shell", "secrets", "database", "filesystem-write")


@dataclass
class Seat:
    id: str                 # "owner:paiement", "specialty:securite", "second"
    reason: str
    candidates: list[str]   # GitHub logins who can fill it ([] = anyone but the first signer)
    level: int
    filled_by: str = ""


@dataclass
class Plan:
    level: int
    seats: list[Seat] = field(default_factory=list)

    @property
    def missing(self) -> list[Seat]:
        return [s for s in self.seats if not s.filled_by]


def load_team(root: Path) -> dict | None:
    """The team file, or None when the project has none (team mode off)."""
    for name in ("team.yaml", "team.yml"):
        p = root / ".aivibes" / name
        if p.is_file():
            data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            if not isinstance(data, dict):
                raise ValueError(f"{p}: expected a mapping")
            return data
    return None


def members(team: dict | None) -> dict[str, dict]:
    out = {}
    for m in (team or {}).get("members") or []:
        if isinstance(m, dict) and m.get("login"):
            out[str(m["login"])] = m
    return out


def specialists(team: dict, specialty: str) -> list[str]:
    return [login for login, m in members(team).items() if specialty in (m.get("specialties") or [])]


def _matches(patterns, files) -> list[str]:
    rxs = [glob_to_regex(str(p)) for p in patterns or []]
    return [f for f in files if any(rx.match(f) for rx in rxs)]


def _card_capabilities(card: dict) -> set[str]:
    caps = card.get("capabilities") or {}
    out = {k for k in ("network", "shell") if caps.get(k)}
    if caps.get("secrets"):
        out.add("secrets")
    if caps.get("database"):
        out.add("database")
    if caps.get("filesystem") == "write":
        out.add("filesystem-write")
    return out


def plan(card: dict, team: dict | None, second_reason: str | None = None) -> Plan:
    """Seats a card needs, and which signature fills each one.

    second_reason: why the validator already asks for a second person without a team
    file (critical card, large change), so both modes agree.
    """
    files = list(card.get("scope", {}).get("files", [])) + list(card.get("tests") or [])
    seats: list[Seat] = []
    critical = card.get("criticality") == "critical"
    reason2 = second_reason
    if team:
        for t in team.get("territories") or []:
            hit = _matches(t.get("paths"), files)
            if not hit:
                continue
            name = str(t.get("name", "?"))
            owners = [str(o) for o in t.get("owners") or []]
            seats.append(Seat(f"owner:{name}", f"touche le territoire {name} ({hit[0]})", owners, 2))
            if t.get("criticality") == "critical":
                critical = True
                reason2 = reason2 or f"territoire critique {name}"
        caps = _card_capabilities(card)
        for name, s in (team.get("specialties") or {}).items():
            s = s or {}
            hit = _matches(s.get("paths"), files)
            why = f"{hit[0]}" if hit else ""
            cap = sorted(caps & set(s.get("capabilities") or []))
            if cap and not why:
                why = f"capacité {cap[0]}"
            if why:
                seats.append(Seat(f"specialty:{name}", f"spécialité {name} ({why})", specialists(team, str(name)), 3))
    if critical and not reason2:
        reason2 = "fiche critique"
    if reason2:
        seats.append(Seat("second", f"deux personnes : {reason2}", [], 4))
    _fill(seats, card.get("review") or {})
    level = max((s.level for s in seats), default=1)
    return Plan(level, seats)


def _signed(review: dict) -> bool:
    return "TODO" not in (str(review.get("by", "TODO")), str(review.get("date", "TODO"))) \
        and review.get("depth") != "none"


def _fill(seats: list[Seat], review: dict) -> None:
    signers = []
    if _signed(review):
        signers.append(str(review["by"]))
        second = review.get("second") or {}
        if _signed(second) and str(second["by"]) != signers[0]:
            signers.append(str(second["by"]))
    for seat in seats:
        if seat.id == "second":
            seat.filled_by = signers[1] if len(signers) == 2 else ""
        else:
            seat.filled_by = next((s for s in signers if s in seat.candidates), "")


def level_of(card: dict, p: Plan) -> int:
    """The level the card has reached: 0 until someone signs, then what is filled."""
    if not _signed(card.get("review") or {}):
        return 0
    reached = 1
    for seat in sorted(p.seats, key=lambda s: s.level):
        if not seat.filled_by:
            break
        reached = max(reached, seat.level)
    return reached


def can_fill(p: Plan, who: str, first: str) -> bool:
    """Whether `who`, signing second after `first`, fills a seat still empty."""
    if who == first:
        return False
    return any(not s.filled_by and (s.id == "second" or who in s.candidates) for s in p.seats)
