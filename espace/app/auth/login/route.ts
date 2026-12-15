import { NextRequest, NextResponse } from "next/server";
import { configure, debutConnexion, retourSur } from "@/lib/github.js";
import { COOKIE_OAUTH, adresse, options, sceller } from "@/lib/session.js";

export const dynamic = "force-dynamic";

export function GET(req: NextRequest) {
  if (!configure()) return NextResponse.redirect(`${adresse()}/?erreur=config`);
  const { url, state, verifier } = debutConnexion();
  const r = NextResponse.redirect(url);
  r.cookies.set(COOKIE_OAUTH, sceller("oauth", { state, verifier, vers: retourSur(req.nextUrl.searchParams.get("vers")) }, 600), options(600));
  return r;
}
