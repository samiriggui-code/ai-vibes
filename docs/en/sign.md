# Sign with a real button

[Version française](../fr/signer.md) · [Back to the docs](README.md)

The site's **Signer** page (https://ai-vibes-virid.vercel.app/signer/) signs a card without editing any file: sign in with GitHub, see the cards of open pull requests that wait for you, tap **J'ai tout lu** (I read all of it) or **J'ai survolé** (I skimmed it).

The server makes the signing commit with **your** GitHub token through GitHub's `createCommitOnBranch` API. GitHub signs it and shows it *Verified* under your account, so the validator's `approval: solo` proof passes. No bot signs for you.

## One-time setup

1. Create an OAuth App at https://github.com/settings/applications/new
   - Homepage URL: your site, e.g. `https://ai-vibes-virid.vercel.app`
   - Authorization callback URL: `https://<your site>/api/auth/callback/`
   - Copy the Client ID, generate a client secret.
2. In your Vercel project, add `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` (Production), then redeploy. Optional: `AIVIBES_REPO` (default `samiriggui-code/ai-vibes`), `GITHUB_SCOPE` (`repo` for a private repository).
3. Optional: set `sign_page:` in `.aivibes/config.yaml` so CI's signature suggestions link to the page.

## Limits

- Scope `public_repo` lets the page write to your public repositories; it only ever replaces the `review:` block of a card on an open pull request's branch of the configured repository.
- Your token lives only in an encrypted, httpOnly cookie (8 hours); nothing is stored server-side.
- If the pull request got a new commit while you were reading, signing is refused: reload, read, sign.
- Revoke at https://github.com/settings/applications.
