# Signer une fiche par un commentaire

[English version](../en/sign.md) · [Retour à la documentation](README.md)

Aucun réglage, aucun fichier à éditer, ça marche dans l'appli GitHub iPhone.

1. Ouvre la pull request.
2. Lis le code (onglet *Files changed*) et la fiche.
3. Tout en bas, dans la case de commentaire, écris **J'ai tout lu** (ou **J'ai survolé** si c'est la vérité) et envoie.

C'est tout. En moins d'une minute :
- un 👍 apparaît sur ton commentaire ;
- la CI répond « ✅ Signé par … » avec le lien du commit qui remplit la fiche ;
- les vérifications se relancent et passent au vert.

## Pourquoi c'est une vraie preuve

GitHub attache chaque commentaire au compte qui l'a écrit : personne ne peut commenter sous ton nom. Le commit de signature est fait par la CI (`github-actions`), marqué *Verified* par GitHub, et son message garde le lien de ton commentaire (`Signed-by-comment:`). Le validateur relit ce commentaire sur GitHub et vérifie qu'il :
- est écrit par le compte inscrit dans `review.by` ;
- est sur cette pull request ;
- dit la même profondeur que la fiche (tout lu ou survolé) ;
- a été posté après le code qu'il signe.

## Ce qui ne signe pas

- Une phrase plus longue : « Je n'ai pas tout lu », « J'ai tout lu sauf le CSS ». Seule la phrase seule compte (les emoji et la ponctuation autour sont acceptés).
- Le commentaire de quelqu'un qui ne peut pas écrire dans le dépôt.
- Un commentaire posté avant les derniers commits : la CI répond qu'il faut relire et recommenter.
- Une pull request venant d'un fork.

Les boutons « Commit suggestion » et la modification à la main restent possibles.

## Pour un autre projet

`scripts/install.py` copie `.github/workflows/sign-by-comment.yml`. Rien d'autre à configurer.
