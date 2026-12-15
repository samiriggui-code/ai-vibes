import { signerPR } from "@/app/actions";
import { NOMS_CONFIANCE, attendus, echelle, manqueSecond, pourMoi, peutAppuyer } from "@/lib/modele.js";
import type { DonneesEspace, PR } from "@/lib/types";
import { Avis } from "./Avis";
import { Cadre } from "./Cadre";
import { Envoi } from "./Envoi";
import { FormEquipe } from "./FormEquipe";

type Q = Record<string, string | undefined>;
type Props = { e: DonneesEspace; moi: string; connexion: boolean; base: string; vue: string; q: Q; code: string[] | null };
export const VUES: Record<string, string> = { "": "Tableau de bord", file: "À signer", controles: "Contrôles", code: "Code", equipe: "Équipe" };

const ETATS: Record<string, [string, string]> = {
  bloquee: ["Bloquée", "echec"], signature: ["À signer", "attente"], encours: ["En cours", "alerte"], prete: ["Prête", "ok"], sansfiche: ["Sans fiche", ""],
};
const ST: Record<string, [string, string]> = { ok: ["OK", "ok"], attente: ["En attente", "attente"], echec: ["Échec", "echec"], saute: ["Non requis", ""], alerte: ["Alerte", "alerte"] };
const ORIGINES: Record<string, string> = { ai: "IA", human: "Humain", mixed: "Mixte (IA + main)", copied: "Copié", unknown: "Inconnue" };
const PROFONDEUR: Record<string, string> = { full: "tout lu", skimmed: "survolé" };
const ERREURS: Record<string, string> = {
  change: "Pas signé : le code a changé depuis que tu as ouvert cette page. Relis la nouvelle version, puis signe.",
  fermee: "Pas signé : cette PR est déjà fermée.", fork: "Pas signé : cette PR vient d'une copie du dépôt.",
  droits: "Pas signé : l'appli n'a pas le droit d'écrire sur cette PR.", github: "Pas signé : GitHub n'a pas répondu. Réessaie.",
};
const Pastille = ({ t }: { t: [string, string] }) => <span className={`pastille ${t[1]}`}>{t[0]}</span>;
const duree = (d: string) => { const h = Math.max(0, Math.floor((Date.now() - Date.parse(d)) / 3600e3)); return h < 1 ? "moins d'une heure" : h < 48 ? `${h} h` : `${Math.floor(h / 24)} jours`; };
const pluriel = (n: number, un: string, des = `${un}s`) => `${n} ${n > 1 ? des : un}`;

export function Espace(p: Props) {
  const { e, moi, base, vue, connexion } = p;
  const mes = e.prs.filter((x) => pourMoi(x, moi) && (moi || !manqueSecond(x)));
  return (
    <Cadre vue={vue} projet={e.nom} login={moi} entrer={connexion ? `/auth/login?vers=${encodeURIComponent(base)}` : undefined}
      vues={Object.entries(VUES).map(([id, nom]) => ({ id, nom, href: `${base}${id && `/${id}`}`, nb: id === "file" ? mes.length : 0 }))}>
      {!e.installe ? <PasInstalle /> : vue === "file" ? <File {...p} mes={mes} /> : vue === "controles" ? <Controles {...p} /> : vue === "code" ? <Code {...p} /> : vue === "equipe" ? <Equipe {...p} /> : <Tableau {...p} mes={mes} />}
    </Cadre>
  );
}

const PasInstalle = () => (
  <div className="carte"><h1>ai-vibes n&apos;est pas encore dans ce dépôt</h1><p>Il faut d&apos;abord y ajouter les fiches et le validateur. Ensuite, reviens ici : tout s&apos;affichera tout seul.</p>
    <div><a className="bouton plein" href="https://github.com/samiriggui-code/ai-vibes#readme">Voir comment l&apos;ajouter</a></div></div>
);

