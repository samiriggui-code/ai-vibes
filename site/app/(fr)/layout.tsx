import type { Metadata } from "next";
import "../globals.css";

export const metadata: Metadata = {
  title: "ai-vibes — Vibe coder, oui. Sans vérifier, non.",
  description:
    "ai-vibes fait le tri entre le code écrit par IA que personne n'a vérifié et le code relu, testé, validé. Cette page en est l'exemple : elle affiche sa propre fiche et ses vérifications.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
