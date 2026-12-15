"use client";
// The two signing buttons of the "Lire et signer" page. They stay grey until the reader
// has scrolled to the end (J'ai survolé), or has kept every file on screen long enough
// (J'ai tout lu). Scrolling is a nudge, not a proof: GitHub's own button, on the next
// page, records who signs.
import { useEffect, useState } from "react";

const tempsMin = (lignes: number) => Math.min(60, Math.max(2, Math.round(lignes * 0.08)));

export default function Signature({ lu, survole }: { lu: string; survole: string }) {
  const [bas, setBas] = useState(false);
  const [vus, setVus] = useState(0);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    const blocs = Array.from(document.querySelectorAll<HTMLElement>("[data-lignes]"));
    setTotal(blocs.length);
    const temps = new Map<HTMLElement, number>();
    const visibles = new Set<HTMLElement>();
    const fini = new Set<HTMLElement>();
    const obs = new IntersectionObserver((entries) => {
      for (const e of entries) {
        const el = e.target as HTMLElement;
        if (e.isIntersecting) visibles.add(el); else visibles.delete(el);
      }
    }, { threshold: 0.15 });
    blocs.forEach((b) => obs.observe(b));
    const tic = setInterval(() => {
      for (const el of visibles) {
        const t = (temps.get(el) || 0) + 0.5;
        temps.set(el, t);
        if (t >= tempsMin(Number(el.dataset.lignes))) fini.add(el);
      }
      setVus(fini.size);
      const fin = document.getElementById("fin-lecture");
      if (fin && fin.getBoundingClientRect().top < window.innerHeight) setBas(true);
    }, 500);
    return () => { clearInterval(tic); obs.disconnect(); };
  }, []);

  const toutLu = bas && total > 0 && vus >= total;
  return (
    <div className="signature" data-testid="signature">
      <p className="progression">
        {bas ? "✅ Tu es arrivé en bas." : "⬇️ Défile jusqu'en bas pour activer « J'ai survolé »."}{" "}
        Fichiers lus : {vus} / {total}
      </p>
      <div className="boutons">
        {bas
          ? <a className="bouton fantome" href={survole} data-testid="survole">👀 J&apos;ai survolé</a>
          : <button className="bouton fantome" disabled data-testid="survole">👀 J&apos;ai survolé</button>}
        {toutLu
          ? <a className="bouton" href={lu} data-testid="tout-lu">✅ J&apos;ai tout lu</a>
          : <button className="bouton" disabled data-testid="tout-lu">✅ J&apos;ai tout lu</button>}
      </div>
      <p className="note">Sur GitHub, appuie sur « Run workflow », puis sur le bouton vert « Run workflow ». C&apos;est ce bouton qui signe à ton nom.</p>
    </div>
  );
}
