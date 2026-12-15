"""Proofs: ask GitHub what really happened, instead of trusting what a card says.

Runs once per pull request, after the card rules. Configured in .aivibes/config.yaml:

    proofs:
      checks: required      # every other check run on the PR's head commit is green
      vercel: optional      # a "Vercel" commit status is success
      coderabbit: off       # a "CodeRabbit" status or review exists
      approval: solo        # solo | team | off
      ignore_checks: []     # check run names not to wait for
      wait_for_checks: 900  # seconds to wait for running checks before judging (0: do not wait)

Each proof is required (missing or failed = error), optional (= warning) or off.
approval: team  -> review.by (and review.second.by) must be GitHub logins that approved
                   the PR's head commit, other than the PR author (GitHub forbids
                   approving your own PR).
approval: solo  -> the commit that last wrote the review (by, date or depth) must be authored by that same
                   GitHub account and verified by GitHub (edits made on github.com are), or be
                   written by CI after that account commented "J'ai tout lu" / "J'ai survolé"
                   on the pull request (see comment_sign.py).

Needs, in CI: GITHUB_TOKEN, GITHUB_REPOSITORY and GITHUB_EVENT_PATH (a pull_request
event). Without them, proofs are reported as not checked: nothing is invented.
"""
from __future__ import annotations

import json
import os
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from .comment_sign import BOT, BUTTON_WORKFLOWS, comment_id, depth_of, run_id
from .core import Finding, signature_commit

LEVELS = ("required", "optional", "off")
FAILED_CONCLUSIONS = {"failure", "timed_out", "cancelled", "action_required", "startup_failure", "stale"}


@dataclass
class GitHub:
    repo: str
    pr: int
    sha: str
    author: str
    token: str
    api: str = "https://api.github.com"
    job: str = ""
    head_ref: str = ""

    @classmethod
    def from_env(cls) -> "GitHub | None":
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        repo = os.environ.get("GITHUB_REPOSITORY")
        event_path = os.environ.get("GITHUB_EVENT_PATH")
        if not (token and repo and event_path and Path(event_path).is_file()):
            return None
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
        pr = event.get("pull_request")
        if not pr and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
            # Re-run started after a signature by comment (a push made with the workflow
            # token starts no pull_request run): find the open pull request of this branch.
            api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
            owner, branch = repo.split("/")[0], os.environ.get("GITHUB_REF_NAME", "")
            found = http_get(f"{api}/repos/{repo}/pulls?state=open&head={owner}:{branch}", token) if branch else []
            pr = found[0] if found else None
        if not pr:
            return None
        return cls(repo, pr["number"], pr["head"]["sha"], pr["user"]["login"], token,
                   os.environ.get("GITHUB_API_URL", "https://api.github.com"),
                   os.environ.get("GITHUB_JOB", ""), pr["head"].get("ref", ""))

    def get(self, path: str):
        """GET an API path; lists are read page by page (at most 10 pages of 100)."""
        items, page = [], 1
        while True:
            sep = "&" if "?" in path else "?"
            url = f"{self.api}/repos/{self.repo}/{path}{sep}per_page=100&page={page}"
            data = http_get(url, self.token)
            if not isinstance(data, list) and not (isinstance(data, dict) and "check_runs" in data):
                return data
            chunk = data["check_runs"] if isinstance(data, dict) else data
            items.extend(chunk)
            if len(chunk) < 100 or page >= 10:
                return items
            page += 1


def http_get(url: str, token: str):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ai-vibes-validator",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


# Replaced in tests, so waiting costs no real time.
sleep = time.sleep
clock = time.monotonic


def waiting(fetch, wait: int, every: int = 20):
    """Call fetch() until its proof is no longer pending, or `wait` seconds have passed."""
    deadline = clock() + wait
    while True:
        proof = fetch()
        if proof.status != "pending" or clock() >= deadline:
            return proof
        print(f"waiting for {proof.name}: {proof.detail}", flush=True)
        sleep(every)


@dataclass
class Proof:
    name: str
    status: str          # ok | pending | failed | missing | not-checked
    detail: str
    url: str = ""


