<div align="center">

# ai-vibes

**Vibe coder, oui. Sans vérifier, non.**

Savoir quelle partie de son code a été écrite par une IA, pourquoi elle existe, ce qu'elle a le droit de faire,<br>
et si un humain l'a vraiment lue. À chaque pull request, automatiquement.

[![tests](https://github.com/samiriggui-code/ai-vibes/actions/workflows/tests.yml/badge.svg)](https://github.com/samiriggui-code/ai-vibes/actions/workflows/tests.yml)
[![spec v0.1](https://img.shields.io/badge/spec-v0.1%20brouillon-orange)](SPEC.md)
[![licence : MIT + CC BY 4.0](https://img.shields.io/badge/licence-MIT%20%2B%20CC%20BY%204.0-blue)](LICENSE)
[![dépendances : PyYAML et jsonschema](https://img.shields.io/badge/d%C3%A9pendances-pyyaml%20%2B%20jsonschema-lightgrey)](scripts/requirements.txt)

[**La page en ligne**](https://ai-vibes-git-claude-project-th-9ae6b5-samiriggui-9243s-projects.vercel.app) · [Démarrage rapide](#démarrage-rapide-2-minutes) · [Documentation](docs/fr/README.md) · [Format de la fiche](SPEC.md) · [Read in English](README.md)

<img src="docs/images/readme/fr-landing.png" alt="La landing page d'ai-vibes" width="820">

</div>

---

## Le problème

Une grande partie du nouveau code est aujourd'hui écrite par IA, et c'est une bonne nouvelle : des gens qui ne savaient pas coder peuvent enfin construire leurs idées. Ne pas savoir coder n'est pas une tare. Mais ce code arrive souvent en production sans que personne puisse répondre à quatre questions simples :

| Question | Ce qui se passe d'habitude |
| --- | --- |
| **D'où vient ce code ?** | L'IA, un collègue, un copier-coller trouvé sur un forum ? Personne ne s'en souvient. |
| **Pourquoi existe-t-il ?** | La raison est perdue dans une conversation fermée. |
| **Qu'a-t-il le droit de faire ?** | Appelle-t-il le réseau, lance-t-il des commandes, lit-il des secrets ? Personne n'a regardé. |
| **Un humain l'a-t-il lu ?** | Peut-être. Peut-être pas. Personne ne peut le dire. |

Les outils de revue comme CodeRabbit commentent le diff. Git enregistre *qui a commité*. Aucun des deux n'enregistre *qui ou quoi a écrit le code, pourquoi, et à quel point un humain l'a vérifié*, sous une forme qu'un outil peut contrôler.

## La solution

ai-vibes attache une courte **fiche** YAML à chaque changement. L'IA l'écrit avec le code ; un petit validateur en Python la confronte au vrai code dans la CI ; un humain la signe, honnêtement.

```yaml
# .aivibes/fiches/2026-12-11-cart-total.yaml
spec: "0.1"
id: 2026-12-11-cart-total
scope:
  files: [src/cart.js]
origin:
  type: ai                 # human | ai | mixed
  model: unknown           # le modèle, tel que l'outil l'indique
  captured: false          # déclaré après coup, pas enregistré à la génération
purpose: Cart total on the checkout page
why: Ticket #42, the total was wrong with discounts
capabilities:
  network: false           # vérifié contre le code par la CI
  shell: false             # vérifié contre le code par la CI
risks: [Rounding of prices]
not_checked: [Discount codes stacking]
review:
  by: samir                # seul un humain remplit ce bloc
  date: "2026-12-11"
  depth: full              # full | skimmed | none, affiché tel quel
```

Les noms de champs sont en anglais pour être lisibles partout ; le contenu peut être en français.

Ensuite, à chaque pull request, le validateur répond oui ou non. Ces quatre réponses sont des sorties réelles, enregistrées pendant la construction de la [page en ligne](https://ai-vibes-git-claude-project-th-9ae6b5-samiriggui-9243s-projects.vercel.app) :

<img src="docs/images/readme/fr-cas.png" alt="Quatre exécutions réelles du validateur : du code sans fiche, une fiche qui ment, une fiche pas encore relue, une fiche honnête et relue" width="820">

## Ce que vérifie le validateur

[`scripts/validate_fiches.py`](scripts/validate_fiches.py), environ 170 lignes de Python, lisibles en dix minutes.

| Contrôle | Résultat s'il échoue |
| --- | --- |
| Chaque fichier de code modifié est couvert par une fiche (`--base <branche>`). « Code » veut dire [ces extensions](docs/fr/validateur.md#ce-quil-vérifie-dans-lordre) : JS/TS (dont `.mts`), Python, Go, PHP, Ruby, Rust, Java, Kotlin, C#, Swift, shell, SQL, Vue, Svelte | ❌ erreur |
| La fiche respecte le [schéma JSON](schema/fiche.schema.json) : champs obligatoires, aucune clé inconnue ou mal orthographiée, au moins un risque pour du code IA ou mixte | ❌ erreur |
| `network: false` mais un fichier couvert contient un appel réseau courant (`fetch(`, `axios`, `requests.get`…). Les fichiers de texte (Markdown, texte) ne sont pas fouillés | ❌ erreur |
| `shell: false` mais le code lance des commandes (`subprocess`, `child_process`, `exec.Command`…) | ❌ erreur |
| Quelque chose qui ressemble à un secret (clé d'API, clé privée, jeton), dans la fiche ou dans les fichiers qu'elle couvre | ❌ erreur |
| Un fichier listé dans la fiche n'existe pas | ❌ erreur |
| Le code a changé après la relecture : seulement pour les fiches qui portent un `scope.hash` ([comment le calculer](docs/fr/validateur.md#calculer-scopehash)) | ❌ erreur |
| La relecture humaine n'est pas remplie (`TODO` ou vide) | ❌ erreur (⚠️ avertissement avec `--allow-pending-review`) |
| L'humain a validé sans lire (`review.depth: none`) | ⚠️ avertissement, affiché tel quel |

**Les limites, honnêtement.** Les contrôles de capacités sont des recherches de motifs : ils attrapent un oubli, pas quelqu'un qui veut tricher. Une fiche valide décrit le code ; elle ne prouve pas qu'il est sûr. Voir [la documentation du validateur](docs/fr/validateur.md).

## Démarrage rapide (2 minutes)

Il faut Git et Python 3.10 ou plus récent. Rien à installer sur la machine, pas de compte, aucun service à payer.

```bash
git clone https://github.com/samiriggui-code/ai-vibes.git
python ai-vibes/scripts/install.py chemin/vers/ton-projet
```

L'installeur copie six fichiers texte dans ton projet, n'écrase jamais un fichier existant (`--dry-run` pour voir avant, `--force` pour écraser), et crée une première fiche pour le validateur copié, parce que du code copié d'ailleurs a lui aussi sa fiche :

```text
copy       AGENTS.md                            les règles que lit ton assistant de code
copy       scripts/validate_fiches.py           le validateur
copy       scripts/requirements-ai-vibes.txt    ses deux dépendances
copy       schema/fiche.schema.json             le format de la fiche, pour les machines
copy       .github/workflows/ai-vibes.yml       lance le validateur à chaque pull request
copy       .github/PULL_REQUEST_TEMPLATE.md     la liste de contrôle ai-vibes
create     .aivibes/fiches/                     là où vivent les fiches
create     .aivibes/fiches/<date>-install-ai-vibes.yaml   la fiche du validateur, à signer
```

Ensuite :

```bash
cd chemin/vers/ton-projet
python -m venv .venv                 # garde les deux dépendances hors du Python du système
source .venv/bin/activate            # Windows : .venv\Scripts\activate
pip install -r scripts/requirements-ai-vibes.txt
python scripts/validate_fiches.py --allow-pending-review
```

Ajoute `.venv/` à ton `.gitignore`. Lis `scripts/validate_fiches.py`, puis signe sa fiche : la CI refuse les fiches non signées, à commencer par celle-là.

À partir de là, demande un changement à ton assistant de code : il lit `AGENTS.md` et écrit la fiche avec le code. Le pas à pas complet, sans GitHub ou avec une autre CI : [Démarrer](docs/fr/demarrer.md).

## Avec tes outils

ai-vibes ne remplace rien. Il comble le vide entre eux.

| Outil | Ce qu'il fait | Ce qu'ajoute ai-vibes |
| --- | --- | --- |
| Git / GitHub | Qui a commité, ce qui a changé | Qui l'a *écrit* (humain, IA, mixte), pourquoi, et à quel point un humain l'a lu |
| CodeRabbit, relecteurs IA | Commentent le diff | Une trace durable, qui reste dans le dépôt une fois la pull request fermée |
| Tests | Est-ce que ça marche ? | Ce qui n'a *pas* été vérifié, écrit noir sur blanc |
| Vercel, déploiements | Mettre en ligne | L'état honnête de la relecture, visible à côté du code livré |

Fonctionne avec tout langage qui vit dans Git (JS/TS, Python, Go, PHP, Ruby, Rust, Java…) et tout assistant de code qui lit `AGENTS.md` ou une compétence d'agent ([`skills/ai-vibes/SKILL.md`](skills/ai-vibes/SKILL.md)).

## Ce dépôt s'applique sa propre règle

La [landing page](site/) a été écrite par une IA. Elle affiche sa propre fiche, le rapport du validateur et l'état de sa relecture humaine, **même tant que personne ne l'a relue**. Sa pull request est rouge exprès, jusqu'à ce qu'un humain signe. Le 12 décembre 2026, le mainteneur a relu et signé les six fiches depuis GitHub, et la CI est passée au vert : [voir les captures](docs/fr/demarrer.md#signer-depuis-le-navigateur-exemple-réel).

<table>
<tr>
<td width="50%"><img src="docs/images/readme/fr-verifications.png" alt="Comment cette page a été vérifiée : chaque contrôle et son vrai résultat"></td>
<td width="50%"><img src="docs/images/readme/fr-extrait.png" alt="Le code du validateur, cité depuis le dépôt au moment du build"></td>
</tr>
<tr>
<td>Chaque contrôle et son vrai résultat, y compris ce qui n'est pas encore fait.</td>
<td>Les extraits de code sont lus dans ce dépôt au moment du build : ils ne peuvent pas diverger.</td>
</tr>
</table>

Le [parcours pas à pas](docs/fr/parcours-pas-a-pas.md) suit sa construction : branche, code, tests en Python, fiche, pull request, CI, relecture, mise en ligne.

## Carte du dépôt

| Chemin | Ce que c'est |
| --- | --- |
| [`SPEC.md`](SPEC.md) | Le format de la fiche, v0.1 |
| [`schema/fiche.schema.json`](schema/fiche.schema.json) | Le même format, en schéma JSON |
| [`scripts/validate_fiches.py`](scripts/validate_fiches.py) | Le validateur |
| [`scripts/install.py`](scripts/install.py) | Installe ai-vibes dans un projet |
| [`tests/`](tests/) | Les tests du validateur et de l'installeur, sur Linux, macOS et Windows |
| [`AGENTS.md`](AGENTS.md) | Les règles à déposer pour n'importe quel assistant de code |
| [`skills/ai-vibes/`](skills/ai-vibes/SKILL.md) | Les mêmes règles, en compétence d'agent |
| [`templates/github/`](templates/github/) | Le workflow GitHub Actions à copier |
| [`examples/`](examples/) | Une fiche complète et relue |
| [`docs/`](docs/fr/README.md) | La documentation, FR et EN |
| [`guide/`](guide/fr/guide-pratique.md) | Guide pratique pour débuter : Git, branches, travailler avec une IA sans risque |
| [`site/`](site/) | La landing page (Next.js) et ses tests en Python |
| [`.aivibes/fiches/`](.aivibes/fiches/) | Les fiches des propres changements de ce dépôt |

## Feuille de route

La v0.1 est un brouillon ouvert. Ensuite : des origines plus fines (code copié de source inconnue), des niveaux de confiance calculés, des règles que chacun peut ajouter, un rapport fichier par fichier de ce qui est vérifié et de ce qui ne l'est pas. Voir [ROADMAP.md](ROADMAP.md).

## Contribuer

Retours sur le format, fiches de vrais projets, meilleurs contrôles pour ton langage, traductions : tout est bienvenu. Les contributions écrites avec une IA aussi, du moment qu'elles viennent avec leur fiche. Lis [CONTRIBUTING.md](CONTRIBUTING.md) et le [code de conduite](CODE_OF_CONDUCT.md). Une faille de sécurité ? Voir [SECURITY.md](SECURITY.md).

## Licence

Code (`scripts/`, `schema/`, `templates/`, `site/`, `tests/`) : MIT. Documentation et spécification : CC BY 4.0. Voir [LICENSE](LICENSE). Forke, copie, adapte.
