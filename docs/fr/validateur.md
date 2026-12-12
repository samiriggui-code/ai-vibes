# Le validateur

[English version](../en/validator.md) · [Documentation](README.md)

[`scripts/validate_fiches.py`](../../scripts/validate_fiches.py) lit chaque fiche de `.aivibes/fiches/`, la compare au code, et sort avec `0` (accepté) ou `1` (refusé). C'est un court point d'entrée plus de petites règles dans [`scripts/aivibes/`](../../scripts/aivibes/) (environ 700 lignes de Python en tout) avec deux dépendances, PyYAML et jsonschema : tu peux le lire avant de lui faire confiance. Depuis la v0.2, il donne aussi un niveau de confiance à chaque fichier de code et peut écrire un rapport (`--report rapport.md`), et tu peux ajouter tes propres règles : voir le [README](../../README.fr.md#ajoute-tes-propres-règles).

## Utilisation

```bash
python scripts/validate_fiches.py [--base <ref git>] [--allow-pending-review]
```

| Option | Effet |
| --- | --- |
| *(aucune)* | Vérifie toutes les fiches. Une fiche sans relecture humaine est une erreur. |
| `--base origin/main` | Exige en plus que chaque fichier de code modifié depuis `origin/main` soit couvert par une fiche. C'est ce qu'utilise la CI. |
| `--allow-pending-review` | Une relecture humaine manquante devient un avertissement. Pour travailler en local et pour l'IA, jamais pour le contrôle avant fusion. |

Lance-le depuis la racine de ton projet : il cherche `.aivibes/fiches/` dans le dossier courant.

## Ce qu'il vérifie, dans l'ordre

Pour chaque fiche :

1. **Aucun secret dans la fiche.** Motifs pour les clés de type OpenAI (`sk-…`), les jetons GitHub (`ghp_…`), les clés AWS (`AKIA…`), les blocs de clé privée et les jetons Slack. → erreur.
2. **YAML valide** et **conforme au [schéma](../../schema/fiche.schema.json)** : champs obligatoires, valeurs permises, aucune clé inconnue (une faute comme `capabilites` est attrapée), `origin.model` obligatoire pour `ai` et `mixed`, au moins un risque pour `ai` et `mixed`. Une date sans guillemets (`date: 2026-12-11`) est acceptée. → erreur.
3. **Chaque fichier de `scope.files` existe.** → erreur.
4. **Aucun secret dans les fichiers couverts**, mêmes motifs qu'à l'étape 1. Les fichiers binaires (images, polices) sont ignorés, sauf les fichiers de code, toujours lus. → erreur.
5. **Relecture humaine.** `review.by` ou `review.date` encore à `TODO` (une valeur vide échoue déjà au schéma, étape 2) → erreur (avertissement avec `--allow-pending-review`). `review.depth: none` → avertissement : permis, mais affiché.
6. **Pas périmée.** Si la fiche a un `scope.hash`, il est recalculé ; s'il ne correspond plus, le code a changé après la relecture. → erreur.
7. **Réseau.** Si `capabilities.network` vaut `false`, tous les fichiers couverts sauf le texte (`.md`, `.markdown`, `.rst`, `.txt`, `.adoc`) sont fouillés, HTML et fichiers de configuration compris, à la recherche d'appels réseau courants : `fetch(`, `axios`, `requests.get/post/…`, `urllib`, `httpx`, `http.Get/Post/NewRequest` en Go, `curl_exec` en PHP, `Net::HTTP` en Ruby, `WebSocket(`. → erreur.
8. **Commandes.** Si `capabilities.shell` vaut `false`, même chose pour les commandes : `child_process`, `execSync`, `subprocess`, `os.system`, `exec.Command` en Go, `shell_exec` et `proc_open` en PHP, substitutions shell entre accents graves. → erreur.

Ensuite, avec `--base` : chaque fichier modifié entre la base et `HEAD` (ajouté, copié, modifié ou renommé) dont l'extension est une extension de code (`.js .jsx .ts .tsx .mjs .cjs .mts .cts .vue .svelte .py .go .php .rb .rs .java .kt .cs .swift .sh .sql`, en majuscules ou minuscules) doit apparaître dans le `scope.files` d'une fiche. → erreur. Les noms de fichiers avec accents, espaces ou autres caractères inhabituels sont comparés exactement. Un fichier d'une autre extension (HTML, YAML…) n'est pas obligé d'avoir une fiche, même si une fiche peut le couvrir.

## Lire la sortie

```text
WARNING  2026-12-11-landing-page.yaml: human review not filled in (review.by / review.date)
ERROR    2026-12-11-cart-total.yaml: declares network: false but code looks networked: src/cart.js (\bfetch\s*\()
ERROR    src/checkout.ts: changed but not covered by any card

2 card(s) checked, 2 error(s), 1 warning(s).
```

Chaque ligne nomme la fiche ou le fichier, et la raison. Pour une erreur de capacité, le motif trouvé est affiché entre parenthèses, pour retrouver la ligne.

## Calculer `scope.hash`

Le hash fige la version relue des fichiers. Pour le calculer, depuis la racine du projet :

```bash
python -c "import sys; sys.path.insert(0, 'scripts'); from validate_fiches import files_hash; print(files_hash(sys.argv[1:]))" src/cart.js src/cart.test.js
```

Colle le résultat dans `scope.hash` au moment de signer. Si quelqu'un modifie ces fichiers ensuite, la fiche devient périmée et la CI la refuse jusqu'à une nouvelle relecture.

## Ce qu'il ne fait pas

Le dire clairement fait partie de la méthode.

- **Une recherche de motifs n'est pas une preuve.** Elle attrape un oubli, pas quelqu'un qui veut tricher : un appel réseau construit en morceaux, ou caché dans une dépendance, n'est pas vu. Lis un passage au vert comme « la fiche est cohérente avec le code », pas comme « le code est sûr ».
- **Il ne sait pas si le code a été écrit par une IA.** `origin` est déclaré. Personne ne sait détecter de façon fiable du code écrit par IA, et ai-vibes n'essaie pas.
- **Il ne juge pas la qualité du code.** C'est le rôle des tests, des linters, de la relecture et d'outils comme CodeRabbit.
- **Sans `scope.hash`, pas de contrôle de péremption.** Ajoute-le en signant une fiche si tu veux que la CI repère les modifications ultérieures.
- **Il n'applique pas les niveaux de criticité** (Light, Standard, Critical dans [SPEC.md](../../SPEC.md)). Ce sont les relecteurs qui le font.

## L'adapter

Le validateur est fait pour être copié et modifié. Changements courants :

- **Ajouter un motif** : ajoute une expression régulière à `NETWORK_PATTERNS`, `SHELL_PATTERNS` ou `SECRET_PATTERNS`.
- **Couvrir un autre langage** : ajoute son extension à `CODE_SUFFIXES`, et ses appels réseau ou commandes aux listes de motifs.
- **Ajouter une règle** : écris-la dans la boucle sur les fiches de `main()`, ajoute à `errors` ou `warnings`, et ajoute un test dans [`tests/test_validator.py`](../../tests/test_validator.py) qui construit un petit projet où la règle doit se déclencher.

Si ton changement peut servir à d'autres, ouvre une pull request. Rendre les règles branchables sans modifier le script est sur la [feuille de route](../../ROADMAP.md).
