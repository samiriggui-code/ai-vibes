export type Siege = { role: string; niveau: number; candidats: string[]; par: string; second?: boolean };
export type Constat = { severity: string; message: string; rule: string };
export type Carte = {
  fichier: string; illisible: boolean; but: string; pourquoi?: string; origine: string; modele?: string; criticite?: string; aRefaire: boolean;
  touche: string[]; risques: string[]; nonVerifie: string[]; signatures: { qui: string; profondeur: string }[]; places: Siege[]; constats: Constat[];
};
export type PR = {
  numero: number; titre: string; auteur: string; depuis: string; lien: string; sha: string; fork: boolean; etat: string; niveau: number; rapport: boolean;
  parties: string[]; cartes: Carte[]; manque: Siege[]; erreurs: Constat[]; avertissements: Constat[]; robots: { nom: string; etat: string }[];
  changements: { chemin: string; statut: string; plus: number; moins: number; patch: string | null; couleur: string | null }[];
};
export type Equipe = {
  membres: { login: string; specialites: string[]; externe: boolean }[];
  territoires: { nom: string; chemins: string[]; proprietaires: string[]; critique: boolean }[];
  specialites: { nom: string; chemins: string[]; capacites: string[] }[];
};
export type DonneesEspace = {
  nom: string; owner: string; repo: string; branche: string; installe: boolean; signable: boolean; ecrit: boolean;
  equipe: Equipe | null; prs: PR[]; fusionnees: { numero: number; titre: string; le: string; lien: string }[]; fichiers: { chemin: string; couleur: string; origine: string; raison: string; fiche: string }[]; rapportDe: { sha: string; date: string } | null;
};
