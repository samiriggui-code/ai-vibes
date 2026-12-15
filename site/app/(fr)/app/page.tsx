import type { Metadata } from "next";
import PageApp from "@/components/PageApp";

export const metadata: Metadata = {
  title: "ai-vibes — L'appli d'équipe (bêta)",
  description: "Le code écrit par IA qui attend un humain, la bonne personne pour le lire, et ce que personne n'a encore vérifié. Sans compte, rien n'est envoyé.",
};

export default function Page() {
  return <PageApp lang="fr" />;
}
