"""Sign in one click: post GitHub suggestions on the review block of cards waiting for a human.

GitHub shows a suggestion with a "Commit suggestion" button. When the reviewer clicks
it, GitHub writes the commit under the reviewer's own account and marks it Verified,
which is exactly what `approval: solo` asks for. Nobody edits YAML by hand.

Two suggestions per card: "I read everything" (depth: full) and "I skimmed it"
(depth: skimmed). The reviewer picks the honest one. The bot that posts them signs
nothing: the click does.
"""
from __future__ import annotations

import datetime
import json
import subprocess
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import yaml

from .core import commits_after, signature_commit
from .signing import sign_text, split_review

MARKER = "<!-- ai-vibes-sign {card} {sha} {depth} -->"
DEPTHS = (("full", "J'ai tout lu / I read all of it"),
          ("skimmed", "J'ai survolé / I skimmed it"))


def http_send(method: str, url: str, token: str, body: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ai-vibes-validator",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else None


@dataclass
class Suggestion:
    card: str          # file name in .aivibes/fiches/
    reason: str        # "pending" or "changed after signature"
    start: int         # first line of the review block (1-based)
    end: int           # last line of the review block
    blocks: dict       # depth -> replacement lines


def needs_signature(root: Path, base: str, name: str, card: dict) -> str | None:
    review = card["review"]
    if "TODO" in (str(review["by"]), str(review["date"])):
        return "pending"
    rel = f".aivibes/fiches/{name}"
    sig = signature_commit(root, rel)
    if sig and commits_after(root, sig, base, card["scope"]["files"] + list(card.get("tests") or [])):
        return "changed after signature"
    return None


def build(root: Path, base: str, name: str, signer: str, now: str) -> Suggestion | None:
    path = root / ".aivibes" / "fiches" / name
    text = path.read_text(encoding="utf-8")
    try:
        card = yaml.safe_load(text)
    except yaml.YAMLError:
        return None   # the validator reports it; a suggestion cannot target a broken block
    if not isinstance(card, dict) or not isinstance(card.get("review"), dict) or "scope" not in card:
        return None
    reason = needs_signature(root, base, name, card)
    if not reason:
        return None
    lines = text.splitlines()
    rest, block, at = split_review(text)
    if not block or rest[:at] != lines[:at]:
        return None   # no clean `review:` block to point at
    blocks = {}
    for depth, _ in DEPTHS:
        signed = sign_text(text, signer, depth, now, second=False, name=name).splitlines()
        blocks[depth] = signed[at:at + len(signed) - len(rest)]
    return Suggestion(name, reason, at + 1, at + len(block), blocks)


COMMENT_TIP = ("💬 Plus simple, partout (appli iPhone comprise) : écrivez juste **J'ai tout lu** ou "
               "**J'ai survolé** en commentaire de la pull request. Simpler, anywhere: comment "
               "**I read all of it** or **I skimmed it**.\n\n")


def body(s: Suggestion, depth: str, label: str, sha: str, by_comment: bool = False) -> str:
    why = ("this card waits for a human review" if s.reason == "pending"
           else "code changed after the signature: read the new commits, then sign again")
    return (f"{MARKER.format(card=s.card, sha=sha, depth=depth)}\n"
            f"**ai-vibes · {label}** ({why})\n\n" + (COMMENT_TIP if by_comment else "") +
            "Cliquez **Commit suggestion** pour signer cette fiche sous votre propre compte GitHub. "
            "Click **Commit suggestion** to sign this card under your own GitHub account.\n\n"
            "```suggestion\n" + "\n".join(s.blocks[depth]) + "\n```")


def post(gh, root: Path, base: str, signer: str | None = None, now: str | None = None) -> list[str]:
    """Post the missing suggestions on the pull request. Returns what was done, for the log."""
    from .engine import changed_paths   # late import: engine imports proofs, not this module
    signer = signer or gh.author
    # Comment workflows run from the base branch: only mention signing by comment once it is there.
    by_comment = subprocess.run(["git", "cat-file", "-e", f"{base}:.github/workflows/sign-by-comment.yml"],
                                cwd=root, capture_output=True).returncode == 0
    now = now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    api = f"{gh.api}/repos/{gh.repo}"
    existing = " ".join(c.get("body") or "" for c in gh.get(f"pulls/{gh.pr}/comments"))
    existing += " ".join(c.get("body") or "" for c in gh.get(f"issues/{gh.pr}/comments"))
    done = []
    for rel in changed_paths(root, base, ".aivibes/fiches/"):
        name = rel.rsplit("/", 1)[-1]
        if not name.endswith((".yaml", ".yml")) or not (root / rel).is_file():
            continue
        s = build(root, base, name, signer, now)
        if not s:
            continue
        for depth, label in DEPTHS:
            if MARKER.format(card=name, sha=gh.sha, depth=depth) in existing:
                continue
            comment = {"path": rel, "line": s.end, "side": "RIGHT", "body": body(s, depth, label, gh.sha, by_comment)}
            if s.start < s.end:
                comment.update(start_line=s.start, start_side="RIGHT")
            try:
                http_send("POST", f"{api}/pulls/{gh.pr}/reviews", gh.token,
                          {"commit_id": gh.sha, "event": "COMMENT", "comments": [comment]})
                done.append(f"suggested signature ({depth}) on {name}")
            except urllib.error.HTTPError as exc:
                if exc.code == 403:
                    return done + ["no permission to comment (pull request from a fork?): skipped"]
                # 422: the review block is outside the diff. Say it in a plain comment instead.
                edit = f"https://github.com/{gh.repo}/edit/{gh.head_ref or gh.sha}/{rel}"
                text = (f"{MARKER.format(card=name, sha=gh.sha, depth=depth)}\n"
                        f"**ai-vibes · {label}**: [edit {name}]({edit}) and replace lines "
                        f"{s.start}-{s.end} with:\n\n```yaml\n" + "\n".join(s.blocks[depth]) + "\n```"
                        + ("\n\n" + COMMENT_TIP.strip() if by_comment else ""))
                http_send("POST", f"{api}/issues/{gh.pr}/comments", gh.token, {"body": text})
                done.append(f"posted signature instructions ({depth}) for {name}")
    return done
