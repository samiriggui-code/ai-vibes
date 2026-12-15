"use client";
import { useState } from "react";
import { equipeYaml, lienProposer } from "@/lib/equipe-yaml.js";

type Membre = { login: string; securite: boolean };
type Territoire = { nom: string; chemins: string; proprietaires: string; critique: boolean };
const changer = <T,>(l: T[], i: number, v: Partial<T>) => l.map((x, j) => (j === i ? { ...x, ...v } : x));

export function FormEquipe({ nom, branche, moi, exemple }: { nom: string; branche: string; moi: string; exemple: boolean }) {
  const [membres, setM] = useState<Membre[]>([{ login: moi, securite: false }, { login: "", securite: false }]);
  const [territoires, setT] = useState<Territoire[]>([{ nom: "", chemins: "", proprietaires: "", critique: false }]);
  const yaml = equipeYaml({ membres, territoires });
  return (
    <div className="carte">
      <h2>Passer en équipe : qui fait quoi</h2>
      <div>
        {membres.map((m, i) => (
          <div className="rang" key={i}>
            <label>Compte GitHub<input value={m.login} autoCapitalize="none" autoCorrect="off" onChange={(e) => setM(changer(membres, i, { login: e.target.value }))} /></label>
            <label>Rôle<select value={m.securite ? "s" : "r"} onChange={(e) => setM(changer(membres, i, { securite: e.target.value === "s" }))}><option value="r">Senior Approver</option><option value="s">Senior Approver sécurité</option></select></label>
          </div>
        ))}
        <button type="button" className="lien" onClick={() => setM([...membres, { login: "", securite: false }])}>Ajouter une personne</button>
      </div>
      <div>
        {territoires.map((t, i) => (
          <div className="rang" key={i}>
            <label>Partie du code<input value={t.nom} placeholder="paiement" onChange={(e) => setT(changer(territoires, i, { nom: e.target.value }))} /></label>
            <label>Dossiers<input value={t.chemins} placeholder="src/paiement/**" autoCapitalize="none" onChange={(e) => setT(changer(territoires, i, { chemins: e.target.value }))} /></label>
            <label>Propriétaires<input value={t.proprietaires} placeholder="compte GitHub" autoCapitalize="none" onChange={(e) => setT(changer(territoires, i, { proprietaires: e.target.value }))} /></label>
            <label>Deux signatures<select value={t.critique ? "o" : "n"} onChange={(e) => setT(changer(territoires, i, { critique: e.target.value === "o" }))}><option value="n">Non</option><option value="o">Oui</option></select></label>
          </div>
        ))}
        <button type="button" className="lien" onClick={() => setT([...territoires, { nom: "", chemins: "", proprietaires: "", critique: false }])}>Ajouter une partie</button>
      </div>
      <pre className="yaml">{yaml}</pre>
      {exemple ? <p className="doux">Exemple : rien n&apos;est envoyé.</p> : (
        <div><a className="bouton plein" href={lienProposer(nom, branche, yaml)} target="_blank" rel="noreferrer">Proposer sur GitHub</a>
          <p className="doux" style={{ marginTop: 8 }}>GitHub s&apos;ouvre avec le fichier prêt. Choisis « Create a new branch » : l&apos;équipe se valide par une PR, comme le reste.</p></div>
      )}
    </div>
  );
}
