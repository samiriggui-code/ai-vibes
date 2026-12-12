# Démarrer

[English version](../en/getting-started.md) · [Documentation](README.md)

Cette page t'emmène de zéro à une pull request vérifiée par ai-vibes. Compte une dizaine de minutes.

## Ce qu'il faut

- Un projet dans un dépôt Git (n'importe quel langage).
- Python 3.10 ou plus récent, pour lancer le validateur. Vérifie avec `python --version` (ou `python3 --version`).
- Un assistant de code si tu veux que l'IA écrive les fiches pour toi. Tout assistant qui lit un fichier `AGENTS.md` à la racine du projet convient.

## 1. Installer

```bash
git clone https://github.com/samiriggui-code/ai-vibes.git
python ai-vibes/scripts/install.py chemin/vers/ton-projet --dry-run   # voir ce qui sera copié
python ai-vibes/scripts/install.py chemin/vers/ton-projet             # copier
```

L'installeur copie seulement des fichiers texte, crée `.aivibes/fiches/` et écrit une première fiche, `<date>-install-ai-vibes.yaml`, pour le validateur copié : du code copié d'ailleurs a lui aussi sa fiche, et tu la signes une fois le script lu. Il ne lance aucune commande, n'utilise pas le réseau, et saute tout fichier qui existe déjà (`--force` pour écraser). Si ton projet a déjà un `AGENTS.md`, il est gardé : recopie à la main la section « Every change gets a card » de l'[AGENTS.md d'ai-vibes](../../AGENTS.md) dans le tien.

Tu préfères copier à la main ? Voici les fichiers :

| Depuis le dépôt ai-vibes | Vers ton projet |
| --- | --- |
| `AGENTS.md` | `AGENTS.md` |
| `scripts/validate_fiches.py` | `scripts/validate_fiches.py` |
| `scripts/requirements.txt` | `scripts/requirements-ai-vibes.txt` |
| `schema/fiche.schema.json` | `schema/fiche.schema.json` |
| `templates/github/workflows/ai-vibes.yml` | `.github/workflows/ai-vibes.yml` |
| `.github/PULL_REQUEST_TEMPLATE.md` | `.github/PULL_REQUEST_TEMPLATE.md` |

Le validateur cherche le schéma dans `../schema/` à côté de son propre dossier : garde `scripts/` et `schema/` côte à côte.

## 2. Vérifier que ça tourne

```bash
cd chemin/vers/ton-projet
python -m venv .venv
source .venv/bin/activate            # Windows : .venv\Scripts\activate
pip install -r scripts/requirements-ai-vibes.txt
python scripts/validate_fiches.py --allow-pending-review
```

Un environnement virtuel garde les deux dépendances à l'écart du Python du système (certains systèmes refusent `pip install` en dehors). Ajoute `.venv/` à ton `.gitignore`.

Sortie attendue juste après l'installation :

```text
WARNING  2026-12-11-install-ai-vibes.yaml: human review not filled in (review.by / review.date)

1 card(s) checked, 0 error(s), 1 warning(s).
```

Lis `scripts/validate_fiches.py`, puis signe cette fiche (l'étape 3 montre comment). Commite l'installation sur une branche et ouvre une première pull request : c'est le premier changement vérifié par ai-vibes.

## 3. Ta première fiche

Travaille sur une branche, puis demande un changement à ton assistant, comme d'habitude :

```bash
git switch -c feat/total-panier
```

> Ajoute une fonction qui calcule le total du panier.

L'assistant lit `AGENTS.md`, écrit le code, et ajoute une fiche comme `.aivibes/fiches/2026-12-11-cart-total.yaml`. Il laisse le bloc `review` à `TODO` : ce bloc est à toi. Pas d'assistant ? Copie [examples/fiche-example.yaml](../../examples/fiche-example.yaml) et remplis-la toi-même.

Commite sur ta branche, puis lance le validateur contre ta branche principale, exactement comme la CI le fera. Le contrôle de couverture compare des commits (`main...HEAD`) : un fichier pas encore commité n'est pas vu.

```bash
git add src/ .aivibes/fiches/
git commit -m "feat: total du panier"
python scripts/validate_fiches.py --base main
```

```text
ERROR    2026-12-11-cart-total.yaml: human review not filled in (review.by / review.date)

1 card(s) checked, 1 error(s), 0 warning(s).
```

Cette erreur est normale. Lis le code, puis signe la fiche honnêtement :

```yaml
review:
  by: ton-nom
  date: "2026-12-11"
  depth: full      # full : tout lu · skimmed : survolé · none : pas lu
```

`depth: none` est permis. Le validateur l'accepte avec un avertissement et la fiche l'affiche tel quel. Ce qu'ai-vibes refuse, c'est de faire semblant.

### Signer depuis le navigateur (exemple réel)

Pas besoin de terminal pour signer. Sur GitHub, ouvre la fiche dans ta branche, clique sur le crayon (« Edit this file »), remplace les trois lignes du bloc `review`, puis clique sur **Commit changes…** et garde « Commit directly to the … branch ».

C'est ce qu'a fait le mainteneur de ce dépôt le 12 décembre 2026 pour les six fiches de la [PR 2](https://github.com/samiriggui-code/ai-vibes/pull/2). Voici ce que GitHub montre ensuite.

Le commit de signature, ligne par ligne : `TODO` devient un nom, une date et une profondeur de relecture.

![Commit de signature : by, date et depth remplacent TODO dans le bloc review](../images/signature/1-diff.png)

Les six commits de signature. Les cinq premiers restent marqués d'une croix rouge : il reste des fiches non signées. Le sixième, la dernière signature, passe au vert.

![Les six commits de signature dans la PR 2 : croix rouges puis coche verte au dernier](../images/signature/2-commits.png)

Après la dernière signature, tous les contrôles de la pull request passent, sur Linux, macOS et Windows.

![Les contrôles de la PR 2 au vert après la dernière signature](../images/signature/3-checks.png)

## 4. La pull request

```bash
git add .aivibes/fiches/
git commit -m "review: fiche du total du panier signée"
python scripts/validate_fiches.py --base main     # 0 error(s) : prêt
git push -u origin feat/total-panier
```

Ouvre la pull request. Le workflow `ai-vibes` lance le validateur avec `--base` réglé sur la branche cible. Il passe au rouge si un fichier de code modifié n'a pas de fiche, si une fiche sous-déclare l'accès au réseau ou aux commandes, contient quelque chose qui ressemble à un secret, ou n'est pas signée par un humain.

## Sans GitHub

Le validateur est un simple script Python qui sort avec `0` (tout va bien) ou `1` (refusé). N'importe quelle CI peut le lancer :

```yaml
# GitLab CI
ai-vibes:
  image: python:3.12
  script:
    - pip install -r scripts/requirements-ai-vibes.txt
    - git fetch origin "$CI_MERGE_REQUEST_TARGET_BRANCH_NAME"
    - python scripts/validate_fiches.py --base "origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME"
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

Pas de CI du tout ? Lance-le à la main avant de fusionner, ou dans un hook Git `pre-push` :

```bash
#!/bin/sh
# .git/hooks/pre-push
python scripts/validate_fiches.py --base origin/main --allow-pending-review
```

## Ensuite

- Ce qui est vérifié exactement, et les limites : [le validateur](validateur.md).
- Chaque champ de la fiche : [SPEC.md](../../SPEC.md).
