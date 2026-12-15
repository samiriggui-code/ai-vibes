"use server";
import { redirect } from "next/navigation";
import { oublier } from "@/lib/charger.js";
import { ErreurGitHub, signer } from "@/lib/github.js";
import { visite } from "@/lib/visite";

// The Sign buttons. Next.js refuses a form sent from another site (Origin check).
export async function signerPR(form: FormData) {
  const champ = (n: string) => String(form.get(n) ?? "");
  const v = await visite();
  if (!v) redirect("/?erreur=session");
  const [owner, repo, numero] = [champ("owner"), champ("repo"), Number(champ("numero"))];
  let r: { erreur?: string; commentaire?: number };
  try {
    r = await signer(v.token, { owner, repo, numero, sha: champ("sha"), profondeur: champ("profondeur") });
  } catch (e) {
    const s = e instanceof ErreurGitHub ? e.status : 0;
    console.error("signature failed:", s);
    r = { erreur: s === 401 ? "session" : s === 403 || s === 404 ? "droits" : "github" };
  }
  if (r.erreur === "demande") redirect("/projets");
  oublier(v.token, owner, repo);
  redirect(`/p/${owner}/${repo}/file?pr=${numero}&${r.erreur ? `erreur=${r.erreur}` : `signe=${r.commentaire}`}`);
}
