# Trouver un Senior Approver, ou le devenir

[English version](../en/reviewers.md) · [Retour à la documentation](README.md)

L'IA écrit vite, mais beaucoup d'équipes ne relisent pas leur code, faute d'experts ou de temps. De leur côté, des développeurs se sentent remplacés par l'IA. ai-vibes leur offre un lieu de rencontre, **gratuit et en test** : la page [Senior Approvers](https://ai-vibes-virid.vercel.app/relecteurs/).

## Le principe

ai-vibes fournit les outils et le lieu de rencontre. **Il ne prend aucune commission, n'encaisse rien et n'est partie à aucun accord.** L'équipe et le Senior Approver s'entendent directement : salaire, prestation ou bénévolat, accord de confidentialité.

## Tu es développeur

1. Ouvre le formulaire [Je suis Senior Approver](https://github.com/samiriggui-code/ai-vibes/issues/new?template=relecteur.yml).
2. Indique tes années d'expérience, tes langages et frameworks, ton niveau sur chacun, tes spécialités, ta disponibilité et un lien public pour te contacter.
3. Publie. Ton profil apparaît dans la [liste des Senior Approvers](https://github.com/samiriggui-code/ai-vibes/issues?q=is%3Aissue+is%3Aopen+label%3Arelecteur).
4. Pour retirer ton profil, ferme l'issue.

## Tu es une équipe

1. Ouvre le formulaire [Je cherche un Senior Approver](https://github.com/samiriggui-code/ai-vibes/issues/new?template=annonce.yml).
2. Décris le projet en une phrase, puis la stack, l'expérience minimum, le niveau attendu, les spécialités et ce que le code touche (paiement, données personnelles…). Ne colle ni code, ni secret.
3. Les Senior Approvers te contactent. Tu peux aussi parcourir la [liste des Senior Approvers](https://github.com/samiriggui-code/ai-vibes/issues?q=is%3Aissue+is%3Aopen+label%3Arelecteur) et les contacter toi-même.

## Une fois d'accord

1. Ajoute le Senior Approver comme collaborateur du dépôt avec le rôle **Read** (Settings > Collaborators). Il peut lire et commenter, pas modifier le code. Ajoute aussi son login dans `.aivibes/team.yaml` (voir [Mode équipe](equipe.md)) : c'est ce qui lui permet de signer en lecture seule.
2. Il relit les pull requests et signe en commentant « J'ai tout lu » ou « J'ai survolé » (voir [Signer par un commentaire](signer.md)).
3. GitHub prouve qui a signé, et le rapport ai-vibes l'affiche.

## Les règles

- L'expérience et le niveau sont déclarés par chacun : ai-vibes ne les vérifie pas. Demande des preuves avant de donner l'accès.
- Tout est public : pas d'e-mail, de téléphone, de code ni de secret dans un profil ou une annonce.
- Signer une relecture veut dire « j'ai relu », pas « ce code est sans défaut ».
- Un profil ou une annonce abusifs sont fermés. Pour signaler un abus, voir [SECURITY.md](../../SECURITY.md).
