// The cards of the open pull requests, and which ones wait for a signature.
import { config } from "@/lib/session.mjs";
import { json, notReady, session } from "@/lib/http.mjs";
import { pendingCards } from "@/lib/github.mjs";

export const dynamic = "force-dynamic";

export async function GET(request) {
  const off = notReady();
  if (off) return off;
  const s = session(request);
  if (!s) return json({ error: "signed_out" }, 401);
  try {
    return json({ login: s.login, repo: config().repo, pulls: await pendingCards(s.token, config().repo) });
  } catch (e) {
    return json({ error: e.message }, e.status === 401 ? 401 : 502);
  }
}
