import { redirect } from "next/navigation";
import { Entete } from "@/components/Entete";
import { configure } from "@/lib/github.js";
import { PUBLIC, visite } from "@/lib/visite";

const ERREURS: Record<string, string> = { connexion: "La connexion n'a pas abouti. Réessaie.", session: "Ta session est finie. Reconnecte-toi.", config: "La connexion GitHub n'est pas encore réglée sur ce site." };

export default async function Accueil({ searchParams }: { searchParams: Promise<{ erreur?: string }> }) {
  const { erreur } = await searchParams;
  if (!erreur && PUBLIC) redirect(`/p/${PUBLIC}`);
  if (!erreur && (await visite())) redirect("/projets");
  return (
    <>
      <Entete />
      <main className="accueil">
        <h1>Relis et signe le code écrit par l&apos;IA</h1>
        <p>Tes PR, ce qu&apos;elles changent, ce qui n&apos;a pas été vérifié, et le bouton pour signer. Seul ou en équipe.</p>
        {erreur && ERREURS[erreur] && <div className="avis alerte" role="alert">{ERREURS[erreur]}</div>}
        {configure() ? <a className="bouton plein" href="/auth/login">Se connecter avec GitHub</a> : <p className="avis attente">La connexion GitHub arrive dès que l&apos;appli est reliée à GitHub.</p>}
        {PUBLIC && <a className="bouton" href={`/p/${PUBLIC}`}>Voir le projet {PUBLIC.split("/")[1]}</a>}
        <p className="doux">Pas de mot de passe et pas de base de données : tout reste dans ton dépôt GitHub.</p>
      </main>
    </>
  );
}
