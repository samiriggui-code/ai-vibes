import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import Menu from "./Menu";
import AppEquipe, { type Projet } from "./AppEquipe";
import { T } from "@/lib/app-textes";
import { GITHUB } from "@/lib/card";

// Built by tools/donnees_app.py just before the site.
function exemples(): Projet[] {
  const f = path.join(process.cwd(), "app-donnees.json");
  return existsSync(f) ? JSON.parse(readFileSync(f, "utf8")) : [];
}

export default function PageApp({ lang }: { lang: "fr" | "en" }) {
  const t = T[lang];
  const fr = lang === "fr";
  return (
    <main>
      <Menu lang={lang} autre={fr ? { href: "/en/app/", label: "English" } : { href: "/app/", label: "Français" }} />
      <section className="section page-app">
        <p className="marque">{t.kicker}</p>
        <h1 className="titre-relecteurs">{t.title}</h1>
        <p className="intro">{t.lead}</p>
        <AppEquipe lang={lang} exemples={exemples()} />
        <p className="note" data-testid="prive">{t.privacy}</p>
      </section>
      <section className="section">
        <h2>{t.use.title}</h2>
        <ol className="grille numerotee">{t.use.steps.map(([h, p]) => <li key={h} className="carte"><h3>{h}</h3><p>{p}</p></li>)}</ol>
        <pre className="commande"><code>python ai-vibes/scripts/export_app.py {fr ? "chemin/vers/ton-projet" : "path/to/your-project"} --code --out equipe.json</code></pre>
        <p className="note">{t.use.warn}</p>
        <p className="liens-or"><a href={`${GITHUB}/blob/main/docs/${fr ? "fr/equipe" : "en/team"}.md`}>{t.use.doc} →</a></p>
      </section>
      <footer className="pied"><p>{fr ? "Réalisé par Claude, vérifié avec ai-vibes" : "Made by Claude, checked with ai-vibes"}</p></footer>
    </main>
  );
}
