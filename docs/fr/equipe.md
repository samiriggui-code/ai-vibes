# Mode équipe : qui doit relire quoi

[English version](../en/team.md) · [Retour à la documentation](README.md)

Sans rien configurer, ai-vibes demande **une** signature par fiche (deux pour une fiche critique). C'est parfait pour un projet solo. Dans une équipe, ce n'est pas la même chose : un changement dans le paiement doit être lu par la personne qui connaît le paiement, un appel réseau par quelqu'un qui connaît la sécurité.

Le mode équipe s'active avec un seul fichier : `.aivibes/team.yaml`. Exemple complet : [examples/team.yaml](../../examples/team.yaml).

## Les 5 niveaux

| Niveau | Qui signe | Quand |
| --- | --- | --- |
| 0 · robots | personne encore | les tests, scans et vérifications GitHub tournent |
| 1 · une personne | l'auteur ou un mainteneur | tout changement |
| 2 · responsable du territoire | un des `owners` du territoire | le changement touche un chemin d'un `territories` |
| 3 · spécialiste | un membre qui a la spécialité | le changement touche un chemin ou une capacité (réseau, shell, secrets…) que la spécialité surveille |
| 4 · deux personnes | deux personnes différentes | fiche critique, ou territoire critique |

ai-vibes calcule le niveau tout seul, à partir des fichiers et des capacités déclarés dans la fiche. Personne ne choisit son niveau.

## Une histoire

Karim s'occupe du paiement. Lina est relectrice externe, spécialisée en sécurité, avec le rôle **Read** sur le dépôt. Samir pousse une PR qui touche `src/payment/carte.py` et fait un appel réseau.

1. Le validateur affiche : niveau requis 4. Il faut `owner:paiement` (Karim), `specialty:securite` (Lina) et deux personnes.
2. Karim commente **J'ai tout lu** : il signe en premier, le siège `owner:paiement` est rempli.
3. Lina commente **J'ai tout lu** : elle devient la deuxième signature (`review.second`), les sièges `specialty:securite` et `deux personnes` sont remplis.
4. Le rapport passe au niveau 4 atteint. GitHub prouve les deux signatures : chaque commentaire est lié au compte qui l'a écrit.

Une fiche porte deux signatures au plus. Une même personne peut remplir plusieurs sièges (le responsable du paiement qui est aussi spécialiste sécurité).

## Ce qui est vérifié

- Une signature manquante pour un siège est une **erreur** (`team/escalation`), avec le nom des personnes qui peuvent signer.
- Les deux signatures sont prouvées par GitHub (`proofs.approval: solo`) : la dernière vient de la 2e personne, celle d'avant de la 1re.
- Les membres de `team.yaml` peuvent signer par commentaire même en lecture seule. Le fichier est lu sur la branche principale, jamais dans la PR : une PR ne peut pas ajouter son auteur à l'équipe.
- Un `team.yaml` mal écrit est une erreur (`team/schema`) et il est ignoré : il ne baisse ni ne monte aucun niveau en silence.
- Le rapport (`--report rapport.json`) a une section `team` : niveau requis, niveau atteint et sièges de chaque fiche. 

## L'appli d'équipe (bêta)

La page [L'appli](https://ai-vibes-virid.vercel.app/app/) montre ce qui attend un humain, pour qui, et pourquoi. Elle ouvre un fichier que tu crées depuis ton projet :

```bash
python ai-vibes/scripts/export_app.py chemin/vers/ton-projet --code --out equipe.json
```

Choisis ensuite « Ouvrir mon fichier ». Il est lu dans ton navigateur et n'est envoyé nulle part. Avec `--code`, il contient le code des fichiers à relire : garde-le aussi privé que ton projet. Les fichiers qui semblent contenir un secret sont laissés de côté, par recherche de motifs : ce n'est pas une garantie.

L'appli ne signe pas : la signature se fait sur GitHub, où elle est prouvée. Elle montre le projet au moment où le fichier a été créé.

Une fiche « bloquée » est une fiche que deux signatures ne peuvent pas compléter (par exemple un responsable, un spécialiste et une première signature déjà donnée par quelqu'un d'autre). Donne deux rôles à une même personne, ou coupe le changement en deux.

## Ce qui n'est pas encore fait

- La connexion directe de l'appli à GitHub.

- Plus de deux signatures par fiche.
- Les équipes GitHub (`@org/securite`) à la place des logins.
- Les notifications Slack.
