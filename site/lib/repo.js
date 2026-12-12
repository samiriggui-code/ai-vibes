// Build-time only: reads real files of the ai-vibes repository so the page can
// quote them as they are. Nothing is rewritten for the page: if a file changes,
// the next build shows the new lines. Nothing here runs in the visitor's browser.
import { readFileSync, existsSync, statSync, readdirSync } from "node:fs";
import path from "node:path";

const REPO = path.resolve(process.cwd(), "..");

const lire = (file) => readFileSync(path.join(REPO, file), "utf8").split("\n");

// Returns the lines of `file` from the first line containing `from` to the
// first following line containing `to` (both included), with line numbers.
// If a marker is missing, the build fails: better than quoting the wrong lines.
export function extrait(file, from, to) {
  const lines = lire(file);
  // A marker starting with "^" must start the line (e.g. "^review:" skips "ai_review:").
  const hit = (l, m) => (m.startsWith("^") ? l.startsWith(m.slice(1)) : l.includes(m));
  const start = lines.findIndex((l) => hit(l, from));
  if (start < 0) throw new Error(`extrait: "${from}" not found in ${file}`);
  const rel = to ? lines.slice(start).findIndex((l) => hit(l, to)) : 0;
  if (rel < 0) throw new Error(`extrait: "${to}" not found in ${file} after line ${start + 1}`);
  const end = start + rel;
  return { file, start: start + 1, end: end + 1, lines: lines.slice(start, end + 1) };
}

// Size of a file (lines) or a folder (entries), to describe the repository honestly.
export function taille(p) {
  const full = path.join(REPO, p);
  if (!existsSync(full)) return null;
  if (statSync(full).isDirectory()) return { dir: true, n: readdirSync(full).length };
  return { dir: false, n: lire(p).filter((l, i, a) => i < a.length - 1 || l !== "").length };
}

// Real runs of the validator on four small cases, recorded at build time by
// tools/cas_validateur.py. Empty if the script did not run.
export function cas() {
  const f = path.join(process.cwd(), "cas-validateur.json");
  return existsSync(f) ? JSON.parse(readFileSync(f, "utf8")) : [];
}
