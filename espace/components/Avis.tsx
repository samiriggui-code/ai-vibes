"use client";
import { useState } from "react";

// Asking a senior for an opinion: give them access on GitHub, then send them the page. The app
// invites nobody itself: GitHub asks its owner to confirm, and the senior signs as themselves.
export function Avis({ depot, chemin }: { depot: string; chemin: string }) {
  const [fait, setFait] = useState("");
  const envoyer = async () => {
    const url = new URL(chemin, location.href).href;
    try {
      if (navigator.share) return await navigator.share({ title: "ai-vibes", text: "Peux-tu relire et signer cette PR ?", url });
      await navigator.clipboard.writeText(url); setFait("Lien copié");
    } catch (e) { if ((e as Error).name !== "AbortError") setFait(url); }
  };
  return (
    <div className="carte">
      <h2>Un doute ? Demande à un senior</h2>
      <ol className="etapes">
        <li><a className="bouton" href={`https://github.com/${depot}/settings/access`} target="_blank" rel="noreferrer">Inviter sur GitHub</a></li>
        <li><button className="bouton" onClick={envoyer}>Lui envoyer le lien</button></li>
      </ol>
      <p className="doux" role="status">{fait || "Il se connecte ici avec son compte GitHub, lit et signe. L'inviter lui donne aussi accès à ton dépôt."}</p>
    </div>
  );
}
