import type { Metadata } from "next";
import Relecteurs from "@/components/Relecteurs";

export const metadata: Metadata = {
  title: "ai-vibes — Des humains pour relire le code écrit par l'IA",
  description: "Les équipes trouvent des relecteurs, les développeurs proposent leurs relectures. Gratuit, sans commission : ai-vibes fournit les outils et le lieu de rencontre.",
};

export default function Page() {
  return <Relecteurs lang="fr" />;
}
