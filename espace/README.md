# ai-vibes · Espace

The app to read and sign AI-written code, alone or as a team. It is a screen on top of GitHub: cards, signatures and checks stay in the repository.

| Screen | Shows |
| --- | --- |
| Tableau de bord | What blocks, since when, at whose desk, and how much of the code is trusted |
| Ma file de revue | The pull requests waiting for you, the card, the diff, the two Sign buttons |
| Contrôles | The validator's levels, rules and signatures for one pull request |
| Code et confiance | Every file with its trust level |
| Équipe et règles | Solo or team; writes a first `.aivibes/team.yaml` and opens it on GitHub |

Alone, you are your own Senior Approver. With a doubt, **Demande à un senior** opens GitHub's invitation page, then shares the link of the pull request; the senior signs in here and adds their signature. For that, the GitHub App must be public ("Any account"): a private one only lets its owner sign in.

With `PUBLIC_REPO`, the app opens on that public repository and anyone can read it; signing needs GitHub sign-in. It never shows invented data.

## Signing

A Sign button posts `J'ai tout lu` or `J'ai survolé` on the pull request as the connected person. `sign-by-comment.yml`, in the repository, then writes the card. The app never edits a card and never merges.

## GitHub App

Create one at <https://github.com/settings/apps/new>:

- Callback URL: `<APP_URL>/auth/retour`. Keep "Expire user authorization tokens" on. Webhook: off.
- Repository permissions: Contents read, Actions read, Checks read, Pull requests **read and write** (the signing comment).
- Install it only on the repositories the app should see.

Then set the variables of `.env.example` on the server. `SESSION_SECRET`: `openssl rand -hex 32`. Changing it signs everyone out.

The trust screens need the validator's JSON report: `--report ai-vibes-report.json`, uploaded in the `ai-vibes-report` artifact.

## Develop

```sh
npm ci && npm test && npm run build
node tests/faux-github.mjs   # a fake GitHub on port 4010, to try the whole path
```
