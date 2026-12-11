// Fond animé du héros : des lignes de code défilent, un faisceau les parcourt,
// et ce qu'il a passé apparaît en vert (vérifié). Positions déterministes,
// pour un rendu identique au build et dans le navigateur.
function generateur(graine: number) {
  let s = graine;
  return () => {
    s = (s * 16807) % 2147483647;
    return s / 2147483647;
  };
}

type Ligne = { x: number; y: number; w: number; teinte: number };

function lignes(): Ligne[] {
  const rnd = generateur(20261211);
  const out: Ligne[] = [];
  for (let y = 18; y < 1000; y += 26) {
    let x = 40 + Math.floor(rnd() * 4) * 28;
    const n = 1 + Math.floor(rnd() * 4);
    for (let i = 0; i < n && x < 960; i++) {
      const w = 30 + rnd() * 160;
      out.push({ x, y, w: Math.min(w, 960 - x), teinte: Math.floor(rnd() * 3) });
      x += w + 14;
    }
  }
  return out;
}

const LIGNES = lignes();

function Code({ couleurs }: { couleurs: string[] }) {
  return (
    <svg viewBox="0 0 1000 1000" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      {LIGNES.map((l, i) => (
        <rect key={i} x={l.x} y={l.y} width={l.w.toFixed(1)} height="9" rx="4.5" fill={couleurs[l.teinte]} />
      ))}
    </svg>
  );
}

export default function Flux() {
  return (
    <div className="flux" aria-hidden="true">
      <div className="flux-couche brut"><Code couleurs={["#2a2d3a", "#353a4b", "#3d2a26"]} /></div>
      <div className="flux-couche verifie"><Code couleurs={["#1f5a44", "#2c7a5c", "#5a2a1e"]} /></div>
      <div className="faisceau" />
    </div>
  );
}