@dataclass
class ProofResult:
    proofs: list[Proof] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    signed: dict[str, str] = field(default_factory=dict)   # card name -> what proves its signature


def _level(cfg: dict, key: str, default: str = "off") -> str:
    value = cfg.get(key, default)
    if value is False:
        return "off"
    value = str(value)
    if value not in LEVELS and not (key == "approval" and value in ("solo", "team")):
        raise SystemExit(f"ERROR    .aivibes/config.yaml: proofs.{key} must be one of {LEVELS}, got {value!r}")
    return value


def _judge(res: ProofResult, proof: Proof, level: str, card: str = "") -> None:
    res.proofs.append(proof)
    rule = f"github/{proof.name.split(':')[0]}"
    if proof.status in ("failed", "missing"):
        sev = "error" if level in ("required", "solo", "team") else "warning"
    elif proof.status in ("pending", "not-checked"):
        sev = "warning" if level in ("required", "solo", "team") else "info"
    else:
        return
    res.findings.append(Finding(sev, f"{proof.detail}", rule, card))


def check_runs(gh: GitHub, ignore: set[str]) -> Proof:
    runs = [r for r in gh.get(f"commits/{gh.sha}/check-runs") if r["name"] not in ignore and r["name"] != gh.job]
    if not runs:
        return Proof("checks", "missing", f"no check run on {gh.sha[:7]}")
    failed = [r["name"] for r in runs if r.get("conclusion") in FAILED_CONCLUSIONS]
    pending = [r["name"] for r in runs if r["status"] != "completed"]
    url = f"https://github.com/{gh.repo}/pull/{gh.pr}/checks"
    if failed:
        return Proof("checks", "failed", f"check runs failed on {gh.sha[:7]}: {', '.join(sorted(failed))}", url)
    if pending:
        return Proof("checks", "pending", f"check runs not finished yet on {gh.sha[:7]}: {', '.join(sorted(pending))}", url)
    return Proof("checks", "ok", f"{len(runs)} check run(s) green on {gh.sha[:7]}", url)


def commit_status(gh: GitHub, name: str, prefix: str) -> Proof:
    data = gh.get(f"commits/{gh.sha}/status")
    statuses = [s for s in data.get("statuses", []) if s["context"].lower().startswith(prefix)]
    if not statuses:
        return Proof(name, "missing", f"no {prefix} status on {gh.sha[:7]}")
    s = statuses[0]  # the API lists the latest status per context first
    state = {"success": "ok", "pending": "pending"}.get(s["state"], "failed")
    return Proof(name, state, f"{s['context']}: {s['state']} on {gh.sha[:7]} ({s.get('description') or ''})".rstrip(" ()"),
                 s.get("target_url") or "")


def coderabbit(gh: GitHub) -> Proof:
    proof = commit_status(gh, "coderabbit", "coderabbit")
    if proof.status == "ok" and "skip" in proof.detail.lower():
        return Proof("coderabbit", "missing", "CodeRabbit skipped the review on " + gh.sha[:7], proof.url)
    if proof.status != "ok":
        reviews = gh.get(f"pulls/{gh.pr}/reviews")
        if any(r["user"]["login"].startswith("coderabbitai") for r in reviews):
            return Proof("coderabbit", "ok", "CodeRabbit posted a review on the pull request",
                         f"https://github.com/{gh.repo}/pull/{gh.pr}")
    return proof


def approval_solo(gh: GitHub, root: Path, name: str, card: dict) -> Proof:
    """Each name in the review block signed it themselves, as GitHub proves.

    One signer: the last commit that wrote the review lines. With review.second (team
    mode, critical code): the last commit is the second reviewer's, the one before
    it is the first reviewer's; both are checked.
    """
    review = card["review"]
    second = review.get("second") or {}
    if second.get("by") and "TODO" not in (str(second["by"]), str(second.get("date"))):
        later = _prove(gh, root, name, str(second["by"]), str(second.get("depth")), 0)
        if later.status != "ok":
            return later
        first = _prove(gh, root, name, str(review["by"]), str(review.get("depth")), 1)
        if first.status != "ok":
            return first
        return Proof(f"approval:{name}", "ok", f"{first.detail}; then {later.detail}", later.url)
    return _prove(gh, root, name, str(review["by"]), str(review.get("depth")), 0)


