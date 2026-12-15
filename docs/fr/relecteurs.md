# Trouver un relecteur, proposer ses relectures

[English version](../en/reviewers.md) · [Retour à la documentation](README.md)

L'IA écrit vite, mais beaucoup d'équipes ne relisent pas leur code, faute d'experts ou de temps. De leur côté, des développeurs se sentent remplacés par l'IA. ai-vibes leur offre un lieu de rencontre, **gratuit et en test** : la page [Relecteurs](https://ai-vibes-virid.vercel.app/relecteurs/).

## Le principe

ai-vibes fournit les outils et le lieu de rencontre. **Il ne prend aucune commission, n'encaisse rien et n'est partie à aucun accord.** L'équipe et le relecteur s'entendent directement : salaire, prestation ou bénévolat, accord de confidentialité.

## Tu es développeur

1. Ouvre le formulaire [Je propose mes relectures](https://github.com/samiriggui-code/ai-vibes/issues/new?template=relecteur.yml).
2. Coche tes spécialités (sécurité, données personnelles, lisibilité…), indique tes langages, ta disponibilité et un lien public pour te contacter.
3. Publie. Ton profil apparaît dans la [liste des relecteurs](https://github.com/samiriggui-code/ai-vibes/issues?q=is%3Aissue+is%3Aopen+label%3Arelecteur).
4. Pour retirer ton profil, ferme l'issue.

## Tu es une équipe

1. Ouvre le formulaire [Je cherche un relecteur](https://github.com/samiriggui-code/ai-vibes/issues/new?template=annonce.yml).
2. Décris le projet en une phrase, les spécialités recherchées, le volume et un lien pour vous contacter. Ne colle ni code, ni secret.
3. Les relecteurs te contactent. Tu peux aussi parcourir la [liste des relecteurs](https://github.com/samiriggui-code/ai-vibes/issues?q=is%3Aissue+is%3Aopen+label%3Arelecteur) et les contacter toi-même.

## Une fois d'accord

1. Ajoute le relecteur comme collaborateur du dépôt avec le rôle **Read** (Settings > Collaborators). Il peut lire et commenter, pas modifier le code. Ajoute aussi son login dans `.aivibes/team.yaml` (voir [Mode équipe](equipe.md)) : c'est ce qui lui permet de signer en lecture seule.
2. Il relit les pull requests et signe en commentant « J'ai tout lu » ou « J'ai survolé » (voir [Signer par un commentaire](signer.md)).
3. GitHub prouve qui a signé, et le rapport ai-vibes l'affiche.

## Les règles

- Tout est public : pas d'e-mail, de téléphone, de code ni de secret dans un profil ou une annonce.
- Signer une relecture veut dire « j'ai relu », pas « ce code est sans défaut ».
- Un profil ou une annonce abusifs sont fermés. Pour signaler un abus, voir [SECURITY.md](../../SECURITY.md).
