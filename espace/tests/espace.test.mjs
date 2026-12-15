import test, { after, before } from "node:test";
import assert from "node:assert/strict";
import { SHA, fauxGitHub, zip } from "./faux-github.mjs";

const { serveur, etat } = fauxGitHub();
let gh, session, charge, modele, ex, token;
before(async () => {
  await new Promise((r) => serveur.listen(0, r));
  const url = `http://localhost:${serveur.address().port}`;
  Object.assign(process.env, { GITHUB_WEB_URL: url, GITHUB_API_URL: url, GITHUB_CLIENT_ID: "client", GITHUB_CLIENT_SECRET: "secret", SESSION_SECRET: "s".repeat(40), APP_URL: "http://localhost:3000" });
  [gh, session, charge, modele, ex] = await Promise.all(["github", "session", "charger", "modele", "exemple"].map((n) => import(`../lib/${n}.js`)));
  const d = gh.debutConnexion();
  const r = await fetch(d.url, { redirect: "manual" });
  const retour = new URL(r.headers.get("location"));
  assert.equal(retour.searchParams.get("state"), d.state);
  await assert.rejects(gh.echanger(retour.searchParams.get("code"), "wrong-verifier"));
  token = (await gh.echanger(retour.searchParams.get("code"), d.verifier)).token;
});
after(() => serveur.close());

test("session: encrypted, bound to its use, refuses changes and old age", () => {
  const c = session.sceller("session", { token: "ghu_secret", login: "ada" }, 60);
  assert.ok(!c.includes("ghu_secret") && !Buffer.from(c, "base64url").toString().includes("ghu_secret"));
  assert.equal(session.ouvrir("session", c).login, "ada");
  assert.equal(session.ouvrir("oauth", c), null);
  const b = Buffer.from(c, "base64url"); b[b.length - 1] ^= 1;
  assert.equal(session.ouvrir("session", b.toString("base64url")), null);
  assert.equal(session.ouvrir("session", "x"), null);
  assert.equal(session.ouvrir("session", session.sceller("session", {}, -1)), null);
});

test("a short SESSION_SECRET never starts a session", () => {
  const s = process.env.SESSION_SECRET; process.env.SESSION_SECRET = "court";
  assert.equal(gh.configure(), false); assert.throws(() => session.sceller("session", {}, 60));
  process.env.SESSION_SECRET = s;
});

test("the space reads the repository: card, report, trust, latest run of a check", async () => {
  const e = await charge.charger(token, "ada", "app"), pr = e.prs[0];
  assert.equal(e.installe && e.signable, true); assert.equal(e.equipe, null);
  assert.equal(pr.etat, "signature"); assert.deepEqual(pr.robots.map((r) => r.etat), ["ok", "echec"]);
  assert.equal(pr.cartes[0].nonVerifie[0], "Le lien ouvert deux fois."); assert.equal(pr.changements[0].couleur, "jaune");
  assert.equal(modele.pourMoi(pr, "ada"), true); assert.equal(e.fichiers.length, 2);
  assert.deepEqual((await charge.code(token, e, "src/auth.ts"))[0], "export const x = 1;");
  assert.equal(await charge.code(token, e, "../../user"), null);
  await assert.rejects(charge.charger("nobody", "ada", "app"), { status: 401 });
  assert.equal((await charge.projets(token))[0].installe, true);
});

test("signing posts the exact phrase, once, and only for the version on screen", async () => {
  const bon = { owner: "ada", repo: "app", numero: 7, sha: SHA, profondeur: "full" };
  for (const [champ, v] of [["profondeur", "constructor"], ["profondeur", "lgtm"], ["owner", "../x"], ["repo", "a/b"], ["numero", NaN]]) assert.equal((await gh.signer(token, { ...bon, [champ]: v })).erreur, "demande");
  assert.equal((await gh.signer(token, { ...bon, sha: "b".repeat(40) })).erreur, "change");
  etat.fork = true; assert.equal((await gh.signer(token, bon)).erreur, "fork"); etat.fork = false;
  assert.equal(etat.commentaires.length, 0);
  assert.equal((await gh.signer(token, bon)).commentaire, 100);
  assert.equal((await gh.signer(token, { ...bon, profondeur: "skimmed" })).commentaire, 101);
  assert.deepEqual(etat.commentaires.map((c) => c.body), ["J'ai tout lu", "J'ai survolé"]);
});

test("zip: deflated, stored, missing, too big, not a zip", async () => {
  const { extraire } = await import("../lib/zip.js");
  for (const m of [0, 8]) assert.equal(extraire(zip("a.json", "{}", m), "a.json").toString(), "{}");
  assert.equal(extraire(zip("a.json", "{}"), "b.json"), null); assert.equal(extraire(Buffer.from("no"), "a"), null);
  assert.throws(() => extraire(zip("a", "x".repeat(5000)), "a", 100));
});

test("cards are data: broken or strange YAML does not break the screen", () => {
  for (const t of ["a: [", "- x", "", "review: 3\nscope: no"]) assert.ok(Array.isArray(modele.lireFiche("x.yaml", t).fichiers));
  assert.equal(modele.lireEquipe("members: 3").membres.length, 0); assert.equal(modele.lireEquipe(null), null);
});

test("examples: solo and team queues follow the seats", () => {
  const eq = ex.exemple("equipe"), solo = ex.exemple("solo");
  const file = (e, q) => e.prs.filter((p) => modele.pourMoi(p, q)).map((p) => p.numero);
  assert.deepEqual(file(eq, "sofia"), [412, 407]); assert.deepEqual(file(eq, "thomas"), [412]); assert.deepEqual(file(eq, "claire"), []);
  assert.deepEqual(file(solo, "sofia"), [412, 407, 405]); assert.equal(eq.prs[2].etat, "bloquee");
  assert.deepEqual(modele.echelle(eq.prs[0]).map((s) => s.etat), ["ok", "ok", "ok", "attente", "attente"]);
});

test("the first team file is one the validator reads", async () => {
  const { equipeYaml, lienProposer } = await import("../lib/equipe-yaml.js");
  const y = equipeYaml({ membres: [{ login: "@ada", securite: true }, { login: " " }], territoires: [{ nom: "paiement", chemins: "src/p/**, app/p/**", proprietaires: "@ada", critique: true }] });
  const t = modele.lireEquipe(y);
  assert.deepEqual([t.membres[0].login, t.territoires[0].chemins.length, t.specialites[0].nom], ["ada", 2, "securite"]);
  assert.equal(new URL(lienProposer("ada/app", "main", y)).searchParams.get("value"), y);
});
