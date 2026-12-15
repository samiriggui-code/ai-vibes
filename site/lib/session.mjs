// Server only. The GitHub sign-in of the "Signer" page.
// The visitor's GitHub token lives only in an encrypted, httpOnly cookie on their
// own browser (AES-256-GCM, key derived from GITHUB_CLIENT_SECRET): no database,
// nothing stored on the server, unreadable by the page's JavaScript.
import { createCipheriv, createDecipheriv, createHash, randomBytes, timingSafeEqual } from "node:crypto";

export const SESSION = "aivibes_session";
export const STATE = "aivibes_state";
const HOURS = 8;

export function config() {
  const id = process.env.GITHUB_CLIENT_ID;
  const secret = process.env.GITHUB_CLIENT_SECRET;
  return {
    ready: Boolean(id && secret),
    id,
    secret,
    repo: process.env.AIVIBES_REPO || "samiriggui-code/ai-vibes",
    scope: process.env.GITHUB_SCOPE || "public_repo",
  };
}

function key() {
  return createHash("sha256").update("ai-vibes-session:" + config().secret).digest();
}

export function seal(data) {
  const iv = randomBytes(12);
  const c = createCipheriv("aes-256-gcm", key(), iv);
  const body = Buffer.concat([c.update(JSON.stringify(data), "utf8"), c.final()]);
  return Buffer.concat([iv, c.getAuthTag(), body]).toString("base64url");
}

export function unseal(value) {
  try {
    const raw = Buffer.from(value, "base64url");
    const d = createDecipheriv("aes-256-gcm", key(), raw.subarray(0, 12));
    d.setAuthTag(raw.subarray(12, 28));
    const data = JSON.parse(Buffer.concat([d.update(raw.subarray(28)), d.final()]).toString("utf8"));
    return data.exp > Date.now() ? data : null;
  } catch {
    return null;
  }
}

export function newSession(token, login) {
  return seal({ token, login, exp: Date.now() + HOURS * 3600 * 1000 });
}

export const cookieOptions = (maxAge) => ({
  httpOnly: true,
  secure: true,
  sameSite: "lax",
  path: "/",
  maxAge,
});
export const SESSION_MAX_AGE = HOURS * 3600;

export function sameState(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  return timingSafeEqual(Buffer.from(a), Buffer.from(b));
}

export const newState = () => randomBytes(24).toString("base64url");

// Requests that change something must come from this site's own page.
export function sameOrigin(request) {
  const origin = request.headers.get("origin");
  const host = request.headers.get("x-forwarded-host") || request.headers.get("host");
  if (!origin || !host) return false;
  try {
    return new URL(origin).host === host;
  } catch {
    return false;
  }
}
