// All visible text, French first. Keep both languages in step.
export const T = {
  fr: {
    lang: "fr",
    other: { href: "/en/", label: "English" },
    nav: [
      ["#histoire", "L'histoire"],
      ["#parcours", "Le parcours"],
      ["#faire", "Ce qu'il faut faire"],
      ["#preuve", "La preuve"],
    ],
    hero: {
      pendingTitle: "Cette page a été écrite par une IA. Personne ne l'a encore relue.",
      doneTitle: "Cette page a été écrite par une IA. Voici qui l'a relue, et à quel point.",
      lead:
        "Elle vous le dit, parce que c'est toute l'idée d'ai-vibes : chaque changement de code arrive avec une fiche courte qui dit qui l'a écrit, pourquoi, ce qu'il a le droit de faire, et surtout ce que personne n'a vérifié.",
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
    story: {
      title: "Mardi, 23 h 40. Le site du client ne répond plus.",
      lead:
        "Un freelance a livré une boutique il y a trois semaines. Une bonne partie du code a été écrite avec une IA. Ce soir, les commandes ne passent plus. Deux façons de vivre la nuit qui suit.",
      note: "Scénario illustratif.",
      without: "Sans fiche",
      with: "Avec une fiche ai-vibes",
      a: [
        ["23:40", "Alerte : les commandes échouent."],
        ["23:58", "Le fichier en cause fait 300 lignes. Personne ne se souvient de l'avoir écrit."],
        ["00:35", "Il appelle une API externe. Pourquoi ? Aucune trace, aucun ticket."],
        ["02:10", "On réécrit en urgence, à l'aveugle, en espérant ne rien casser d'autre."],
      ],
      b: [
        ["23:40", "Alerte : les commandes échouent."],
        ["23:43", "La fiche du fichier : écrit par IA, envoie les commandes à l'API du transporteur, network: true."],
        ["23:45", "not_checked : « comportement si l'API ne répond pas ». review.depth : skimmed."],
        ["23:55", "On sait où chercher : le cas que personne n'avait vérifié. Correctif, nouvelle fiche, au lit."],
      ],
    },
    ideas: {
      title: "Trois idées, et rien de plus",
      items: [
        {
          h: "Ce qui n'a pas été vérifié est écrit noir sur blanc.",
          p: "Deux champs obligatoires forcent l'honnêteté : not_checked liste ce que personne n'a testé, review.depth dit si l'humain a lu le code en entier, l'a survolé, ou pas du tout. Une liste vide est une affirmation, pas un oubli.",
          code: "not_checked:\n  - Comportement si l'API ne répond pas\n  - Affichage sur Safari iOS\nreview:\n  by: samir\n  depth: skimmed",
        },
        {
          h: "La fiche dit « pas de réseau ». La CI vérifie.",
          p: "On ne croit pas la fiche sur parole. Le validateur relit le code : si la fiche déclare network: false et que le code appelle le réseau, la pull request est bloquée.",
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
        ["Une branche, jamais main", "L'IA travaille sur sa propre branche. main reste toujours une version qui marche.", "Cette page : branche claude/project-thread-574sn1."],
        ["Un plan court", "Un seul objectif par changement, relisible en un quart d'heure.", "Cette page : une landing page Next.js exportée en statique, avec des tests en Python."],
        ["Le code", "Des noms clairs, pas de secret dans le code, aucune dépendance sans raison.", "Cette page : Next.js, React et une lib YAML. Aucun appel réseau dans le navigateur."],
        ["Les tests", "Écrits avec le code. Le langage des tests n'a pas besoin d'être celui du site.", "Cette page : pytest relit le HTML construit et vérifie que la fiche et la relecture sont affichées telles quelles."],
        ["La fiche", "Remplie par l'IA : origine, pourquoi, capacités, risques, ce qui n'est pas vérifié. La relecture reste vide.", "Cette page : .aivibes/fiches/2026-12-11-landing-page.yaml."],
        ["La pull request", "Le modèle de PR rappelle les cases ai-vibes à cocher.", "Cette page : une PR vers main, assignée à son relecteur."],
        ["La CI", "Valide la fiche contre le code, lance les tests. Rien ne passe si la fiche ment.", ""],
        ["La relecture humaine", "Un humain lit, puis écrit honnêtement à quel point il a lu. L'IA ne remplit jamais ce champ.", ""],
        ["Merge et mise en ligne", "Fusion dans main, déploiement automatique, la branche est supprimée.", ""],
      ],
      ci: {
        none: "Cet aperçu n'a pas été construit par la CI : pas de rapport de validation.",
        ok: (v) => `Rapport de ce build : ${v.cards} fiche(s), ${v.errors} erreur(s), ${v.warnings} avertissement(s).`,
        ko: (v) => `Rapport de ce build : ${v.errors} erreur(s). La page les affiche quand même, plus bas.`,
      },
      review: {
        pending: "Personne ne l'a encore fait. Cette étape attend samir.",
        done: (r, d) => `Relue par ${r.by} le ${r.date} : ${d}.`,
      },
      deploy: {
        yes: "Vous lisez la version en ligne : le déploiement n'a lieu que si les tests passent.",
        no: "Pas encore fusionnée : vous regardez un aperçu.",
      },
    },
    todo: {
      title: "Ce qu'il faut faire pour que votre code soit traçable",
      steps: [
        ["Copiez AGENTS.md à la racine", "La plupart des assistants de code le lisent et écriront une fiche dans .aivibes/fiches/ à chaque changement."],
        ["Branchez le validateur sur vos PR", "Un workflow GitHub, un script Python, un schéma. Une fiche manquante, fausse ou périmée bloque la fusion."],
        ["Relisez, puis dites la vérité", "Remplissez review.by et review.depth. « survolé » est une réponse honnête, et elle restera visible."],
        ["Gardez les règles de base", "Une branche par tâche, des petits pas, des tests, aucun secret dans le code. Le guide pratique les détaille."],
      ],
      links: [["AGENTS.md", "/blob/main/AGENTS.md"], ["Le guide pratique", "/blob/main/guide/fr/guide-pratique.md"], ["La spécification", "/blob/main/SPEC.md"]],
    },
    who: {
      title: "Pour qui",
      items: [
        ["Freelances et agences", "Vous livrez du code écrit avec une IA à un client. Le jour où il demande « qui a écrit ça, et qui l'a vérifié ? », la réponse est dans le dépôt."],
        ["Équipes", "Vous savez enfin ce qui a vraiment été relu, ce qui a été survolé, et ce qui ne l'a pas été du tout."],
      ],
    },
    proof: {
      title: "La preuve : la fiche de cette page",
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
      ["#histoire", "The story"],
      ["#parcours", "The journey"],
      ["#faire", "What to do"],
      ["#preuve", "The proof"],
    ],
    hero: {
      pendingTitle: "An AI wrote this page. Nobody has reviewed it yet.",
      doneTitle: "An AI wrote this page. Here is who reviewed it, and how closely.",
      lead:
        "It tells you so, because that is the whole idea of ai-vibes: every code change ships with a short card saying who wrote it, why, what it is allowed to do, and above all what nobody checked.",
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
    story: {
      title: "Tuesday, 11:40 pm. The client's site is down.",
      lead:
        "A freelancer shipped an online shop three weeks ago. Much of the code was written with an AI. Tonight, orders fail. Two ways to spend the night.",
      note: "Illustrative scenario.",
      without: "Without a card",
      with: "With an ai-vibes card",
      a: [
        ["23:40", "Alert: orders are failing."],
        ["23:58", "The culprit file is 300 lines long. Nobody remembers writing it."],
        ["00:35", "It calls an external API. Why? No trace, no ticket."],
        ["02:10", "An emergency rewrite, blind, hoping nothing else breaks."],
      ],
      b: [
        ["23:40", "Alert: orders are failing."],
        ["23:43", "The file's card: AI-written, sends orders to the carrier's API, network: true."],
        ["23:45", "not_checked: \"behaviour when the API does not answer\". review.depth: skimmed."],
        ["23:55", "You know where to look: the case nobody checked. Fix, new card, bed."],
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
