import Flux from "./Flux";
import Video from "./Video";
import Menu from "./Menu";
import { T } from "@/lib/content";
import { extrait, taille, cas } from "@/lib/repo";
import { siteCards, validation, build, reviewState, GITHUB } from "@/lib/card";

type Lang = "fr" | "en";
type Etat = "ok" | "warn" | "todo";

// État d'un contrôle noté à la main dans le champ `checks` de la fiche.
// Only an explicit success counts as done: "failed", "error"... are shown as problems.
const etatCheck = (v?: string): Etat =>
  !v || /^(not|pending|todo|en attente)/i.test(v) ? "todo"
  : /^(fail|error|ko|broken|échec|échoué|refus)/i.test(v) ? "warn"
  : "ok";

type Ext = { file: string; start: number; end: number; lines: string[] };

// A real excerpt of a repository file, with its line numbers and a link to it.
function Extrait({ x, t, gitRef }: { x: Ext; t: any; gitRef: string }) {
  return (
    <figure className="extrait">
      <figcaption>
        <code>{x.file}</code>
        <a href={`${GITHUB}/blob/${gitRef}/${x.file}#L${x.start}-L${x.end}`}>{t.validator.lines} {x.start}–{x.end} →</a>
      </figcaption>
      <pre><code>{x.lines.map((l, i) => <span key={i} className="ligne"><i>{x.start + i}</i>{l + "\n"}</span>)}</code></pre>
    </figure>
  );
}

