import { signerPR } from "@/app/actions";
import { NIVEAUX, NOMS_CONFIANCE, attendus, echelle, pourMoi } from "@/lib/modele.js";
import type { DonneesEspace, PR } from "@/lib/types";
import { Entete } from "./Entete";
import { Envoi } from "./Envoi";
import { FormEquipe } from "./FormEquipe";
import { Menu } from "./Menu";

type Q = Record<string, string | undefined>;
type Props = { e: DonneesEspace; moi: string; connexion: boolean; base: string; vue: string; q: Q; code: string[] | null };
export const VUES: Record<string, string> = { "": "Tableau de bord", file: "Ma file de revue", controles: "Contrôles", code: "Code et confiance", equipe: "Équipe et règles" };

const ETATS: Record<string, [string, string]> = {
  bloquee: ["Bloquée", "echec"], signature: ["Attend une signature", "attente"], encours: ["Vérifications en cours", "alerte"], prete: ["Prête à fusionner", "ok"], sansfiche: ["Sans fiche", ""],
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
  const mes = e.prs.filter((x) => pourMoi(x, moi));
  const membre = e.equipe?.membres.find((m) => m.login === moi);
  return (
    <>
      <Entete nom={e.nom} login={moi || undefined} entrer={connexion ? `/auth/login?vers=${encodeURIComponent(base)}` : undefined} />
      {!moi && <div className="bandeau">Tu regardes en visiteur{connexion ? " : connecte-toi pour signer." : ". La signature dans l'appli arrive avec la connexion GitHub."}</div>}
      <div className="cadre">
        <Menu>
          {Object.entries(VUES).map(([id, nom]) => (
            <a key={id} href={`${base}${id && `/${id}`}`} aria-current={id === vue ? "page" : undefined}>{nom}{id === "file" && mes.length > 0 && <span className="pastille attente">{mes.length}</span>}</a>
          ))}
          <div className="poste"><b>{e.equipe ? "Mode équipe" : "Mode solo"}</b><br />{!moi ? "Visiteur" : e.equipe ? (membre ? membre.specialites.join(", ") || "Senior Approver" : "Tu n'es pas dans la liste de l'équipe.") : "Tu signes toi-même chaque fiche."}</div>
        </Menu>
        <main className="contenu">
          {!e.installe ? <PasInstalle /> : vue === "file" ? <File {...p} mes={mes} /> : vue === "controles" ? <Controles {...p} /> : vue === "code" ? <Code {...p} /> : vue === "equipe" ? <Equipe {...p} /> : <Tableau {...p} mes={mes} />}
        </main>
      </div>
    </>
  );
}

const PasInstalle = () => (
  <div className="carte"><h1>ai-vibes n&apos;est pas encore dans ce dépôt</h1><p>Il faut d&apos;abord y ajouter les fiches et le validateur. Ensuite, reviens ici : tout s&apos;affichera tout seul.</p>
    <div><a className="bouton plein" href="https://github.com/samiriggui-code/ai-vibes#readme">Voir comment l&apos;ajouter</a></div></div>
);

function LignePR({ pr, href }: { pr: PR; href: string }) {
  const qui = pr.etat === "bloquee" ? [...pr.erreurs.map((x) => String(x.message)), ...pr.robots.filter((r) => r.etat === "echec").map((r) => `${r.nom} en échec`)][0] : pr.manque.length ? `Attend ${attendus(pr).join(", ")}` : "";
  return (
    <a className="ligne pr" href={href}>
      <span><b>#{pr.numero} {pr.titre}</b><br />{pr.parties.map((x) => <span key={x} className="pastille partie">{x}</span>)}<span className="doux">{pr.auteur} · ouverte depuis {duree(pr.depuis)}{qui && ` · ${qui}`}</span></span>
      <Pastille t={ETATS[pr.etat]} />
    </a>
  );
}

