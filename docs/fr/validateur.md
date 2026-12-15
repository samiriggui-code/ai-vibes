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
| `--report rapport.md` | Écrit le rapport fichier par fichier (`.json` pour les machines), avec les preuves GitHub s'il y en a. |
| `--no-proofs` | Ne demande pas de preuves à GitHub (voir [Vérifier au lieu de croire](#vérifier-au-lieu-de-croire)). |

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

## Grands projets et preuves GitHub (v0.3)

### Un projet de 10 000 fichiers

- **Seuls les fichiers modifiés par la pull request** doivent avoir une fiche (`--base`). Le reste du dépôt n'est pas relu à chaque PR.
- **Des motifs dans `scope.files`** : `src/paiement/**` couvre tout le dossier, `src/**/*.test.ts` tous les tests. Un motif qui ne trouve aucun fichier est une erreur.
- **Une fiche « héritage »** pour le code d'avant ai-vibes : `scope.files: ["**"]`, `origin.type: unknown`, et dans `not_checked` ce qui n'a jamais été relu. Elle rend l'existant visible (🔴 dans le rapport) sans bloquer personne. Elle ne couvre pas les nouvelles modifications : un fichier modifié dans une PR doit être couvert par une fiche ajoutée ou modifiée dans cette même PR.
- **Signer par un commentaire (le plus simple).** Dans la pull request, écris juste **J'ai tout lu** (ou **J'ai survolé**) en commentaire et envoie. Ça marche partout, appli GitHub iPhone comprise, sans aucun réglage. GitHub attache chaque commentaire au compte qui l'a écrit : c'est la preuve. La CI (`sign-by-comment.yml`) remplit le bloc `review:` pour toi dans un commit *Verified* qui garde le lien du commentaire, puis relance les vérifications. Le validateur contrôle que le commentaire est bien de `review.by`, sur cette PR, dit la même profondeur, et a été posté après le code signé. Seul un commentaire fait de la phrase seule compte : « Je n'ai pas tout lu » ne signe rien. Voir [signer.md](signer.md).
- **Signer en un clic.** Quand une fiche attend un humain, la CI pose deux suggestions GitHub sur son bloc `review:`, dans l'onglet *Files changed* de la PR : « J'ai tout lu » (`depth: full`) et « J'ai survolé » (`depth: skimmed`). Tu cliques **Commit suggestion** sur celle qui est vraie : GitHub écrit le commit sous ton compte, marqué *Verified*, donc la preuve de signature passe. Aucune ligne de YAML à taper, aucune indentation à respecter. Si du code change après ta signature, deux nouvelles suggestions apparaissent sur le nouveau commit.
- **Signer plusieurs fiches d'un coup**, sans toucher au YAML à la main :

```bash
python scripts/sign_fiches.py --by ton-login-github --pending            # toutes les fiches en TODO
python scripts/sign_fiches.py --by autre-login --second .aivibes/fiches/2026-12-12-x.yaml
```

Seul le bloc `review:` change ; une ligne `review:` effacée par erreur est réparée.

- **Une signature par PR, à la fin.** Si du code couvert par une fiche change après ta signature, la fiche passe 🔴 (`builtin/changed-after-signature`) et l'erreur te donne quoi faire : relire, puis mettre la date et l'heure du moment dans `review.date` (par exemple `"2026-12-12 14:05"`) ou lancer `sign_fiches.py`. Les commits d'autres PR ramenés par une fusion de `main` ne comptent pas.

### Vérifier au lieu de croire

Une fiche peut écrire « tests verts » ou « relu par samir ». Avec une section `proofs:` dans `.aivibes/config.yaml`, le validateur pose la question à GitHub, sur le commit de tête de la pull request :

```yaml
proofs:
  checks: required        # les autres checks de la PR sont verts
  vercel: required        # le déploiement Vercel de la PR a réussi
  coderabbit: optional    # CodeRabbit a relu (il ignore les dépôts de moins de 10 étoiles)
  approval: solo          # solo | team | off
  ignore_checks: [Vercel Preview Comments]
```

| Niveau | Preuve absente ou en échec | Preuve pas encore là (en cours) |
| --- | --- | --- |
| `required` | erreur | avertissement |
| `optional` | avertissement | info |
| `off` | non demandée | |

**Qui a vraiment signé ?** GitHub interdit d'approuver sa propre pull request. Deux modes :

- `approval: team` : `review.by` (et `review.second.by`) doit être un login GitHub qui a cliqué *Approve* sur le dernier commit de la PR, et ce n'est pas l'auteur de la PR.
- `approval: solo` (un seul mainteneur) : le commit qui a écrit la ligne `by:` de la fiche doit venir du même compte GitHub que `review.by`, et être marqué *Verified* par GitHub. Une modification faite sur github.com l'est toujours. Si quelqu'un d'autre écrit ton nom, la fiche passe 🔴.

Le rapport (`--report`) gagne une colonne « Preuve de signature » et un tableau « Preuves GitHub » avec les liens. Dans la CI, le workflow l'affiche sur la page du run. Il faut un jeton en lecture seule (`GITHUB_TOKEN`, permissions `contents`, `pull-requests`, `checks`, `statuses` en `read`), déjà réglé dans [le modèle de workflow](../../templates/github/workflows/ai-vibes.yml). Sans contexte de pull request (en local par exemple), les preuves sont marquées « non vérifié » : rien n'est inventé. `--no-proofs` les saute.

Limites : les checks qui tournent en même temps que le validateur sont « en cours » (avertissement, pas erreur). La preuve dit qui a signé, pas ce qu'il a lu.

### Protéger `main`, attendre les checks, signer le rapport

- **`main` protégée** : sur ce dépôt, rien n'entre dans `main` sans pull request, et la pull request ne peut pas être fusionnée tant que `cards-and-tests` (le validateur) n'est pas vert. Réglage GitHub : *Settings → Branches → Branch protection rule* sur `main`, cocher *Require a pull request before merging* (0 approbation, puisqu'on ne peut pas approuver sa propre PR) et *Require status checks to pass*, avec `cards-and-tests`. Le workflow tourne donc sur toutes les pull requests, sans filtre de chemins.
- **Attendre la fin des checks** : `proofs.wait_for_checks: 900` fait patienter le validateur jusqu'à 15 minutes pendant que les autres tests et Vercel finissent. Un échec tardif est attrapé au lieu d'être un simple avertissement.
- **Fusions faites par l'IA** : GitHub les affiche au nom de l'humain dont l'IA utilise le jeton. Le message du commit de fusion dit la vérité : `Merged-by: Claude Code (AI)` et `Requested-by: <login>` (règle dans `AGENTS.md`).
- **Rapport signé** : la CI écrit le rapport en JSON et GitHub le signe (attestation Sigstore). N'importe qui peut vérifier plus tard que ce rapport exact sort de ce workflow, sur ce commit : télécharger l'artefact `ai-vibes-report` du run, puis `gh attestation verify ai-vibes-report.json -R samiriggui-code/ai-vibes`. Gratuit pour les dépôts publics.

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
