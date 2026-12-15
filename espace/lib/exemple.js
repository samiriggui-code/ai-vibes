// The example space: invented project, people and code. It goes through the same functions as
// real data, so what it shows is what the screens really do. Nothing here calls GitHub.
import { construirePR, fichiersDuRapport, lireEquipe, lireFiche } from "./modele.js";

const EQUIPE = `members:
  - {login: sofia, specialties: [securite]}
  - {login: omar, specialties: [securite]}
  - {login: claire}
  - {login: thomas}
territories:
  - {name: paiement, paths: ["src/paiement/**"], owners: [claire], criticality: critical}
  - {name: export, paths: ["src/export/**"], owners: [thomas]}
specialties:
  securite: {paths: ["**/auth/**"], capabilities: [network, secrets]}
`;
const fiche = (o) => JSON.stringify({ origin: { type: "ai", model: "claude-opus-5-5" }, review: { by: "TODO", date: "TODO", depth: "none" }, ...o });
const FICHES = {
  "remboursement.yaml": { purpose: "Calcul du remboursement", why: "Rembourser le montant exact, frais déduits, quand une réservation est annulée.", criticality: "critical", capabilities: { network: true, secrets: ["BANK_API_KEY"] }, not_checked: ["Remboursement partiel en devise étrangère."], risks: ["Un arrondi faux rembourserait trop."], scope: { files: ["src/paiement/remboursement.ts"] } },
  "webhook.yaml": { purpose: "Webhook de paiement", why: "Confirmer la réservation dès que le paiement est validé.", capabilities: { network: true, secrets: ["WEBHOOK_SECRET"] }, not_checked: ["Deux appels reçus au même moment."], risks: [], scope: { files: ["src/paiement/webhook.ts"] } },
  "export.yaml": { purpose: "Export CSV des clients", why: "Envoyer la liste des clients au comptable chaque mois.", origin: { type: "copied" }, capabilities: { database: "lecture" }, data: ["e-mail", "téléphone"], not_checked: ["La licence du code copié."], risks: ["Données personnelles dans un fichier."], scope: { files: ["src/export/clients.ts"] }, review: { by: "thomas", date: "2026-12-14", depth: "full" } },
};
const PATCH = {
  "src/paiement/remboursement.ts": "@@ -0,0 +1,7 @@\n+export function rembourser(resa) {\n+  const base = resa.montant - resa.frais;\n+  const montant = arrondiCentimes(base);\n+  if (montant <= 0) return { ok: false };\n+  return banque.rembourser(resa.paiementId, montant);\n+}\n+",
  "src/paiement/webhook.ts": "@@ -1,4 +1,5 @@\n export async function recevoir(req) {\n-  const evt = await req.json();\n+  const evt = verifier(await req.text(), req.headers);\n+  if (!evt) return refuser(400);\n   return confirmer(evt.reservation);\n }",
  "src/export/clients.ts": "@@ -0,0 +1,3 @@\n+export const enCsv = (clients) =>\n+  clients.map((c) => [c.nom, c.email, c.tel].join(\";\")).join(\"\\n\");\n+",
};
const CODE = [["src/paiement/banque.ts", "ai", "human-reviewed", "relu en entier par claire"], ["src/reservation/calendrier.ts", "human", "human-reviewed", "relu en entier par omar"], ["src/reservation/dispo.ts", "ai", "tool-checked", "2 tests, pas encore relu"], ["src/accueil/page.tsx", "ai", "declared", "pas de test listé"], ["src/commun/dates.ts", "unknown", "unverified", "aucune fiche"]]
  .map(([file, origin, trust, reason]) => ({ file, origin, trust, reason, card: "" }));
const LIGNES = ["// Extrait inventé pour l'exemple", "export function exemple() {", "  return true;", "}"];

const siege = (seat, level, candidates, signed_by = null) => ({ seat, level, candidates, signed_by });
const SIEGES = {
  "remboursement.yaml": [siege("owner:paiement", 2, ["claire"], "claire"), siege("specialty:securite", 3, ["sofia", "omar"]), siege("second", 4, ["thomas", "sofia"])],
  "webhook.yaml": [siege("owner:paiement", 2, ["claire"], "claire"), siege("specialty:securite", 3, ["sofia", "omar"])],
  "export.yaml": [siege("owner:export", 2, ["thomas"], "thomas")],
};

export function exemple(mode, maintenant = Date.now()) {
  const equipe = mode === "equipe";
  const depot = { full_name: "exemple/reservation-app" };
  const pr = (number, title, login, heures, nom, findings = [], rouge = false) => {
    const f = { ...FICHES[nom] };
    if (equipe && nom !== "export.yaml") f.review = { by: "claire", date: "2026-12-15", depth: "full" };
    if (!equipe && nom === "export.yaml") f.review = undefined;
    const chemin = f.scope.files[0];
    return construirePR({
      pr: { number, title, user: { login: equipe ? login : "sofia" }, created_at: new Date(maintenant - heures * 3600e3).toISOString(), head: { sha: "0".repeat(40), ref: `claude/${nom.split(".")[0]}`, repo: depot }, base: { repo: depot } },
      fiches: [lireFiche(nom, fiche(f))],
      rapport: { findings: findings.map((x) => ({ card: nom, file: "", ...x })), rules: ["builtin/secrets-in-files"], proofs: [], files: [{ file: chemin, trust: rouge ? "unverified" : "tool-checked" }], team: equipe ? { [nom]: { seats: SIEGES[nom] } } : {} },
      controles: [{ id: 1, name: "tests", status: "completed", conclusion: "success" }, { id: 2, name: "ai-vibes", status: "completed", conclusion: "failure" }],
      changes: [{ filename: chemin, status: "added", additions: 7, deletions: 0, patch: PATCH[chemin] }],
    });
  };
  return {
    nom: depot.full_name, owner: "exemple", repo: "reservation-app", branche: "main", installe: true, signable: true, exemple: true,
    equipe: equipe ? lireEquipe(EQUIPE) : null,
    prs: [pr(412, "Calcul du remboursement", "yanis", 30, "remboursement.yaml"), pr(407, "Webhook de paiement", "karim", 8, "webhook.yaml"),
      pr(405, "Export CSV des clients", "nadia", 76, "export.yaml", [{ severity: "error", rule: "builtin/copied-source", message: "Code copié : la source est inconnue." }], true)],
    fichiers: fichiersDuRapport({ files: CODE }), rapportDe: { sha: "0000000", date: new Date(maintenant - 2 * 3600e3).toISOString() },
  };
}
export const codeExemple = () => LIGNES;
