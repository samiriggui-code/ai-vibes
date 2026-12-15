"""Sign by writing a comment: "J'ai tout lu" or "J'ai survolé" on the pull request.

Nothing to set up and nothing to edit: commenting works everywhere, including the
GitHub iPhone app. GitHub ties every comment to the account that wrote it, so the
comment is the proof of who signed. CI then writes the review block for the signer
(a commit by github-actions, verified by GitHub, whose message links the comment) and
the validator checks that link: see approval_solo in proofs.py.

Only a comment made of the phrase alone counts ("Je n'ai pas tout lu" never signs).
"""
from __future__ import annotations

import re

PHRASES = {
    "j'ai tout lu": "full", "jai tout lu": "full", "tout lu": "full",
    "i read all of it": "full", "i read it all": "full",
    "j'ai survolé": "skimmed", "j'ai survole": "skimmed", "jai survolé": "skimmed",
    "jai survole": "skimmed", "survolé": "skimmed", "survole": "skimmed",
    "i skimmed it": "skimmed", "skimmed": "skimmed",
}
MARK = "Signed-by-comment:"
BUTTON_MARK = "Signed-by-button:"
BUTTON_WORKFLOWS = {"full": ".github/workflows/sign-read.yml", "skimmed": ".github/workflows/sign-skimmed.yml"}
BOT = "github-actions[bot]"


def depth_of(comment: str) -> str | None:
    """'full' or 'skimmed' if the comment is only a signing phrase, else None."""
    text = (comment or "").strip().lower().replace("’", "'").replace("`", "'")
    text = re.sub(r"\s+", " ", text)
    # Leading and trailing punctuation, emoji and spaces do not count: "J'ai tout lu ✅" signs.
    text = re.sub(r"^[^\w']+|[^\w']+$", "", text)
    return PHRASES.get(text)


def comment_id(message: str) -> int | None:
    """The comment id from a signing commit message ("Signed-by-comment: <url>"), if any."""
    m = re.search(re.escape(MARK) + r"\s*\S*#issuecomment-(\d+)", message or "")
    return int(m.group(1)) if m else None


def run_id(message: str) -> int | None:
    """The workflow run id from a commit made by the Sign button ("Signed-by-button: <run url>")."""
    m = re.search(re.escape(BUTTON_MARK) + r"\s*\S*/actions/runs/(\d+)", message or "")
    return int(m.group(1)) if m else None
