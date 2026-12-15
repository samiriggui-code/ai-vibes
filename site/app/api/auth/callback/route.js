// Step 2 of the GitHub sign-in: GitHub sends the visitor back with a code; the
// server swaps it for a token and keeps it only in the visitor's encrypted cookie.
import { NextResponse } from "next/server";
import { config, cookieOptions, newSession, sameState, SESSION, SESSION_MAX_AGE, STATE } from "@/lib/session.mjs";
import { origin } from "@/lib/http.mjs";
import { gh } from "@/lib/github.mjs";

export const dynamic = "force-dynamic";

export async function GET(request) {
  const c = config();
  const back = (q) => {
    const res = NextResponse.redirect(new URL(`/signer/${q}`, origin(request)));
    res.cookies.set(STATE, "", cookieOptions(0));
    return res;
  };
  const params = request.nextUrl.searchParams;
  if (!c.ready) return back("?erreur=config");
  if (!sameState(params.get("state"), request.cookies.get(STATE)?.value)) return back("?erreur=connexion");
  const r = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST",
    headers: { Accept: "application/json", "Content-Type": "application/json" },
    body: JSON.stringify({
      client_id: c.id,
      client_secret: c.secret,
      code: params.get("code"),
      redirect_uri: `${origin(request)}/api/auth/callback/`,
    }),
    cache: "no-store",
  });
  const data = await r.json().catch(() => ({}));
  if (!data.access_token) return back("?erreur=connexion");
  const me = await gh(data.access_token, "/user");
  const res = back("");
  res.cookies.set(SESSION, newSession(data.access_token, me.login), cookieOptions(SESSION_MAX_AGE));
  return res;
}
