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
import re
import subprocess
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import yaml

from .comment_sign import BOT
from .core import commits_after, signature_commit
from .signing import sign_text, split_review

MARKER = "<!-- ai-vibes-sign {card} {sha} {depth} -->"
READ_MARK = "<!-- ai-vibes-read -->"
ALL_SIGNED = "**ai-vibes** · ✅ Toutes les fiches sont signées / Every card is signed."
SIGN_MARK = re.compile(r"<!-- ai-vibes-sign \S+ (\S+) (?:full|skimmed) -->")


def summary_comment(repo: str, sha: str, rows: dict[str, dict[str, str]], buttons: bool) -> str:
    """One table per pull request: each card, readable on GitHub, and its two buttons in this
    pull request. Nothing leads out of GitHub."""
    lines = [READ_MARK, "**ai-vibes · À signer / To sign**", "",
             "| Fiche / Card | J'ai tout lu / Read all | J'ai survolé / Skimmed |", "| --- | --- | --- |"]
    for name, urls in sorted(rows.items()):
        card = f"https://github.com/{repo}/blob/{sha}/.aivibes/fiches/{name}"
        lines.append(f"| [{name}]({card}) | [✅ Signer]({urls['full']}) | [👀 Signer]({urls['skimmed']}) |")
    lines += ["", "Le lien mène au bouton **Commit suggestion**, ici, dans la pull request. "
                  "The link goes to the **Commit suggestion** button, here in the pull request."]
    if buttons and len(rows) > 1:
        gh = f"https://github.com/{repo}/actions/workflows"
        lines += ["", f"Tout signer d'un coup / Sign all at once: [✅ J'ai tout lu]({gh}/sign-read.yml) · "
                      f"[👀 J'ai survolé]({gh}/sign-skimmed.yml), puis / then **Run workflow**."]
    return "\n".join(lines)


def from_bot(comment: dict) -> bool:
    return (comment.get("user") or {}).get("login") == BOT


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


def body(s: Suggestion, depth: str, label: str, sha: str) -> str:
    why = ("this card waits for a human review" if s.reason == "pending"
           else "code changed after the signature: read the new commits, then sign again")
    return (f"{MARKER.format(card=s.card, sha=sha, depth=depth)}\n"
            f"**ai-vibes · {label}** ({why})\n\n" +
            "Cliquez **Commit suggestion** pour signer cette fiche sous votre propre compte GitHub. "
            "Click **Commit suggestion** to sign this card under your own GitHub account.\n\n"
            "```suggestion\n" + "\n".join(s.blocks[depth]) + "\n```")


def post(gh, root: Path, base: str, signer: str | None = None, now: str | None = None) -> list[str]:
    """Post the missing suggestions on the pull request. Returns what was done, for the log."""
    from .engine import changed_paths   # late import: engine imports proofs, not this module
    signer = signer or gh.author
    now = now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    api = f"{gh.api}/repos/{gh.repo}"
    on_diff, on_pull = gh.get(f"pulls/{gh.pr}/comments"), gh.get(f"issues/{gh.pr}/comments")
    existing = " ".join(c.get("body") or "" for c in on_diff + on_pull)
    done: list[str] = []
    rows: dict[str, dict[str, str]] = {}
    mine = next((c for c in on_pull if READ_MARK in (c.get("body") or "") and from_bot(c)), None)
    waiting = False
    for rel in changed_paths(root, base, ".aivibes/fiches/"):
        name = rel.rsplit("/", 1)[-1]
        if not name.endswith((".yaml", ".yml")) or not (root / rel).is_file():
            continue
        s = build(root, base, name, signer, now)
        if not s:
            continue
        waiting = True
        for depth, label in DEPTHS:
            if MARKER.format(card=name, sha=gh.sha, depth=depth) in existing:
                continue
            comment = {"path": rel, "line": s.end, "side": "RIGHT", "body": body(s, depth, label, gh.sha)}
            if s.start < s.end:
                comment.update(start_line=s.start, start_side="RIGHT")
            try:
                sent = http_send("POST", f"{api}/pulls/{gh.pr}/reviews", gh.token,
                                 {"commit_id": gh.sha, "event": "COMMENT", "comments": [comment]})
                done.append(f"suggested signature ({depth}) on {name}")
            except urllib.error.HTTPError as exc:
                if exc.code == 403:
                    return done + ["no permission to comment (pull request from a fork?): skipped"]
                # 422: the review block is outside the diff. Say it in a plain comment instead.
                edit = f"https://github.com/{gh.repo}/edit/{gh.head_ref or gh.sha}/{rel}"
                text = (f"{MARKER.format(card=name, sha=gh.sha, depth=depth)}\n"
                        f"**ai-vibes · {label}**: [edit {name}]({edit}) and replace lines "
                        f"{s.start}-{s.end} with:\n\n```yaml\n" + "\n".join(s.blocks[depth]) + "\n```")
                sent = http_send("POST", f"{api}/issues/{gh.pr}/comments", gh.token, {"body": text})
                done.append(f"posted signature instructions ({depth}) for {name}")
            rows.setdefault(name, {})[depth] = (sent or {}).get("html_url") or f"https://github.com/{gh.repo}/pull/{gh.pr}/files"
    rows = {name: urls for name, urls in rows.items() if len(urls) == len(DEPTHS)}
    if mine and not waiting and ALL_SIGNED not in mine["body"]:
        http_send("PATCH", f"{api}/issues/comments/{mine['id']}", gh.token, {"body": f"{READ_MARK}\n{ALL_SIGNED}"})
        return ["said that every card is signed"]
    if not rows:
        return done
    # Buttons of earlier commits no longer sign the right code: take them away.
    for kind, comments in (("pulls", on_diff), ("issues", on_pull)):
        for c in comments:
            m = SIGN_MARK.search(c.get("body") or "")
            if m and m.group(1) != gh.sha and from_bot(c):
                try:
                    http_send("DELETE", f"{api}/{kind}/comments/{c['id']}", gh.token)
                except urllib.error.HTTPError:
                    pass   # an old button left behind is clutter, not an error
    buttons = subprocess.run(["git", "cat-file", "-e", f"{base}:.github/workflows/sign-read.yml"],
                             cwd=root, capture_output=True).returncode == 0
    text = {"body": summary_comment(gh.repo, gh.sha, rows, buttons)}
    if mine:
        http_send("PATCH", f"{api}/issues/comments/{mine['id']}", gh.token, text)
    else:
        http_send("POST", f"{api}/issues/{gh.pr}/comments", gh.token, text)
    done.append("listed the cards to sign")
    return done
