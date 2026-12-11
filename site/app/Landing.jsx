import Link from "next/link";
import { T } from "../lib/content";
import { PROMPTS } from "../lib/prompts";
import { siteCards, validation, build, reviewState, GITHUB } from "../lib/card";

export default function Landing({ lang }) {
  const t = T[lang];
  const cards = siteCards();
  const main = cards[0];
  const card = main?.card;
  const review = reviewState(card);
  const v = validation();
  const b = build();
  const depth = t.hero.depth[review.depth] || review.depth;
  const ciOk = v.ran && v.errors === 0;

  const states = [
    ...Array(6).fill(card ? "done" : "todo"),
    ciOk ? "done" : "now",
    review.pending ? "now" : "done",
    b.deployed ? "done" : "todo",
  ];
  const extra = [
    ...t.journey.steps.slice(0, 6).map((s) => s[2]),
    !v.ran ? t.journey.ci.none : ciOk ? t.journey.ci.ok(v) : t.journey.ci.ko(v),
    review.pending ? t.journey.review.pending : t.journey.review.done(review, depth),
    b.deployed ? t.journey.deploy.yes : t.journey.deploy.no,
  ];

  return (
    <>
      <header className="top band">
        <Link href={lang === "fr" ? "/" : "/en/"} className="logo">ai-vibes</Link>
        <nav className="scroll">
          {t.nav.map(([h, l]) => <a key={h} href={h}>{l}</a>)}
          <Link href={t.other.href} hrefLang={lang === "fr" ? "en" : "fr"}>{t.other.label}</Link>
        </nav>
      </header>

      <section className="hero">
        <div className="copy band">
          <h1>{t.hero.title}</h1>
          <p className="lead">{t.hero.lead}</p>
          <p className="ctas">
            <a className="btn" href="#preuve">{t.hero.cta[0]}</a>
            <a className="btn ghost" href="#faire">{t.hero.cta[1]}</a>
          </p>
        </div>
        <div className="field">
        <figure className="ticket" aria-label={t.hero.cardLabel}>
          <figcaption>{t.hero.cardLabel}</figcaption>
          {card ? (
            <dl>
              <dt>{t.hero.fields.origin}</dt>
              <dd>{card.origin.type} · {card.origin.model} · {card.origin.tool}</dd>
              <dt>{t.hero.fields.purpose}</dt>
              <dd>{card.purpose}</dd>
              <dt>{t.hero.fields.network}</dt>
              <dd>{card.capabilities.network ? t.hero.yes : t.hero.no}</dd>
              <dt>{t.hero.fields.notChecked}</dt>
              <dd><ul>{card.not_checked.map((n) => <li key={n}>{n}</li>)}</ul></dd>
              <dt>{t.hero.fields.review}</dt>
              <dd className="stamp">
                {review.pending ? `${t.hero.pending} · depth: ${review.depth}` : `${review.by} · ${depth}`}
              </dd>
            </dl>
          ) : <p>{t.proof.noCard}</p>}
          <span className="file">.aivibes/fiches/{main?.file}</span>
        </figure>
        </div>
      </section>

      <section className="manifesto band">
        <h2>{t.manifesto.title}</h2>
        <div className="three">
          {t.manifesto.items.map(([h, p]) => <div key={h}><h3>{h}</h3><p>{p}</p></div>)}
        </div>
      </section>

      <section id="prompts" className="prompts band">
        <h2>{t.prompts.title}</h2>
        <p className="lead">{t.prompts.lead}</p>
        <ol className="chat">
          {PROMPTS.map((m, i) => (
            <li key={i}>
              <time>{m.time}</time>
              <blockquote lang="fr">
                <span className="who">{t.prompts.me}</span>
                {m.text}
              </blockquote>
              <p className="did"><span className="who">{t.prompts.ai}</span>{m.did[lang]}</p>
            </li>
          ))}
        </ol>
        <p className="small note">{t.prompts.note}</p>
      </section>

      <section id="histoire" className="story band">
        <h2>{t.story.title}</h2>
        <p className="lead">{t.story.lead}</p>
        <div className="two">
          {[[t.story.without, t.story.a, "bad"], [t.story.with, t.story.b, "good"]].map(([h, rows, cls]) => (
            <div key={cls} className={`night ${cls}`}>
              <h3>{h}</h3>
              <ol>{rows.map(([time, txt]) => <li key={time}><time>{time}</time><span>{txt}</span></li>)}</ol>
            </div>
          ))}
        </div>
        <p className="small">{t.story.note}</p>
      </section>

      <section className="ideas band">
        <h2>{t.ideas.title}</h2>
        <div className="three">
          {t.ideas.items.map((i) => (
            <article key={i.h}>
              <h3>{i.h}</h3>
              <p>{i.p}</p>
              <pre><code>{i.code}</code></pre>
            </article>
          ))}
        </div>
      </section>

      <section id="parcours" className="journey band">
        <h2>{t.journey.title}</h2>
        <p className="lead">{t.journey.lead}</p>
        <ol className="steps">
          {t.journey.steps.map(([h, p], i) => (
            <li key={h} className={states[i]}>
              <span className="state">{t.journey.states[states[i]]}</span>
              <h3>{h}</h3>
              <p>{p}</p>
              {extra[i] && <p className="real">{extra[i]}</p>}
            </li>
          ))}
        </ol>
      </section>

      <section id="faire" className="todo band">
        <h2>{t.todo.title}</h2>
        <ol className="four">
          {t.todo.steps.map(([h, p]) => <li key={h}><h3>{h}</h3><p>{p}</p></li>)}
        </ol>
        <p className="links">
          {t.todo.links.map(([l, h]) => <a key={h} href={GITHUB + h}>{l}</a>)}
        </p>
      </section>

      <section className="for band">
        <h2>{t.who.title}</h2>
        <div className="three">
          {t.who.items.map(([h, p]) => <div key={h}><h3>{h}</h3><p>{p}</p></div>)}
        </div>
      </section>

      <section id="preuve" className="proof band">
        <h2>{t.proof.title}</h2>
        <p className="lead">{t.proof.lead}</p>
        <div className="two">
          <div>
            <h3>{t.proof.card}</h3>
            {cards.length ? cards.map((c) => (
              <div key={c.file}>
                <pre data-testid="card"><code>{c.raw}</code></pre>
                <a href={`${GITHUB}/blob/main/.aivibes/fiches/${c.file}`}>{t.proof.source}</a>
              </div>
            )) : <p>{t.proof.noCard}</p>}
          </div>
          <div>
            <h3>{t.proof.report}</h3>
            <pre data-testid="report"><code>{v.ran ? v.text : t.proof.noReport}</code></pre>
            {b.sha && <p className="small">{t.proof.commit} <a href={`${GITHUB}/commit/${b.sha}`}>{b.sha}</a></p>}
          </div>
        </div>
      </section>

      <section className="limits band">
        <h2>{t.limits.title}</h2>
        <ul>{t.limits.items.map((l) => <li key={l}>{l}</li>)}</ul>
        <p><a className="btn" href={GITHUB}>{t.limits.cta}</a></p>
      </section>

      <footer className="band small">{t.footer}</footer>
    </>
  );
}