const etat = (pr: PR): [string, string] => (pr.etat === "signature" && manqueSecond(pr) ? ["Attend une 2e personne", "alerte"] : ETATS[pr.etat]);
const LignePR = ({ pr, href }: { pr: PR; href: string }) => (
  <a className="ligne pr" href={href}><span>{pr.titre}<small>#{pr.numero}{pr.parties.length > 0 && ` · ${pr.parties.join(", ")}`}</small></span><Pastille t={etat(pr)} /></a>
);

function Tableau({ e, base, mes, moi, q }: Props & { mes: PR[] }) {
  const toutes = [...new Set(e.prs.flatMap((p) => p.parties))].sort();
  const partie = toutes.includes(q.partie || "") ? q.partie : undefined;
  const nb = (s: string) => e.prs.filter((p) => p.etat === s).length;
  const couleurs = Object.keys(NOMS_CONFIANCE).map((c) => [c, e.fichiers.filter((f) => f.couleur === c).length] as const);
  const chez = new Map<string, number>();
  if (e.equipe) for (const p of e.prs) for (const x of attendus(p)) chez.set(x, (chez.get(x) || 0) + 1);
  const ordre = ["bloquee", "signature", "encours", "sansfiche", "prete"];
  const tri = e.prs.filter((p) => !partie || p.parties.includes(partie)).sort((a, b) => ordre.indexOf(a.etat) - ordre.indexOf(b.etat) || a.depuis.localeCompare(b.depuis));
  return (
    <>
      <h1>Tableau de bord</h1>
      <section className="carte appel"><span className="geant">{mes.length}</span><h2>{mes.length ? <>PR à signer{moi && <> <em>par toi</em></>}</> : "Rien à signer"}</h2>{mes.length > 0 && <a className="bouton plein" href={`${base}/file`}>Lire et signer</a>}</section>
      <div className="tuiles">
        <div className="tuile"><b>{e.prs.length}</b><span>{e.prs.length > 1 ? "ouvertes" : "ouverte"}</span></div>
        <div className="tuile"><b className={nb("bloquee") ? "echec" : ""}>{nb("bloquee")}</b><span>{nb("bloquee") > 1 ? "bloquées" : "bloquée"}</span></div>
        <div className="tuile"><b className={nb("prete") ? "ok" : ""}>{nb("prete")}</b><span>{nb("prete") > 1 ? "prêtes" : "prête"}</span></div>
      </div>
      <section className="carte"><h2>Mes PR</h2>
        {toutes.length > 1 && <div className="puces">{[undefined, ...toutes].map((x) => <a key={x || ""} className="puce" href={x ? `${base}?partie=${encodeURIComponent(x)}` : base} aria-current={x === partie ? "true" : undefined}>{x || "Tout"}</a>)}</div>}
        {tri.length ? <div>{tri.map((p) => <LignePR key={p.numero} pr={p} href={`${base}/file?pr=${p.numero}`} />)}</div> : <p className="doux">Aucune PR ouverte.</p>}
      </section>
      {chez.size > 0 && <section className="carte"><h2>Chez qui ça attend</h2><div>{[...chez].sort((a, b) => b[1] - a[1]).map(([x, n]) => <div className="ligne pr" key={x}><span>{x}</span><b>{n}</b></div>)}</div></section>}
      <section className="carte"><h2>Confiance du code</h2>
        {e.fichiers.length ? <>
          <div className="barre" aria-hidden>{couleurs.filter(([, n]) => n).map(([c, n]) => <span key={c} className={c} style={{ flexGrow: n }} />)}</div>
          <div className="legende">{couleurs.map(([c, n]) => <span key={c}><i className={`point ${c}`} /><b>{n}</b> {NOMS_CONFIANCE[c as keyof typeof NOMS_CONFIANCE]}</span>)}</div>
        </> : <SansRapport moi={moi} />}
      </section>
      {e.fusionnees.length > 0 && <section className="carte"><h2>Fusionnées</h2><div>{e.fusionnees.slice(0, 5).map((p) => <a className="ligne pr" key={p.numero} href={p.lien}><span>{p.titre}<small>#{p.numero} · il y a {duree(p.le)}</small></span></a>)}</div></section>}
    </>
  );
}
const SansRapport = ({ moi }: { moi: string }) => !moi ? <p className="doux">Connecte-toi pour la voir : GitHub la réserve aux personnes connectées.</p> : <p className="doux">Pas encore de rapport lisible. Il arrive après le prochain passage du validateur sur GitHub, s&apos;il publie <span className="mono">ai-vibes-report.json</span>.</p>;

const Diff = ({ patch }: { patch: string }) => {
  const l = patch.split("\n");
  return <><pre className="code" tabIndex={0}>{l.slice(0, 1500).map((x, i) => <div key={i} className={x[0] === "+" ? "p" : x[0] === "-" ? "m" : x[0] === "@" ? "h" : ""}>{x || " "}</div>)}</pre>{l.length > 1500 && <p className="doux">Fichier coupé ici : lis la suite sur GitHub.</p>}</>;
};

function File(p: Props & { mes: PR[] }) {
  const { e, moi, base, q, mes } = p;
  const pr = e.prs.find((x) => x.numero === Number(q.pr)) || (mes.length === 1 ? mes[0] : undefined);
  if (pr) return <Detail {...p} pr={pr} aMoi={pourMoi(pr, moi) && Boolean(moi || !manqueSecond(pr))} appui={!e.equipe && e.ecrit && peutAppuyer(pr, moi)} />;
  return <><h1>À signer</h1><div className="carte">{mes.length ? <div>{mes.map((x) => <LignePR key={x.numero} pr={x} href={`${base}/file?pr=${x.numero}`} />)}</div> : <p>Rien n&apos;attend ta signature.</p>}</div></>;
}

function Detail({ e, base, q, pr, aMoi: attendu, appui, moi, connexion }: Props & { pr: PR; aMoi: boolean; appui: boolean }) {
  const aMoi = attendu || appui;
  const signe = /^\d+$/.test(q.signe || "") ? q.signe : undefined;
  const bloc = (t: string, v: string | string[], non = false) => (v.length ? <div className={`bloc ${non ? "non" : ""}`}><b>{t}</b>{Array.isArray(v) ? <ul>{v.map((x, i) => <li key={i}>{x}</li>)}</ul> : v}</div> : null);
  return (
    <>
      <div className="tete"><div><h1>{pr.titre}</h1><p className="doux">#{pr.numero}{pr.parties.length > 0 && ` · ${pr.parties.join(", ")}`} · <a href={pr.lien}>Ouvrir sur GitHub</a></p></div><Pastille t={etat(pr)} /></div>
      {manqueSecond(pr) && <div className="avis alerte"><b>Bloquée : il manque une 2e personne.</b> Cette PR est critique. {pr.cartes[0].signatures[0] && `@${pr.cartes[0].signatures[0].qui} a déjà signé : `}une autre personne doit signer aussi.</div>}
      {signe && <div className="avis ok" role="status"><b>Signature envoyée.</b> GitHub met les fiches à jour dans la minute, puis relance les vérifications. <a href={`${pr.lien}#issuecomment-${signe}`}>Voir ton commentaire</a> · <a href={`${base}/file?pr=${pr.numero}`}>Actualiser</a></div>}
      {q.erreur && ERREURS[q.erreur] && <div className="avis echec" role="alert">{ERREURS[q.erreur]}</div>}
      {!pr.cartes.length && <p>Cette PR n&apos;a pas de fiche : il n&apos;y a rien à signer.</p>}
      {pr.cartes.map((c) => (
        <section className="carte" key={c.fichier}>
          {c.illisible ? <p>La fiche <span className="mono">{c.fichier}</span> est illisible.</p> : <>
            <div className="tete"><h2>{c.but}</h2>{c.criticite === "critical" && <Pastille t={["Critique", "echec"]} />}</div>
            {bloc("Pas vérifié", c.nonVerifie, true)}
          </>}
          {c.constats.map((x, i) => <div key={i} className={`avis ${x.severity === "error" ? "echec" : "alerte"}`}>{String(x.message)}</div>)}
          {c.aRefaire && <p className="alerte">Le code a changé depuis la dernière signature.</p>}
          {c.places.map((s, i) => <div key={i} className={`siege ${s.par ? "ok" : "attente"}`}><b>{s.role}</b><span>{s.par ? `@${s.par} · ${PROFONDEUR[c.signatures.find((x) => x.qui === s.par)?.profondeur ?? ""] || "signé"}` : s.candidats.length ? s.candidats.map((x) => `@${x}`).join(" ou ") : "En attente"}</span></div>)}
          {!c.illisible && <details><summary>En savoir plus</summary>{bloc("Pourquoi", c.pourquoi || "")}{bloc("Risques", c.risques)}{bloc("Ce qu'il touche", c.touche.length ? c.touche.join(", ") : "Rien de sensible déclaré.")}{bloc("Origine", `${ORIGINES[c.origine] || c.origine}${c.modele ? ` · ${c.modele}` : ""}`)}</details>}
        </section>
      ))}
      <section className="carte"><h2>Le code ({pluriel(pr.changements.length, "fichier")})</h2><div>
        {pr.changements.map((f) => (
          <details key={f.chemin}><summary><span className="mono">{f.couleur && <i className={`point ${f.couleur}`} title={NOMS_CONFIANCE[f.couleur as keyof typeof NOMS_CONFIANCE]} />}{f.chemin}</span><span className="doux">{f.statut === "removed" ? "supprimé" : `+${f.plus} −${f.moins}`}</span></summary>
            {f.patch == null ? <p className="doux">Trop gros ou pas du texte : <a href={`${pr.lien}/files`}>lis-le sur GitHub</a>.</p> : <Diff patch={f.patch} />}</details>
        ))}</div>
        {pr.changements.length >= 100 && <p className="doux">Les 100 premiers fichiers. <a href={`${pr.lien}/files`}>Voir tout sur GitHub</a></p>}
      </section>
      {appui && !attendu ? <div className="avis ok"><b>Ton avis de senior.</b> @{pr.cartes[0].signatures[0].qui} a signé. Si tu as lu le code, ajoute ta signature.</div>
        : !e.equipe && <Avis depot={e.nom} chemin={`${base}/file?pr=${pr.numero}`} />}
      {pr.etat === "prete" && <div><a className="bouton plein" href={pr.lien}>Fusionner sur GitHub</a></div>}
      {aMoi && !e.signable && <div className="avis alerte">Ce dépôt n&apos;a pas encore la signature par commentaire (<span className="mono">sign-by-comment.yml</span>).</div>}
      {aMoi && pr.fork && <div className="avis alerte">Cette PR vient d&apos;une copie du dépôt : elle ne peut pas être signée ici.</div>}
      {aMoi && !signe && e.signable && !pr.fork && (!moi ? (
        <div className="signer">{connexion ? <a className="bouton plein" href={`/auth/login?vers=${encodeURIComponent(`${base}/file?pr=${pr.numero}`)}`}>Se connecter pour signer</a> : <a className="bouton plein" href={pr.lien}>Signer sur GitHub</a>}</div>
      ) : (
        <form className="signer" action={signerPR}>
          <input type="hidden" name="owner" value={e.owner} /><input type="hidden" name="repo" value={e.repo} /><input type="hidden" name="numero" value={pr.numero} /><input type="hidden" name="sha" value={pr.sha} />
          <Envoi />
        </form>
      ))}
    </>
  );
}

function Controles({ e, base, q, moi }: Props) {
  const pr = e.prs.find((x) => x.numero === Number(q.pr)) || e.prs[0];
  const ligne = (cle: string, nom: string, etat: string) => <div className="ligne" key={cle}><span>{nom}</span><Pastille t={ST[etat] || ST.alerte} /></div>;
  return (
    <>
      <h1>Contrôles</h1>
      {!pr ? <div className="carte"><p>Aucune PR ouverte.</p></div> : <>
        <div className="puces">{e.prs.map((x) => <a key={x.numero} className="puce" href={`${base}/controles?pr=${x.numero}`} aria-current={x === pr ? "true" : undefined}>#{x.numero}</a>)}</div>
        <section className="carte"><div className="tete"><h2>{pr.titre}</h2><Pastille t={ETATS[pr.etat]} /></div>
          <ul className="echelle">{echelle(pr).map((s) => <li key={s.i}><i>{s.i}</i><b>{s.nom}</b><Pastille t={ST[s.etat]} /></li>)}</ul></section>
        <details><summary>Robots (GitHub)</summary><div>{pr.robots.length ? pr.robots.map((r) => ligne(r.nom, r.nom, r.etat)) : <p className="doux">Aucune vérification trouvée.</p>}</div>
          {pr.manque.length > 0 && pr.robots.some((r) => r.etat === "echec") && <p className="doux">Le contrôle ai-vibes reste rouge tant qu&apos;il manque une signature.</p>}</details>
        <details><summary>Règles ai-vibes</summary>{pr.rapport ? <div>
          {pr.erreurs.map((x, i) => ligne(`e${i}`, String(x.message), "echec"))}{pr.avertissements.map((x, i) => ligne(`a${i}`, String(x.message), "alerte"))}
          {!pr.erreurs.length && ligne("ok", "Aucune règle en échec", "ok")}</div> : <SansRapport moi={moi} />}</details>
        <details><summary>Signatures humaines</summary><div>{pr.cartes.flatMap((c) => c.places.map((s, i) => ligne(`${c.fichier}${i}`, `${s.role} · ${s.par ? `@${s.par}` : s.candidats.map((x) => `@${x}`).join(" ou ") || "à signer"} · ${c.but}`, s.par ? "ok" : "attente")))}{!pr.cartes.length && <p className="doux">Aucune fiche.</p>}</div></details>
      </>}
    </>
  );
}

const FILTRES: [string, string, (f: DonneesEspace["fichiers"][number]) => boolean][] = [
  ["", "Tout", () => true], ["rouge", "Non vérifié", (f) => f.couleur === "rouge"], ["relire", "Pas relu", (f) => f.couleur !== "vert"], ["ia", "Écrit par l'IA", (f) => ["ai", "mixed"].includes(f.origine)], ["copie", "Copié ou inconnu", (f) => ["copied", "unknown"].includes(f.origine)],
];
function Code({ e, base, q, code, moi }: Props) {
  if (!e.fichiers.length) return <><h1>Code</h1><div className="carte"><SansRapport moi={moi} /></div></>;
  const f = FILTRES.find((x) => x[0] === (q.filtre || "")) || FILTRES[0];
  const vus = e.fichiers.filter(f[2]);
  const choisi = e.fichiers.find((x) => x.chemin === q.fichier);
  const dossiers = new Map<string, typeof vus>();
  for (const x of vus) { const d = x.chemin.split("/").slice(0, -1).join("/") || "/"; dossiers.set(d, [...(dossiers.get(d) || []), x]); }
  const lien = (o: Record<string, string>) => `${base}/code?${new URLSearchParams(o)}`;
  return (
    <>
      <h1>Code</h1>
      <div className="puces">{FILTRES.map(([id, nom, t]) => <a key={id} className="puce" href={lien({ filtre: id })} aria-current={id === f[0] ? "true" : undefined}>{nom} ({e.fichiers.filter(t).length})</a>)}</div>
      <div className="deux">
        <nav className="carte arbre" aria-label="Fichiers">{[...dossiers].map(([d, l]) => <div key={d}><h3>{d}</h3>{l.map((x) => <a key={x.chemin} href={lien({ filtre: f[0], fichier: x.chemin })} aria-current={x === choisi ? "true" : undefined}><i className={`point ${x.couleur}`} />{x.chemin.split("/").pop()}</a>)}</div>)}{!vus.length && <p className="doux">Aucun fichier ici.</p>}</nav>
        <section className="carte">{!choisi ? <><div className="legende">{Object.entries(NOMS_CONFIANCE).map(([c, n]) => <span key={c}><i className={`point ${c}`} />{n}</span>)}</div><p className="doux">Choisis un fichier.</p></> : <>
          <div className="tete"><b className="mono">{choisi.chemin}</b><span><i className={`point ${choisi.couleur}`} />{NOMS_CONFIANCE[choisi.couleur as keyof typeof NOMS_CONFIANCE]}</span></div>
          <div className="modes"><div className="bloc"><b>Origine</b>{ORIGINES[choisi.origine] || choisi.origine}</div><div className="bloc"><b>Pourquoi ce niveau</b>{choisi.raison}</div>{choisi.fiche && <div className="bloc"><b>Fiche</b><span className="mono">{choisi.fiche}</span></div>}</div>
          {code ? <pre className="code" tabIndex={0}>{code.map((l, i) => <div key={i}><i>{i + 1}</i>{l}</div>)}</pre> : <p className="doux">Contenu introuvable dans cette version.</p>}
        </>}</section>
      </div>
    </>
  );
}

function Equipe({ e, base, moi }: Props) {
  const t = e.equipe;
  return (
    <>
      <h1>Équipe</h1>
      <div className="modes">
        <div className="carte"><div className="tete"><b>Solo</b>{!t && <Pastille t={["Actif", "ok"]} />}</div><p className="doux">Tu es ton propre Senior Approver.</p></div>
        <div className="carte"><div className="tete"><b>Équipe</b>{t && <Pastille t={["Actif", "ok"]} />}</div><p className="doux">Chacun signe la partie du code dont il s&apos;occupe. Le sensible passe par un spécialiste.</p></div>
      </div>
      {!t && <Avis depot={e.nom} chemin={`${base}/file`} />}
      {!t ? <details><summary>Passer en équipe</summary><FormEquipe nom={e.nom} branche={e.branche} moi={moi} /></details> : t.membres.length === 0 ? <div className="avis echec">Le fichier <span className="mono">.aivibes/team.yaml</span> est vide ou illisible.</div> : <>
        <section className="carte"><h2>Membres</h2><div>{t.membres.map((m) => <div className="ligne" key={m.login}><span>@{m.login}{m.externe && <span className="doux"> · externe</span>}</span><span className="doux">{m.specialites.join(", ") || "Senior Approver"}</span></div>)}</div></section>
        <section className="carte"><h2>Parties du code</h2><div>{t.territoires.map((x) => <div className="ligne" key={x.nom}><span><b>{x.nom}</b><br /><span className="mono doux">{x.chemins.join(", ")}</span></span><span>{x.proprietaires.map((o) => `@${o}`).join(", ")} {x.critique && <Pastille t={["2 signatures", "echec"]} />}</span></div>)}</div></section>
        {t.specialites.length > 0 && <section className="carte"><h2>Spécialités</h2><div>{t.specialites.map((s) => <div className="ligne" key={s.nom}><b>{s.nom}</b><span className="mono doux">{[...s.capacites, ...s.chemins].join(", ")}</span></div>)}</div></section>}
        {moi && <div><a className="bouton" href={`https://github.com/${e.nom}/edit/${encodeURIComponent(e.branche)}/.aivibes/team.yaml`}>Modifier sur GitHub</a></div>}
      </>}
    </>
  );
}
