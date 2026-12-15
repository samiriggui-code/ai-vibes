// Reads one file out of a GitHub artifact (a zip). Small on purpose: stored and deflated
// entries only, a size limit, and nothing is ever written to disk.
import { inflateRawSync } from "node:zlib";

export function extraire(zip, nom, max = 20_000_000) {
  let fin = zip.length - 22;
  while (fin >= 0 && zip.readUInt32LE(fin) !== 0x06054b50) fin--;
  if (fin < 0) return null;
  let p = zip.readUInt32LE(fin + 16);
  for (let i = zip.readUInt16LE(fin + 10); i > 0; i--) {
    if (zip.readUInt32LE(p) !== 0x02014b50) return null;
    const methode = zip.readUInt16LE(p + 10), taille = zip.readUInt32LE(p + 20);
    const n = zip.readUInt16LE(p + 28), suite = n + zip.readUInt16LE(p + 30) + zip.readUInt16LE(p + 32);
    if (zip.toString("utf8", p + 46, p + 46 + n) === nom) {
      const l = zip.readUInt32LE(p + 42);
      const debut = l + 30 + zip.readUInt16LE(l + 26) + zip.readUInt16LE(l + 28);
      const brut = zip.subarray(debut, debut + taille);
      if (methode === 0) return brut;
      return methode === 8 ? inflateRawSync(brut, { maxOutputLength: max }) : null;
    }
    p += 46 + suite;
  }
  return null;
}
