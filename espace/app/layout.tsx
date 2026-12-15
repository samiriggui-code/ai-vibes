import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = { title: "ai-vibes · L'appli", description: "Lire et signer le code écrit par IA, seul ou en équipe.", robots: { index: false } };
export const viewport: Viewport = { width: "device-width", initialScale: 1, viewportFit: "cover" };

// Runs before the first paint, so the chosen theme and menu do not flash.
const choix = `try{var r=document.documentElement,t=localStorage.getItem("av-theme");if(t==="light")r.dataset.theme=t;if(localStorage.getItem("av-menu")==="replie")r.dataset.menu="replie"}catch(e){}`;

export default function Racine({ children }: { children: React.ReactNode }) {
  return <html lang="fr" data-theme="dark" suppressHydrationWarning><head><script dangerouslySetInnerHTML={{ __html: choix }} /></head><body>{children}</body></html>;
}
