# ai-vibes

**Every line of AI-written code deserves a paper trail.**

[Lire en français](README.fr.md)

Most new code is now written by AI. It ships because it works, and often nobody can say who wrote a block, why, from which prompt, or what risks it carries. ai-vibes is an open, language-agnostic convention that attaches a short, human-readable **card** (*fiche*) to every change, filled in by the AI and checked against the real code.

ai-vibes is not a new language and not tied to any AI vendor. It works with Next.js, Python, Go, PHP, Ruby or anything else that lives in Git, and with any coding assistant.

## What a card looks like

```yaml
spec: "0.2"
id: 2026-12-11-auth-login
scope:
  files: [app/api/login/route.ts, lib/session.ts]
origin:
  type: ai            # human | ai | mixed | copied | unknown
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
  date: 2026-12-11
  depth: skimmed      # full | skimmed | none
```

Full format: [SPEC.md](SPEC.md) · JSON Schema: [schema/fiche.schema.json](schema/fiche.schema.json)

## Principles

1. **Language-agnostic.** Works on files and Git history, not on a compiler.
2. **Automatic.** The AI fills the card while it writes the code; a human validates.
3. **Verifiable.** Declarations that can be checked are checked (a card saying "no network" is contradicted if the code calls an API).
4. **Low friction.** If it slows developers down, it will be bypassed.
5. **Honest.** A card states what was *not* checked and how deeply a human really reviewed.

## Quick start

1. Copy [`AGENTS.md`](AGENTS.md) to the root of your project. Most coding assistants read it and will write a card in `.aivibes/fiches/` with each change.
2. Copy [`templates/github/workflows/ai-vibes.yml`](templates/github/workflows/ai-vibes.yml), [`scripts/`](scripts/) and [`schema/`](schema/) to validate cards in CI.
3. Read the [practical guide](guide/en/practical-guide.md): Git branches, clean code, working safely with AI, choosing plugins and skills.

## Which code is verified, and which is not

The validator gives every code file a trust level, computed from evidence it can check (never declared by hand), and writes a report:

```
python scripts/validate_fiches.py --report report.md
```

Real output on the [demo project](examples/demo-project/) ([full report](examples/demo-project/rapport.md)):

| File | Origin | Level | Why |
| --- | --- | --- | --- |
| `app/api/login/route.ts` | AI | 🟢 Relu par un humain | read in full by 2 people, 1 test, up to date |
| `lib/cart.ts` | Mixed | 🟡 Vérifié par outils | tests and scans, review TODO |
| `components/Header.tsx` | AI | 🟠 Déclaré | no test listed |
| `lib/date-utils.js` | Copied (unknown source) | 🔴 Non vérifié | copied, source unknown |
| `lib/session.ts` | AI | 🔴 Non vérifié | critical: counter-review by a second developer required |
| `scripts/deploy.sh` | No card | 🔴 Non vérifié | no card covers this file |

A level says which checks happened. It never certifies that code is safe.

## Add your own rules

Fork it, copy it, add the checks that match how you work. Without code, in `.aivibes/rules.yaml`:

```yaml
rules:
  - id: no-eval
    message: "eval() runs any text as code"
    files: "**/*.{js,ts}"
    forbid: "\\beval\\s*\\("
    severity: error
```

Or in Python, in `.aivibes/rules/*.py` with `from aivibes import rule, Finding`. Built-in rules can be turned off or softened in `.aivibes/config.yaml`. Examples of all three are in [examples/demo-project/.aivibes/](examples/demo-project/.aivibes/).

## What's in this repo

| Path | What it is |
| --- | --- |
| [SPEC.md](SPEC.md) | The card format, v0.2 |
| [schema/](schema/) | JSON Schema for validation |
| [examples/](examples/) | Example card and a demo project with its trust report |
| [AGENTS.md](AGENTS.md) | Drop-in instructions for any coding assistant |
| [skills/ai-vibes/](skills/ai-vibes/SKILL.md) | The same instructions packaged as an agent skill |
| [guide/](guide/) | Practical guide for beginners (EN / FR) |
| [scripts/](scripts/) | Card validator used in CI, with extensible rules |
| [tests/](tests/) | Validator tests (`pytest`) |
| [ROADMAP.md](ROADMAP.md) | What comes next |

## Status

v0.2, an open draft. The format will change based on feedback. Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code: MIT. Documentation and specification: CC BY 4.0. See [LICENSE](LICENSE).
