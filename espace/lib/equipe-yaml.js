// Writes the first .aivibes/team.yaml from the form. Pure, so it runs in the browser.
import YAML from "yaml";

const mots = (v) => v.split(/[\s,]+/).map((x) => x.replace(/^@/, "")).filter(Boolean);

export function equipeYaml({ membres, territoires }) {
  const m = membres.filter((x) => x.login.trim()).map((x) => ({ login: mots(x.login)[0], ...(x.securite ? { specialties: ["securite"] } : {}) }));
  const t = territoires.filter((x) => x.nom.trim() && x.chemins.trim()).map((x) => ({
    name: x.nom.trim(), paths: mots(x.chemins), owners: mots(x.proprietaires), ...(x.critique ? { criticality: "critical" } : {}),
  }));
  const doc = { members: m };
  if (t.length) doc.territories = t;
  if (m.some((x) => x.specialties)) doc.specialties = { securite: { paths: ["**/auth/**", ".github/workflows/**"], capabilities: ["network", "shell", "secrets"] } };
  return YAML.stringify(doc);
}

export const lienProposer = (nom, branche, yaml) =>
  `https://github.com/${nom}/new/${encodeURIComponent(branche)}?${new URLSearchParams({ filename: ".aivibes/team.yaml", value: yaml })}`;
