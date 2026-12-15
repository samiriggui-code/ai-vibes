// Turns what GitHub and the validator say into what the screens show. The validator decides
// (levels, seats, trust); this file only arranges. Everything read is treated as data.
import YAML from "yaml";

export const NIVEAUX = ["Robots", "Auteur", "Propriétaire", "Spécialiste", "Double revue"];
export const CONFIANCE = { "human-reviewed": "vert", "tool-checked": "jaune", declared: "orange", unverified: "rouge" };
export const NOMS_CONFIANCE = { vert: "Relu par un humain", jaune: "Vérifié par outils", orange: "Déclaré", rouge: "Non vérifié" };

const texte = (v) => (v == null ? "" : typeof v === "object" ? JSON.stringify(v) : String(v));
const liste = (v) => (Array.isArray(v) ? v.map(texte) : []);
const signe = (r) => Boolean(r?.by && r?.date && texte(r.by) !== "TODO" && texte(r.date) !== "TODO");

export function lireFiche(fichier, contenu) {
  let d;
  try { d = YAML.parse(contenu, { maxAliasCount: 50 }); } catch { d = null; }
  if (!d || typeof d !== "object" || Array.isArray(d)) return { fichier, illisible: true, but: fichier, signatures: [], risques: [], nonVerifie: [], fichiers: [], touche: [] };
  const c = d.capabilities || {}, r = d.review || {};
  const touche = [c.network && "réseau", c.shell && "commandes système", c.filesystem && c.filesystem !== "none" && `fichiers (${c.filesystem === "write" ? "écriture" : "lecture"})`,
    c.database && `base : ${texte(c.database)}`, liste(c.secrets).length > 0 && `secrets : ${liste(c.secrets).join(", ")}`, liste(d.data).length > 0 && `données : ${liste(d.data).join(", ")}`].filter(Boolean);
  return {
    fichier, illisible: false, but: texte(d.purpose), pourquoi: texte(d.why), origine: texte(d.origin?.type) || "unknown", modele: texte(d.origin?.model),
    criticite: texte(d.criticality) || "standard", touche, risques: liste(d.risks), nonVerifie: liste(d.not_checked), fichiers: liste(d.scope?.files),
    signatures: [signe(r) && { qui: texte(r.by), profondeur: texte(r.depth) }, signe(r) && signe(r.second) && { qui: texte(r.second.by), profondeur: texte(r.second.depth) }].filter(Boolean),
  };
}

// What one card still needs: from the report in team mode, one signature otherwise.
function sieges(fiche, equipe, double) {
  if (equipe) {
    const auteur = { role: "Auteur", niveau: 1, candidats: [], par: fiche.signatures[0]?.qui || "" };
    const autres = (equipe.seats || []).map((s) => {
      const [genre, ...nom] = texte(s.seat).split(":");
      return { role: genre === "owner" ? `Propriétaire ${nom.join(":")}` : genre === "specialty" ? `Spécialiste ${nom.join(":")}` : "2e Senior Approver",
        niveau: Number(s.level) || 1, candidats: liste(s.candidates), par: texte(s.signed_by), second: genre === "second" };
    });
    return autres.length ? autres : [auteur];
  }
  const s = [{ role: "Senior Approver", niveau: 1, candidats: [], par: fiche.signatures[0]?.qui || "" }];
  if (double || fiche.signatures[1]) s.push({ role: "2e Senior Approver", niveau: 4, candidats: [], par: fiche.signatures[1]?.qui || "", second: true });
  return s;
}

// The same check can run twice on one commit: the most recent run is the one that counts.
const derniers = (controles) => [...[...controles].sort((a, b) => Number(a.id) - Number(b.id)).reduce((m, c) => m.set(c.name, c), new Map()).values()];
const ATTENTE = ["action_required", "stale", null, undefined];
const etatRobot = (c) => c.status !== "completed" || ATTENTE.includes(c.conclusion) ? "attente" : c.conclusion === "success" ? "ok" : ["skipped", "neutral"].includes(c.conclusion) ? "saute" : "echec";

// Same rule as the validator: without a team file, one signature is enough, even on a critical card.
export function estSolo(reglages, equipe) {
  let choix;
  try { choix = YAML.parse(reglages || "")?.second_review?.critical_cards; } catch { choix = undefined; }
  return choix === "solo" || (choix !== "two" && !equipe);
}

