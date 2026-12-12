# The validator

[Version française](../fr/validateur.md) · [Documentation](README.md)

[`scripts/validate_fiches.py`](../../scripts/validate_fiches.py) reads every card in `.aivibes/fiches/`, compares it with the code, and exits with `0` (accepted) or `1` (refused). It is a short entry point plus small rules in [`scripts/aivibes/`](../../scripts/aivibes/) (about 700 lines of Python in all) with two dependencies, PyYAML and jsonschema, so you can read it before trusting it. Since v0.2 it also gives each code file a trust level and can write a report (`--report report.md`), and you can add your own rules: see the [README](../../README.md#add-your-own-rules).

## Usage

```bash
python scripts/validate_fiches.py [--base <git ref>] [--allow-pending-review]
```

| Option | Effect |
| --- | --- |
| *(none)* | Checks every card. A card without a human review is an error. |
| `--base origin/main` | Also requires every code file changed since `origin/main` to be covered by a card. This is what CI uses. |
| `--allow-pending-review` | A missing human review becomes a warning. For local runs and for the AI, never for the merge check. |

Run it from the root of your project: it looks for `.aivibes/fiches/` in the current folder.

## What it checks, in order

For each card:

1. **No secret in the card.** Patterns for OpenAI-style keys (`sk-…`), GitHub tokens (`ghp_…`), AWS keys (`AKIA…`), private key blocks and Slack tokens. → error.
2. **Valid YAML** and **valid against [the schema](../../schema/fiche.schema.json)**: required fields, allowed values, no unknown key (a typo such as `capabilites` is caught), `origin.model` required for `ai` and `mixed`, at least one risk for `ai` and `mixed`. An unquoted date (`date: 2026-12-11`) is accepted. → error.
3. **Every file in `scope.files` exists.** → error.
4. **No secret in the covered files**, same patterns as step 1. Binary files (images, fonts) are skipped, except code files, which are always read. → error.
5. **Human review.** `review.by` or `review.date` still `TODO` (an empty value fails the schema at step 2) → error (warning with `--allow-pending-review`). `review.depth: none` → warning: allowed, but shown.
6. **Not stale.** If the card has a `scope.hash`, it is recomputed; a mismatch means the code changed after the review. → error.
7. **Network.** If `capabilities.network` is `false`, every covered file except prose (`.md`, `.markdown`, `.rst`, `.txt`, `.adoc`) is searched for common network calls, HTML and config files included: `fetch(`, `axios`, `requests.get/post/…`, `urllib`, `httpx`, Go `http.Get/Post/NewRequest`, PHP `curl_exec`, Ruby `Net::HTTP`, `WebSocket(`. → error.
8. **Shell.** If `capabilities.shell` is `false`, same for commands: `child_process`, `execSync`, `subprocess`, `os.system`, Go `exec.Command`, PHP `shell_exec` and `proc_open`, shell substitutions in backticks. → error.

Then, with `--base`: every file changed between the base and `HEAD` (added, copied, modified or renamed) whose extension is a code extension (`.js .jsx .ts .tsx .mjs .cjs .mts .cts .vue .svelte .py .go .php .rb .rs .java .kt .cs .swift .sh .sql`, upper or lower case) must appear in some card's `scope.files`. → error. File names with accents, spaces or other unusual characters are matched exactly. A file with another extension (HTML, YAML…) is not required to have a card, though cards may cover it.

## Reading the output

```text
WARNING  2026-12-11-landing-page.yaml: human review not filled in (review.by / review.date)
ERROR    2026-12-11-cart-total.yaml: declares network: false but code looks networked: src/cart.js (\bfetch\s*\()
ERROR    src/checkout.ts: changed but not covered by any card

2 card(s) checked, 2 error(s), 1 warning(s).
```

Each line names the card or file and the reason. For a capability error, the pattern that matched is shown in parentheses, so you can find the line.

## Computing `scope.hash`

The hash freezes the reviewed version of the files. To compute it for a card, from the root of your project:

```bash
python -c "import sys; sys.path.insert(0, 'scripts'); from validate_fiches import files_hash; print(files_hash(sys.argv[1:]))" src/cart.js src/cart.test.js
```

Paste the result as `scope.hash` when you sign the card. If anyone changes those files later, the card becomes stale and CI refuses it until someone reviews again.

## What it does not do

Being clear about this is part of the method.

- **Pattern searches are not proofs.** They catch an oversight, not someone who wants to cheat: a network call built from pieces, or hidden in a dependency, is not seen. Treat a green run as "the card is consistent with the code", not as "the code is safe".
- **It does not know if code was written by AI.** `origin` is declared. Nobody can reliably detect AI-written code, and ai-vibes does not try.
- **It does not check the quality of the code.** That is the job of tests, linters, code review and tools like CodeRabbit.
- **A missing `scope.hash` means no staleness check.** Add one when you sign a card if you want CI to catch later edits.
- **It does not enforce criticality levels** (Light, Standard, Critical in [SPEC.md](../../SPEC.md)). Reviewers do.

## Adapting it

The validator is meant to be copied and modified. Typical changes:

- **Add a pattern**: append a regular expression to `NETWORK_PATTERNS`, `SHELL_PATTERNS` or `SECRET_PATTERNS`.
- **Cover another language**: add its extension to `CODE_SUFFIXES`, and its network or command calls to the pattern lists.
- **Add a rule**: write it in the loop over cards in `main()`, append to `errors` or `warnings`, and add a test in [`tests/test_validator.py`](../../tests/test_validator.py) that builds a small project where the rule must fire.

If your change can help others, open a pull request. Making rules pluggable without editing the script is on the [roadmap](../../ROADMAP.md).
