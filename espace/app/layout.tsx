import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = { title: "ai-vibes · Espace", description: "Relire et signer le code écrit par IA, seul ou en équipe.", robots: { index: false } };
export const viewport: Viewport = { width: "device-width", initialScale: 1, viewportFit: "cover" };

export default function Racine({ children }: { children: React.ReactNode }) {
  return <html lang="fr"><body>{children}</body></html>;
}
