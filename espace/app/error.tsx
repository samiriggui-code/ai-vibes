"use client";
export default function Erreur({ reset }: { reset: () => void }) {
  return <main className="accueil"><h1>GitHub n&apos;a pas répondu</h1><p>Rien n&apos;a été perdu. Tu peux toujours signer directement dans la PR sur GitHub.</p><button className="bouton plein" onClick={reset}>Réessayer</button><a href="/projets">Mes projets</a></main>;
}
