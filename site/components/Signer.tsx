"use client";
// La page « Signer » : se connecter avec GitHub, voir les fiches qui attendent,
// appuyer sur « J'ai tout lu » ou « J'ai survolé ». Le serveur fait le commit avec
// le compte GitHub de la personne connectée : aucun fichier à éditer.
import { useCallback, useEffect, useState } from "react";

type Card = {
  path: string;
  name: string;
  id?: string;
  purpose?: string;
  criticality: string;
  origin?: string;
  files: string[];
  risks: string[];
  not_checked: string[];
  review: { by?: string; date?: string; depth?: string };
  reason: "pending" | "changed" | null;
  after: { sha: string; message: string }[];
  broken?: boolean;
};
type Pull = { number: number; title: string; url: string; branch: string; sha: string; sameRepo: boolean; cards: Card[] };
type Etat =
  | { k: "chargement" }
  | { k: "deconnecte" }
  | { k: "config" }
  | { k: "erreur"; msg: string }
  | { k: "pret"; login: string; repo: string; pulls: Pull[] };

const ERREURS: Record<string, string> = {
  connexion: "La connexion à GitHub n'a pas abouti. Réessayez.",
  config: "La page n'est pas encore branchée à GitHub (réglages Vercel manquants).",
};

export default function Signer() {
  const [etat, setEtat] = useState<Etat>({ k: "chargement" });
  const [enCours, setEnCours] = useState<string | null>(null);
  const [faits, setFaits] = useState<Record<string, { url: string; oid: string; depth: string }>>({});
  const [msg, setMsg] = useState<string | null>(null);

  const charger = useCallback(async () => {
    setEtat({ k: "chargement" });
    const r = await fetch("/api/fiches/", { cache: "no-store" }).catch(() => null);
    if (!r) return setEtat({ k: "erreur", msg: "Pas de réseau." });
    const d = await r.json().catch(() => ({}));
    if (r.status === 401) return setEtat({ k: "deconnecte" });
    if (r.status === 503) return setEtat({ k: "config" });
    if (!r.ok) return setEtat({ k: "erreur", msg: d.error || "GitHub n'a pas répondu." });
    setEtat({ k: "pret", ...d });
  }, []);

  useEffect(() => {
    const e = new URLSearchParams(window.location.search).get("erreur");
    if (e) setMsg(ERREURS[e] || "Erreur.");
    charger();
  }, [charger]);

  async function signer(pull: Pull, card: Card, depth: "full" | "skimmed") {
    setEnCours(card.path + depth);
    setMsg(null);
    const r = await fetch("/api/signer/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pr: pull.number, path: card.path, depth, sha: pull.sha }),
    }).catch(() => null);
    const d = r ? await r.json().catch(() => ({})) : { error: "Pas de réseau." };
    setEnCours(null);
    if (!r || !r.ok) {
      setMsg(`Pas signé : ${d.error || "erreur"}.`);
      if (r?.status === 409) charger();
      return;
    }
    setFaits((f) => ({ ...f, [card.path]: { url: d.commit.url, oid: d.commit.oid, depth } }));
    // Le commit change la tête de la PR : on relit pour avoir le nouvel état.
    setTimeout(charger, 1500);
  }

  async function deconnexion() {
    await fetch("/api/auth/logout/", { method: "POST" });
    setEtat({ k: "deconnecte" });
  }

  return (
    <main className="signer">
      <header className="signer-tete">
        <a href="/" className="marque-mini">ai-vibes</a>
        {etat.k === "pret" && (
          <button className="lien-discret" onClick={deconnexion}>
            Déconnecter {etat.login}
          </button>
        )}
      </header>
      <h1>Signer une fiche</h1>
      <p className="muet">
        Un bouton par fiche. Le commit de signature est fait avec <strong>votre</strong> compte GitHub, marqué
        Verified par GitHub : c&apos;est ce que le validateur vérifie.
      </p>
      {msg && <p className="alerte" role="alert">{msg}</p>}

      {etat.k === "chargement" && <p className="muet">Chargement…</p>}
      {etat.k === "config" && (
        <p className="alerte">Cette page n&apos;est pas encore branchée à GitHub : il manque les réglages Vercel (voir docs/fr/signer.md).</p>
      )}
      {etat.k === "erreur" && (
        <p className="alerte">
          {etat.msg} <button className="lien-discret" onClick={charger}>Réessayer</button>
        </p>
      )}
      {etat.k === "deconnecte" && (
        <a className="gros-bouton" href="/api/auth/login/">Se connecter avec GitHub</a>
      )}

      {etat.k === "pret" && (
        <>
          {etat.pulls.every((p) => p.cards.every((c) => !c.reason)) && (
            <p className="ok">Rien à signer : toutes les fiches des pull requests ouvertes sont signées.</p>
          )}
          {etat.pulls.map((p) => (
            <section key={p.number} className="pr">
              <h2>
                <a href={p.url}>PR #{p.number}</a> · {p.title}
              </h2>
              {p.cards.map((c) => {
                const fait = faits[c.path];
                return (
                  <article key={c.path} className={`fiche-a-signer ${c.reason ? "attend" : "signee"}`}>
                    <h3>{c.id || c.name}</h3>
                    {c.broken ? (
                      <p className="alerte">Cette fiche ne se lit plus (YAML cassé) : à réparer avant de signer.</p>
                    ) : (
                      <>
                        {c.purpose && <p>{c.purpose}</p>}
                        <p className="muet petit">
                          {c.origin === "ai" ? "Écrite par IA" : c.origin} · {c.criticality} · {c.files.length} fichier(s)
                          {" · "}
                          <a href={`${p.url}/files`}>voir le code</a>
                        </p>
                        {c.risks.length > 0 && (
                          <details>
                            <summary>Risques ({c.risks.length}) et non vérifié ({c.not_checked.length})</summary>
                            <ul>
                              {c.risks.map((r) => <li key={r}>⚠️ {r}</li>)}
                              {c.not_checked.map((r) => <li key={r}>❔ {r}</li>)}
                            </ul>
                          </details>
                        )}
                        {fait ? (
                          <p className="ok">
                            ✓ Signé ({fait.depth === "full" ? "tout lu" : "survolé"}) ·{" "}
                            <a href={fait.url}>commit {fait.oid.slice(0, 7)}</a>
                          </p>
                        ) : !c.reason ? (
                          <p className="ok">✓ Signée par {c.review.by} ({c.review.depth})</p>
                        ) : !p.sameRepo ? (
                          <p className="muet">PR venant d&apos;un fork : à signer sur GitHub.</p>
                        ) : (
                          <>
                            {c.reason === "changed" && (
                              <p className="alerte">
                                Le code a changé après la signature de {c.review.by} ({c.after.length} commit(s)) : relisez, puis signez à nouveau.
                              </p>
                            )}
                            <div className="boutons">
                              <button className="gros-bouton" disabled={!!enCours} onClick={() => signer(p, c, "full")}>
                                {enCours === c.path + "full" ? "Signature…" : "J'ai tout lu"}
                              </button>
                              <button className="gros-bouton second" disabled={!!enCours} onClick={() => signer(p, c, "skimmed")}>
                                {enCours === c.path + "skimmed" ? "Signature…" : "J'ai survolé"}
                              </button>
                            </div>
                          </>
                        )}
                      </>
                    )}
                  </article>
                );
              })}
            </section>
          ))}
          {etat.pulls.length === 0 && <p className="muet">Aucune pull request ouverte avec une fiche.</p>}
        </>
      )}
    </main>
  );
}
