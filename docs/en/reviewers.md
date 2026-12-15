# Find a reviewer, offer your reviews

[Version française](../fr/relecteurs.md) · [Back to the documentation](README.md)

AI writes fast, but many teams do not review their code, for lack of experts or time. Meanwhile, some developers feel replaced by AI. ai-vibes gives them a meeting place, **free and in testing**: the [Reviewers](https://ai-vibes-virid.vercel.app/en/reviewers/) page.

## The principle

ai-vibes provides the tools and the meeting place. **It takes no fee, handles no payment and is not a party to any agreement.** The team and the reviewer agree directly: salary, freelance or volunteer work, NDA.

## You are a developer

1. Open the [I offer code reviews](https://github.com/samiriggui-code/ai-vibes/issues/new?template=relecteur.yml) form.
2. Tick your specialties (security, personal data, readability…), give your languages, availability and a public link to reach you.
3. Publish. Your profile shows in the [reviewer list](https://github.com/samiriggui-code/ai-vibes/issues?q=is%3Aissue+is%3Aopen+label%3Arelecteur).
4. To remove your profile, close the issue.

## You are a team

1. Open the [Looking for a reviewer](https://github.com/samiriggui-code/ai-vibes/issues/new?template=annonce.yml) form.
2. Describe the project in one sentence, the specialties you need, the volume and a link to reach you. Paste no code and no secret.
3. Reviewers contact you. You can also browse the [reviewer list](https://github.com/samiriggui-code/ai-vibes/issues?q=is%3Aissue+is%3Aopen+label%3Arelecteur) and reach out yourself.

## Once you agree

1. Add the reviewer as a repository collaborator with the **Read** role (Settings > Collaborators). They can read and comment, not change the code. Also add their login to `.aivibes/team.yaml` (see [Team mode](team.md)): that is what lets them sign with the Read role.
2. They review pull requests and sign by commenting "J'ai tout lu" (read it all) or "J'ai survolé" (skimmed): see [Sign with a comment](sign.md).
3. GitHub proves who signed, and the ai-vibes report shows it.

## The rules

- Everything is public: no email, phone, code or secret in a profile or a request.
- Signing a review means "I read it", not "this code is flawless".
- Abusive profiles or requests are closed. To report abuse, see [SECURITY.md](../../SECURITY.md).
