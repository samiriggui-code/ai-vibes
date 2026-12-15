"use client";
// The site menu: two groups that open, then direct links. On a phone, everything
// sits behind one "Menu" button. Every link is in the HTML at build time; this
// component only opens and closes. It stores nothing and loads nothing.
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { T } from "@/lib/content";

type Lang = "fr" | "en";

// `accueil`: true on the landing page, where section links stay on the page.
export default function Menu({ lang, accueil = false, autre }: { lang: Lang; accueil?: boolean; autre: { href: string; label: string } }) {
  const t = T[lang].menu;
  const home = lang === "fr" ? "/" : "/en/";
  const [tiroir, setTiroir] = useState(false);
  const [groupe, setGroupe] = useState(-1);
  const barre = useRef<HTMLElement>(null);
  const fermer = () => { setTiroir(false); setGroupe(-1); };

  useEffect(() => {
    const dehors = (e: PointerEvent) => { if (!barre.current?.contains(e.target as Node)) fermer(); };
    const echap = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      // Give the focus back to the button that opened the panel.
      barre.current?.querySelector<HTMLElement>('.groupe > [aria-expanded="true"], .burger[aria-expanded="true"]')?.focus();
      fermer();
    };
    document.addEventListener("pointerdown", dehors);
    document.addEventListener("keydown", echap);
    return () => { document.removeEventListener("pointerdown", dehors); document.removeEventListener("keydown", echap); };
  }, []);

  const href = (h: string) => (h.startsWith("#") && !accueil ? home + h : h);
  return (
    <nav className="barre" ref={barre} aria-label={t.label}>
      <Link href={home} className="marque-mini">ai-vibes</Link>
      <button type="button" className="burger" aria-expanded={tiroir} aria-controls="menu-liens"
        onClick={() => { setTiroir(!tiroir); setGroupe(tiroir ? -1 : 0); }}>
        {tiroir ? t.close : t.open}
      </button>
      <div id="menu-liens" className={`menu${tiroir ? " ouvert" : ""}`}>
        {t.groups.map(([nom, liens], i) => (
          <div key={nom as string} className="groupe">
            <button type="button" aria-expanded={groupe === i} aria-controls={`menu-${i}`} onClick={() => setGroupe(groupe === i ? -1 : i)}>
              {nom as string}<i aria-hidden="true">▾</i>
            </button>
            <ul id={`menu-${i}`} className={groupe === i ? "ouvert" : ""}>
              {(liens as string[][]).map(([h, l, d]) => (
                <li key={h}><a href={href(h)} onClick={fermer}><b>{l}</b><span>{d}</span></a></li>
              ))}
            </ul>
          </div>
        ))}
        {t.links.map(([h, l]) => <a key={h} href={href(h)} className="direct" onClick={fermer}>{l}</a>)}
        <a href={href(t.cta[0])} className="adopter" onClick={fermer}>{t.cta[1]}</a>
        <Link href={autre.href} hrefLang={lang === "fr" ? "en" : "fr"} className="langue">{autre.label}</Link>
      </div>
    </nav>
  );
}
