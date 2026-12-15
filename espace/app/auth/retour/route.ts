import { NextRequest, NextResponse } from "next/server";
import { configure, echanger, lire, retourSur } from "@/lib/github.js";
import { COOKIE, COOKIE_OAUTH, adresse, options, ouvrir, sceller } from "@/lib/session.js";

// GitHub sends the person back here. The state must be the one this very browser was given.
export async function GET(req: NextRequest) {
  const fin = (chemin: string) => {
    const r = NextResponse.redirect(`${adresse()}${chemin}`);
    r.cookies.set(COOKIE_OAUTH, "", options(0));
    return r;
  };
  if (!configure()) return fin("/?erreur=config");
  const q = req.nextUrl.searchParams;
  const attendu = ouvrir("oauth", req.cookies.get(COOKIE_OAUTH)?.value);
  const code = q.get("code");
  if (!attendu || !code || q.get("state") !== attendu.state) return fin("/?erreur=connexion");
  try {
    const { token, duree } = await echanger(code, attendu.verifier);
    const { login } = await lire(token, "user");
    const r = fin(retourSur(attendu.vers));
    r.cookies.set(COOKIE, sceller("session", { token, login }, duree), options(duree));
    return r;
  } catch (e) {
    console.error("sign-in failed:", e instanceof Error ? e.message : "unknown");
    return fin("/?erreur=connexion");
  }
}
