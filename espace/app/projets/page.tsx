import { redirect } from "next/navigation";
import { Entete } from "@/components/Entete";
import { projets } from "@/lib/charger.js";
import { ErreurGitHub } from "@/lib/github.js";
import { visite } from "@/lib/visite";

// Never prerender: without this, a build made before the keys exist would freeze the redirect.
export const dynamic = "force-dynamic";

export default async function Projets() {
  const v = await visite();
  if (!v) redirect("/?erreur=session");
  const liste = await projets(v.token).catch((e: unknown) => { if (e instanceof ErreurGitHub && e.status === 401) redirect("/?erreur=session"); throw e; });
  if (liste.length === 1) redirect(`/p/${liste[0].nom}`);
  const app = process.env.GITHUB_APP_SLUG;
  return (
    <>
      <Entete login={v.login} />
      <main className="accueil" style={{ maxWidth: 720 }}>
        <h1>Tes projets</h1>
        {liste.length > 0 ? <div className="carte">{liste.map((d) => (
          <a className="ligne pr" key={d.nom} href={`/p/${d.nom}`}><span><b>{d.nom}</b>{d.prive && <span className="doux"> · privé</span>}</span><span className={`pastille ${d.installe ? "ok" : ""}`}>{!d.installe ? "Sans ai-vibes" : d.equipe ? "Équipe" : "Solo"}</span></a>
        ))}</div> : <p>Aucun dépôt pour l&apos;instant : choisis ceux que l&apos;appli peut voir.</p>}
        {app && <a className="bouton" href={`https://github.com/apps/${app}/installations/new`}>Choisir les dépôts</a>}
      </main>
    </>
  );
}
