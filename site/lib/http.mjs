// Server only. Small helpers shared by the routes of the "Signer" page.
import { NextResponse } from "next/server";
import { config, SESSION, unseal } from "./session.mjs";

export function origin(request) {
  const host = request.headers.get("x-forwarded-host") || request.headers.get("host");
  const proto = request.headers.get("x-forwarded-proto") || "https";
  return `${proto}://${host}`;
}

export function session(request) {
  const raw = request.cookies.get(SESSION)?.value;
  return raw ? unseal(raw) : null;
}

export const json = (data, status = 200) =>
  NextResponse.json(data, { status, headers: { "Cache-Control": "no-store" } });

export function notReady() {
  return config().ready ? null : json({ error: "not_configured" }, 503);
}
