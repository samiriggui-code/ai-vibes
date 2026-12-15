import { notFound, redirect } from "next/navigation";
import { Espace, VUES } from "@/components/Espace";
import type { DonneesEspace } from "@/lib/types";
import { charger, code } from "@/lib/charger.js";
import { ErreurGitHub, NOM, configure } from "@/lib/github.js";
import { PUBLIC, visite } from "@/lib/visite";

type P = { params: Promise<{ owner: string; repo: string; vue?: string[] }>; searchParams: Promise<Record<string, string | string[] | undefined>> };

export default async function Projet({ params, searchParams }: P) {
  const v = await visite();
  const { owner, repo, vue: [vue = "", ...reste] = [] } = await params;
  if (!v && `${owner}/${repo}` !== PUBLIC) redirect("/?erreur=session");
  if (!NOM.test(owner) || !NOM.test(repo) || reste.length || !Object.hasOwn(VUES, vue)) notFound();
  const q = Object.fromEntries(Object.entries(await searchParams).map(([k, x]) => [k, Array.isArray(x) ? x[0] : x]));
  if (q.erreur === "session") redirect("/?erreur=session");
  const ou = (e: unknown): never => {
    if (e instanceof ErreurGitHub && e.status === 401) redirect("/?erreur=session");
    if (e instanceof ErreurGitHub && e.status === 404) notFound();
    throw e;
  };
  const e = (await charger(v?.token ?? null, owner, repo).catch(ou)) as DonneesEspace;
  const lignes = vue === "code" && q.fichier ? await code(v?.token ?? null, e, q.fichier).catch(ou) : null;
  return <Espace e={e} moi={v?.login ?? ""} connexion={configure()} base={`/p/${owner}/${repo}`} vue={vue} q={q} code={lignes} />;
}
