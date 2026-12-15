# Signer avec un vrai bouton

[English version](../en/sign.md) · [Retour à la documentation](README.md)

La page **Signer** du site (https://ai-vibes-virid.vercel.app/signer/) signe une fiche sans toucher à aucun fichier :

1. Tu ouvres la page, sur ton téléphone ou ton ordinateur.
2. Tu appuies sur **Se connecter avec GitHub** (la première fois, GitHub te demande d'autoriser « ai-vibes Signer »).
3. Tu vois les fiches des pull requests ouvertes qui attendent ta signature, avec ce qu'elles couvrent, leurs risques et ce qui n'a pas été vérifié.
4. Tu appuies sur **J'ai tout lu** ou **J'ai survolé**. C'est signé.

Le serveur fait le commit de signature avec **ton** compte GitHub, via l'API de GitHub. GitHub le marque *Verified* sous ton nom, exactement comme une modification faite sur github.com : la preuve `approval: solo` du validateur passe. Aucun robot ne signe à ta place.

## À faire une seule fois (5 minutes, sur un ordinateur de préférence)

### 1. Créer l'application GitHub « ai-vibes Signer »

Ouvre https://github.com/settings/applications/new et remplis :

| Champ | Valeur à coller |
| --- | --- |
| Application name | `ai-vibes Signer` |
| Homepage URL | `https://ai-vibes-virid.vercel.app` |
| Authorization callback URL | `https://ai-vibes-virid.vercel.app/api/auth/callback/` |

Laisse « Enable Device Flow » décoché, puis clique **Register application**.

Sur la page qui s'ouvre :
- copie le **Client ID** ;
- clique **Generate a new client secret** et copie le secret (GitHub ne le montre qu'une fois).

### 2. Donner ces deux valeurs à Vercel

Ouvre https://vercel.com/samiriggui-9243s-projects/ai-vibes/settings/environment-variables et ajoute deux variables (environnement **Production** coché) :

| Key | Value |
| --- | --- |
| `GITHUB_CLIENT_ID` | le Client ID |
| `GITHUB_CLIENT_SECRET` | le secret |

Clique **Save**. Le site doit être redéployé pour les lire : fais-le avant de fusionner la pull request, la mise en production qui suit les prendra.

### 3. Essayer

Ouvre https://ai-vibes-virid.vercel.app/signer/ et appuie sur **Se connecter avec GitHub**.

## Ce que la page peut faire, et ce qu'elle ne fait pas

- Elle demande à GitHub le droit `public_repo` : écrire dans tes dépôts publics. Elle s'en sert pour un seul type de commit : remplacer le bloc `review:` d'une fiche, sur la branche d'une pull request ouverte de ce dépôt.
- Ton jeton GitHub reste dans un cookie chiffré de ton navigateur (8 heures). Il n'est stocké nulle part sur le serveur.
- Si la pull request a reçu un nouveau commit pendant que tu lisais, la signature est refusée : tu recharges, tu relis, tu signes.
- Pour retirer l'accès : https://github.com/settings/applications, puis **Revoke** sur « ai-vibes Signer ».
- Les boutons « Commit suggestion » dans la pull request restent là, avec un lien vers cette page.
