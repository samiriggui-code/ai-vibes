import Link from "next/link";
import { GITHUB } from "@/lib/card";

type Lang = "fr" | "en";

// The reviewers' meeting place: GitHub issues are the directory. Profiles and
// requests are issue forms (.github/ISSUE_TEMPLATE/relecteur.yml and annonce.yml);
// this page only explains the rules and links to them. ai-vibes takes no fee,
// handles no payment and signs no contract: people agree directly.
const liste = (label: string) => `${GITHUB}/issues?q=is%3Aissue+is%3Aopen+label%3A${label}`;
const formulaire = (file: string) => `${GITHUB}/issues/new?template=${file}`;

const T = {
  fr: {
    home: "/", other: { href: "/en/reviewers/", label: "English" },
    kicker: "RELECTEURS · GRATUIT, EN TEST",
    title: "Des humains pour relire le code écrit par l'IA",
    lead: "L'IA écrit vite. Beaucoup d'équipes ne relisent pas, faute d'experts ou de temps. Et des développeurs se sentent remplacés par l'IA. Ici, les deux se trouvent : les équipes cherchent des relecteurs, les développeurs proposent leurs relectures.",
    principle: "ai-vibes fournit les outils et le lieu de rencontre. Il ne prend aucune commission, n'encaisse rien et n'est partie à aucun accord : vous vous entendez directement.",
    dev: { title: "Tu es développeur", text: "Publie ton profil : tes spécialités (sécurité, données, lisibilité…), tes langages, ta disponibilité et un lien public pour te contacter.", cta: "Publier mon profil", list: "Voir les annonces des équipes" },
    team: { title: "Tu es une équipe", text: "Décris ton besoin : le projet en une phrase, les spécialités recherchées, le volume de relecture et un lien pour vous contacter.", cta: "Publier une annonce", list: "Voir les profils de relecteurs" },
    howTitle: "Comment ça se passe",
    how: [
      ["Vous vous trouvez", "Profils et annonces sont publics, sur GitHub. Vous vous contactez par le lien de chacun."],
      ["Vous vous mettez d'accord", "Salaire, prestation ou bénévolat, accord de confidentialité : directement entre vous."],
      ["L'équipe donne l'accès", "Le relecteur devient collaborateur du dépôt en lecture seule, et l'équipe l'ajoute dans .aivibes/team.yaml : il peut commenter et signer, pas modifier le code."],
      ["Le relecteur signe", "Il commente « J'ai tout lu » ou « J'ai survolé » sur la pull request. GitHub prouve qui a signé, ai-vibes l'affiche."],
    ],
    rulesTitle: "Les règles",
    rules: [
      "Tout est public : pas d'e-mail, de téléphone, de code ni de secret dans un profil ou une annonce.",
      "Signer une relecture veut dire « j'ai relu », pas « ce code est sans défaut ».",
      "Un profil ou une annonce abusifs sont fermés. Pour signaler un abus, voir SECURITY.md.",
    ],
    why: "Pourquoi : que les projets aboutissent avec du code vérifié, propre et plus sûr, et redonner aux développeurs un rôle que l'IA ne remplace pas.",
    footer: "Réalisé par Claude, vérifié avec ai-vibes",
  },
  en: {
    home: "/en/", other: { href: "/relecteurs/", label: "Français" },
    kicker: "REVIEWERS · FREE, IN TESTING",
    title: "Humans to review the code AI writes",
    lead: "AI writes fast. Many teams do not review, for lack of experts or time. And some developers feel replaced by AI. Here they meet: teams look for reviewers, developers offer their reviews.",
    principle: "ai-vibes provides the tools and the meeting place. It takes no fee, handles no payment and is not a party to any agreement: you agree directly.",
    dev: { title: "You are a developer", text: "Publish your profile: your specialties (security, data, readability…), your languages, your availability and a public link to reach you.", cta: "Publish my profile", list: "See the teams' requests" },
    team: { title: "You are a team", text: "Describe what you need: the project in one sentence, the specialties you look for, how much review, and a link to reach you.", cta: "Post a request", list: "See reviewer profiles" },
    howTitle: "How it works",
    how: [
      ["You find each other", "Profiles and requests are public, on GitHub. You reach each other through the link each one gives."],
      ["You agree", "Salary, freelance or volunteer work, NDA: directly between you."],
      ["The team gives access", "The reviewer becomes a read-only collaborator, and the team adds them to .aivibes/team.yaml: they can comment and sign, not change the code."],
      ["The reviewer signs", "They comment \"J'ai tout lu\" (read it all) or \"J'ai survolé\" (skimmed) on the pull request. GitHub proves who signed, ai-vibes shows it."],
    ],
    rulesTitle: "The rules",
    rules: [
      "Everything is public: no email, phone, code or secret in a profile or a request.",
      "Signing a review means \"I read it\", not \"this code is flawless\".",
      "Abusive profiles or requests are closed. To report abuse, see SECURITY.md.",
    ],
    why: "Why: so projects ship with code that is checked, clean and safer, and so developers keep a role AI does not replace.",
    footer: "Made by Claude, checked with ai-vibes",
  },
};

export default function Relecteurs({ lang }: { lang: Lang }) {
  const t = T[lang];
  return (
    <main>
      <nav className="barre">
        <Link href={t.home} className="marque-mini">ai-vibes</Link>
        <div className="liens scroll" />
        <Link href={t.other.href} hrefLang={lang === "fr" ? "en" : "fr"} className="langue">{t.other.label}</Link>
      </nav>

      <section className="section" data-testid="relecteurs">
        <p className="marque">{t.kicker}</p>
        <h1 className="titre-relecteurs">{t.title}</h1>
        <p className="intro">{t.lead}</p>
        <p className="principe" data-testid="principe">{t.principle}</p>

        <div className="grille deux">
          {[["dev", "relecteur.yml", "annonce"], ["team", "annonce.yml", "relecteur"]].map(([k, form, other]) => {
            const c = t[k as "dev" | "team"];
            return (
              <article key={k} className="carte">
                <h3>{c.title}</h3>
                <p>{c.text}</p>
                <div className="boutons gauche">
                  <a className="bouton" href={formulaire(form)}>{c.cta}</a>
                  <a className="bouton fantome" href={liste(other)}>{c.list}</a>
                </div>
              </article>
            );
          })}
        </div>
      </section>

      <section className="section">
        <h2>{t.howTitle}</h2>
        <ol className="paliers quatre">
          {t.how.map(([h, p], i) => (
            <li key={h}><code>{i + 1}</code><h4>{h}</h4><p>{p}</p></li>
          ))}
        </ol>
      </section>

      <section className="section">
        <h2>{t.rulesTitle}</h2>
        <ul className="regles">
          {t.rules.map((r) => <li key={r}>{r}</li>)}
        </ul>
        <p className="citation">{t.why}</p>
      </section>

      <footer className="pied">
        <p>{t.footer}</p>
      </footer>
    </main>
  );
}
