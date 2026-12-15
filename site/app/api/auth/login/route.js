// Step 1 of the GitHub sign-in: send the visitor to GitHub with a one-time state.
import { NextResponse } from "next/server";
import { config, cookieOptions, newState, STATE } from "@/lib/session.mjs";
import { origin } from "@/lib/http.mjs";

export const dynamic = "force-dynamic";

export function GET(request) {
  const c = config();
  if (!c.ready) return NextResponse.redirect(new URL("/signer/?erreur=config", origin(request)));
  const state = newState();
  const url = new URL("https://github.com/login/oauth/authorize");
  url.searchParams.set("client_id", c.id);
  url.searchParams.set("redirect_uri", `${origin(request)}/api/auth/callback/`);
  url.searchParams.set("scope", c.scope);
  url.searchParams.set("state", state);
  url.searchParams.set("allow_signup", "false");
  const res = NextResponse.redirect(url);
  res.cookies.set(STATE, state, cookieOptions(600));
  return res;
}
