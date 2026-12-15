# Find a Senior Approver, or be one

[Version française](../fr/relecteurs.md) · [Back to the documentation](README.md)

AI writes fast, but many teams do not review their code, for lack of experts or time. Meanwhile, some developers feel replaced by AI. ai-vibes gives them a meeting place, **free and in testing**: the [Senior Approvers](https://ai-vibes-virid.vercel.app/en/reviewers/) page.

## The principle

ai-vibes provides the tools and the meeting place. **It takes no fee, handles no payment and is not a party to any agreement.** The team and the Senior Approver agree directly: salary, freelance or volunteer work, NDA.

## You are a developer

1. Open the [I am a Senior Approver](https://github.com/samiriggui-code/ai-vibes/issues/new?template=relecteur.yml) form.
2. Give your years of experience, your languages and frameworks, your level on each, your specialties, availability and a public link to reach you.
3. Publish. Your profile shows in the [Senior Approver list](https://github.com/samiriggui-code/ai-vibes/issues?q=is%3Aissue+is%3Aopen+label%3Arelecteur).
4. To remove your profile, close the issue.

## You are a team

1. Open the [Looking for a Senior Approver](https://github.com/samiriggui-code/ai-vibes/issues/new?template=annonce.yml) form.
2. Describe the project in one sentence, then the stack, minimum experience, expected level, specialties and what the code touches (payments, personal data…). Paste no code and no secret.
3. Senior Approvers contact you. You can also browse the [Senior Approver list](https://github.com/samiriggui-code/ai-vibes/issues?q=is%3Aissue+is%3Aopen+label%3Arelecteur) and reach out yourself.

## Once you agree

1. Add the Senior Approver as a repository collaborator with the **Read** role (Settings > Collaborators). They can read and comment, not change the code. Also add their login to `.aivibes/team.yaml` (see [Team mode](team.md)): that is what lets them sign with the Read role.
2. They review pull requests and sign by commenting "J'ai tout lu" (read it all) or "J'ai survolé" (skimmed): see [Sign with a comment](sign.md).
3. GitHub proves who signed, and the ai-vibes report shows it.

## The rules

- Experience and level are self-declared: ai-vibes does not check them. Ask for evidence before giving access.
- Everything is public: no email, phone, code or secret in a profile or a request.
- Signing a review means "I read it", not "this code is flawless".
- Abusive profiles or requests are closed. To report abuse, see [SECURITY.md](../../SECURITY.md).
