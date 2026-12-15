// Build-time only: the files of the cards that wait for a signature in the version
// this site was built from (on a pull request preview: that pull request's cards).
// The "Lire et signer" page shows them so the reviewer scrolls through the real code.
import { readFileSync, readdirSync, existsSync, statSync } from "node:fs";
import path from "node:path";
import YAML from "yaml";
import { reviewState } from "./card";

const REPO = path.resolve(process.cwd(), "..");
const CARDS = path.join(REPO, ".aivibes", "fiches");
const MAX_BYTES = 150_000;   // a bigger file is linked, not shown
const MAX_LINES = 1500;

function contenu(rel) {
  const p = path.join(REPO, rel);
  if (!existsSync(p) || !statSync(p).isFile()) return { absent: true, lines: [] };
  if (statSync(p).size > MAX_BYTES) return { tropGros: true, lines: [] };
  const buf = readFileSync(p);
  if (buf.subarray(0, 8000).includes(0)) return { binaire: true, lines: [] };
  const lines = buf.toString("utf8").split("\n");
  return { lines: lines.slice(0, MAX_LINES), coupe: lines.length > MAX_LINES };
}

export function aSigner() {
  if (!existsSync(CARDS)) return [];
  return readdirSync(CARDS)
    .filter((f) => /\.ya?ml$/.test(f))
    .sort()
    .map((file) => ({ file, card: YAML.parse(readFileSync(path.join(CARDS, file), "utf8")) }))
    .filter(({ card }) => card && reviewState(card).pending)
    .map(({ file, card }) => {
      const files = [...(card.scope?.files || []), ...(card.tests || [])]
        .filter((f, i, all) => all.indexOf(f) === i && !/[*?{]/.test(f));
      return { file, id: card.id, purpose: card.purpose, files: files.map((f) => ({ path: f, ...contenu(f) })) };
    });
}
