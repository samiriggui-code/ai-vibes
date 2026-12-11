# ai-vibes

**Chaque ligne de code écrite par IA mérite une trace.**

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
2. Copie [`templates/github/workflows/ai-vibes.yml`](templates/github/workflows/ai-vibes.yml), [`scripts/`](scripts/) et [`schema/`](schema/) pour valider les fiches dans la CI.
3. Lis le [guide pratique](guide/fr/guide-pratique.md) : branches Git, code clair, travailler avec une IA sans risque, trier ses plugins et skills.

## Quel code est vérifié, et lequel ne l'est pas

Le validateur donne à chaque fichier de code un niveau de confiance, calculé à partir de preuves qu'il contrôle lui-même (jamais déclaré à la main), et écrit un rapport :

```
python scripts/validate_fiches.py --report rapport.md
```

Sortie réelle sur le [projet de démo](examples/demo-project/) ([rapport complet](examples/demo-project/rapport.md)) :

| Fichier | Origine | Niveau | Pourquoi |
| --- | --- | --- | --- |
| `app/api/login/route.ts` | IA | 🟢 Relu par un humain | relu en entier par 2 personnes, 1 test, à jour |
| `lib/cart.ts` | Mixte | 🟡 Vérifié par outils | tests et scans, revue TODO |
| `components/Header.tsx` | IA | 🟠 Déclaré | pas de test listé |
| `lib/date-utils.js` | Copié (source inconnue) | 🔴 Non vérifié | copié, source inconnue |
| `lib/session.ts` | IA | 🔴 Non vérifié | critique : contre-expertise par un second développeur requise |
| `scripts/deploy.sh` | Aucune fiche | 🔴 Non vérifié | aucune fiche ne couvre ce fichier |

Un niveau dit quelles vérifications ont eu lieu. Il ne certifie jamais que le code est sûr.

## Ajoute tes propres règles

Copie le dépôt, modifie-le, ajoute les vérifications qui collent à ta façon de travailler. Sans coder, dans `.aivibes/rules.yaml` :

```yaml
rules:
  - id: pas-de-eval
    message: "eval() exécute n'importe quel texte comme du code"
    files: "**/*.{js,ts}"
    forbid: "\\beval\\s*\\("
    severity: error
```

Ou en Python, dans `.aivibes/rules/*.py` avec `from aivibes import rule, Finding`. Les règles de base se coupent ou s'adoucissent dans `.aivibes/config.yaml`. Un exemple de chaque est dans [examples/demo-project/.aivibes/](examples/demo-project/.aivibes/).

## Statut

v0.2, brouillon ouvert. Les retours sont bienvenus : voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Code : MIT. Documentation et spécification : CC BY 4.0. Voir [LICENSE](LICENSE).
