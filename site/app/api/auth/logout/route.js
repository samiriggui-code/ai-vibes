// Sign out: forget the cookie. (The GitHub authorization itself can be revoked at
// https://github.com/settings/applications.)
import { NextResponse } from "next/server";
import { cookieOptions, sameOrigin, SESSION } from "@/lib/session.mjs";

export const dynamic = "force-dynamic";

export function POST(request) {
  if (!sameOrigin(request)) return NextResponse.json({ error: "origin" }, { status: 403 });
  const res = NextResponse.json({ ok: true });
  res.cookies.set(SESSION, "", cookieOptions(0));
  return res;
}
