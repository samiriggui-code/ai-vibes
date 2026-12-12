import type { Metadata } from "next";
import "../../globals.css";

export const metadata: Metadata = {
  title: "ai-vibes — Vibe code, yes. Without checking, no.",
  description:
    "ai-vibes separates AI-written code nobody checked from code that was reviewed, tested and approved. This page is the example: it shows its own card and checks.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
