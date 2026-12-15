import type { Metadata } from "next";
import Relecteurs from "@/components/Relecteurs";

export const metadata: Metadata = {
  title: "ai-vibes — Humans to review the code AI writes",
  description: "Teams find a Senior Approver by stack, level and specialty. Free, no fee: ai-vibes provides the tools and the meeting place.",
};

export default function Page() {
  return <Relecteurs lang="en" />;
}