// Which part of the project a pull request changes, from its top folders.
const PARTIES = { site: "Landing", espace: "Appli", scripts: "Validateur" };
export function parties(chemins) {
  const p = chemins.filter((c) => c.includes("/") && !c.startsWith(".") && !/^(docs|tests|examples)\//.test(c)).map((c) => c.split("/")[0]);
  return [...new Set(p)].map((d) => PARTIES[d] || d).sort();
}

export function construirePR({ pr, fiches, rapport, controles, changes = [], solo = false }) {
  const constats = rapport?.findings || [];
  const confiance = new Map((rapport?.files || []).map((f) => [f.file, f.trust]));
  const cartes = fiches.map((f) => {
    const miens = constats.filter((x) => x.card === f.fichier);
    const double = (f.criticite === "critical" && !solo) || miens.some((x) => x.rule === "builtin/second-review");
    const aRefaire = miens.some((x) => x.rule === "builtin/changed-after-signature");
    const places = sieges(f, rapport?.team?.[f.fichier], double).map((s) => (aRefaire ? { ...s, par: "" } : s));
    return { ...f, places, aRefaire, constats: miens.filter((x) => !["builtin/pending-review", "team/escalation"].includes(x.rule)) };
  });
  const places = cartes.flatMap((c) => c.places);
  const robots = derniers(controles).map((c) => ({ nom: texte(c.name), etat: etatRobot(c) }));
  const erreurs = constats.filter((x) => x.severity === "error" && !["builtin/pending-review", "team/escalation", "builtin/second-review", "builtin/changed-after-signature"].includes(x.rule));
  const manque = places.filter((s) => !s.par);
  // The validator's own check is red while a signature is missing: that is not a broken test.
  const casses = robots.filter((r) => r.etat === "echec" && !(manque.length && /cards-and-tests|ai-vibes|validate/i.test(r.nom)));
  const etat = erreurs.length || casses.length ? "bloquee" : robots.some((r) => r.etat === "attente") && !manque.length ? "encours" : manque.length ? "signature" : cartes.length ? "prete" : "sansfiche";
  return {
    numero: Number(pr.number), titre: texte(pr.title), auteur: texte(pr.user?.login), depuis: texte(pr.created_at), brouillon: Boolean(pr.draft),
    lien: `https://github.com/${texte(pr.base?.repo?.full_name)}/pull/${Number(pr.number)}`, sha: texte(pr.head?.sha),
    fork: pr.head?.repo?.full_name !== pr.base?.repo?.full_name, branche: texte(pr.head?.ref),
    changements: changes.map((f) => ({ chemin: texte(f.filename), statut: texte(f.status), plus: Number(f.additions) || 0, moins: Number(f.deletions) || 0, patch: f.patch == null ? null : texte(f.patch), couleur: CONFIANCE[confiance.get(f.filename)] || null })),
    parties: parties(changes.map((f) => texte(f.filename))),
    cartes, robots, rapport: Boolean(rapport), erreurs, preuves: (rapport?.proofs || []).map((p) => ({ nom: texte(p.name ?? p.id), etat: texte(p.status), detail: texte(p.detail) })),
    regles: liste(rapport?.rules), avertissements: constats.filter((x) => x.severity === "warning" && x.rule !== "builtin/pending-review"),
    niveau: Math.max(1, ...places.map((s) => s.niveau)), manque, etat,
  };
}

// Is this pull request waiting for me? In a solo project, everything unsigned is.
export const pourMoi = (pr, moi) => pr.cartes.some((c) => {
  const deja = c.signatures.some((s) => s.qui === moi) && !c.aRefaire;
  return c.places.some((s) => !s.par && !deja && (!s.candidats.length || s.candidats.includes(moi)));
});

// Alone, the owner's signature is enough. A senior they invited can still add theirs.
export const peutAppuyer = (pr, moi) => Boolean(moi) && pr.cartes.length > 0
  && pr.cartes.every((c) => c.signatures.length === 1 && c.signatures[0].qui !== moi && !c.aRefaire);

// Only a second, different person is missing: whoever signed first cannot do more.
export const manqueSecond = (pr) => pr.manque.length > 0 && pr.manque.every((s) => s.second) && pr.cartes.every((c) => c.signatures.length);

export const attendus = (pr) => [...new Set(pr.manque.flatMap((s) => (s.candidats.length ? s.candidats : [s.second ? "une autre personne" : "une signature"])))];

export function echelle(pr) {
  const n = new Set(pr.cartes.flatMap((c) => c.places.map((s) => s.niveau)));
  return NIVEAUX.map((nom, i) => {
    const s = pr.cartes.flatMap((c) => c.places).filter((x) => x.niveau === i);
    const etat = i === 0 ? (pr.robots.some((r) => r.etat === "attente") ? "attente" : pr.erreurs.length || pr.etat === "bloquee" ? "echec" : "ok")
      : i === 1 && !n.has(1) ? (pr.cartes.every((c) => c.signatures.length) ? "ok" : "attente")
      : !s.length ? "saute" : s.every((x) => x.par) ? "ok" : "attente";
    return { i, nom, etat };
  });
}

export const fichiersDuRapport = (rapport) => (rapport?.files || []).map((f) => ({
  chemin: texte(f.file), couleur: CONFIANCE[f.trust] || "rouge", origine: texte(f.origin) || "unknown", raison: texte(f.reason), fiche: texte(f.card),
}));

export function lireEquipe(contenu) {
  if (contenu == null) return null;
  let d;
  try { d = YAML.parse(contenu, { maxAliasCount: 50 }); } catch { return { invalide: true, membres: [], territoires: [], specialites: [] }; }
  return {
    membres: (Array.isArray(d?.members) ? d.members : []).filter((m) => m?.login).map((m) => ({ login: texte(m.login), specialites: liste(m.specialties), externe: Boolean(m.external) })),
    territoires: (Array.isArray(d?.territories) ? d.territories : []).map((t) => ({ nom: texte(t?.name), chemins: liste(t?.paths), proprietaires: liste(t?.owners), critique: t?.criticality === "critical" })),
    specialites: Object.entries(d?.specialties || {}).map(([nom, s]) => ({ nom, chemins: liste(s?.paths), capacites: liste(s?.capabilities) })),
  };
}
