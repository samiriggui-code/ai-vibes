// Writing the review block of a card, for the "Signer" page.
// Same rules as scripts/aivibes/signing.py (the Python version used by CI and
// sign_fiches.py): only the review block changes, every other line stays as it is.
// site/tests/test_signer.py checks that both give the same text on every card.
import YAML from "yaml";

const REVIEW_KEYS = ["by", "date", "depth"];
export const DEPTHS = ["full", "skimmed"];

function reviewBlock(review) {
  const lines = ["review:"];
  for (const key of REVIEW_KEYS) {
    const value = review[key] ?? "TODO";
    lines.push(key === "date" && value !== "TODO" ? `  ${key}: "${value}"` : `  ${key}: ${value}`);
  }
  if (review.second) {
    lines.push("  second:");
    for (const key of REVIEW_KEYS) {
      const value = review.second[key] ?? "TODO";
      lines.push(key === "date" ? `    ${key}: "${value}"` : `    ${key}: ${value}`);
    }
  }
  return lines;
}

// [lines without the review block, review block lines, index where it was]
export function splitReview(text) {
  const lines = text.replace(/\n$/, "").split("\n");
  const start = lines.findIndex((l) => /^review:\s*(#.*)?$|^review:\s*\{/.test(l));
  if (start < 0) {
    // Repair: indented by/date/depth lines left behind without their `review:` key.
    for (let i = 0; i < lines.length - 2; i++) {
      const trio = [0, 1, 2].map((k) => lines[i + k].match(/^\s+(by|date|depth):/));
      if (trio.every(Boolean) && trio.map((m) => m[1]).join() === "by,date,depth") {
        const block = ["review:", ...lines.slice(i, i + 3).map((l) => "  " + l.trim())];
        return [[...lines.slice(0, i), ...lines.slice(i + 3)], block, i];
      }
    }
    return [lines, [], lines.length];
  }
  let end = start + 1;
  while (end < lines.length && (/^[ \t]/.test(lines[end]) || !lines[end].trim())) end++;
  return [[...lines.slice(0, start), ...lines.slice(end)], lines.slice(start, end), start];
}

// The card text with its review block signed by `by`. Throws rather than
// return a card that no longer parses or does not carry the signature.
export function signText(text, by, depth, date) {
  if (!/^[A-Za-z0-9-]+$/.test(by)) throw new Error(`not a GitHub login: ${by}`);
  if (!DEPTHS.includes(depth)) throw new Error(`unknown depth: ${depth}`);
  const [rest, block, at] = splitReview(text);
  const parsed = block.length ? YAML.parse(block.join("\n")) : null;
  const review = { ...((parsed && parsed.review) || {}) };
  Object.assign(review, { by, date, depth });
  const out = [...rest.slice(0, at), ...reviewBlock(review), ...rest.slice(at)].join("\n") + "\n";
  const card = YAML.parse(out);
  if (card?.review?.by !== by || String(card.review.date) !== date || card.review.depth !== depth) {
    throw new Error("the signed card does not read back as signed");
  }
  return out;
}

// "pending" if nobody signed, null otherwise (the "changed after signature"
// case needs the pull request's commits: see lib/github.mjs).
export function isPending(card) {
  const r = card?.review || {};
  return [r.by, r.date].some((v) => v == null || v === "" || String(v) === "TODO");
}

// Glob with ** and {a,b}, like glob_to_regex in scripts/aivibes/core.py.
export function globToRegex(pattern) {
  let out = "";
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&");
  for (let i = 0; i < pattern.length; i++) {
    const c = pattern[i];
    if (pattern.startsWith("**/", i)) { out += "(?:.*/)?"; i += 2; continue; }
    if (pattern.startsWith("**", i)) { out += ".*"; i += 1; continue; }
    if (c === "*") out += "[^/]*";
    else if (c === "?") out += "[^/]";
    else if (c === "{") {
      const end = pattern.indexOf("}", i);
      out += "(?:" + pattern.slice(i + 1, end).split(",").map(esc).join("|") + ")";
      i = end;
    } else out += esc(c);
  }
  return new RegExp("^" + out + "$");
}

export function covers(card, file) {
  const entries = [...(card?.scope?.files || []), ...(card?.tests || [])].map(String);
  return entries.some((e) => (/[*?{]/.test(e) ? globToRegex(e).test(file) && !file.startsWith(".aivibes/") : e === file));
}

// The minute of signing, in UTC, as the CI suggestions write it.
export function nowUtc(d = new Date()) {
  return d.toISOString().slice(0, 16).replace("T", " ");
}
