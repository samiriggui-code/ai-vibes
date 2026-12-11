# ai-vibes

**Every line of AI-written code deserves a paper trail.**

**Live page:** [ai-vibes-git-claude-project-th-9ae6b5-samiriggui-9243s-projects.vercel.app](https://ai-vibes-git-claude-project-th-9ae6b5-samiriggui-9243s-projects.vercel.app) (preview of pull request #2, built by Vercel)

[Lire en français](README.fr.md)

Most new code is now written by AI. It ships because it works, and often nobody can say who wrote a block, why, from which prompt, or what risks it carries. ai-vibes is an open, language-agnostic convention that attaches a short, human-readable **card** (*fiche*) to every change, filled in by the AI and checked against the real code.

ai-vibes is not a new language and not tied to any AI vendor. It works with Next.js, Python, Go, PHP, Ruby or anything else that lives in Git, and with any coding assistant.

## What a card looks like

```yaml
spec: "0.1"
id: 2026-12-11-auth-login
scope:
  files: [app/api/login/route.ts, lib/session.ts]
origin:
  type: ai            # human | ai | mixed
  model: any-model-name
  tool: any-editor
  captured: true      # true = recorded at generation time, false = declared afterwards
purpose: Email + password login with a session cookie
why: Client request, ticket #42
how: bcrypt hashing, httpOnly cookie; JWT rejected (hard to revoke)
capabilities:
  network: false
  database: read users
  secrets: [SESSION_SECRET]
  shell: false
data: [email, password hash]
risks:
  - Brute force on the login form (rate limiting still to add)
not_checked:
  - Load behaviour under heavy traffic
review:
  by: lead-dev
  date: "2026-12-11"
  depth: skimmed      # full | skimmed | none
```

Full format: [SPEC.md](SPEC.md) · JSON Schema: [schema/fiche.schema.json](schema/fiche.schema.json)

## Principles

1. **Language-agnostic.** Works on files and Git history, not on a compiler.
2. **Automatic.** The AI fills the card while it writes the code; a human validates.
3. **Verifiable.** Declarations that can be checked are checked (a card saying "no network" is contradicted if the code calls an API). The check looks for common call patterns: it catches an oversight, it does not prove the absence of network access.
4. **Low friction.** If it slows developers down, it will be bypassed.
5. **Honest.** A card states what was *not* checked and how deeply a human really reviewed.

## Quick start

1. Copy [`AGENTS.md`](AGENTS.md) to the root of your project. Most coding assistants read it and will write a card in `.aivibes/fiches/` with each change.
2. To validate cards in CI, copy [`templates/github/workflows/ai-vibes.yml`](templates/github/workflows/ai-vibes.yml) to `.github/workflows/ai-vibes.yml` in your project, and [`scripts/validate_fiches.py`](scripts/validate_fiches.py) and [`schema/`](schema/) to the root of your project, keeping their paths.
3. Read the [practical guide](guide/en/practical-guide.md): Git branches, clean code, working safely with AI, choosing plugins and skills.

## What's in this repo

| Path | What it is |
| --- | --- |
| [SPEC.md](SPEC.md) | The card format, v0.1 |
| [schema/](schema/) | JSON Schema for validation |
| [examples/](examples/) | Example cards |
| [AGENTS.md](AGENTS.md) | Drop-in instructions for any coding assistant |
| [skills/ai-vibes/](skills/ai-vibes/SKILL.md) | The same instructions packaged as an agent skill |
| [guide/](guide/) | Practical guide for beginners (EN / FR) |
| [scripts/](scripts/) | Card validator used in CI |
| [ROADMAP.md](ROADMAP.md) | What comes next |

## The page that presents itself

[`site/`](site/) holds the ai-vibes landing page, in Next.js. An AI wrote it, and it shows its own card, the validator report and the state of its human review, even when nobody has reviewed it yet. Its message: not knowing how to code is not a flaw. An idea is gold, AI lets you build it yourself, and the card lets you stand behind it as an equal with any developer.

![The ai-vibes landing page and its own card](docs/images/en-hero.png)

The [step-by-step journey](docs/en/step-by-step.md) follows how it was built: branch, code, Python tests, card, pull request, CI, review, merge, deployment on Vercel.

## Status

v0.1, an open draft. The format will change based on feedback. Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code: MIT. Documentation and specification: CC BY 4.0. See [LICENSE](LICENSE).