def _prove(gh: GitHub, root: Path, name: str, by: str, depth: str, skip: int) -> Proof:
    sha = signature_commit(root, f".aivibes/fiches/{name}", skip)
    if not sha:
        return Proof(f"approval:{name}", "missing", f"no commit found that wrote the review of this card ({by})")
    commit = gh.get(f"commits/{sha}")
    login = (commit.get("author") or {}).get("login")
    verified = (commit.get("commit", {}).get("verification") or {}).get("verified")
    url = commit.get("html_url", "")
    message = commit.get("commit", {}).get("message", "")
    if login == BOT and comment_id(message):
        return signed_by_comment(gh, name, {"review": {"by": by, "depth": depth}}, commit, bool(verified))
    if login == BOT and run_id(message):
        return signed_by_button(gh, name, by, depth, commit, bool(verified))
    if login != by:
        return Proof(f"approval:{name}", "failed",
                     f"review.by is {by}, but the commit that wrote the review ({sha[:7]}) is by {login or 'an unknown account'}", url)
    if not verified:
        return Proof(f"approval:{name}", "failed", f"signature commit {sha[:7]} by {login} is not verified by GitHub", url)
    return Proof(f"approval:{name}", "ok", f"signed by {login} in verified commit {sha[:7]}", url)


def signed_by_comment(gh: GitHub, name: str, card: dict, commit: dict, verified: bool) -> Proof:
    """A signature written by CI after a "J'ai tout lu" comment: the comment is the proof.

    The commit must be GitHub-verified and made by github-actions; the comment it links
    must be on this pull request, by review.by, say the same depth as the card, and be
    posted after the code it signs (the signature commit's parent) was pushed.
    """
    review = card["review"]
    by, sha, url = str(review["by"]), commit.get("sha", ""), commit.get("html_url", "")
    fail = lambda why: Proof(f"approval:{name}", "failed", why, url)  # noqa: E731
    if not verified:
        return fail(f"signature commit {sha[:7]} by {BOT} is not verified by GitHub")
    cid = comment_id(commit["commit"]["message"])
    try:
        comment = gh.get(f"issues/comments/{cid}")
    except Exception:  # noqa: BLE001  deleted comment, or no access
        return fail(f"the comment that signed this card (id {cid}) cannot be read on GitHub")
    who = (comment.get("user") or {}).get("login")
    url = comment.get("html_url", url)
    if not str(comment.get("issue_url", "")).endswith(f"/issues/{gh.pr}"):
        return fail(f"the signing comment {cid} is not on pull request #{gh.pr}")
    if who != by:
        return fail(f"review.by is {by}, but the signing comment is by {who or 'an unknown account'}")
    if depth_of(comment.get("body", "")) != str(review.get("depth")):
        return fail(f"the comment by {who} does not say the card's depth ({review.get('depth')})")
    parents = commit.get("parents") or []
    if parents:
        seen = gh.get(f"commits/{parents[0]['sha']}")
        pushed = seen.get("commit", {}).get("committer", {}).get("date", "")
        if pushed and str(comment.get("created_at", "")) < pushed:
            return fail(f"the comment by {who} was posted before the code it signs ({parents[0]['sha'][:7]})")
    return Proof(f"approval:{name}", "ok", f"signed by {who} in a comment, written by CI in verified commit {sha[:7]}", url)


