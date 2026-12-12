// Build-time only: reads this site's own ai-vibes card(s) and the validator
// report written by CI. Nothing here runs in the visitor's browser.
import { readFileSync, readdirSync, existsSync } from "node:fs";
import path from "node:path";
import YAML from "yaml";

const REPO = path.resolve(process.cwd(), "..");
const CARDS = path.join(REPO, ".aivibes", "fiches");
const REPORT = path.join(process.cwd(), "validation.txt");

export const GITHUB = "https://github.com/samiriggui-code/ai-vibes";

export function siteCards() {
  if (!existsSync(CARDS)) return [];
  return readdirSync(CARDS)
    .filter((f) => /\.ya?ml$/.test(f))
    .sort()
    .map((file) => {
      const raw = readFileSync(path.join(CARDS, file), "utf8");
      return { file, raw, card: YAML.parse(raw) };
    })
    .filter(({ card }) => card?.scope?.files?.some((f) => f.startsWith("site/")))
    // The card that built the page covers the most site files; later fix-up cards
    // cover a few. Sort by that count (stable, so ties keep file-name order).
    .sort((a, b) => siteFiles(b.card) - siteFiles(a.card));
}

function siteFiles(card) {
  return (card?.scope?.files || []).filter((f) => f.startsWith("site/")).length;
}

export function validation() {
  if (!existsSync(REPORT)) return { ran: false };
  const text = readFileSync(REPORT, "utf8").trim();
  const m = text.match(/(\d+) card\(s\) checked, (\d+) error\(s\), (\d+) warning\(s\)/);
  if (!m) return { ran: true, text, cards: 0, errors: 1, warnings: 0 };
  return { ran: true, text, cards: +m[1], errors: +m[2], warnings: +m[3] };
}

export function build() {
  const sha = process.env.VERCEL_GIT_COMMIT_SHA || process.env.GITHUB_SHA || "";
  return {
    sha: sha.slice(0, 7),
    // Links to repository files point at the commit this page was built from,
    // so quoted line numbers always match; local builds without a SHA use main.
    ref: sha || "main",
    deployed: process.env.VERCEL_ENV === "production",
  };
}

export function reviewState(card) {
  const r = card?.review || {};
  // Missing, empty or TODO all mean nobody has reviewed yet.
  const pending = [r.by, r.date].some((v) => v == null || v === "" || String(v) === "TODO");
  return { pending, by: r.by, date: r.date, depth: r.depth };
}
