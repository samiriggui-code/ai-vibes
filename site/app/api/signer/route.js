// The button: signs one card with the signed-in person's own GitHub account.
import { config, sameOrigin } from "@/lib/session.mjs";
import { json, notReady, session } from "@/lib/http.mjs";
import { signCard } from "@/lib/github.mjs";

export const dynamic = "force-dynamic";

export async function POST(request) {
  const off = notReady();
  if (off) return off;
  if (!sameOrigin(request)) return json({ error: "origine refusée" }, 403);
  const s = session(request);
  if (!s) return json({ error: "signed_out" }, 401);
  const body = await request.json().catch(() => null);
  if (!body || !Number.isInteger(body.pr) || typeof body.path !== "string" || typeof body.sha !== "string") {
    return json({ error: "requête incomplète" }, 400);
  }
  try {
    return json(await signCard(s.token, config().repo, body));
  } catch (e) {
    return json({ error: e.message }, e.status && e.status < 500 ? e.status : 502);
  }
}