def signed_by_button(gh: GitHub, name: str, by: str, depth: str, commit: dict, verified: bool) -> Proof:
    """A signature made with the green "Run workflow" button: the workflow run is the proof.

    The commit must be GitHub-verified and made by github-actions. The run it links must be
    a manual run (workflow_dispatch) of the button workflow for the card's depth, started by
    review.by, from the default branch, after the code it signs was pushed.
    """
    sha, url = commit.get("sha", ""), commit.get("html_url", "")
    fail = lambda why: Proof(f"approval:{name}", "failed", why, url)  # noqa: E731
    if not verified:
        return fail(f"signature commit {sha[:7]} by {BOT} is not verified by GitHub")
    rid = run_id(commit["commit"]["message"])
    try:
        run = gh.get(f"actions/runs/{rid}")
        repo = http_get(f"{gh.api}/repos/{gh.repo}", gh.token)
    except Exception:  # noqa: BLE001
        return fail(f"the button run that signed this card (id {rid}) cannot be read on GitHub")
    url = run.get("html_url", url)
    who = (run.get("triggering_actor") or run.get("actor") or {}).get("login")
    if run.get("event") != "workflow_dispatch" or run.get("path") != BUTTON_WORKFLOWS.get(depth):
        return fail(f"run {rid} is not a press of the {depth} Sign button ({run.get('path')}, {run.get('event')})")
    if run.get("head_branch") != repo.get("default_branch"):
        return fail(f"run {rid} ran from {run.get('head_branch')}, not from the default branch")
    if who != by:
        return fail(f"review.by is {by}, but the Sign button was pressed by {who or 'an unknown account'}")
    parents = commit.get("parents") or []
    if parents:
        seen = gh.get(f"commits/{parents[0]['sha']}")
        pushed = seen.get("commit", {}).get("committer", {}).get("date", "")
        if pushed and str(run.get("created_at", "")) < pushed:
            return fail(f"the Sign button was pressed before the code it signs ({parents[0]['sha'][:7]})")
    return Proof(f"approval:{name}", "ok", f"signed by {who} with the Sign button, written by CI in verified commit {sha[:7]}", url)


def approval_team(gh: GitHub, approvers: set[str], name: str, card: dict) -> Proof:
    review = card["review"]
    names = [str(review["by"])] + ([str(review["second"]["by"])] if review.get("second") else [])
    url = f"https://github.com/{gh.repo}/pull/{gh.pr}"
    for who in names:
        if who == gh.author:
            return Proof(f"approval:{name}", "failed", f"{who} wrote the pull request and cannot approve it", url)
        if who not in approvers:
            return Proof(f"approval:{name}", "missing",
                         f"{who} has not approved the pull request's head commit {gh.sha[:7]} on GitHub", url)
    return Proof(f"approval:{name}", "ok", f"approved on GitHub by {', '.join(names)} at {gh.sha[:7]}", url)


def run_proofs(root: Path, config: dict, gh: GitHub | None, changed_cards: dict[str, dict]) -> ProofResult:
    cfg = config.get("proofs") or {}
    res = ProofResult()
    wanted = {k: _level(cfg, k) for k in ("checks", "vercel", "coderabbit", "approval")}
    if all(v == "off" for v in wanted.values()):
        return res
    if gh is None:
        for key, level in wanted.items():
            if level != "off":
                _judge(res, Proof(key, "not-checked",
                                  f"{key}: not checked, no GitHub pull request context (GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_EVENT_PATH)"),
                       "optional")
        return res
    ignore = set(cfg.get("ignore_checks") or [])
    wait = int(cfg.get("wait_for_checks") or 0)
    if wanted["checks"] != "off":
        _judge(res, waiting(lambda: check_runs(gh, ignore), wait), wanted["checks"])
    if wanted["vercel"] != "off":
        _judge(res, waiting(lambda: commit_status(gh, "vercel", "vercel"), wait), wanted["vercel"])
    if wanted["coderabbit"] != "off":
        _judge(res, coderabbit(gh), wanted["coderabbit"])
    mode = wanted["approval"]
    if mode != "off":
        approvers = set()
        if mode == "team":
            approvers = {r["user"]["login"] for r in gh.get(f"pulls/{gh.pr}/reviews")
                         if r["state"] == "APPROVED" and r.get("commit_id") == gh.sha}
        for name, card in changed_cards.items():
            if "TODO" in (str(card["review"]["by"]), str(card["review"]["date"])):
                continue  # already reported by builtin/pending-review
            proof = approval_team(gh, approvers, name, card) if mode == "team" \
                else approval_solo(gh, root, name, card)
            _judge(res, proof, mode, name)
            if proof.status == "ok":
                res.signed[name] = proof.detail
    return res
