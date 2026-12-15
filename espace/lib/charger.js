// Loads a repository's space from GitHub, with the visitor's own token: they only ever see
// what GitHub already lets them see. Kept 20 seconds in memory, per token. Without a token,
// a public repository is read as anyone can read it (dashboard and cards, no report).
import { ErreurGitHub, lire, lireOctets, lireTexte, ouNul, chemin } from "./github.js";
import { construirePR, estSolo, fichiersDuRapport, lireEquipe, lireFiche } from "./modele.js";
import { empreinte } from "./session.js";
import { extraire } from "./zip.js";

const memoire = new Map();
const RAPPORT = "ai-vibes-report";

async function parLots(items, n, f) {
  const out = [];
  for (let i = 0; i < items.length; i += n) out.push(...await Promise.all(items.slice(i, i + n).map(f)));
  return out;
}

async function rapport(token, base, artefact) {
  if (!artefact || !token) return null; // GitHub only gives artifacts to signed-in people
  const zip = await ouNul(lireOctets(token, `${base}/actions/artifacts/${artefact.id}/zip`));
  const brut = zip && extraire(zip, `${RAPPORT}.json`);
  try { return brut ? JSON.parse(brut.toString("utf8")) : null; } catch { return null; }
}

export async function charger(token, owner, repo) {
  const cle = empreinte(`${token}:${owner}/${repo}`);
  const vu = memoire.get(cle);
  if (vu && vu.fin > Date.now()) return vu.espace;
  const base = `repos/${owner}/${repo}`;
  const depot = await lire(token, base);
  const ref = encodeURIComponent(depot.default_branch);
  const [ouvertes, artefacts, equipe, fiches, signature, fermees, reglages] = await Promise.all([
    lire(token, `${base}/pulls?state=open&sort=updated&direction=desc&per_page=30`),
    // A repository without Actions, or an app without that permission, still has a space.
    lire(token, `${base}/actions/artifacts?name=${RAPPORT}&per_page=100`).catch((e) => { if (e instanceof ErreurGitHub && [403, 404].includes(e.status)) return { artifacts: [] }; throw e; }),
    ouNul(lireTexte(token, `${base}/contents/.aivibes/team.yaml?ref=${ref}`)),
    ouNul(lire(token, `${base}/contents/.aivibes/fiches?ref=${ref}`)),
    // Without this workflow on the default branch, a signing comment would do nothing.
    ouNul(lireTexte(token, `${base}/contents/.github/workflows/sign-by-comment.yml?ref=${ref}`)),
    lire(token, `${base}/pulls?state=closed&sort=updated&direction=desc&per_page=20`),
    ouNul(lireTexte(token, `${base}/contents/.aivibes/config.yaml?ref=${ref}`)),
  ]);
  const vivants = (artefacts.artifacts || []).filter((a) => !a.expired);
  const solo = estSolo(reglages, equipe != null);
  const prs = await parLots(ouvertes, 5, async (pr) => {
    const sha = pr.head.sha;
    const [changes, controles, r] = await Promise.all([
      lire(token, `${base}/pulls/${pr.number}/files?per_page=100`),
      lire(token, `${base}/commits/${sha}/check-runs?per_page=100`).catch((e) => { if (e instanceof ErreurGitHub && e.status === 403) return { check_runs: [] }; throw e; }),
      rapport(token, base, vivants.find((a) => a.workflow_run?.head_sha === sha)),
    ]);
    const noms = changes.filter((f) => f.status !== "removed" && /^\.aivibes\/fiches\/[^/]+\.ya?ml$/.test(f.filename)).slice(0, 20).map((f) => f.filename);
    const lues = await parLots(noms, 5, async (n) => lireFiche(n.split("/").pop(), await lireTexte(token, `${base}/contents/${chemin(n)}?ref=${sha}`)));
    return construirePR({ pr, fiches: lues, rapport: r, controles: controles.check_runs || [], changes, solo });
  });
  const dernier = vivants[0];
  const espace = {
    nom: depot.full_name, owner, repo, branche: depot.default_branch, installe: Array.isArray(fiches) || prs.some((p) => p.cartes.length > 0),
    signable: signature != null, ecrit: Boolean(depot.permissions?.push), equipe: lireEquipe(equipe), prs,
    fusionnees: fermees.filter((p) => p.merged_at).sort((a, b) => b.merged_at.localeCompare(a.merged_at)).slice(0, 8)
      .map((p) => ({ numero: p.number, titre: p.title, le: p.merged_at, lien: `https://github.com/${depot.full_name}/pull/${p.number}` })),
    fichiers: fichiersDuRapport(await rapport(token, base, dernier)),
    rapportDe: dernier ? { sha: String(dernier.workflow_run?.head_sha || "").slice(0, 7), date: dernier.created_at } : null,
  };
  if (memoire.size > 200) memoire.clear();
  memoire.set(cle, { espace, fin: Date.now() + 20_000 });
  return espace;
}

export const oublier = (token, owner, repo) => memoire.delete(empreinte(`${token}:${owner}/${repo}`));

export async function code(token, espace, fichier) {
  // Only files of the report: the address bar cannot ask for anything else.
  if (!espace.fichiers.some((f) => f.chemin === fichier)) return null;
  const t = await ouNul(lireTexte(token, `repos/${espace.owner}/${espace.repo}/contents/${chemin(fichier)}?ref=${encodeURIComponent(espace.rapportDe?.sha || espace.branche)}`));
  return t == null ? null : t.split("\n").slice(0, 800);
}

export async function projets(token) {
  const { installations = [] } = await lire(token, "user/installations?per_page=50");
  const listes = await parLots(installations, 5, (i) => lire(token, `user/installations/${i.id}/repositories?per_page=100`));
  const depots = listes.flatMap((l) => l.repositories || []).sort((a, b) => String(b.pushed_at).localeCompare(String(a.pushed_at))).slice(0, 60);
  return parLots(depots, 10, async (d) => {
    const dossier = await ouNul(lire(token, `repos/${d.full_name}/contents/.aivibes`));
    const noms = Array.isArray(dossier) ? dossier.map((f) => f.name) : [];
    return { nom: d.full_name, prive: d.private, installe: noms.includes("fiches"), equipe: noms.includes("team.yaml") };
  });
}