function Tableau({ e, base, mes, moi, q }: Props & { mes: PR[] }) {
  const toutes = [...new Set(e.prs.flatMap((p) => p.parties))].sort();
  const partie = toutes.includes(q.partie || "") ? q.partie : undefined;
  const nb = (s: string) => e.prs.filter((p) => p.etat === s).length;
  const couleurs = Object.keys(NOMS_CONFIANCE).map((c) => [c, e.fichiers.filter((f) => f.couleur === c).length] as const);
  const chez = new Map<string, number>();
  if (e.equipe) for (const p of e.prs) for (const q of attendus(p)) chez.set(q, (chez.get(q) || 0) + 1);
  const ordre = ["bloquee", "signature", "encours", "sansfiche", "prete"];
  const tri = e.prs.filter((p) => !partie || p.parties.includes(partie)).sort((a, b) => ordre.indexOf(a.etat) - ordre.indexOf(b.etat) || a.depuis.localeCompare(b.depuis));
  return (
    <>
      <h1>Tableau de bord</h1>
      <div className="tuiles">
        <a className="tuile" href={`${base}/file`}><b>{mes.length}</b><span>à signer{moi && " par toi"}</span></a>
        <div className="tuile"><b>{nb("bloquee")}</b><span>{nb("bloquee") > 1 ? "bloquées" : "bloquée"}</span></div>
        <div className="tuile"><b>{nb("prete")}</b><span>{nb("prete") > 1 ? "prêtes" : "prête"} à fusionner</span></div>
        <div className="tuile"><b>{e.prs.length}</b><span>PR {e.prs.length > 1 ? "ouvertes" : "ouverte"}</span></div>
      </div>
      <section className="carte"><h2>Ce qui attend</h2>
        {toutes.length > 1 && <div className="puces">{[undefined, ...toutes].map((x) => <a key={x || ""} className="puce" href={x ? `${base}?partie=${encodeURIComponent(x)}` : base} aria-current={x === partie ? "true" : undefined}>{x || "Tout"}</a>)}</div>}
        {tri.length ? <div>{tri.map((p) => <LignePR key={p.numero} pr={p} href={`${base}/file?pr=${p.numero}`} />)}</div> : <p className="doux">Aucune PR ouverte. Rien n&apos;attend personne.</p>}
      </section>
      {chez.size > 0 && <section className="carte"><h2>Chez qui ça attend</h2><div>{[...chez].sort((a, b) => b[1] - a[1]).map(([q, n]) => <div className="ligne" key={q}><span>{q}</span><b>{n} PR</b></div>)}</div></section>}
      {e.fusionnees.length > 0 && <section className="carte"><h2>Dernières PR fusionnées</h2><div>{e.fusionnees.map((p) => <a className="ligne pr" key={p.numero} href={p.lien}><span><b>#{p.numero} {p.titre}</b><br /><span className="doux">il y a {duree(p.le)}</span></span><Pastille t={["Fusionnée", "ok"]} /></a>)}</div></section>}
      <section className="carte"><h2>Confiance du code</h2>
        {e.fichiers.length ? <>
          <div className="barre" aria-hidden>{couleurs.filter(([, n]) => n).map(([c, n]) => <span key={c} className={c} style={{ flexGrow: n }} />)}</div>
          <div className="legende">{couleurs.map(([c, n]) => <span key={c}><i className={`point ${c}`} /><b>{n}</b> · {NOMS_CONFIANCE[c as keyof typeof NOMS_CONFIANCE]}</span>)}</div>
          <p className="doux">{pluriel(e.fichiers.length, "fichier")}, dernier rapport il y a {duree(e.rapportDe!.date)}. <a href={`${base}/code`}>Voir le code</a></p>
        </> : <SansRapport moi={moi} />}
      </section>
    </>
  );
}
const SansRapport = ({ moi }: { moi: string }) => !moi ? <p className="doux">GitHub ne donne le rapport du validateur qu&apos;aux personnes connectées.</p> : <p className="doux">Pas encore de rapport lisible. Il arrive après le prochain passage du validateur sur GitHub, s&apos;il publie <span className="mono">ai-vibes-report.json</span>.</p>;

const Diff = ({ patch }: { patch: string }) => {
  const l = patch.split("\n");
  return <><pre className="code" tabIndex={0}>{l.slice(0, 1500).map((x, i) => <div key={i} className={x[0] === "+" ? "p" : x[0] === "-" ? "m" : x[0] === "@" ? "h" : ""}>{x || " "}</div>)}</pre>{l.length > 1500 && <p className="doux">Fichier coupé ici : lis la suite sur GitHub.</p>}</>;
};

function File(p: Props & { mes: PR[] }) {
  const { e, moi, base, q, mes } = p;
  const num = Number(q.pr);
  const pr = e.prs.find((x) => x.numero === num) || mes[0];
  const liste = pr && !mes.includes(pr) ? [...mes, pr] : mes;
  if (!pr) return <><h1>Ma file de revue</h1><div className="carte"><p>Rien n&apos;attend ta signature.</p></div></>;
  return (
    <div className={`file ${q.pr ? "choisie" : ""}`}>
      <section className="liste" aria-label="Ma file de revue">
        <h1>Ma file de revue</h1><p className="doux">{mes.length ? "Ce qui attend ta signature." : "Rien n'attend ta signature."}</p>
        {liste.map((x) => (
          <a key={x.numero} className="choix" href={`${base}/file?pr=${x.numero}`} aria-current={x === pr ? "true" : undefined}>
            <span className="tete"><Pastille t={[`Niveau ${x.niveau} · ${NIVEAUX[x.niveau]}`, x.niveau === 4 ? "echec" : x.niveau > 1 ? "alerte" : "attente"]} /><span className="doux">{duree(x.depuis)}</span></span>
            <b>#{x.numero} {x.titre}</b><span className="doux">{x.auteur} · {pluriel(x.cartes.length, "fiche")}</span>
          </a>
        ))}
      </section>
      <Detail {...p} pr={pr} aMoi={pourMoi(pr, moi)} />
    </div>
  );
}

function Detail({ e, base, q, pr, aMoi, moi, connexion }: Props & { pr: PR; aMoi: boolean }) {
  const signe = /^\d+$/.test(q.signe || "") ? q.signe : undefined;
  const bloc = (t: string, v: string | string[], non = false) => (v.length ? <div className={`bloc ${non ? "non" : ""}`}><b>{t}</b>{Array.isArray(v) ? <ul>{v.map((x, i) => <li key={i}>{x}</li>)}</ul> : v}</div> : null);
  return (
    <article className="carte">
      <a className="retour" href={`${base}/file`}>← Ma file</a>
      <div className="tete"><div><p className="doux">PR #{pr.numero} · par {pr.auteur} · ouverte depuis {duree(pr.depuis)}</p><h2>{pr.titre}</h2></div><Pastille t={ETATS[pr.etat]} /></div>
      {signe && <div className="avis ok" role="status"><b>Signature envoyée.</b> GitHub met les fiches à jour dans la minute, puis relance les vérifications. <a href={`${pr.lien}#issuecomment-${signe}`}>Voir ton commentaire</a> · <a href={`${base}/file?pr=${pr.numero}`}>Actualiser</a></div>}
      {q.erreur && ERREURS[q.erreur] && <div className="avis echec" role="alert">{ERREURS[q.erreur]}</div>}
      {!pr.cartes.length && <p>Cette PR n&apos;a pas de fiche : il n&apos;y a rien à signer.</p>}
      {pr.cartes.map((c) => (
        <section className="fiche" key={c.fichier}>
          {c.illisible ? <p>La fiche <span className="mono">{c.fichier}</span> est illisible.</p> : <>
            <div className="tete"><b>{c.but}</b>{c.criticite === "critical" && <Pastille t={["Critique", "echec"]} />}</div>
            <div className="blocs">{bloc("Pourquoi", c.pourquoi || "")}{bloc("Origine", `${ORIGINES[c.origine] || c.origine}${c.modele ? ` · ${c.modele}` : ""}`)}{bloc("Ce qu'il touche", c.touche.length ? c.touche.join(", ") : "Rien de sensible déclaré.")}{bloc("Pas vérifié par l'auteur", c.nonVerifie, true)}{bloc("Risques", c.risques)}</div>
          </>}
          {c.constats.map((x, i) => <div key={i} className={`avis ${x.severity === "error" ? "echec" : "alerte"}`}>{String(x.message)}</div>)}
          <div><b>Signatures</b>{c.aRefaire && <span className="doux"> · le code a changé depuis la dernière</span>}
            {c.places.map((s, i) => <div key={i} className={`siege ${s.par ? "ok" : "attente"}`}><span><b>{s.role}</b>{s.par ? ` · @${s.par}` : s.candidats.length ? ` · ${s.candidats.map((x) => `@${x}`).join(" ou ")}` : ""}</span><span>{s.par ? PROFONDEUR[c.signatures.find((x) => x.qui === s.par)?.profondeur ?? ""] || "signé" : "En attente"}</span></div>)}
          </div>
        </section>
      ))}
      <section><b>Le code de cette PR</b> <span className="doux">{pluriel(pr.changements.length, "fichier")}</span>
        {pr.changements.map((f) => (
          <details key={f.chemin}><summary><span className="mono">{f.couleur && <i className={`point ${f.couleur}`} title={NOMS_CONFIANCE[f.couleur as keyof typeof NOMS_CONFIANCE]} />}{f.chemin}</span><span className="doux">{f.statut === "removed" ? "supprimé" : `+${f.plus} −${f.moins}`}</span></summary>
            {f.patch == null ? <p className="doux">Trop gros ou pas du texte : <a href={`${pr.lien}/files`}>lis-le sur GitHub</a>.</p> : <Diff patch={f.patch} />}</details>
        ))}
        {pr.changements.length >= 100 && <p className="doux">Les 100 premiers fichiers. <a href={`${pr.lien}/files`}>Voir tout sur GitHub</a></p>}
      </section>
      {pr.etat === "prete" && <div><a className="bouton plein" href={pr.lien}>Fusionner sur GitHub</a></div>}
      <p className="doux"><a href={`${base}/controles?pr=${pr.numero}`}>Voir les contrôles</a> · <a href={pr.lien}>Ouvrir sur GitHub</a>{aMoi && moi && <> · Signer poste un commentaire sur la PR, à ton nom, et vaut pour toutes ses fiches.</>}</p>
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
    </article>
  );
}

function Controles({ e, base, q, moi }: Props) {
  const pr = e.prs.find((x) => x.numero === Number(q.pr)) || e.prs[0];
  const ligne = (cle: string, nom: string, etat: string) => <div className="ligne" key={cle}><span>{nom}</span><Pastille t={ST[etat] || ST.alerte} /></div>;
  return (
    <>
      <div><h1>Contrôles du validateur</h1><p className="doux">Il tourne dans GitHub à chaque push. L&apos;espace affiche son rapport, sans rien recalculer.</p></div>
      {!pr ? <div className="carte"><p>Aucune PR ouverte.</p></div> : <>
        <div className="puces">{e.prs.map((x) => <a key={x.numero} className="puce" href={`${base}/controles?pr=${x.numero}`} aria-current={x === pr ? "true" : undefined}>#{x.numero} {x.titre.slice(0, 40)}</a>)}</div>
        <section className="carte"><div className="tete"><b>Niveau demandé : {pr.niveau} · {NIVEAUX[pr.niveau]}</b><Pastille t={ETATS[pr.etat]} /></div>
          <ul className="echelle">{echelle(pr).map((s) => <li key={s.i}><span className="doux">Niveau {s.i}</span><b>{s.nom}</b><Pastille t={ST[s.etat]} /></li>)}</ul></section>
        <section className="carte"><h2>Robots (GitHub)</h2><div>{pr.robots.length ? pr.robots.map((r) => ligne(r.nom, r.nom, r.etat)) : <p className="doux">Aucune vérification trouvée.</p>}</div>
          {pr.manque.length > 0 && pr.robots.some((r) => r.etat === "echec") && <p className="doux">Le contrôle ai-vibes reste rouge tant qu&apos;il manque une signature.</p>}</section>
        <section className="carte"><h2>Règles ai-vibes</h2>{pr.rapport ? <div>
          {pr.erreurs.map((x, i) => ligne(`e${i}`, String(x.message), "echec"))}{pr.avertissements.map((x, i) => ligne(`a${i}`, String(x.message), "alerte"))}
          {!pr.erreurs.length && ligne("ok", "Aucune règle en échec", "ok")}</div> : <SansRapport moi={moi} />}</section>
        <section className="carte"><h2>Signatures humaines</h2><div>{pr.cartes.flatMap((c) => c.places.map((s, i) => ligne(`${c.fichier}${i}`, `${s.role} · ${s.par ? `@${s.par}` : s.candidats.map((x) => `@${x}`).join(" ou ") || "à signer"} · ${c.but}`, s.par ? "ok" : "attente")))}{!pr.cartes.length && <p className="doux">Aucune fiche.</p>}</div></section>
      </>}
    </>
  );
}

const FILTRES: [string, string, (f: DonneesEspace["fichiers"][number]) => boolean][] = [
  ["", "Tout", () => true], ["rouge", "Non vérifié", (f) => f.couleur === "rouge"], ["relire", "Pas relu", (f) => f.couleur !== "vert"], ["ia", "Écrit par l'IA", (f) => ["ai", "mixed"].includes(f.origine)], ["copie", "Copié ou inconnu", (f) => ["copied", "unknown"].includes(f.origine)],
];
function Code({ e, base, q, code, moi }: Props) {
  if (!e.fichiers.length) return <><h1>Code et confiance</h1><div className="carte"><SansRapport moi={moi} /></div></>;
  const f = FILTRES.find((x) => x[0] === (q.filtre || "")) || FILTRES[0];
  const vus = e.fichiers.filter(f[2]);
  const choisi = e.fichiers.find((x) => x.chemin === q.fichier);
  const dossiers = new Map<string, typeof vus>();
  for (const x of vus) { const d = x.chemin.split("/").slice(0, -1).join("/") || "/"; dossiers.set(d, [...(dossiers.get(d) || []), x]); }
  const lien = (o: Record<string, string>) => `${base}/code?${new URLSearchParams(o)}`;
  return (
    <>
      <div><h1>Code et confiance</h1><p className="doux">Chaque fichier et son niveau de confiance, d&apos;après les fiches et les signatures.</p></div>
      <div className="puces">{FILTRES.map(([id, nom, t]) => <a key={id} className="puce" href={lien({ filtre: id })} aria-current={id === f[0] ? "true" : undefined}>{nom} ({e.fichiers.filter(t).length})</a>)}</div>
      <div className="file">
        <nav className="carte arbre" aria-label="Fichiers">{[...dossiers].map(([d, l]) => <div key={d}><h3>{d}</h3>{l.map((x) => <a key={x.chemin} href={lien({ filtre: f[0], fichier: x.chemin })} aria-current={x === choisi ? "true" : undefined}><i className={`point ${x.couleur}`} />{x.chemin.split("/").pop()}</a>)}</div>)}{!vus.length && <p className="doux">Aucun fichier ici.</p>}</nav>
        <section className="carte">{!choisi ? <><div className="legende">{Object.entries(NOMS_CONFIANCE).map(([c, n]) => <span key={c}><i className={`point ${c}`} />{n}</span>)}</div><p className="doux">Choisis un fichier.</p></> : <>
          <div className="tete"><b className="mono">{choisi.chemin}</b><span><i className={`point ${choisi.couleur}`} />{NOMS_CONFIANCE[choisi.couleur as keyof typeof NOMS_CONFIANCE]}</span></div>
          <div className="blocs"><div className="bloc"><b>Origine</b>{ORIGINES[choisi.origine] || choisi.origine}</div><div className="bloc"><b>Pourquoi ce niveau</b>{choisi.raison}</div>{choisi.fiche && <div className="bloc"><b>Fiche</b><span className="mono">{choisi.fiche}</span></div>}</div>
          {code ? <pre className="code" tabIndex={0}>{code.map((l, i) => <div key={i}><i>{i + 1}</i>{l}</div>)}</pre> : <p className="doux">Contenu introuvable dans cette version.</p>}
        </>}</section>
      </div>
    </>
  );
}

function Equipe({ e, moi }: Props) {
  const t = e.equipe;
  return (
    <>
      <h1>Équipe et règles</h1>
      <div className="modes">
        <div className="carte"><div className="tete"><b>Solo</b>{!t && <Pastille t={["Actif", "ok"]} />}</div><p className="doux">Une signature par fiche, deux si elle est critique. Rien à régler.</p></div>
        <div className="carte"><div className="tete"><b>Équipe</b>{t && <Pastille t={["Actif", "ok"]} />}</div><p className="doux">Chacun signe la partie du code dont il s&apos;occupe. Le sensible passe par un spécialiste.</p></div>
      </div>
      {!t ? <FormEquipe nom={e.nom} branche={e.branche} moi={moi} /> : t.membres.length === 0 ? <div className="avis echec">Le fichier <span className="mono">.aivibes/team.yaml</span> est vide ou illisible.</div> : <>
        <section className="carte"><h2>Membres</h2><div>{t.membres.map((m) => <div className="ligne" key={m.login}><span>@{m.login}{m.externe && <span className="doux"> · externe</span>}</span><span className="doux">{m.specialites.join(", ") || "Senior Approver"}</span></div>)}</div></section>
        <section className="carte"><h2>Parties du code</h2><div>{t.territoires.map((x) => <div className="ligne" key={x.nom}><span><b>{x.nom}</b><br /><span className="mono doux">{x.chemins.join(", ")}</span></span><span>{x.proprietaires.map((o) => `@${o}`).join(", ")} {x.critique && <Pastille t={["2 signatures", "echec"]} />}</span></div>)}</div></section>
        {t.specialites.length > 0 && <section className="carte"><h2>Spécialités</h2><div>{t.specialites.map((s) => <div className="ligne" key={s.nom}><b>{s.nom}</b><span className="mono doux">{[...s.capacites, ...s.chemins].join(", ")}</span></div>)}</div></section>}
        {moi && <div><a className="bouton" href={`https://github.com/${e.nom}/edit/${encodeURIComponent(e.branche)}/.aivibes/team.yaml`}>Modifier sur GitHub</a></div>}
      </>}
    </>
  );
}