export default function Landing({ lang }: { lang: Lang }) {
  const t = T[lang];
  const cards = siteCards();
  const main = cards[0];
  const card = main?.card;
  const review = reviewState(card);
  const v = validation();
  const b = build();
  const depth = (t.hero.depth as Record<string, string>)[review.depth] || review.depth;
  // The page's report runs with --allow-pending-review: pending reviews are warnings
  // here but errors in the strict CI check, so only a report with no warning is "done".
  const ciOk = v.ran && v.errors === 0 && v.warnings === 0;
  const ciTexte = !v.ran ? t.checks.noReport : v.errors ? t.method.ci.ko(v) : t.method.ci.ok(v) + (v.warnings ? " " + t.method.ci.permissive : "");
  const checks: Record<string, string> = card?.checks || {};
  const origine = card ? `${card.origin.type} · ${card.origin.model} · ${card.origin.tool}` : "";
  const reponses: Record<string, string> = card ? { origin: origine, why: card.why, how: card.how, purpose: card.purpose } : {};
  const niveau = review.pending ? "none" : review.depth;

  const tableau: [string, Etat, string | undefined][] = [
    ["validator", v.ran ? (ciOk ? "ok" : "warn") : "todo", ciTexte],
    ["tests", etatCheck(checks.tests), checks.tests],
    ["ai_review", etatCheck(checks.ai_review), checks.ai_review],
    ["coderabbit", etatCheck(checks.coderabbit), checks.coderabbit],
    ["vercel", b.deployed ? "ok" : etatCheck(checks.vercel), b.deployed ? t.method.deploy.yes : checks.vercel],
    ["review", review.pending ? "todo" : "ok", review.pending ? t.checks.reviewPending : t.method.review.done(review, depth)],
  ];

  const etapes = [
    ...Array(6).fill(card ? "done" : "todo"),
    ciOk ? "done" : "now",
    review.pending ? "now" : "done",
    b.deployed ? "done" : "todo",
  ] as ("done" | "now" | "todo")[];
  const reel = [
    ...t.method.steps.slice(0, 6).map((s: string[]) => s[2]),
    !v.ran ? t.method.ci.none : ciTexte,
    review.pending ? t.method.review.pending : t.method.review.done(review, depth),
    b.deployed ? t.method.deploy.yes : t.method.deploy.no,
  ];
  const rows = t.checks.rows as Record<string, string[]>;
  const [titre, accent] = t.hero.title.split(/(?<=\.) /);
  const cardPath = `.aivibes/fiches/${main?.file}`;
  // The card excerpts only exist when a card covers the site; the others must always resolve.
  const extraits = [
    [extrait("AGENTS.md", "## Every change gets a card", "never fill them yourself")],
    main ? [extrait(cardPath, "^origin:", "^purpose:"), extrait(cardPath, "^capabilities:", "shell:")] : [],
    [extrait(".github/workflows/site.yml", "# Strict", "validate_fiches.py")],
    [extrait("scripts/aivibes/builtin.py", "NETWORK_PATTERNS = [", "]"), extrait("scripts/aivibes/builtin.py", '@rule("builtin/network-underdeclared"', "code runs commands")],
    [extrait("scripts/aivibes/engine.py", "if base:", "not covered by any card"), extrait("scripts/aivibes/engine.py", "def changed_files", "return [f")],
    [extrait("scripts/aivibes/builtin.py", '@rule("builtin/pending-review"', "validated without reading")],
    [extrait("scripts/aivibes/proofs.py", "def approval_solo", 'return Proof(f"approval:{name}", "ok"'),
     extrait("scripts/aivibes/engine.py", "# A signature is worth what was read", "later = commits_after")],
  ];
  const signature = main ? extrait(cardPath, "^review:", "depth:") : null;
  const ref = b.ref;
  const lesCas = cas() as { key: string; code: string; card: string | null; command: string; output: string; exit: number }[];

  return (
    <main>
      <Menu lang={lang} accueil autre={t.other} />

      <header className="heros">
        <Flux />
        <div className="heros-contenu">
          <Video lang={lang} titre={t.hero.video} />
          <p className="marque">AI-VIBES</p>
          <h1>{titre} <em>{accent}</em></h1>
          <p className="sous-titre">{t.hero.lead}</p>
          <p className="preuve-ligne">{t.hero.proof}</p>
          <div className="boutons">
            <a href="https://ai-vibes-espace.vercel.app/" className="bouton">{t.hero.app}</a>
            <a href="#verifications" className="bouton fantome">{t.hero.cta[0]}</a>
            <a href="#adopter" className="bouton fantome">{t.hero.cta[1]}</a>
          </div>
          <ul className="puces" aria-label={t.checks.title}>
            {tableau.map(([k, s]) => <li key={k} className={s}><i />{rows[k][0]}</li>)}
          </ul>
        </div>
        <span className="defile" aria-hidden="true">↓</span>
      </header>

      <section className="section">
        <h2>{t.hero.cardLabel}</h2>
        <figure className="ticket">
          <figcaption><code>.aivibes/fiches/{main?.file}</code></figcaption>
          {card ? (
            <dl>
              <dt>{t.hero.fields.origin}</dt><dd>{origine}</dd>
              <dt>{t.hero.fields.purpose}</dt><dd>{card.purpose}</dd>
              <dt>{t.hero.fields.network}</dt><dd>{card.capabilities.network ? t.hero.yes : t.hero.no}</dd>
              <dt>{t.hero.fields.notChecked}</dt>
              <dd><ul>{card.not_checked.map((n: string) => <li key={n}>{n}</li>)}</ul></dd>
              <dt>{t.hero.fields.review}</dt>
              <dd><span className="tampon">{review.pending ? `${t.hero.pending} · depth: ${review.depth}` : `${review.by} · ${depth}`}</span></dd>
            </dl>
          ) : <p>{t.proof.noCard}</p>}
        </figure>
      </section>

      <section id="comparaison" className="section large">
        <h2>{t.compare.title}</h2>
        <p className="intro">{t.compare.lead}</p>
        <div className="duel">
          <div className="colonne brut">
            <h3>{t.compare.classic}</h3>
            <ul>{t.compare.rows.map(([k, a]: string[]) => <li key={k}><span>{k}</span>{a}</li>)}</ul>
          </div>
          <div className="colonne methode">
            <h3>{t.compare.method}</h3>
            <ul>{t.compare.rows.map(([k, , c]: string[]) => <li key={k}><span>{k}</span>{c}</li>)}</ul>
          </div>
        </div>
      </section>

      <section className="section">
        <h2>{t.questions.title}</h2>
        <p className="intro">{t.questions.lead}</p>
        <div className="grille">
          {t.questions.items.map(([q, f]: string[]) => (
            <article key={f} className="carte"><h3>{q}</h3><p>{reponses[f]}</p><code>{f}</code></article>
          ))}
        </div>
        <h3 className="sous-titre-section">{t.questions.tiersTitle}</h3>
        <ol className="paliers">
          {t.questions.tiers.map(([k, h, p]: string[]) => (
            <li key={k} className={`${k}${k === niveau ? " ici" : ""}`}>
              {k === niveau && <span className="drapeau">{t.questions.here}</span>}
              <code>review.depth: {k}</code>
              <h4>{h}</h4>
              <p>{p}</p>
            </li>
          ))}
        </ol>
        <p className="citation">{t.questions.quote}</p>
      </section>

      <section id="verifications" className="section">
        <h2>{t.checks.title}</h2>
        <p className="intro">{t.checks.lead}</p>
        <ul className="controles">
          {tableau.map(([k, s, detail]) => (
            <li key={k} className={s}>
              <span className={`pastille ${s}`}>{(t.checks.state as Record<string, string>)[s]}</span>
              <div>
                <h3>{rows[k][0]}</h3>
                <p>{rows[k][1]}</p>
                {detail && <p className="detail">{detail}</p>}
              </div>
            </li>
          ))}
        </ul>
      </section>

      <section id="methode" className="section large">
        <h2>{t.method.title}</h2>
        <p className="intro">{t.method.lead}</p>
        <ol className="etapes">
          {t.method.steps.map(([h, p]: string[], i: number) => (
            <li key={h} className={etapes[i]}>
              <span className="num">{i + 1}</span>
              <h3>{h}</h3>
              <span className="etat-etape">{(t.method.states as Record<string, string>)[etapes[i]]}</span>
              <p>{p}</p>
              {reel[i] && <p className="reel">{reel[i]}</p>}
            </li>
          ))}
        </ol>
      </section>

      <section id="depot" className="section">
        <h2>{t.repo.title}</h2>
        <p className="intro">{t.repo.lead}</p>
        <ul className="arbo">
          {t.repo.items.map(([f, d]: string[]) => {
            const n = taille(f);
            return (
              <li key={f}>
                <a href={`${GITHUB}/${n?.dir ? "tree" : "blob"}/${ref}/${f.replace(/\/$/, "")}`}><code>{f}</code></a>
                {n && <span className="compte">{n.n} {n.dir ? t.repo.entries : t.repo.lines}</span>}
                <p>{d}</p>
              </li>
            );
          })}
        </ul>
      </section>

      <section id="validateur" className="section large">
        <h2>{t.validator.title}</h2>
        <p className="intro">{t.validator.lead}</p>
        <ol className="mecanisme">
          {t.validator.steps.map(([h, p]: string[], i: number) => (
            <li key={h}>
              <div className="explication">
                <span className="num">{i + 1}</span>
                <h3>{h}</h3>
                <p>{p}</p>
              </div>
              <div className="extraits">
                {extraits[i].map((x) => <Extrait key={x.file + x.start} x={x} t={t} gitRef={ref} />)}
              </div>
            </li>
          ))}
        </ol>
        {signature && <>
          <p className="intro">{t.validator.cardLead}</p>
          <Extrait x={signature} t={t} gitRef={ref} />
        </>}

        <h3 className="sous-titre-section" id="cas">{t.validator.cases.title}</h3>
        <p className="intro">{t.validator.cases.lead}</p>
        {lesCas.length ? (
          <div className="cas">
            {lesCas.map((c) => {
              const [h, p] = (t.validator.cases.items as Record<string, string[]>)[c.key];
              return (
                <article key={c.key} className={`un-cas ${c.exit === 0 ? "oui" : "non"}`}>
                  <h4>{h}</h4>
                  <p>{p}</p>
                  <details>
                    <summary>{t.validator.cases.code} · {t.validator.cases.card}</summary>
                    <pre><code>{c.code}</code></pre>
                    <pre><code>{c.card || t.validator.cases.noCard}</code></pre>
                  </details>
                  <pre className="terminal" data-testid="cas"><code><span className="invite">$ {c.command}</span>{"\n" + c.output}</code></pre>
                  <p className="sortie">{t.validator.cases.exit(c.exit)}</p>
                </article>
              );
            })}
          </div>
        ) : <p className="note">{t.validator.cases.none}</p>}
      </section>

      <section id="github" className="section large">
        <h2>{t.github.title}</h2>
        <p className="intro">{t.github.lead}</p>
        <div className="captures">
          {t.github.shots.map(([f, h, p]: string[]) => (
            <figure key={f} className="capture">
              <a href={`/github/${f}`}><img src={`/github/${f}`} alt={h} loading="lazy" /></a>
              <figcaption><h3>{h}</h3><p>{p}</p></figcaption>
            </figure>
          ))}
        </div>
      </section>

      <section id="signer" className="section large">
        <h2>{t.signer.title}</h2>
        <p className="intro">{t.signer.lead}</p>
        <div className="captures">
          <figure className="capture">
            <a href={`/github/${t.signer.shot[0]}`}><img src={`/github/${t.signer.shot[0]}`} alt={t.signer.title} loading="lazy" /></a>
            <figcaption><p>{t.signer.shot[1]}</p></figcaption>
          </figure>
          <ol className="grille numerotee">
            {t.signer.steps.map(([h, p]: string[]) => <li key={h} className="carte"><h3>{h}</h3><p>{p}</p></li>)}
          </ol>
        </div>
        <h3 className="sous-titre-section">{t.signer.thousandsTitle}</h3>
        <p className="intro">{t.signer.thousands}</p>
        <p className="note">{t.signer.honest}</p>
      </section>

      <section className="section">
        <h2>{t.tools.title}</h2>
        <p className="intro">{t.tools.lead}</p>
        <div className="grille">
          {t.tools.items.map(([h, a, plus]: string[]) => (
            <article key={h} className="carte"><h3>{h}</h3><p>{a}</p><p className="plus">{plus}</p></article>
          ))}
        </div>
      </section>

      <section className="section large" data-testid="bloc-relecteurs">
        <h2>{t.reviewers.title}</h2>
        <p className="intro">{t.reviewers.lead}</p>
        <div className="boutons">
          <a className="bouton" href={`${t.reviewers.href}#equipe`}>{t.reviewers.cta[0]}</a>
          <a className="bouton fantome" href={`${t.reviewers.href}#developpeur`}>{t.reviewers.cta[1]}</a>
        </div>
      </section>

      <section id="adopter" className="section">
        <h2>{t.adopt.title}</h2>
        <ol className="grille numerotee">
          {t.adopt.steps.map(([h, p]: string[]) => <li key={h} className="carte"><h3>{h}</h3><p>{p}</p></li>)}
        </ol>
        <p className="liens-or">{t.adopt.links.map(([l, h]: string[]) => <a key={h} href={GITHUB + h}>{l} →</a>)}</p>
        <h3 className="sous-titre-section">{t.adopt.contribTitle}</h3>
        <ul className="contrib">{t.adopt.contrib.map((c: string) => <li key={c}>{c}</li>)}</ul>
      </section>

      <section id="fiche" className="section large">
        <h2>{t.proof.title}</h2>
        <p className="intro">{t.proof.lead}</p>
        <div className="deux">
          <div>
            <h3>{t.proof.card}</h3>
            {cards.length ? cards.map((c) => (
              <div key={c.file}>
                <pre data-testid="card"><code>{c.raw}</code></pre>
                <a className="lien-or" href={`${GITHUB}/blob/${ref}/.aivibes/fiches/${c.file}`}>{t.proof.source} →</a>
              </div>
            )) : <p>{t.proof.noCard}</p>}
          </div>
          <div>
            <h3>{t.proof.report}</h3>
            <pre data-testid="report"><code>{v.ran ? v.text : t.proof.noReport}</code></pre>
            {b.sha && <p className="note">{t.proof.commit} <a href={`${GITHUB}/commit/${b.sha}`}>{b.sha}</a></p>}
          </div>
        </div>
      </section>

      <section className="section">
        <h2>{t.limits.title}</h2>
        <ul className="limites">{t.limits.items.map((l: string) => <li key={l}>{l}</li>)}</ul>
        <a className="bouton" href={GITHUB}>{t.limits.cta}</a>
      </section>

      <footer className="pied">
        <p>{lang === "fr" ? "Réalisé par Claude, vérifié avec ai-vibes" : "Made by Claude, checked with ai-vibes"}</p>
        <p className="petit">{t.footer}</p>
      </footer>
    </main>
  );
}
