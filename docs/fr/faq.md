# FAQ

[English version](../en/faq.md) · [Documentation](README.md)

### ai-vibes est-il contre le vibe coding ?

Non, c'est l'inverse. L'IA permet à des gens qui n'ont jamais appris à coder de construire ce qu'ils imaginent, et ne pas savoir coder n'est pas une tare. ai-vibes leur donne de quoi répondre de leur code d'égal à égal avec un développeur : d'où il vient, pourquoi il existe, ce qu'il peut faire, et ce qui a été vérifié. Ce qu'il refuse, c'est de ne pas savoir ce qu'on a livré.

### Faut-il être développeur pour l'utiliser ?

Non. Si ton assistant lit `AGENTS.md`, c'est lui qui écrit les fiches. Ta part, c'est le bloc `review` : dire honnêtement si tu as lu le code. `depth: none` est une réponse valable.

### Est-ce que ça ralentit les développeurs ?

Une fiche fait une vingtaine de lignes et c'est l'IA qui l'écrit. Le validateur tourne en une seconde. Si ça ralentissait une équipe, elle le contournerait ; c'est pour ça que le format reste court.

### Quelqu'un peut-il simplement mentir dans la fiche ?

On peut y écrire n'importe quoi, mais certains mensonges sont attrapés : une fiche qui dit `network: false` sur un fichier couvert qui appelle `fetch(` est refusée, comme un fichier de code modifié sans fiche quand la CI tourne avec `--base`. Les appels que les motifs ne connaissent pas, ou construits en morceaux, ne sont pas vus : voir [ce que le validateur ne fait pas](validateur.md#ce-quil-ne-fait-pas). Le reste repose sur l'humain qui signe, et sur le fait que sa signature reste dans l'historique Git, avec son nom.

### Détecte-t-il le code écrit par une IA ?

Non. Personne ne sait le faire de façon fiable. `origin` est déclaré par celui qui écrit la fiche. Les outils qui l'enregistrent au moment de la génération peuvent mettre `origin.captured: true`.

### Pourquoi du YAML et pas une base de données ou un service en ligne ?

Parce que la fiche doit vivre à côté du code, dans la même pull request, relue et versionnée avec lui, lisible par un humain, et utilisable hors ligne sans compte. Un fichier texte dans Git fait tout ça.

### Et par rapport à CodeRabbit, à la revue de Copilot ou aux autres relecteurs IA ?

Ils commentent un diff pendant la relecture. ai-vibes garde dans le dépôt une trace durable et structurée : origine, raison, capacités déclarées, risques, ce qui n'a pas été vérifié, et à quel point un humain a lu. Les deux vont bien ensemble : ce dépôt utilise CodeRabbit sur ses propres pull requests.

### Faut-il mettre le prompt dans la fiche ?

Non. Les prompts contiennent souvent des détails confidentiels. La spec permet un hash et une référence vers l'endroit où tu le gardes (`prompt.hash`, `prompt.ref`), jamais le texte.

### Quels langages sont pris en charge ?

Tout ce qui est dans Git. Le contrôle de couverture connaît les extensions de code habituelles ; les contrôles réseau et commandes connaissent les appels courants en JS/TS, Python, Go, PHP et Ruby. Ajoute les tiens : voir [Adapter le validateur](validateur.md#ladapter).

### C'est gratuit ? Je peux l'utiliser au travail ?

Oui. Code sous MIT, documentation sous CC BY 4.0. Forke-le, modifie-le, utilise-le dans des projets commerciaux.
