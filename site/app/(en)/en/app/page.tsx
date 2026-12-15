import type { Metadata } from "next";
import PageApp from "@/components/PageApp";

export const metadata: Metadata = {
  title: "ai-vibes — The team app (beta)",
  description: "The AI-written code waiting for a human, the right person to read it, and what nobody has checked yet. No account, nothing is sent.",
};

export default function Page() {
  return <PageApp lang="en" />;
}
