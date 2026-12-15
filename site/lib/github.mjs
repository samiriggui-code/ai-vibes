// Server only. What the "Signer" page asks GitHub, with the signed-in person's token.
import YAML from "yaml";
import { covers, isPending, signText, nowUtc } from "./signing.mjs";

const API = "https://api.github.com";
const REVIEW_LINE = /^[+-]\s+(by|date|depth):/m;

export class GitHubError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

export async function gh(token, path, init = {}) {
  const res = await fetch(path.startsWith("https://") ? path : API + path, {
    ...init,
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "ai-vibes-signer",
      ...(init.body ? { "Content-Type": "application/json" } : {}),
    },
    cache: "no-store",
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new GitHubError(res.status, data?.message || `GitHub answered ${res.status}`);
  return data;
}

async function cardAt(token, repo, path, sha) {
  const f = await gh(token, `/repos/${repo}/contents/${encodeURI(path)}?ref=${sha}`);
  return Buffer.from(f.content, "base64").toString("utf8");
}

// Why this card waits for a signature: "pending", "changed" (code changed after the
// signature) or null. Same rule as needs_signature in scripts/aivibes/suggest.py,
// read from the pull request's commits instead of a local git history.
function needsSignature(card, path, commits) {
  if (isPending(card)) return { reason: "pending", after: [] };
  // commits: oldest first, with their files. The signature is the last commit whose
  // diff on the card touches a by/date/depth line; if none in the PR, it came before.
  let sig = -1;
  commits.forEach((c, i) => {
    const f = c.files.find((x) => x.filename === path);
    if (f && REVIEW_LINE.test(f.patch || "")) sig = i;
  });
  const after = commits
    .slice(sig + 1)
    .filter((c) => c.parents === 1 && c.files.some((f) => covers(card, f.filename)));
  return after.length ? { reason: "changed", after: after.map((c) => ({ sha: c.sha, message: c.message })) } : null;
}

// Open pull requests of the repository, with each card they change and its state.
export async function pendingCards(token, repo) {
  const pulls = await gh(token, `/repos/${repo}/pulls?state=open&per_page=30`);
  const out = [];
  for (const pr of pulls) {
    const files = await gh(token, `/repos/${repo}/pulls/${pr.number}/files?per_page=100`);
    const cards = files.filter(
      (f) => f.filename.startsWith(".aivibes/fiches/") && /\.ya?ml$/.test(f.filename) && f.status !== "removed",
    );
    if (!cards.length) continue;
    let commits = null;
    const items = [];
    for (const f of cards) {
      const text = await cardAt(token, repo, f.filename, pr.head.sha);
      let card;
      try {
        card = YAML.parse(text);
      } catch {
        items.push({ path: f.filename, broken: true });
        continue;
      }
      if (!card || typeof card !== "object") continue;
      if (!isPending(card) && commits === null) commits = await prCommits(token, repo, pr.number);
      const need = needsSignature(card, f.filename, commits || []);
      items.push({
        path: f.filename,
        name: f.filename.split("/").pop(),
        id: card.id,
        purpose: card.purpose,
        criticality: card.criticality || "standard",
        origin: card.origin?.type,
        files: card.scope?.files || [],
        risks: card.risks || [],
        not_checked: card.not_checked || [],
        review: card.review || {},
        reason: need?.reason || null,
        after: need?.after || [],
      });
    }
    out.push({
      number: pr.number,
      title: pr.title,
      url: pr.html_url,
      branch: pr.head.ref,
      sha: pr.head.sha,
      sameRepo: pr.head.repo?.full_name === repo,
      cards: items,
    });
  }
  return out;
}

async function prCommits(token, repo, number) {
  const list = await gh(token, `/repos/${repo}/pulls/${number}/commits?per_page=100`);
  // Only the last 30 commits are read in detail: enough for a pull request meant to
  // be reviewed in 15 minutes; older ones count as "before the signature".
  const recent = list.slice(-30);
  return Promise.all(
    recent.map(async (c) => {
      const d = await gh(token, `/repos/${repo}/commits/${c.sha}`);
      return { sha: c.sha, message: c.commit.message.split("\n")[0], parents: c.parents.length, files: d.files || [] };
    }),
  );
}

// Signs one card: one commit on the pull request's branch, made with the signed-in
// person's own token through GitHub's createCommitOnBranch. GitHub signs it, so it
// shows Verified under their account, which is what `approval: solo` checks.
export async function signCard(token, repo, { pr: number, path, depth, sha }) {
  if (!/^\.aivibes\/fiches\/[\w.-]+\.ya?ml$/.test(path)) throw new GitHubError(400, "not a card path");
  const me = await gh(token, "/user");
  const pr = await gh(token, `/repos/${repo}/pulls/${number}`);
  if (pr.state !== "open") throw new GitHubError(409, "cette pull request n'est plus ouverte");
  if (pr.head.repo?.full_name !== repo) throw new GitHubError(409, "pull request venant d'un fork : signez-la sur GitHub");
  if (pr.head.sha !== sha) throw new GitHubError(409, "la pull request a reçu de nouveaux commits : rechargez la page et relisez");
  const text = await cardAt(token, repo, path, sha);
  const signed = signText(text, me.login, depth, nowUtc());
  const label = depth === "full" ? "J'ai tout lu" : "J'ai survolé";
  const query = `mutation($input: CreateCommitOnBranchInput!) {
    createCommitOnBranch(input: $input) { commit { oid url } }
  }`;
  const input = {
    branch: { repositoryNameWithOwner: repo, branchName: pr.head.ref },
    expectedHeadOid: sha,
    message: {
      headline: `sign: ${path.split("/").pop()} (${depth})`,
      body: `${label}, signé par ${me.login} depuis la page Signer d'ai-vibes.`,
    },
    fileChanges: { additions: [{ path, contents: Buffer.from(signed, "utf8").toString("base64") }] },
  };
  const res = await gh(token, `${API}/graphql`, { method: "POST", body: JSON.stringify({ query, variables: { input } }) });
  if (res?.errors?.length) throw new GitHubError(409, res.errors[0].message);
  return { login: me.login, commit: res.data.createCommitOnBranch.commit };
}
