"use client";
// The team app: what waits for a human, for whom, and why. Everything it shows comes from
// one file made by scripts/export_app.py (two examples are built in). A file opened by the
// visitor is read here, in the browser: nothing is sent, nothing is stored.
import { useMemo, useRef, useState } from "react";
import { T } from "@/lib/app-textes";

type Lang = "fr" | "en";
type Place = { id: string; level: number; reason: string; candidates: string[]; signed_by: string };
type Fichier = { path: string; lines?: string[]; cut?: boolean; skipped?: string };
type Fiche = {
  file: string; id: string; broken: boolean; findings: { severity: string; message: string }[];
  purpose: string; why: string; origin: string; criticality: string; capabilities: Record<string, unknown>;
  risks: string[]; not_checked: string[]; files: string[]; signed_by: { login: string; depth: string }[];
  level: { required: number; reached: number }; seats: Place[];
  waiting: { state: string; people: string[]; anyone: boolean; blocked: boolean }; code: Fichier[];
};
export type Projet = {
  format: string; version: number; name: string; repo: string; pull: string; cards: Fiche[];
  team: { on: boolean; members: { login: string; specialties: string[]; external: boolean }[];
    territories: { name: string; paths: string[]; owners: string[]; criticality?: string }[];
    specialties: Record<string, { paths?: string[]; capabilities?: string[] }> };
};

const attend = (f: Fiche) => f.broken || f.waiting.state === "waiting";
const signe = (f: Fiche, moi: string) => !f.broken && f.signed_by.some((s) => s.login === moi);
const pourMoi = (f: Fiche, moi: string) =>
  attend(f) && !f.broken && !signe(f, moi) && (f.waiting.people.includes(moi) || f.waiting.anyone);
// Cards that name me first, then the ones that need the highest level, then the oldest.
const ordre = (moi: string) => (a: Fiche, b: Fiche) =>
  Number(!b.broken && b.waiting.people.includes(moi)) - Number(!a.broken && a.waiting.people.includes(moi)) ||
  (b.level?.required ?? 9) - (a.level?.required ?? 9) || a.id.localeCompare(b.id);

// Links are only built from a plain owner/name and a number, whatever the file says.
const lienDepot = (p: Projet) => (/^[\w.-]+\/[\w.-]+$/.test(p.repo) ? `https://github.com/${p.repo}` : "");
const lienSigner = (p: Projet) => lienDepot(p) && `${lienDepot(p)}/pull${/^\d+$/.test(p.pull) ? `/${p.pull}` : "s"}`;

function lire(texte: string): Projet | null {
  try {
    const d = JSON.parse(texte);
    const ok = d?.format === "ai-vibes-app" && d.version === 1 && Array.isArray(d.cards) && typeof d.name === "string"
      && Array.isArray(d.team?.members) && d.team.members.every((m: any) => typeof m?.login === "string" && Array.isArray(m.specialties))
      && Array.isArray(d.team.territories) && d.team.territories.every((x: any) => Array.isArray(x?.paths) && Array.isArray(x.owners))
      && d.team.specialties && typeof d.team.specialties === "object"
      && d.cards.every((c: Fiche) => typeof c?.id === "string" && Array.isArray(c.findings)
        && (c.broken || (Array.isArray(c.seats) && Array.isArray(c.files) && Array.isArray(c.code) && Array.isArray(c.signed_by)
          && Array.isArray(c.risks) && Array.isArray(c.not_checked) && Array.isArray(c.waiting?.people) && c.level)));
    return ok ? d : null;
  } catch { return null; }
}

// Only the steps this card needs: a card with a specialist but no owner has no step 2.
function Echelle({ f, noms }: { f: Fiche; noms: string[] }) {
  const sieges = (i: number) => f.seats.filter((s) => s.level === i);
  const atteint = (i: number) => i === 0 || (i === 1 ? f.signed_by.length > 0 : sieges(i).every((s) => s.signed_by));
  return (
    <ol className="echelle" aria-label={`${f.level.reached} / ${f.level.required}`}>
      {noms.map((n, i) => (i < 2 || sieges(i).length > 0) && (
        <li key={n} className={atteint(i) ? "atteint" : "manque"}><b>{i}</b><span>{n}</span></li>
      ))}
    </ol>
  );
}

