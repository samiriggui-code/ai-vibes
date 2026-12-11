import { verifyPassword } from "../../../lib/session";

export async function POST(req: Request) {
  const { email, password } = await req.json();
  const ok = await verifyPassword(email, password);
  return new Response(null, { status: ok ? 204 : 401 });
}
