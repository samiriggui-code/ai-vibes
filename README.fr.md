# ai-vibes

**Chaque ligne de code écrite par IA mérite une trace.**

**La page en ligne :** [ai-vibes-git-claude-project-th-9ae6b5-samiriggui-9243s-projects.vercel.app](https://ai-vibes-git-claude-project-th-9ae6b5-samiriggui-9243s-projects.vercel.app) (aperçu de la pull request n°2, construit par Vercel)

[Read in English](README.md)

Une grande partie du nouveau code est aujourd'hui écrite par IA. Il est livré parce qu'il fonctionne, et souvent personne ne peut dire qui a écrit un bloc, pourquoi, avec quel prompt, ni quels risques il comporte. ai-vibes est une convention ouverte, indépendante du langage, qui attache à chaque changement une courte **fiche** lisible par un humain, remplie par l'IA et vérifiée contre le code réel.

ai-vibes n'est pas un nouveau langage et n'est lié à aucun fournisseur d'IA. Il fonctionne avec Next.js, Python, Go, PHP, Ruby ou tout ce qui vit dans Git, et avec n'importe quel assistant de code.

## Ce que contient une fiche

- **Périmètre** : les fichiers concernés
- **Origine** : humain, IA ou mixte ; modèle ; outil ; capturée ou déclarée
- **Utilité, pourquoi, comment** : ce que fait le code, le besoin, les choix et alternatives écartées
- **Capacités** : réseau, base de données, secrets, commandes système
- **Données** : données personnelles ou sensibles touchées
- **Risques** et **ce qui n'a pas été vérifié**
- **Relecture** : qui a validé, quand, et à quel point (entière, survolée, aucune)

Les noms de champs sont en anglais pour être lisibles partout. Format complet : [SPEC.md](SPEC.md). Exemple : [examples/fiche-example.yaml](examples/fiche-example.yaml).

## Principes

1. **Indépendant du langage** : fonctionne sur les fichiers et l'historique Git.
2. **Automatique** : l'IA remplit la fiche en écrivant le code ; l'humain valide.
3. **Vérifiable** : ce qui peut être vérifié l'est.
4. **Sans friction** : sinon, l'outil est contourné.
5. **Honnête** : la fiche dit ce qui n'a pas été vérifié.

## Démarrage rapide

1. Copie [`AGENTS.md`](AGENTS.md) à la racine de ton projet. La plupart des assistants de code le lisent et écriront une fiche dans `.aivibes/fiches/` à chaque changement.
2. Pour valider les fiches dans la CI, copie [`templates/github/workflows/ai-vibes.yml`](templates/github/workflows/ai-vibes.yml) dans `.github/workflows/ai-vibes.yml` de ton projet, et [`scripts/validate_fiches.py`](scripts/validate_fiches.py) et [`schema/`](schema/) à la racine de ton projet, en gardant leurs chemins.
3. Lis le [guide pratique](guide/fr/guide-pratique.md) : branches Git, code clair, travailler avec une IA sans risque, trier ses plugins et skills.

## La page qui se présente elle-même

Le dossier [`site/`](site/) contient la landing page d'ai-vibes, en Next.js. Elle a été écrite par une IA, et elle affiche sa propre fiche, le rapport du validateur et l'état de sa relecture humaine, même quand personne ne l'a encore relue. Son message : ne pas savoir coder n'est pas une tare. Une idée vaut de l'or, l'IA permet de la construire soi-même, et la fiche permet d'en répondre d'égal à égal avec un développeur.

![La landing page d'ai-vibes et sa propre fiche](docs/images/fr-hero.png)

Le [parcours pas à pas](docs/fr/parcours-pas-a-pas.md) suit sa construction : branche, code, tests en Python, fiche, pull request, CI, relecture, merge, mise en ligne sur Vercel.

## Statut

v0.1, brouillon ouvert. Les retours sont bienvenus : voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Code : MIT. Documentation et spécification : CC BY 4.0. Voir [LICENSE](LICENSE).
