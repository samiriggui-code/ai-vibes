import type { Metadata } from "next";
import Signer from "@/components/Signer";

export const metadata: Metadata = {
  title: "Signer une fiche — ai-vibes",
  description: "Signer une fiche ai-vibes en un bouton, depuis un téléphone ou un ordinateur, sous son propre compte GitHub.",
  robots: { index: false },
};

export default function Page() {
  return <Signer />;
}
