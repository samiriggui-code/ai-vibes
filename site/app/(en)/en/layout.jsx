import { fontClass } from "../../../lib/fonts";
import "../../globals.css";

export const metadata = {
  title: "ai-vibes: traceable AI code",
  description:
    "A page written by an AI that shows its own ai-vibes card: who wrote it, why, what it can do, and what nobody checked.",
};

export default function Layout({ children }) {
  return (
    <html lang="en" className={fontClass}>
      <body>{children}</body>
    </html>
  );
}
