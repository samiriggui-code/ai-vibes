// Everything that talks to GitHub. The space writes one thing only: the signing comment
// the connected person asked for, in their own name (see `signer`).
import { adresse, aleatoire, empreinte } from "./session.js";

const WEB = () => process.env.GITHUB_WEB_URL || "https://github.com";
const API = () => process.env.GITHUB_API_URL || "https://api.github.com";

export class ErreurGitHub extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

export const configure = () =>
  Boolean(process.env.GITHUB_CLIENT_ID && process.env.GITHUB_CLIENT_SECRET && (process.env.SESSION_SECRET || "").length >= 32);

export function debutConnexion() {
  const state = aleatoire(), verifier = aleatoire();
  const url = new URL(`${WEB()}/login/oauth/authorize`);
  url.search = new URLSearchParams({
    client_id: process.env.GITHUB_CLIENT_ID, redirect_uri: `${adresse()}/auth/retour`,
    state, code_challenge: empreinte(verifier), code_challenge_method: "S256",
  });
  return { url: url.toString(), state, verifier };
}

export async function echanger(code, verifier) {
  const r = await fetch(`${WEB()}/login/oauth/access_token`, {
    method: "POST", cache: "no-store", headers: { accept: "application/json", "content-type": "application/json" },
    body: JSON.stringify({
      client_id: process.env.GITHUB_CLIENT_ID, client_secret: process.env.GITHUB_CLIENT_SECRET,
      code, code_verifier: verifier, redirect_uri: `${adresse()}/auth/retour`,
    }),
  });
  const d = await r.json().catch(() => ({}));
  if (!r.ok || !d.access_token) throw new ErreurGitHub(r.status, d.error || "no token");
  return { token: d.access_token, duree: Math.min(Number(d.expires_in) || 28800, 28800) };
}

export async function revoquer(token) {
  const id = process.env.GITHUB_CLIENT_ID;
  await fetch(`${API()}/applications/${id}/token`, {
    method: "DELETE", body: JSON.stringify({ access_token: token }),
    headers: { authorization: `Basic ${Buffer.from(`${id}:${process.env.GITHUB_CLIENT_SECRET}`).toString("base64")}`, accept: "application/vnd.github+json" },
  });
}

async function demander(token, chemin, { accept = "application/vnd.github+json", corps } = {}) {
  const r = await fetch(`${API()}/${chemin}`, {
    cache: "no-store", signal: AbortSignal.timeout(15000), method: corps ? "POST" : "GET", body: corps && JSON.stringify(corps),
    headers: { authorization: `Bearer ${token}`, accept, "x-github-api-version": "2022-11-28", "user-agent": "ai-vibes-espace" },
  });
  if (!r.ok) throw new ErreurGitHub(r.status, `${chemin.split("?")[0]}: ${r.status}`);
  return r;
}

export const lire = async (token, chemin) => (await demander(token, chemin)).json();
export const lireOctets = async (token, chemin) => Buffer.from(await (await demander(token, chemin)).arrayBuffer());
export const lireTexte = async (token, chemin) => (await demander(token, chemin, { accept: "application/vnd.github.raw+json" })).text();

// Missing things are normal (no team file, no report yet); anything else is a real error.
export const ouNul = (p) => p.catch((e) => { if (e instanceof ErreurGitHub && [404, 410].includes(e.status)) return null; throw e; });

export const NOM = /^[A-Za-z0-9](?:[A-Za-z0-9._-]{0,99})$/;
export const chemin = (p) => p.split("/").map(encodeURIComponent).join("/");

// The exact phrases .github/workflows/sign-by-comment.yml accepts. Nothing else is ever posted.
export const PHRASES = { full: "J'ai tout lu", skimmed: "J'ai survolé" };

// Posts the signature of the connected person. GitHub ties the comment to their account and
// the repository's own workflow writes the card: the space never edits a card itself.
// `sha` is the version they had on screen: if the code moved since, nothing is signed.
export async function signer(token, { owner, repo, numero, sha, profondeur }) {
  if (!NOM.test(owner) || !NOM.test(repo) || !Number.isInteger(numero) || numero < 1 || !Object.hasOwn(PHRASES, profondeur)) return { erreur: "demande" };
  const base = `repos/${owner}/${repo}`;
  const pr = await lire(token, `${base}/pulls/${numero}`);
  if (pr.state !== "open") return { erreur: "fermee" };
  if (pr.head?.repo?.full_name !== pr.base?.repo?.full_name) return { erreur: "fork" };
  if (pr.head.sha !== sha) return { erreur: "change" };
  const c = await (await demander(token, `${base}/issues/${numero}/comments`, { corps: { body: PHRASES[profondeur] } })).json();
  return { commentaire: Number(c.id) };
}
