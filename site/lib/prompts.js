// A conversation reconstructed from samir's real messages to Claude while
// building ai-vibes: same order, same ideas, rewritten with correct spelling
// and without rough language, at samir's request. Not verbatim.
// "did" is what the AI made of each message, per language.
export const PROMPTS = [
  {
    time: "13:58",
    text: "Dans le dépôt ai-vibes, crée une branche init/v0.1, ajoute la spec, le schéma, le validateur et le guide, puis ouvre une pull request vers main.",
    did: {
      fr: "Une branche, la spec, le schéma, le validateur, AGENTS.md et le guide pratique. Pull request n°1.",
      en: "A branch, the spec, the schema, the validator, AGENTS.md and the practical guide. Pull request #1.",
    },
  },
  {
    time: "14:01",
    text: "Il faut préparer la publication LinkedIn. Pas du texte : fais-moi le plus bel artefact possible.",
    did: { fr: "Un carrousel LinkedIn qui listait des principes.", en: "A LinkedIn carousel listing principles." },
  },
  {
    time: "14:28",
    text: "Ça ne veut rien dire. C'est joli, mais ça ne raconte rien.",
    did: {
      fr: "Le carrousel part à la poubelle. Retour à la question de fond.",
      en: "The carousel goes in the bin. Back to the real question.",
    },
  },
  {
    time: "15:24",
    text: "D'accord, mais qu'est-ce que j'apporte ? Qu'est-ce qu'ai-vibes apporte de plus que le reste ? C'est ça que je te demande : la valeur ajoutée.",
    did: {
      fr: "La vraie réponse : l'honnêteté obligatoire, des déclarations vérifiées par la CI, un format simple et neutre.",
      en: "The real answer: mandatory honesty, declarations checked by CI, a simple vendor-neutral format.",
    },
  },
  {
    time: "15:28",
    text: "On fait un site : une landing page qui se présente elle-même. On y met toutes nos idées et ce qu'il faut faire pour que le code soit traçable et vérifiable. Elle servira de témoin d'une nouvelle façon de voir le vibe coding.",
    did: { fr: "Cette page, qui affiche sa propre fiche.", en: "This page, which shows its own card." },
  },
  {
    time: "15:28",
    text: "En Next.js !",
    did: { fr: "Next.js, exporté en pages statiques.", en: "Next.js, exported as static pages." },
  },
  {
    time: "15:29",
    text: "Et du Python pour les tests, les IA aiment bien. Raconte le parcours d'une IA qui code correctement : branche, tests, pull request, merge. La page parlera d'elle-même et du process qu'on met en place.",
    did: {
      fr: "Des tests en Python, et la section « Le parcours », racontée avec ce qui s'est vraiment passé.",
      en: "Python tests, and the journey section, told with what really happened.",
    },
  },
  {
    time: "15:31",
    text: "On publie la landing sur Vercel, et on met des captures dans le README de GitHub, avec la doc étape par étape.",
    did: {
      fr: "Une config Vercel, des captures d'écran dans le README, et le parcours pas à pas dans docs/.",
      en: "A Vercel config, screenshots in the README, and the step-by-step guide in docs/.",
    },
  },
  {
    time: "15:34",
    text: "On s'inspirera de la landing pour le post LinkedIn. Le dépôt servira de démo à ceux qui veulent adopter la méthode.",
    did: { fr: "Le dépôt devient une démo qu'on peut copier.", en: "The repository becomes a demo anyone can copy." },
  },
  {
    time: "15:44",
    text: "Il ne faut pas décourager les gens de vibe coder. Une idée vaut de l'or, même si on ne sait pas coder. Ne pas savoir coder, ce n'est pas une tare.",
    did: {
      fr: "Une nouvelle accroche, « Ne pas savoir coder n'est pas une tare » en grand, et une histoire où la personne qui garde la main sur son projet ne sait pas coder.",
      en: "A new headline, \"Not knowing how to code is not a flaw\" in large type, and a story where the person who keeps control of the project can't code.",
    },
  },
  {
    time: "15:52",
    text: "Rends le front un peu plus beau, et montre la conversation pour qu'on voie comment j'ai construit cette idée.",
    did: { fr: "Ce nouveau design, et cette section.", en: "This new design, and this section." },
  },
];
