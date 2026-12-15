import { NextRequest, NextResponse } from "next/server";
import { revoquer } from "@/lib/github.js";
import { COOKIE, adresse, options } from "@/lib/session.js";
import { visite } from "@/lib/visite";

// POST only, from our own pages: a link elsewhere cannot sign anyone out.
export async function POST(req: NextRequest) {
  if (req.headers.get("origin") !== new URL(adresse()).origin) return new NextResponse(null, { status: 403 });
  const v = await visite();
  if (v) await revoquer(v.token).catch(() => {}); // the cookie goes away in any case
  const r = NextResponse.redirect(`${adresse()}/`, 303);
  r.cookies.set(COOKIE, "", options(0));
  return r;
}
