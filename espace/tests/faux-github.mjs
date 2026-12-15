// A small fake GitHub: sign-in, one repository, one pull request, comments. For the tests and
// for trying the whole path by hand: `node tests/faux-github.mjs` then start the space on it.
import { createServer } from "node:http";
import { deflateRawSync } from "node:zlib";
import { createHash, randomBytes } from "node:crypto";

export function zip(nom, contenu, methode = 8) {
  const brut = Buffer.from(contenu), corps = methode === 8 ? deflateRawSync(brut) : brut, n = Buffer.from(nom);
  const l = Buffer.alloc(30); l.writeUInt32LE(0x04034b50, 0); l.writeUInt16LE(methode, 8); l.writeUInt16LE(n.length, 26);
  const c = Buffer.alloc(46); c.writeUInt32LE(0x02014b50, 0); c.writeUInt16LE(methode, 10); c.writeUInt32LE(corps.length, 20); c.writeUInt32LE(brut.length, 24); c.writeUInt16LE(n.length, 28);
  const f = Buffer.alloc(22); f.writeUInt32LE(0x06054b50, 0); f.writeUInt16LE(1, 10); f.writeUInt32LE(46 + n.length, 12); f.writeUInt32LE(30 + n.length + corps.length, 16);
  return Buffer.concat([l, n, corps, c, n, f]);
}

export const SHA = "a".repeat(40);
const FICHE = `purpose: "Connexion par lien"\nwhy: "Entrer sans mot de passe."\norigin: {type: ai, model: claude-opus-5-5}\ncriticality: standard\ncapabilities: {network: true, secrets: [MAIL_KEY]}\nnot_checked: ["Le lien ouvert deux fois."]\nrisks: ["Un lien volé ouvre le compte."]\nscope: {files: [src/auth.ts]}\nreview: {by: TODO, date: TODO, depth: none}\n`;
const RAPPORT = JSON.stringify({ cards: 1, files: [{ file: "src/auth.ts", origin: "ai", trust: "tool-checked", reason: "2 tests", card: "connexion.yaml" }, { file: "src/vieux.ts", origin: "unknown", trust: "unverified", reason: "aucune fiche", card: "" }], findings: [{ severity: "error", message: "pas signée", rule: "builtin/pending-review", card: "connexion.yaml", file: "" }], rules: [], proofs: [], team: {} });

export function fauxGitHub({ login = "ada" } = {}) {
  const etat = { sha: SHA, commentaires: [], revoques: [], public: Boolean(process.env.DEPOT_PUBLIC), codes: new Map(), jetons: new Set(), fork: false };
  const depot = { full_name: "ada/app", default_branch: "main", private: true, pushed_at: "2026-12-15T10:00:00Z" };
  const pr = () => ({ number: 7, state: "open", title: "Connexion par lien", user: { login }, created_at: "2026-12-15T08:00:00Z", head: { sha: etat.sha, ref: "claude/connexion", repo: etat.fork ? { full_name: "eve/app" } : depot }, base: { repo: depot } });
  const serveur = createServer(async (req, res) => {
    let corps = ""; for await (const m of req) corps += m;
    const u = new URL(req.url, "http://x"), p = u.pathname;
    const json = (d, s = 200) => { res.writeHead(s, { "content-type": "application/json" }); res.end(JSON.stringify(d)); };
    const texte = (t) => { res.writeHead(200); res.end(t); };
    if (p === "/login/oauth/authorize") {
      const code = randomBytes(8).toString("hex"); etat.codes.set(code, u.searchParams.get("code_challenge"));
      res.writeHead(302, { location: `${u.searchParams.get("redirect_uri")}?code=${code}&state=${u.searchParams.get("state")}` }); return res.end();
    }
    if (p === "/login/oauth/access_token") {
      const b = JSON.parse(corps);
      if (b.client_secret !== "secret" || etat.codes.get(b.code) !== createHash("sha256").update(b.code_verifier).digest("base64url")) return json({ error: "bad_verification_code" });
      etat.codes.delete(b.code); const t = `jeton-${randomBytes(6).toString("hex")}`; etat.jetons.add(t);
      return json({ access_token: t, expires_in: 28800 });
    }
    if (req.method === "DELETE" && p === "/applications/client/token") { const t = JSON.parse(corps).access_token; etat.jetons.delete(t); etat.revoques.push(t); res.writeHead(204); return res.end(); }
    if (etat.public && p.startsWith("/raw/ada/app/")) { const f = p.replace(/^\/raw\/ada\/app\/[^/]+\//, ""); const d = { ".aivibes/fiches/connexion.yaml": FICHE, ".github/workflows/sign-by-comment.yml": "name: sign" }[f]; return d ? texte(d) : json({}, 404); }
    const anonyme = etat.public && req.method === "GET" && !p.endsWith("/zip") && !/^Bearer/.test(req.headers.authorization || "");
    if (!anonyme && !etat.jetons.has((req.headers.authorization || "").replace("Bearer ", ""))) return json({ message: "Bad credentials" }, 401);
    const r = "/repos/ada/app";
    if (req.method === "POST" && p === `${r}/issues/7/comments`) { const c = { id: 100 + etat.commentaires.length, body: JSON.parse(corps).body }; etat.commentaires.push(c); return json(c, 201); }
    if (req.method !== "GET") return json({}, 405);
    const routes = {
      "/user": () => json({ login }), "/user/installations": () => json({ installations: [{ id: 1 }] }), "/user/installations/1/repositories": () => json({ repositories: [depot] }),
      [r]: () => json(depot), [`${r}/pulls`]: () => json(u.searchParams.get("state") === "closed" ? [{ number: 5, title: "Première", merged_at: "2026-12-14T08:00:00Z" }, { number: 4, title: "Abandon", merged_at: null }] : [pr()]), [`${r}/pulls/7`]: () => json(pr()),
      [`${r}/pulls/7/files`]: () => json([{ filename: "src/auth.ts", status: "added", additions: 1, deletions: 0, patch: "@@ -0,0 +1 @@\n+export const x = '<script>alert(1)</script>';" }, { filename: ".aivibes/fiches/connexion.yaml", status: "added", additions: 9, deletions: 0, patch: "@@" }]),
      [`${r}/commits/${etat.sha}/check-runs`]: () => json({ check_runs: [{ id: 1, name: "tests", status: "completed", conclusion: "failure" }, { id: 2, name: "tests", status: "completed", conclusion: "success" }, { id: 3, name: "ai-vibes", status: "completed", conclusion: "failure" }] }),
      [`${r}/actions/artifacts`]: () => json({ artifacts: [{ id: 5, expired: false, created_at: "2026-12-15T09:00:00Z", workflow_run: { head_sha: SHA } }] }),
      [`${r}/actions/artifacts/5/zip`]: () => texte(zip("ai-vibes-report.json", RAPPORT)),
      [`${r}/contents/.aivibes`]: () => json([{ name: "fiches" }]), [`${r}/contents/.aivibes/fiches`]: () => json([]),
      [`${r}/contents/.aivibes/fiches/connexion.yaml`]: () => texte(FICHE), [`${r}/contents/.github/workflows/sign-by-comment.yml`]: () => texte("name: sign"), [`${r}/contents/src/auth.ts`]: () => texte("export const x = 1;\n"),
    };
    return routes[p] ? routes[p]() : json({ message: "Not Found" }, 404);
  });
  return { serveur, etat };
}

if (import.meta.url === `file://${process.argv[1]}`) fauxGitHub().serveur.listen(Number(process.env.PORT) || 4010);
