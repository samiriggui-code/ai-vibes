<div align="center">

# ai-vibes

**Vibe code, yes. Without checking, no.**

Know which part of your code was written by AI, why it exists, what it is allowed to do,<br>
and whether a human really read it. On every pull request, automatically.

[![tests](https://github.com/samiriggui-code/ai-vibes/actions/workflows/tests.yml/badge.svg)](https://github.com/samiriggui-code/ai-vibes/actions/workflows/tests.yml)
[![spec v0.2](https://img.shields.io/badge/spec-v0.2%20draft-orange)](SPEC.md)
[![license: MIT + CC BY 4.0](https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-blue)](LICENSE)
[![dependencies: PyYAML and jsonschema](https://img.shields.io/badge/deps-pyyaml%20%2B%20jsonschema-lightgrey)](scripts/requirements.txt)

[**Live page**](https://ai-vibes-virid.vercel.app) · [Quick start](#quick-start-2-minutes) · [Documentation](docs/en/README.md) · [Card format](SPEC.md) · [Lire en français](README.fr.md)

<img src="docs/images/readme/en-landing.png" alt="The ai-vibes landing page" width="820">

</div>

---

## The problem

AI now writes a large share of new code, and it is a good thing: people who could not code can finally build their ideas. But that code often reaches production with nobody able to answer four simple questions:

| Question | What usually happens |
| --- | --- |
| **Where does this code come from?** | AI, a colleague, a copy-paste from a forum? Nobody remembers. |
| **Why does it exist?** | The reason is lost in a closed chat window. |
| **What is it allowed to do?** | Does it call the network, run commands, read secrets? Nobody checked. |
| **Did a human read it?** | Maybe. Maybe not. Nobody can tell. |

Code review tools such as CodeRabbit comment on the diff. Git records *who committed*. Neither records *who or what wrote the code, why, and how deeply a human verified it*, in a form that tooling can check.

## The solution

ai-vibes attaches a short YAML **card** (*fiche*) to every change. The AI writes it with the code; a small Python validator checks it against the real code in CI; a human signs it, honestly.

```yaml
# .aivibes/fiches/2026-12-11-cart-total.yaml
spec: "0.2"
id: 2026-12-11-cart-total
scope:
  files: [src/cart.js]
origin:
  type: ai                 # human | ai | mixed | copied | unknown
  model: unknown           # the model, as the tool reports it
  captured: false          # declared afterwards, not recorded at generation time
purpose: Cart total on the checkout page
why: Ticket #42, the total was wrong with discounts
capabilities:
  network: false           # checked against the code by CI
  shell: false             # checked against the code by CI
risks: [Rounding of prices]
not_checked: [Discount codes stacking]
review:
  by: samir                # only a human fills this block
  date: "2026-12-11"
  depth: full              # full | skimmed | none, shown as is
```

Then on every pull request, the validator answers yes or no. These four answers are real outputs, recorded while the [live page](https://ai-vibes-virid.vercel.app) was built:

<img src="docs/images/readme/en-cas.png" alt="Four real runs of the validator: code with no card, a card that lies, a card not reviewed yet, an honest reviewed card" width="820">

## What the validator checks

[`scripts/validate_fiches.py`](scripts/validate_fiches.py) runs small rules from [`scripts/aivibes/builtin.py`](scripts/aivibes/builtin.py), each a few lines of Python, readable in ten minutes.

| Check | Result if it fails |
| --- | --- |
| Every changed code file is covered by a card (`--base <branch>`). Code means [these extensions](docs/en/validator.md#what-it-checks-in-order): JS/TS (incl. `.mts`), Python, Go, PHP, Ruby, Rust, Java, Kotlin, C#, Swift, shell, SQL, Vue, Svelte | ❌ error |
| The card matches the [JSON Schema](schema/fiche.schema.json): required fields, no unknown or misspelled key, at least one risk for AI or mixed code | ❌ error |
| `network: false` but a covered file contains a common network call (`fetch(`, `axios`, `requests.get`…). Prose files (Markdown, text) are not scanned | ❌ error |
| `shell: false` but the code runs commands (`subprocess`, `child_process`, `exec.Command`…) | ❌ error |
| Something that looks like a secret (API keys, private keys, tokens), in the card or in the files it covers | ❌ error |
| A file listed in the card does not exist | ❌ error |
| The code changed after the review: only for cards that carry a `scope.hash` ([how to compute it](docs/en/validator.md#computing-scopehash)) | ❌ error |
| The human review is not filled in (`TODO` or empty) | ❌ error (⚠️ warning with `--allow-pending-review`) |
| The human approved without reading (`review.depth: none`) | ⚠️ warning, shown as is |
| A critical card, a large change or a critical project has no second reviewer, or the same person twice (`review.second`) | ❌ error |
| Copied code from an unknown source (`origin.copied_from: unknown`) | ⚠️ warning, and the file stays 🔴 |
| A test listed in the card does not exist | ⚠️ warning |

**Honest limits.** The capability checks are pattern searches: they catch an oversight, not someone who wants to cheat. A valid card describes the code; it does not prove the code is secure. See [the validator documentation](docs/en/validator.md).

## Which code is verified, and which is not

The validator gives every code file a trust level, computed from evidence it can check (never declared by hand), and can write a report:

```bash
python scripts/validate_fiches.py --report report.md   # or report.json
```

Real output on the [demo project](examples/demo-project/) ([full report](examples/demo-project/rapport.md)):

| File | Origin | Level | Why (from the report) |
| --- | --- | --- | --- |
| `app/api/login/route.ts` | AI | 🟢 Relu par un humain | read in full by 2 people, 1 test, up to date |
| `lib/cart.ts` | Mixed | 🟡 Vérifié par outils | tests and scans, review TODO |
| `components/Header.tsx` | AI | 🟠 Déclaré | no test listed |
| `lib/date-utils.js` | Copied (unknown source) | 🔴 Non vérifié | copied, source unknown |
| `lib/session.ts` | AI | 🔴 Non vérifié | critical card: counter-review by a second developer required |
| `scripts/deploy.sh` | No card | 🔴 Non vérifié | no card covers this file |

A level says which checks happened. It never certifies that code is safe. Origins: `human`, `ai`, `mixed`, `copied` (with `copied_from`, a URL or `unknown`) and `unknown`. A second reviewer is required for critical cards, large changes, or a project declared critical; otherwise one is enough. Details in [SPEC.md](SPEC.md#trust-levels).

## Add your own rules

Copy it, change it, add the checks that match how you work. Without code, in `.aivibes/rules.yaml`:

```yaml
rules:
  - id: no-eval
    message: "eval() runs any text as code"
    files: "**/*.{js,ts}"
    forbid: "\\beval\\s*\\("
    severity: error
```

Or in Python, in `.aivibes/rules/*.py` with `from aivibes import rule, Finding` (these run in CI with the same rights as your tests: review them like code, or skip them with `--no-python-rules`). Built-in rules can be turned off or softened in `.aivibes/config.yaml`. One example of each is in [examples/demo-project/.aivibes/](examples/demo-project/.aivibes/).

## Quick start (2 minutes)

You need Git and Python 3.10 or later. Nothing to install globally, no account, no service to pay.

```bash
git clone https://github.com/samiriggui-code/ai-vibes.git
python ai-vibes/scripts/install.py path/to/your-project
```

The installer copies fifteen text files into your project, never overwrites an existing one (add `--dry-run` to see first, `--force` to overwrite), and creates a first card for the copied validator, because code copied from elsewhere gets a card too:

```text
copy       AGENTS.md                            rules your coding assistant reads
copy       scripts/validate_fiches.py           the validator
copy       scripts/aivibes/*.py                 its rules, GitHub proofs and signing (7 files)
copy       scripts/sign_fiches.py               signs cards without editing YAML
copy       scripts/suggest_signatures.py        posts one-click signature buttons on pull requests
copy       scripts/requirements-ai-vibes.txt    its two dependencies
copy       schema/fiche.schema.json             the card format, for machines
copy       .github/workflows/ai-vibes.yml       runs the validator on every pull request
copy       .github/PULL_REQUEST_TEMPLATE.md     the ai-vibes checklist
create     .aivibes/fiches/                     where the cards live
create     .aivibes/fiches/<date>-install-ai-vibes.yaml   the validator's own card, for you to sign
```

Then:

```bash
cd path/to/your-project
python -m venv .venv                 # keeps the two dependencies out of your system Python
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r scripts/requirements-ai-vibes.txt
python scripts/validate_fiches.py --allow-pending-review
```

Add `.venv/` to your `.gitignore`. Read `scripts/validate_fiches.py` and `scripts/aivibes/`, then sign its card: CI refuses unsigned cards, starting with that one.

From now on, ask your coding assistant to change something: it reads `AGENTS.md` and writes the card with the code. Full walkthrough, without GitHub and with other CI systems: [Getting started](docs/en/getting-started.md).

## How it fits with your tools

ai-vibes does not replace anything. It fills the gap between them.

| Tool | What it does | What ai-vibes adds |
| --- | --- | --- |
| Git / GitHub | Who committed, what changed | Who *wrote* it (human, AI, mixed), why, and how deeply a human read it |
| CodeRabbit, AI reviewers | Comment on the diff | A durable record that stays in the repo after the pull request is closed |
| Tests | Does it work? | What was *not* checked, written down |
| Vercel, deployments | Ship it | The honest state of review, visible next to the code that ships |

Works with any language that lives in Git (JS/TS, Python, Go, PHP, Ruby, Rust, Java…) and any coding assistant that reads `AGENTS.md` or an agent skill ([`skills/ai-vibes/SKILL.md`](skills/ai-vibes/SKILL.md)).

## This repository practices what it preaches

The [landing page](site/) was written by an AI. It shows its own card, the validator report and the state of its human review, **even while nobody has reviewed it yet**. Its pull request stayed red on purpose until a human signed. On 12 December 2026 the maintainer reviewed and signed the six cards from GitHub, and CI turned green: [see the screenshots](docs/en/getting-started.md#signing-from-the-browser-a-real-example).

<table>
<tr>
<td width="50%"><img src="docs/images/readme/en-verifications.png" alt="How this page was checked: every check and its real result"></td>
<td width="50%"><img src="docs/images/readme/en-extrait.png" alt="The validator code, quoted from the repository at build time"></td>
</tr>
<tr>
<td>Every check and its real result, including what is not done yet.</td>
<td>Code excerpts are read from this repository at build time, so they cannot drift.</td>
</tr>
</table>

The [step-by-step journey](docs/en/step-by-step.md) follows how it was built: branch, code, Python tests, card, pull request, CI, review, deployment.

## Repository map

| Path | What it is |
| --- | --- |
| [`SPEC.md`](SPEC.md) | The card format, v0.2 |
| [`schema/fiche.schema.json`](schema/fiche.schema.json) | The same format as a JSON Schema |
| [`scripts/validate_fiches.py`](scripts/validate_fiches.py) | The validator |
| [`scripts/aivibes/`](scripts/aivibes/) | Its rules, trust levels and report |
| [`scripts/install.py`](scripts/install.py) | Installs ai-vibes into a project |
| [`tests/`](tests/) | Tests of the validator and the installer, run on Linux, macOS and Windows |
| [`AGENTS.md`](AGENTS.md) | Drop-in rules for any coding assistant |
| [`skills/ai-vibes/`](skills/ai-vibes/SKILL.md) | The same rules as an agent skill |
| [`templates/github/`](templates/github/) | The GitHub Actions workflow to copy |
| [`examples/`](examples/) | A complete, reviewed card, and a demo project with its trust report |
| [`docs/`](docs/en/README.md) | Documentation, EN and FR |
| [`guide/`](guide/en/practical-guide.md) | Practical guide for beginners: Git, branches, working safely with AI |
| [`site/`](site/) | The landing page (Next.js) and its Python tests |
| [`.aivibes/fiches/`](.aivibes/fiches/) | The cards of this repository's own changes |

## Roadmap

v0.2 is an open draft: finer origins, computed trust levels, a second reviewer for critical code, rules you can add yourself and a per-file report. Validator v0.3 adds what large projects need (glob patterns, a legacy card, `sign_fiches.py`) and proofs read from GitHub: checks, Vercel, CodeRabbit, and who really signed each card, signed in one click from the pull request ([details](docs/en/validator.md#large-projects-and-github-proofs-v03)). Next: signed attestations. See [ROADMAP.md](ROADMAP.md).

## Contributing

Feedback on the format, real-world cards, better checks for your language, translations: all welcome. AI-assisted contributions too, as long as they come with their card. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md). Security issue? See [SECURITY.md](SECURITY.md).

## License

Code (`scripts/`, `schema/`, `templates/`, `site/`, `tests/`): MIT. Documentation and specification: CC BY 4.0. See [LICENSE](LICENSE). Fork it, copy it, adapt it.
