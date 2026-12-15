import { notFound } from "next/navigation";
import { Espace, VUES } from "@/components/Espace";
import type { DonneesEspace } from "@/lib/types";
import { codeExemple, exemple } from "@/lib/exemple.js";

type P = { params: Promise<{ mode: string; vue?: string[] }>; searchParams: Promise<Record<string, string | undefined>> };

export default async function Exemple({ params, searchParams }: P) {
  const { mode, vue: [vue = "", ...reste] = [] } = await params;
  if (!["solo", "equipe"].includes(mode) || reste.length || !Object.hasOwn(VUES, vue)) notFound();
  const q = await searchParams;
  return <Espace e={exemple(mode) as DonneesEspace} moi="sofia" base={`/exemple/${mode}`} vue={vue} q={q} code={q.fichier ? codeExemple() : null} />;
}
