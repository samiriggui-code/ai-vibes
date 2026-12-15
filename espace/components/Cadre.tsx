"use client";
import { useEffect, useState } from "react";

type Vue = { id: string; nom: string; href: string; nb: number };
const ICONES: Record<string, string> = {
  "": "M4 13h6V4H4zM14 20h6V4h-6zM4 20h6v-3H4z", file: "M9 6h11M9 12h11M9 18h11M4 6l1 1 2-2M4 12l1 1 2-2M4 18l1 1 2-2", controles: "M12 3l8 3v6c0 5-3.5 8-8 9-4.500-1-8-4-8-9V6zM9 12l2 2 4-4",
  code: "M8 7l-5 5 5 5M16 7l5 5-5 5", equipe: "M9 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM2.500 20c.5-4 3-6 6.500-6s6 2 6.500 6M16 4.500a3.500 3.500 0 0 1 0 6M18 14.500c2 .8 3.200 2.700 3.500 5.500",
};
// Under the icons when the menu is folded, and on a phone.
const COURTS: Record<string, string> = { "": "Accueil", file: "À signer", controles: "Contrôles", code: "Code", equipe: "Équipe" };
const Icone = ({ d, c }: { d: string; c?: string }) => <svg viewBox="0 0 24 24" aria-hidden className={c}><path d={d} /></svg>;
// The choice stays in this browser. Storage can be refused (private mode): the page still works.
const garder = (cle: string, v: string) => { try { localStorage.setItem(cle, v); } catch {} };

export function Cadre({ vues, vue, projet, login, entrer, children }: { vues: Vue[]; vue: string; projet: string; login: string; entrer?: string; children: React.ReactNode }) {
  const [ouvert, setOuvert] = useState(false);
  useEffect(() => {
    const f = (e: KeyboardEvent) => { if (e.key === "Escape") setOuvert(false); };
    addEventListener("keydown", f); return () => removeEventListener("keydown", f);
  }, []);
  // On a phone the menu opens over the page; on a wide screen it folds and stays so.
  const replier = () => { if (matchMedia("(max-width:860px)").matches) return setOuvert(!ouvert); const r = document.documentElement; const v = r.dataset.menu === "replie" ? "" : "replie"; r.dataset.menu = v; garder("av-menu", v); };
  const theme = () => { const r = document.documentElement; const v = r.dataset.theme === "light" ? "dark" : "light"; r.dataset.theme = v; garder("av-theme", v); };
  const marque = <a className="marque" href="/"><i>a</i>i<span>-vibes</span></a>;
  return (
    <div className={`espace ${ouvert ? "ouvert" : ""}`}>
      <button className="voile" aria-label="Fermer le menu" onClick={() => setOuvert(false)} />
      <aside className="cote" id="cote">
        {marque}<p className="projet">{projet}</p>
        <nav aria-label="Écrans">{vues.map((v) => <a key={v.id} className="vue" href={v.href} title={v.nom} aria-current={v.id === vue ? "page" : undefined}><Icone d={ICONES[v.id]} /><span className="mot">{v.nom}</span><span className="court">{COURTS[v.id]}</span>{v.nb > 0 && <span className="nb">{v.nb}</span>}</a>)}</nav>
        <div className="bas">
          {!login && entrer && <a className="vue" href={entrer} title="Se connecter"><Icone d="M10 4h9v16h-9M3 12h11M10 8l4 4-4 4" /><span className="mot">Se connecter</span><span className="court">Entrer</span></a>}
          <a className="vue" href="https://ai-vibes-virid.vercel.app/" title="Le site ai-vibes"><Icone d="M4 11l8-7 8 7M6 9.500V20h12V9.500M10 20v-6h4v6" /><span className="mot">Le site</span><span className="court">Le site</span></a>
          <button className="outil" onClick={theme} title="Clair ou sombre"><Icone c="soleil" d="M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.500 1.500M17.500 17.500L19 19M5 19l1.500-1.500M17.500 6.500L19 5" /><Icone c="lune" d="M20 14A8 8 0 1 1 10 4a6.500 6.500 0 0 0 10 10z" /><span className="mot">Clair / sombre</span><span className="court">Thème</span></button>
          <button className="outil replier" onClick={replier} title="Replier ou ouvrir le menu" aria-expanded={ouvert || undefined}><Icone c="fleche" d="M14 6l-6 6 6 6M20 4v16" /><span className="mot">Replier</span><span className="court">Ouvrir</span></button>
          {login && <form action="/auth/sortie" method="post"><button className="outil" title={`Sortir (${login})`}><Icone d="M14 4H5v16h9M21 12H10M17 8l4 4-4 4" /><span className="mot">Sortir ({login})</span><span className="court">Sortir</span></button></form>}
        </div>
      </aside>
      <main className="contenu">{children}</main>
    </div>
  );
}