export default function AppEquipe({ lang, exemples }: { lang: Lang; exemples: Projet[] }) {
  const t = T[lang];
  const [projets, setProjets] = useState(exemples);
  const [n, setN] = useState(0);
  const [moi, setMoi] = useState("");
  const [vue, setVue] = useState<"file" | "signees" | "equipe">("file");
  const [choix, setChoix] = useState("");
  const [erreur, setErreur] = useState("");
  const [copie, setCopie] = useState(false);
  const detail = useRef<HTMLDivElement>(null);
  const p = projets[n];

  const fiches = useMemo(() => {
    if (!p) return [];
    if (vue === "signees") return p.cards.filter((f) => !attend(f)).reverse();
    return p.cards.filter((f) => attend(f) && (!moi || pourMoi(f, moi))).sort(ordre(moi));
  }, [p, vue, moi]);
  const f = fiches.find((x) => x.file === choix) || null;

  const changer = (i: number) => { setN(i); setMoi(""); setChoix(""); setVue("file"); };
  const montrer = (file: string) => {
    setChoix(file); setCopie(false);
    // On a phone the card replaces the list, so go to its top; beside the list, stay put.
    requestAnimationFrame(() => detail.current?.focus({ preventScroll: window.matchMedia("(min-width: 861px)").matches }));
  };
  async function ouvrir(file?: File) {
    if (!file) return;
    const d = file.size < 30_000_000 ? lire(await file.text()) : null;
    if (!d) return setErreur(t.open.bad);
    setErreur("");
    setProjets([...exemples, d]);
    changer(exemples.length);
  }
  async function copier() {
    try { await navigator.clipboard.writeText(t.sign.words[0]); setCopie(true); } catch { setCopie(false); }
  }

  if (!p) return <p className="note">{t.empty.noData}</p>;
  const total = p.cards.filter(attend).length;
  const place = (s: Place) => {
    const [genre, nom] = [s.id.split(":")[0], s.id.split(":").slice(1).join(":")];
    return genre === "owner" ? t.card.owner(nom) : genre === "specialty" ? t.card.specialty(nom) : t.card.two;
  };
  const qui = (c: Fiche) => c.broken ? t.card.broken : c.waiting.blocked ? t.card.blocked
    : [...c.waiting.people, ...(c.waiting.anyone ? [c.signed_by.length ? t.card.another : t.card.anyone] : [])].join(t.card.or);

  return (
    <div className="appli" data-testid="appli">
      <div className="appli-barre">
        <div className="choix" role="group" aria-label={t.project}>
          {projets.map((x, i) => (
            <button type="button" key={i} aria-pressed={i === n} onClick={() => changer(i)}>
              {i === 0 ? t.demo : i < exemples.length ? t.here : x.name}
            </button>
          ))}
          <label className="ouvrir">{t.open.cta}
            <input type="file" accept=".json,application/json" onChange={(e) => { ouvrir(e.target.files?.[0]); e.target.value = ""; }} />
          </label>
        </div>
        {p.team.on && (
          <label className="moi">{t.me}{" "}
            <select value={moi} onChange={(e) => { setMoi(e.target.value); setChoix(""); setVue("file"); }}>
              <option value="">{t.everyone}</option>
              {p.team.members.map((m) => <option key={m.login}>{m.login}</option>)}
            </select>
          </label>
        )}
      </div>
      {erreur && <p className="alerte" role="alert">{erreur}</p>}

      <div className="onglets" role="group" aria-label={t.views}>
        {([["file", `${t.tabs.queue} (${moi ? p.cards.filter((c) => pourMoi(c, moi)).length : total})`],
          ["signees", `${t.tabs.signed} (${p.cards.length - total})`], ["equipe", t.tabs.team]] as const).map(([k, l]) => (
          <button type="button" key={k} aria-pressed={vue === k} onClick={() => { setVue(k); setChoix(""); }}>{l}</button>
        ))}
      </div>

      {vue === "equipe" ? (
        p.team.on ? (
          <div className="equipe">
            <section><h3>{t.team.members}</h3><ul>
              {p.team.members.map((m) => {
                const charge = p.cards.filter((c) => !c.broken && attend(c) && !signe(c, m.login) && c.waiting.people.includes(m.login)).length;
                return <li key={m.login}><b>{m.login}</b>{m.external && <em>{t.team.external}</em>}<p>{m.specialties.join(", ") || "—"}</p>
                  <span className={`pastille ${charge ? "warn" : "ok"}`}>{t.team.load(charge)}</span></li>;
              })}
            </ul></section>
            <section><h3>{t.team.territories}</h3><ul>
              {p.team.territories.map((x) => <li key={x.name}><b>{x.name}</b>{x.criticality === "critical" && <em>{t.team.critical}</em>}
                <p>{t.team.owners} {x.owners.join(", ")}</p><code>{x.paths.join("  ")}</code></li>)}
            </ul></section>
            <section><h3>{t.team.specialties}</h3><ul>
              {Object.entries(p.team.specialties).map(([k, x]) => <li key={k}><b>{k}</b>
                <p>{t.team.watches} {(x.capabilities || []).join(", ") || "—"}</p><code>{(x.paths || []).join("  ")}</code></li>)}
            </ul></section>
          </div>
        ) : <div className="vide"><p>{t.team.off}</p></div>
      ) : (
        <div className={`panneaux${f ? " lecture-ouverte" : ""}`}>
          <ul className="file">
            {fiches.map((c) => (
              <li key={c.file}>
                <button type="button" aria-pressed={c.file === choix} onClick={() => montrer(c.file)}>
                  <span className={`niveau n${c.broken ? "x" : c.level.required}`}>{c.broken ? "!" : c.level.required}</span>
                  <span className="resume"><b>{c.broken ? c.id : c.purpose}</b>
                    <small>{attend(c) ? `${t.card.waitsFor} ${qui(c)}` : `${t.card.signedBy} ${c.signed_by.map((s) => s.login).join(", ")}`}</small></span>
                </button>
              </li>
            ))}
            {!fiches.length && <li className="vide">{moi ? t.empty.me(moi) : t.empty.queue}</li>}
          </ul>

          <div className="detail" ref={detail} tabIndex={-1}>
            {!f ? <p className="vide">{t.card.pick}</p> : (
              <>
                <button type="button" className="retour" onClick={() => setChoix("")}>← {t.card.back}</button>
                <code>{f.id}</code>
                <h2>{f.broken ? t.card.brokenTitle : f.purpose}</h2>
                {f.findings.length > 0 && <ul className="constats">{f.findings.map((x, i) => <li key={i} className={x.severity}>{x.message}</li>)}</ul>}
                {!f.broken && <>
                  {f.why && <p className="pourquoi">{f.why}</p>}
                  <p className="etiquettes">
                    <span>{t.origin[f.origin as keyof typeof t.origin] || f.origin}</span>
                    {f.criticality === "critical" && <span className="crit">{t.team.critical}</span>}
                    {Object.entries(f.capabilities).filter(([, v]) => v && v !== "none" && !(Array.isArray(v) && !v.length))
                      .map(([k, v]) => <span key={k}>{k}{typeof v === "string" ? ` : ${v}` : ""}</span>)}
                  </p>

                  <h3>{t.card.level}</h3>
                  <Echelle f={f} noms={t.levels} />
                  <ul className="places">
                    {f.signed_by.map((s) => <li key={s.login} className="ok">✓ {s.login}, {t.depth[s.depth as keyof typeof t.depth] || s.depth}</li>)}
                    {f.seats.filter((s) => !s.signed_by).map((s) => <li key={s.id}>○ {place(s)}{s.candidates.length > 0 && <b> → {s.candidates.join(", ")}</b>}</li>)}
                    {!f.seats.length && attend(f) && <li>○ {t.card.one}</li>}
                  </ul>
                  {f.waiting.blocked && <p className="alerte">{t.card.blockedWhy}</p>}

                  <div className="deux-listes">
                    <section><h3>{t.card.notChecked}</h3><ul>{f.not_checked.map((x) => <li key={x}>{x}</li>)}{!f.not_checked.length && <li>{t.card.nothing}</li>}</ul></section>
                    <section><h3>{t.card.risks}</h3><ul>{f.risks.map((x) => <li key={x}>{x}</li>)}{!f.risks.length && <li>{t.card.nothing}</li>}</ul></section>
                  </div>

                  <h3>{t.card.files} ({f.files.length})</h3>
                  {f.code.length ? f.code.map((c) => (
                    <details key={c.path} className="extrait">
                      <summary><code>{c.path}</code></summary>
                      {c.lines ? <pre><code>{c.lines.map((l, i) => <span key={i} className="ligne"><i>{i + 1}</i>{l + "\n"}</span>)}</code></pre>
                        : <p className="note">{t.skipped[c.skipped as keyof typeof t.skipped] || t.skipped.absent}</p>}
                      {c.cut && <p className="note">{t.card.cut}</p>}
                    </details>
                  )) : <ul className="fichiers">{f.files.map((x) => <li key={x}>{lienDepot(p)
                    ? <a href={`${lienDepot(p)}/blob/HEAD/${x.split("/").map(encodeURIComponent).join("/")}`}><code>{x}</code></a> : <code>{x}</code>}</li>)}</ul>}

                  {attend(f) && !f.waiting.blocked && (
                    <div className="signer-ici">
                      <h3>{t.sign.title}</h3>
                      <p>{t.sign.how}</p>
                      <div className="boutons gauche">
                        {lienSigner(p) ? <a className="bouton" href={lienSigner(p)}>{t.sign.go}</a> : <span className="note">{t.sign.demo}</span>}
                        <button type="button" className="bouton fantome" onClick={copier}>{copie ? t.sign.copied : t.sign.copy}</button>
                      </div>
                      <p className="note">{t.sign.honest}</p>
                    </div>
                  )}
                </>}
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
