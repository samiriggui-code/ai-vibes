# Le parcours pas à pas : une IA qui code correctement

Ce document suit un vrai changement du début à la fin : la construction de la [landing page d'ai-vibes](../../site/). La page a été écrite par une IA, et elle affiche sa propre fiche. Chaque étape ci-dessous dit ce qu'on attend de l'IA, puis ce qui s'est réellement passé.

![La page, en haut : sa propre fiche, relecture en attente](../images/fr-hero.png)

## 0. L'idée

Tout part de messages écrits vite, par quelqu'un qui a une idée et ne code pas. Les vrais prompts restent hors du dépôt, comme le demande la spec. La page ne montre pas la conversation : elle montre le dépôt, le validateur ligne par ligne (extraits lus dans les fichiers au moment du build, voir [`site/lib/repo.js`](../../site/lib/repo.js)), quatre cas réels joués par [`site/tools/cas_validateur.py`](../../site/tools/cas_validateur.py) et des captures de GitHub.

## 1. Une branche, jamais `main`

L'IA crée sa propre branche. `main` reste toujours une version qui fonctionne.

Pour la page : branche `claude/project-thread-574sn1`.

```bash
git switch -c claude/project-thread-574sn1
```

## 2. Un plan court

Un seul objectif, relisible en un quart d'heure. Si le changement touche beaucoup de fichiers, l'IA propose le plan avant d'écrire.

Pour la page : une landing page Next.js exportée en HTML statique, avec des tests en Python.

## 3. Le code

Noms clairs, aucun secret dans le code, aucune dépendance sans raison. Chaque dépendance ajoutée est justifiée dans le champ `how` de la fiche.

Pour la page : `next`, `react`, `react-dom` et `yaml`, rien d'autre. La fiche et le rapport du validateur sont lus au moment du build, donc le navigateur du visiteur ne fait aucun appel réseau. Les polices sont hébergées par le site lui-même.

## 4. Les tests

Écrits avec le code. Ils n'ont pas besoin d'être dans le langage du site : les IA écrivent volontiers leurs tests en Python, et c'est très bien.

Pour la page : [`site/tests/test_site.py`](../../site/tests/test_site.py) relit le HTML construit et vérifie que :

- la page affiche sa fiche, son but et la liste `not_checked` ;
- une relecture en attente est affichée telle quelle (`depth: none`), jamais cachée ;
- aucun script, style, police ou image ne vient d'un autre site ;
- chaque fichier de `site/` est couvert par une fiche.

```bash
pip install -r scripts/requirements.txt pytest
cd site && npm ci && python tools/cas_validateur.py && npm run build && cd ..
python -m pytest -q site/tests
```

## 5. La fiche

L'IA remplit la fiche dans `.aivibes/fiches/` : origine, pourquoi, comment, capacités, risques, et ce qu'elle n'a pas vérifié. Elle laisse la relecture vide.

Pour la page : [`.aivibes/fiches/2026-12-11-landing-page.yaml`](../../.aivibes/fiches/2026-12-11-landing-page.yaml). Deux détails honnêtes :

- `shell: true`, `network: true` et `filesystem: write`, parce que le build (script Vercel et CI) lance des commandes, télécharge des paquets et écrit des fichiers, même si la page elle-même ne fait rien de tout ça dans le navigateur ;
- `checks` note ce qui a été vérifié (tests, revue IA, CodeRabbit, déploiement Vercel), et `not_checked` ce qui ne l'a pas été : le rendu sur vrais téléphones, les lecteurs d'écran, la formulation anglaise par un anglophone.

## 6. La pull request

Le [modèle de PR](../../.github/PULL_REQUEST_TEMPLATE.md) rappelle les cases ai-vibes. La PR est assignée à son relecteur.

## 7. La CI

Le workflow [`site.yml`](../../.github/workflows/site.yml) construit le site, lance les tests Python, puis valide les fiches en mode strict. Tant qu'aucun humain n'a rempli `review.by` et `review.date`, la CI reste rouge. C'est voulu.

```text
ERROR    2026-12-11-landing-page.yaml: human review not filled in (review.by / review.date)
...
5 card(s) checked, 5 error(s), 0 warning(s).
```

En local, avec `--allow-pending-review`, ces mêmes lignes deviennent des avertissements (`WARNING`) et le code de sortie est 0 : pratique pour travailler, jamais pour fusionner.

Si la fiche déclarait `network: false` alors que le code appelle le réseau, le validateur bloquerait aussi la PR.

Premier bug trouvé grâce à la méthode : en ajoutant les captures d'écran à une fiche, le validateur a affirmé que des images PNG « lançaient des commandes ». Il lisait les octets des images comme du texte. Correction dans `scripts/validate_fiches.py`, avec sa propre fiche : [`2026-12-11-validator-skip-binary.yaml`](../../.aivibes/fiches/2026-12-11-validator-skip-binary.yaml).

![La page compare le vibe coding sans méthode et la méthode ai-vibes](../images/fr-compare.png)

## 8. La relecture humaine

Un humain lit le diff, puis remplit lui-même la fiche, honnêtement :

```yaml
review:
  by: samir
  date: "2026-12-12"
  depth: skimmed   # full, skimmed ou none : la vérité, pas la réponse attendue
```

L'IA ne remplit jamais ce bloc. Si l'humain met `depth: none`, la page l'affichera.

## 9. Merge et mise en ligne

Fusion dans `main`, suppression de la branche. Vercel reconstruit le site : le build lance le validateur, puis Next.js, et la page affiche le rapport de ce build précis.

![Le tableau des vérifications de la page : ce qui est fait, et ce qui ne l'est pas encore](../images/fr-checks.png)

## Brancher CodeRabbit

1. Sur coderabbit.ai, se connecter avec GitHub et autoriser l'application sur le dépôt `ai-vibes`.
2. La configuration est déjà dans [`.coderabbit.yaml`](../../.coderabbit.yaml) : revue en français, et des consignes pour vérifier que chaque fiche dit la vérité sur le code.
3. À la prochaine pull request, CodeRabbit commente. Son résultat va dans le champ `checks` de la fiche, jamais dans `review`, qui reste réservé à un humain.

## Mettre la page en ligne sur Vercel

1. Sur vercel.com, **Add New… → Project**, puis importer le dépôt `ai-vibes`.
2. **Root Directory** : `site`. Laisser activée l'option qui inclut les fichiers hors de ce dossier pendant le build (la page lit `.aivibes/` et `scripts/` à la racine).
3. Le reste vient de [`site/vercel.json`](../../site/vercel.json) : framework Next.js, commande de build, dossier `out`.
4. Déployer. Chaque PR reçoit une URL d'aperçu, et `main` la version de production.
