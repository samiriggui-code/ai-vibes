import { fontClass } from "../../lib/fonts";
import "../globals.css";

export const metadata = {
  title: "ai-vibes : du code IA traçable",
  description:
    "Une page écrite par une IA qui montre sa propre fiche ai-vibes : qui l'a écrite, pourquoi, ce qu'elle peut faire, et ce que personne n'a vérifié.",
};

export default function Layout({ children }) {
  return (
    <html lang="fr" className={fontClass}>
      <body>{children}</body>
    </html>
  );
}
