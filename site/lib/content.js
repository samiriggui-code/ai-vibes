// All visible text, French first. Keep both languages in step.
export const T = {
  fr: {
    lang: "fr",
    other: { href: "/en/", label: "English" },
    nav: [
      ["#prompts", "Les prompts"],
      ["#histoire", "L'histoire"],
      ["#parcours", "Le parcours"],
      ["#faire", "Ce qu'il faut faire"],
      ["#preuve", "La preuve"],
    ],
    hero: {
      title: "Ton idée vaut de l'or. Construis-la avec l'IA, et assume chaque ligne.",
      lead:
        "Avec ai-vibes, chaque changement de code arrive avec une fiche courte : qui l'a écrit, pourquoi, ce qu'il a le droit de faire, et ce que personne n'a encore vérifié. Cette page en est la preuve. Une IA l'a écrite, et elle te montre sa fiche, même quand personne ne l'a encore relue.",
      cta: ["Voir sa fiche complète", "Adopter ai-vibes"],
      cardLabel: "La fiche de cette page, lue au moment du build",
      fields: {
        origin: "Écrite par",
        purpose: "Ce qu'elle fait",
        network: "Appels réseau",
        notChecked: "Pas vérifié",
        review: "Relecture humaine",
      },
      yes: "oui",
      no: "non",
      pending: "en attente",
      depth: { none: "validée sans lire le code", skimmed: "survolée", full: "lue en entier" },
    },
    manifesto: {
      title: "Ne pas savoir coder n'est pas une tare.",
      items: [
        ["L'idée d'abord", "Beaucoup de gens ont eu la bonne idée. Jusqu'ici, il fallait la confier à un développeur, puis faire ce qu'il disait possible. Avec l'IA, celui qui a l'idée peut enfin la construire lui-même, la tester, et sortir des sentiers battus."],
        ["Ce qui manquait, c'est la crédibilité", "Le jour où un client, un associé ou un développeur demande « qui a écrit ça, et c'est fiable ? », il faut une réponse. Pas un « l'IA l'a fait, ça marche »."],
        ["La fiche, c'est cette réponse", "Elle te permet de défendre ton code, d'en discuter d'égal à égal avec un développeur, et de lui montrer exactement où regarder. Tu restes aux commandes de ton projet."],
      ],
    },
    prompts: {
      title: "Comment cette idée est née, en une conversation",
      lead:
        "samir, le créateur d'ai-vibes, n'a pas écrit de cahier des charges. Il a écrit des messages à Claude, vite, depuis son téléphone. En face de chacun, ce que l'IA en a fait.",
      me: "samir",
      ai: "Ce que l'IA en a fait",
      note:
        "Conversation reconstituée d'après la vraie : mêmes étapes, mêmes idées, orthographe corrigée et langage adouci. La spécification demande de garder les vrais prompts hors du dépôt, et c'est ce que nous avons fait.",
    },
    story: {
      title: "Mardi, 23 h 40. La boutique ne répond plus.",
      lead:
        "Inès n'est pas développeuse. Elle a construit sa boutique en ligne avec une IA, et ça marche depuis trois semaines. Ce soir, les commandes ne passent plus. Elle appelle un développeur. Deux façons de vivre la nuit qui suit.",
      note: "Scénario illustratif.",
      without: "Sans fiche",
      with: "Avec une fiche ai-vibes",
      a: [
        ["23:40", "Alerte : les commandes échouent."],
        ["00:10", "Le développeur ouvre le code. 300 lignes, aucune trace de qui a écrit quoi, ni pourquoi."],
        ["00:50", "« Je ne sais pas ce que fait ce code. Il faut tout réécrire. »"],
        ["02:30", "Inès n'a pas d'argument. Le projet lui échappe."],
      ],
      b: [
        ["23:40", "Alerte : les commandes échouent."],
        ["23:50", "Inès envoie la fiche : écrit par IA, envoie les commandes à l'API du transporteur, network: true."],
        ["23:52", "Le développeur lit not_checked : « comportement si l'API ne répond pas », et sait où regarder."],
        ["00:15", "Correctif ciblé, nouvelle fiche. Le reste du code reste. Inès garde son projet."],
      ],
    },
    ideas: {
      title: "Trois idées, et rien de plus",
      items: [
        {
          h: "Ce qui n'a pas été vérifié est écrit noir sur blanc.",
          p: "Deux champs obligatoires forcent l'honnêteté : not_checked liste ce que personne n'a testé, review.depth dit si l'humain a lu le code en entier, l'a survolé, ou pas du tout. Une liste vide est une affirmation, pas un oubli.",
          code: "not_checked:\n  - Comportement si l'API ne répond pas\n  - Affichage sur Safari iOS\nreview:\n  by: samir\n  depth: skimmed",
        },
        {
          h: "La fiche dit « pas de réseau ». La CI vérifie.",
          p: "On ne croit pas la fiche sur parole. Le validateur relit le code : si la fiche déclare network: false et que le code appelle le réseau, la pull request est bloquée.",
          code:
            "$ python scripts/validate_fiches.py\nERROR    2026-12-02-livraison.yaml: declares network: false\n         but code looks networked: lib/livraison.ts\n\n1 card(s) checked, 1 error(s), 0 warning(s).",
        },
        {
          h: "Un fichier YAML. N'importe quel langage, n'importe quelle IA.",
          p: "Pas de plateforme, pas de compte, pas de fournisseur imposé. Un AGENTS.md à la racine suffit pour que la plupart des assistants de code écrivent la fiche eux-mêmes, dès demain.",
          code:
            "mon-projet/\n├── AGENTS.md\n├── .aivibes/\n│   └── fiches/\n│       └── 2026-12-11-panier.yaml\n└── src/ …",
        },
      ],
    },
    journey: {
      title: "Le parcours d'une IA qui code correctement",
      lead:
        "Voici les étapes que nous demandons à toute IA de suivre. Chacune est illustrée par ce qui s'est réellement passé pour construire cette page.",
      states: { done: "fait", now: "en attente", todo: "à venir" },
      steps: [
        ["Une branche, jamais main", "L'IA travaille sur sa propre branche. main reste toujours une version qui marche.", "Cette page : branche claude/project-thread-574sn1."],
        ["Un plan court", "Un seul objectif par changement, relisible en un quart d'heure.", "Cette page : une landing page Next.js exportée en statique, avec des tests en Python."],
        ["Le code", "Des noms clairs, pas de secret dans le code, aucune dépendance sans raison.", "Cette page : Next.js, React et une lib YAML. Aucun appel réseau dans le navigateur."],
        ["Les tests", "Écrits avec le code. Le langage des tests n'a pas besoin d'être celui du site.", "Cette page : pytest relit le HTML construit et vérifie que la fiche et la relecture sont affichées telles quelles."],
        ["La fiche", "Remplie par l'IA : origine, pourquoi, capacités, risques, ce qui n'est pas vérifié. La relecture reste vide.", "Cette page : .aivibes/fiches/2026-12-11-landing-page.yaml."],
        ["La pull request", "Le modèle de PR rappelle les cases ai-vibes à cocher.", "Cette page : une PR vers main, assignée à son relecteur."],
        ["La CI", "Valide la fiche contre le code, lance les tests. Rien ne passe si la fiche ment.", ""],
        ["La relecture humaine", "Un humain lit, puis écrit honnêtement à quel point il a lu. L'IA ne remplit jamais ce champ.", ""],
        ["Merge et mise en ligne", "Fusion dans main, déploiement automatique, la branche est supprimée.", ""],
      ],
      ci: {
        none: "Cet aperçu n'a pas été construit par la CI : pas de rapport de validation.",
        ok: (v) => `Rapport de ce build : ${v.cards} fiche(s), ${v.errors} erreur(s), ${v.warnings} avertissement(s).`,
        ko: (v) => `Rapport de ce build : ${v.errors} erreur(s). La page les affiche quand même, plus bas.`,
      },
      review: {
        pending: "Personne ne l'a encore fait. Cette étape attend samir.",
        done: (r, d) => `Relue par ${r.by} le ${r.date} : ${d}.`,
      },
      deploy: {
        yes: "Vous lisez la version en ligne : le déploiement n'a lieu que si les tests passent.",
        no: "Pas encore fusionnée : vous regardez un aperçu.",
      },
    },
    todo: {
      title: "Ce qu'il faut faire pour que votre code soit traçable",
      steps: [
        ["Copiez AGENTS.md à la racine", "La plupart des assistants de code le lisent et écriront une fiche dans .aivibes/fiches/ à chaque changement."],
        ["Branchez le validateur sur vos PR", "Un workflow GitHub, un script Python, un schéma. Une fiche manquante, fausse ou périmée bloque la fusion."],
        ["Relisez, puis dites la vérité", "Remplissez review.by et review.depth. « survolé » est une réponse honnête, et elle restera visible."],
        ["Gardez les règles de base", "Une branche par tâche, des petits pas, des tests, aucun secret dans le code. Le guide pratique les détaille."],
      ],
      links: [["AGENTS.md", "/blob/main/AGENTS.md"], ["Le guide pratique", "/blob/main/guide/fr/guide-pratique.md"], ["La spécification", "/blob/main/SPEC.md"]],
    },
    who: {
      title: "Pour qui",
      items: [
        ["Porteurs d'idées", "Vous ne codez pas, mais vous construisez avec l'IA. La fiche vous donne les mots pour défendre votre projet face à un client, un investisseur ou un développeur."],
        ["Freelances et agences", "Vous livrez du code écrit avec une IA à un client. Le jour où il demande « qui a écrit ça, et qui l'a vérifié ? », la réponse est dans le dépôt."],
        ["Équipes", "Vous savez enfin ce qui a vraiment été relu, ce qui a été survolé, et ce qui ne l'a pas été du tout."],
      ],
    },
    proof: {
      title: "La preuve : la fiche de cette page",
      lead:
        "Cette section est générée au build, directement depuis le dépôt. Si la fiche ment, la CI le voit. Si personne ne relit, ça s'affiche ici.",
      card: "La fiche",
      report: "Le rapport du validateur",
      noReport: "Pas de rapport pour ce build (aperçu local).",
      noCard: "Aucune fiche trouvée pour ce site. C'est exactement ce que le validateur doit refuser.",
      source: "Voir le fichier sur GitHub",
      commit: "Build du commit",
    },
    limits: {
      title: "Ce qu'ai-vibes ne fait pas",
      items: [
        "Une fiche décrit, elle ne certifie pas. Une fiche valide n'est pas une preuve de sécurité.",
        "Le contrôle des capacités est une recherche de motifs, pas une analyse complète du code.",
        "Il reste à prouver que les développeurs remplissent vraiment les fiches. Essayez sur un vrai projet et racontez-nous.",
      ],
      cta: "Ouvrir le dépôt sur GitHub",
    },
    footer: "ai-vibes v0.1, brouillon ouvert. Code sous licence MIT, spécification sous CC BY 4.0.",
  },

  en: {
    lang: "en",
    other: { href: "/", label: "Français" },
    nav: [
      ["#prompts", "The prompts"],
      ["#histoire", "The story"],
      ["#parcours", "The journey"],
      ["#faire", "What to do"],
      ["#preuve", "The proof"],
    ],
    hero: {
      title: "Your idea is gold. Build it with AI, and stand behind every line.",
      lead:
        "With ai-vibes, every code change ships with a short card: who wrote it, why, what it is allowed to do, and what nobody has checked yet. This page is the proof. An AI wrote it, and it shows you its card, even while nobody has reviewed it.",
      cta: ["See its full card", "Adopt ai-vibes"],
      cardLabel: "This page's card, read at build time",
      fields: {
        origin: "Written by",
        purpose: "What it does",
        network: "Network calls",
        notChecked: "Not checked",
        review: "Human review",
      },
      yes: "yes",
      no: "no",
      pending: "pending",
      depth: { none: "approved without reading the code", skimmed: "skimmed", full: "read in full" },
    },
    manifesto: {
      title: "Not knowing how to code is not a flaw.",
      items: [
        ["The idea comes first", "Plenty of people have had the right idea. Until now, they had to hand it to a developer and settle for what the developer said was possible. With AI, the person with the idea can finally build it, test it, and go off the beaten path."],
        ["What was missing is credibility", "The day a client, a partner or a developer asks \"who wrote this, and can we trust it?\", you need an answer. Not \"the AI did it, it works\"."],
        ["The card is that answer", "It lets you defend your code, discuss it as an equal with a developer, and show them exactly where to look. You stay in charge of your project."],
      ],
    },
    prompts: {
      title: "How this idea was born, in one conversation",
      lead:
        "samir, who created ai-vibes, did not write a specification. He wrote messages to Claude, quickly, from his phone, in French. Next to each one, what the AI made of it.",
      me: "samir",
      ai: "What the AI made of it",
      note:
        "Conversation reconstructed from the real one: same steps, same ideas, spelling fixed and language softened. The specification says to keep real prompts out of the repository, and that is what we did.",
    },
    story: {
      title: "Tuesday, 11:40 pm. The shop is down.",
      lead:
        "Inès is not a developer. She built her online shop with an AI, and it has worked for three weeks. Tonight, orders fail. She calls a developer. Two ways to spend the night.",
      note: "Illustrative scenario.",
      without: "Without a card",
      with: "With an ai-vibes card",
      a: [
        ["23:40", "Alert: orders are failing."],
        ["00:10", "The developer opens the code. 300 lines, no trace of who wrote what, or why."],
        ["00:50", "\"I don't know what this code does. It all needs rewriting.\""],
        ["02:30", "Inès has no argument left. The project slips away from her."],
      ],
      b: [
        ["23:40", "Alert: orders are failing."],
        ["23:50", "Inès sends the card: AI-written, sends orders to the carrier's API, network: true."],
        ["23:52", "The developer reads not_checked: \"behaviour when the API does not answer\", and knows where to look."],
        ["00:15", "A targeted fix, a new card. The rest of the code stays. Inès keeps her project."],
      ],
    },
    ideas: {
      title: "Three ideas, nothing more",
      items: [
        {
          h: "What was not checked is written down.",
          p: "Two required fields force honesty: not_checked lists what nobody tested, review.depth says whether the human read the code in full, skimmed it, or not at all. An empty list is a claim, not an oversight.",
          code: "not_checked:\n  - Behaviour when the API does not answer\n  - Layout on iOS Safari\nreview:\n  by: samir\n  depth: skimmed",
        },
        {
          h: "The card says \"no network\". CI checks.",
          p: "The card is not taken at its word. The validator reads the code: if the card declares network: false and the code calls the network, the pull request is blocked.",
          code:
            "$ python scripts/validate_fiches.py\nERROR    2026-12-02-shipping.yaml: declares network: false\n         but code looks networked: lib/shipping.ts\n\n1 card(s) checked, 1 error(s), 0 warning(s).",
        },
        {
          h: "One YAML file. Any language, any AI.",
          p: "No platform, no account, no vendor. An AGENTS.md at the root is enough for most coding assistants to write the card themselves, starting tomorrow.",
          code:
            "my-project/\n├── AGENTS.md\n├── .aivibes/\n│   └── fiches/\n│       └── 2026-12-11-cart.yaml\n└── src/ …",
        },
      ],
    },
    journey: {
      title: "The journey of an AI that codes properly",
      lead: "These are the steps we ask every AI to follow. Each one shows what actually happened while building this page.",
      states: { done: "done", now: "waiting", todo: "next" },
      steps: [
        ["A branch, never main", "The AI works on its own branch. main always stays a working version.", "This page: branch claude/project-thread-574sn1."],
        ["A short plan", "One goal per change, reviewable in fifteen minutes.", "This page: a Next.js landing page exported as static files, with Python tests."],
        ["The code", "Clear names, no secrets in code, no dependency without a reason.", "This page: Next.js, React and a YAML library. No network calls in the browser."],
        ["The tests", "Written with the code. Tests need not be in the site's language.", "This page: pytest reads the built HTML and checks the card and review are shown as they are."],
        ["The card", "Filled in by the AI: origin, why, capabilities, risks, what was not checked. Review stays empty.", "This page: .aivibes/fiches/2026-12-11-landing-page.yaml."],
        ["The pull request", "The PR template lists the ai-vibes boxes to tick.", "This page: a PR to main, assigned to its reviewer."],
        ["CI", "Checks the card against the code, runs the tests. Nothing passes if the card lies.", ""],
        ["Human review", "A human reads, then honestly writes how closely. The AI never fills this in.", ""],
        ["Merge and release", "Merged into main, deployed automatically, branch deleted.", ""],
      ],
      ci: {
        none: "This preview was not built by CI: no validation report.",
        ok: (v) => `This build's report: ${v.cards} card(s), ${v.errors} error(s), ${v.warnings} warning(s).`,
        ko: (v) => `This build's report: ${v.errors} error(s). The page shows them anyway, below.`,
      },
      review: {
        pending: "Nobody has done it yet. This step is waiting for samir.",
        done: (r, d) => `Reviewed by ${r.by} on ${r.date}: ${d}.`,
      },
      deploy: {
        yes: "You are reading the live version: deployment only happens when the tests pass.",
        no: "Not merged yet: you are looking at a preview.",
      },
    },
    todo: {
      title: "What to do to make your code traceable",
      steps: [
        ["Copy AGENTS.md to your root", "Most coding assistants read it and will write a card in .aivibes/fiches/ for every change."],
        ["Plug the validator into your PRs", "One GitHub workflow, one Python script, one schema. A missing, false or stale card blocks the merge."],
        ["Review, then tell the truth", "Fill in review.by and review.depth. \"skimmed\" is an honest answer, and it stays visible."],
        ["Keep the basics", "One branch per task, small steps, tests, no secrets in code. The practical guide covers them."],
      ],
      links: [["AGENTS.md", "/blob/main/AGENTS.md"], ["Practical guide", "/blob/main/guide/en/practical-guide.md"], ["Specification", "/blob/main/SPEC.md"]],
    },
    who: {
      title: "Who it is for",
      items: [
        ["Idea makers", "You don't code, but you build with AI. The card gives you the words to defend your project to a client, an investor or a developer."],
        ["Freelancers and agencies", "You ship AI-written code to a client. The day they ask \"who wrote this, and who checked it?\", the answer is in the repository."],
        ["Teams", "You finally know what was really reviewed, what was skimmed, and what was not read at all."],
      ],
    },
    proof: {
      title: "The proof: this page's card",
      lead: "This section is generated at build time, straight from the repository. If the card lies, CI sees it. If nobody reviews, it shows here.",
      card: "The card",
      report: "The validator's report",
      noReport: "No report for this build (local preview).",
      noCard: "No card found for this site. That is exactly what the validator must reject.",
      source: "See the file on GitHub",
      commit: "Built from commit",
    },
    limits: {
      title: "What ai-vibes does not do",
      items: [
        "A card describes; it does not certify. A valid card is not proof of security.",
        "The capability check is pattern matching, not a full code analysis.",
        "It remains to be shown that developers really fill in the cards. Try it on a real project and tell us.",
      ],
      cta: "Open the repository on GitHub",
    },
    footer: "ai-vibes v0.1, open draft. Code under MIT, specification under CC BY 4.0.",
  },
};
