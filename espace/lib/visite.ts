import { cookies } from "next/headers";
import { COOKIE, ouvrir } from "./session.js";
import { configure } from "./github.js";

export type Visite = { token: string; login: string };

// Who is here? Null when nobody is connected (or when the space has no GitHub App yet).
export async function visite(): Promise<Visite | null> {
  if (!configure()) return null;
  return ouvrir("session", (await cookies()).get(COOKIE)?.value) as Visite | null;
}
