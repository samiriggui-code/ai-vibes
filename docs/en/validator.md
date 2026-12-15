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
| `--report report.md` | Writes the file-by-file report (`.json` for machines), with the GitHub proofs when there are any. |
| `--no-proofs` | Does not ask GitHub for proofs (see [GitHub proofs](#verify-instead-of-trusting)). |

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

## Large projects and GitHub proofs (v0.3)

### A 10,000-file project

- **Only files changed by the pull request** need a card (`--base`). The rest of the repository is not re-checked on every PR.
- **Patterns in `scope.files`**: `src/payments/**` covers the whole folder, `src/**/*.test.ts` every test. A pattern that matches no file is an error.
- **A legacy card** for code written before ai-vibes: `scope.files: ["**"]`, `origin.type: unknown`, and in `not_checked` what was never reviewed. It makes existing code visible (🔴 in the report) without blocking anyone. It does not cover new changes: a file changed in a PR must be covered by a card added or changed in that same PR.
- **Sign with a comment (simplest).** On the pull request, comment just **I read all of it** or **I skimmed it** (or the French **J'ai tout lu** / **J'ai survolé**). Works anywhere, the GitHub iPhone app included, with no setup. GitHub ties every comment to its author's account: that is the proof. CI (`sign-by-comment.yml`) writes the `review:` block for you in a *Verified* commit that keeps the comment's link, then restarts the checks. The validator checks the comment is by `review.by`, on this PR, says the same depth, and came after the signed code. Only a comment made of the phrase alone counts. See [sign.md](sign.md).
- **Sign in one click.** When a card waits for a human, CI posts two GitHub suggestions on its `review:` block, in the PR's *Files changed* tab: "I read all of it" (`depth: full`) and "I skimmed it" (`depth: skimmed`). Click **Commit suggestion** on the true one: GitHub writes the commit under your account, marked *Verified*, so the signature proof passes. No YAML to type, no indentation to get right. If code changes after your signature, two new suggestions appear on the new commit.
- **Sign many cards at once**, without editing YAML by hand:

```bash
python scripts/sign_fiches.py --by your-github-login --pending           # every TODO card
python scripts/sign_fiches.py --by another-login --second .aivibes/fiches/2026-12-12-x.yaml
```

Only the `review:` block changes; a `review:` line deleted by mistake is repaired.

- **One signature per PR, at the end.** If code covered by a card changes after your signature, the card turns 🔴 (`builtin/changed-after-signature`) and the error says what to do: re-read, then put the current date and time in `review.date` (for instance `"2026-12-12 14:05"`) or run `sign_fiches.py`. Commits from other PRs brought in by merging `main` do not count.

### Verify instead of trusting

A card can say "tests green" or "reviewed by samir". With a `proofs:` section in `.aivibes/config.yaml`, the validator asks GitHub, on the pull request's head commit:

```yaml
proofs:
  checks: required        # the PR's other checks are green
  vercel: required        # the PR's Vercel deployment succeeded
  coderabbit: optional    # CodeRabbit reviewed (it skips repositories with fewer than 10 stars)
  approval: solo          # solo | team | off
  ignore_checks: [Vercel Preview Comments]
```

| Level | Proof missing or failed | Proof not there yet (running) |
| --- | --- | --- |
| `required` | error | warning |
| `optional` | warning | info |
| `off` | not asked | |

**Who really signed?** GitHub does not let you approve your own pull request. Two modes:

- `approval: team`: `review.by` (and `review.second.by`) must be a GitHub login that clicked *Approve* on the PR's latest commit, and not the PR's author.
- `approval: solo` (one maintainer): the commit that wrote the card's `by:` line must come from the same GitHub account as `review.by`, and be marked *Verified* by GitHub. Edits made on github.com always are. If someone else writes your name, the card turns 🔴.

The report (`--report`) gains a "Preuve de signature" column and a "Preuves GitHub" table with links; in CI the workflow shows it on the run page. It needs a read-only token (`GITHUB_TOKEN` with `contents`, `pull-requests`, `checks`, `statuses` set to `read`), already set in [the workflow template](../../templates/github/workflows/ai-vibes.yml). Without a pull request context (locally, for instance), proofs are marked "not checked": nothing is invented. `--no-proofs` skips them.

Limits: checks running at the same time as the validator are "pending" (a warning, not an error). A proof says who signed, not what they read.

### Protect `main`, wait for checks, sign the report

- **`main` protected**: in this repository nothing enters `main` without a pull request, and a pull request cannot be merged until `cards-and-tests` (the validator) is green. GitHub setting: *Settings → Branches → Branch protection rule* on `main`, tick *Require a pull request before merging* (0 approvals, since you cannot approve your own PR) and *Require status checks to pass* with `cards-and-tests`. The workflow therefore runs on every pull request, with no path filter.
- **Wait for checks**: `proofs.wait_for_checks: 900` makes the validator wait up to 15 minutes while the other tests and Vercel finish. A late failure is caught instead of being a mere warning.
- **Merges made by the AI**: GitHub shows them under the account of the human whose token the AI uses. The merge commit message tells the truth: `Merged-by: Claude Code (AI)` and `Requested-by: <login>` (rule in `AGENTS.md`).
- **Signed report**: CI writes the report as JSON and GitHub signs it (Sigstore attestation). Anyone can later check that this exact report came from this workflow, on this commit: download the run's `ai-vibes-report` artifact, then `gh attestation verify ai-vibes-report.json -R samiriggui-code/ai-vibes`. Free for public repositories.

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
