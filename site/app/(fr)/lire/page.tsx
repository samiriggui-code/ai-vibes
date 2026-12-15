import type { Metadata } from "next";
import Link from "next/link";
import Signature from "@/components/Signature";
import { aSigner } from "@/lib/lecture";
import { GITHUB } from "@/lib/card";

export const metadata: Metadata = {
  title: "Lire et signer — ai-vibes",
  description: "Le code qui attend ta signature. Les boutons s'allument quand tu as parcouru le code.",
};

export default function Lire() {
  const fiches = aSigner();
  const lu = `${GITHUB}/actions/workflows/sign-read.yml`;
  const survole = `${GITHUB}/actions/workflows/sign-skimmed.yml`;
  return (
    <main>
      <nav className="barre">
        <Link href="/" className="marque-mini">ai-vibes</Link>
      </nav>
      <section className="section lecture">
        <p className="marque">LIRE ET SIGNER</p>
        <h1>Le code qui attend ta signature</h1>
        <p className="intro">
          Défile le code. « J&apos;ai survolé » s&apos;allume en bas de la page, « J&apos;ai tout lu » quand chaque
          fichier est resté assez longtemps à l&apos;écran. Le défilement ne prouve pas que tu as compris :
          c&apos;est ta responsabilité de dev. GitHub, lui, prouve que c&apos;est toi qui signes.
        </p>
        {fiches.length === 0 && (
          <p className="note" data-testid="rien">Rien à signer dans cette version : toutes les fiches sont signées.</p>
        )}
        {fiches.map((f) => (
          <article key={f.file} className="fiche-lecture">
            <h2><code>{f.id}</code></h2>
            <p>{f.purpose}</p>
            {f.files.map((x) => (
              <figure key={x.path} className="extrait" data-lignes={x.lines.length || 1}>
                <figcaption>
                  <code>{x.path}</code>
                  <a href={`${GITHUB}/blob/main/${x.path}`}>GitHub →</a>
                </figcaption>
                {x.lines.length > 0
                  ? <pre><code>{x.lines.map((l, i) => <span key={i} className="ligne"><i>{i + 1}</i>{l + "\n"}</span>)}</code></pre>
                  : <p className="note">{x.binaire ? "Fichier binaire (image…) : ouvre-le sur GitHub." : x.tropGros ? "Fichier trop gros pour cette page : ouvre-le sur GitHub." : "Fichier absent de cette version."}</p>}
                {x.coupe && <p className="note">… la suite sur GitHub.</p>}
              </figure>
            ))}
          </article>
        ))}
        <div id="fin-lecture" />
        {fiches.length > 0 && <Signature lu={lu} survole={survole} />}
      </section>
    </main>
  );
}
