// The session lives in one encrypted cookie: no database. It holds the GitHub token, so it
// is encrypted and authenticated (AES-256-GCM), httpOnly, and dies with the token.
import { createCipheriv, createDecipheriv, createHash, hkdfSync, randomBytes } from "node:crypto";

export const COOKIE = "av_session";
export const COOKIE_OAUTH = "av_oauth";

function cle(usage) {
  const secret = process.env.SESSION_SECRET || "";
  if (secret.length < 32) throw new Error("SESSION_SECRET is missing or shorter than 32 characters");
  // One key per use: an OAuth cookie can never be read as a session.
  return Buffer.from(hkdfSync("sha256", secret, "ai-vibes-espace", usage, 32));
}

export function sceller(usage, donnees, secondes) {
  const iv = randomBytes(12);
  const c = createCipheriv("aes-256-gcm", cle(usage), iv);
  const texte = JSON.stringify({ ...donnees, exp: Math.floor(Date.now() / 1000) + secondes });
  const corps = Buffer.concat([c.update(texte, "utf8"), c.final()]);
  return Buffer.concat([iv, c.getAuthTag(), corps]).toString("base64url");
}

// Returns the data, or null if the cookie is missing, altered, expired or of another use.
export function ouvrir(usage, valeur) {
  if (!valeur) return null;
  const k = cle(usage);
  try {
    const b = Buffer.from(valeur, "base64url");
    const d = createDecipheriv("aes-256-gcm", k, b.subarray(0, 12), { authTagLength: 16 });
    d.setAuthTag(b.subarray(12, 28));
    const donnees = JSON.parse(Buffer.concat([d.update(b.subarray(28)), d.final()]).toString("utf8"));
    return donnees.exp > Date.now() / 1000 ? donnees : null;
  } catch {
    return null;
  }
}

/** @returns {{httpOnly: boolean, secure: boolean, sameSite: "lax", path: string, maxAge: number}} */
export const options = (secondes) => ({
  httpOnly: true, secure: adresse().startsWith("https:"), sameSite: "lax", path: "/", maxAge: secondes,
});

export const adresse = () =>
  (process.env.APP_URL
    || (process.env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}` : "http://localhost:3000")
  ).replace(/\/$/, "");

export const aleatoire = () => randomBytes(32).toString("base64url");
export const empreinte = (v) => createHash("sha256").update(v).digest("base64url");
