# Changelog

All notable changes to ai-vibes. The card format version (`spec`) is tracked separately in [SPEC.md](SPEC.md).

## Unreleased

### Landing
- The film opens the page, in French or in English, with a narrator. No autoplay.
- "L'appli" / "The app" in the menu and at the top of the page.

### Solo projects
- **Changes the default.** Without `.aivibes/team.yaml`, one person is their own Senior Approver: their signature is enough, even on critical cards, if they read everything (`builtin/solo-critical` refuses a skim). With a team file, two people as before. `second_review.critical_cards: two` keeps the old rule without a team file.
- A second opinion is a choice: a senior invited on GitHub comments "J'ai tout lu", and their signature is added to the cards next to the owner's.

### Senior Approver
- The person who signs AI-written code is now called a **Senior Approver** on the site, in the forms and in the guides, instead of "relecteur" / "reviewer".
- Both forms ask for years of experience, languages, frameworks, level on the stack and more specialties; the request also says what the code touches. Experience is self-declared.
- The static page `/app/` is gone: the real app, with sign-in, is in `espace/`.

### Sign inside the pull request
- CI posts one "To sign" table in the pull request: each card, a link to read it on GitHub, and its two **Commit suggestion** buttons. Buttons of earlier commits are removed instead of piling up.
- The **Lire et signer** page (`/lire/`) is gone from the site: signing has nothing to do on Vercel.

### A real Sign button
- Two workflows, `sign-read.yml` and `sign-skimmed.yml`, nothing to fill in: GitHub's green **Run workflow** button signs the cards of the pull request waiting for a signature, in the name of whoever pressed it (`scripts/sign_by_button.py`). Runs from the default branch only.
- `github/approval` (`solo`) accepts these signatures: the run must be a manual run of the button for the card's depth, from the default branch, by `review.by`, after the code.

### Team mode (v0.5 engine)
- Optional `.aivibes/team.yaml` (schema `schema/team.schema.json`, example `examples/team.yaml`): members, territories with owners, specialties watching paths or capabilities.
- Escalation level per card, computed: 0 robots, 1 one person, 2 territory owner, 3 specialist, 4 two people. Rule `team/escalation` names who must still sign; a broken team file is a `team/schema` error and is ignored.
- Signing by comment: members of `team.yaml` (read from the default branch) may sign with the Read role, and a comment by a second person fills `review.second` when the card still needs it.
- `github/approval` in `solo` mode proves both signatures when there is a `review.second`.
- JSON report gains a `team` section (required level, reached level, seats), meant for the team app. Installer copies 20 files (2 new: `team.py`, `team.schema.json`).

### Protected main, patient proofs, signed report
- `proofs.wait_for_checks`: the validator waits for the other checks and Vercel to finish (up to the given seconds) instead of reporting them as pending.
- `--report` can be given twice (Markdown and JSON). This repository's CI signs the JSON report with a GitHub artifact attestation and keeps both as an artifact.
- The site workflow runs on every pull request, so `main` can require it. `main` is now protected: pull request and green `cards-and-tests` required.
- `AGENTS.md`: a merge made by an AI says so in its commit message (`Merged-by`, `Requested-by`).

### Sign in one click
- `scripts/suggest_signatures.py` (run by CI): every card waiting for a human gets two GitHub suggestions on its review block, "read all" and "skimmed". Clicking **Commit suggestion** signs under the reviewer's own account, verified, with no YAML to type. Signing logic moved to `scripts/aivibes/signing.py`, shared with `sign_fiches.py`. Installer copies 15 files.

### Validator v0.3: large projects and proofs
- `scope.files` accepts glob patterns (`src/payments/**`); a pattern that matches nothing is an error.
- With `--base`, a changed file must be covered by a card added or changed in the same pull request: a legacy card (`**`, origin `unknown`) shows existing code without covering new changes.
- `scripts/sign_fiches.py`: sign one card, every `--pending` card, or as `--second` reviewer; only the review block changes, and a lost `review:` line is repaired.
- `builtin/changed-after-signature` (with `--base`): code covered by a card and changed after its signature in the same pull request is an error, with the line to paste to sign again. `sign_fiches.py` dates to the minute.
- `proofs:` in `.aivibes/config.yaml`: rules `github/checks`, `github/vercel`, `github/coderabbit` and `github/approval` (`solo`: the signature commit is by the signer's account and verified; `team`: the signer approved the head commit and is not the PR author). Report gains a "Preuve de signature" column and a "Preuves GitHub" table; `--no-proofs` skips them.
- Workflows: read-only `GITHUB_TOKEN` permissions, report shown on the run page. Installer copies 12 files.

### Spec v0.2
- Origins `copied` (with `copied_from` and `license`) and `unknown`; `criticality`; `review.second` for a counter-review by another person.
- Trust level per code file, computed from checkable evidence: 🔴 Non vérifié, 🟠 Déclaré, 🟡 Vérifié par outils, 🟢 Relu par un humain.
- A second reviewer is required for critical cards, changes with more than 10 code files, or a project declared critical (v0.2 cards only).
- Validator split into rules (`scripts/aivibes/`); add your own in `.aivibes/rules.yaml` (no code) or `.aivibes/rules/*.py`; turn built-in rules off or change their severity in `.aivibes/config.yaml`.
- `--report report.md|report.json` writes a file-by-file report; `--summary` prints the count per level.
- `examples/demo-project/`: a demo with its real report. v0.1 cards remain valid.

### Added
- `scripts/install.py`: installs ai-vibes into a project in one command, never overwrites a file, `--dry-run` and `--force`.
- `tests/`: 25 tests of the validator and the installer, run on Linux, macOS and Windows with Python 3.10 and 3.13.
- Documentation in English and French: getting started, the validator, FAQ.
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, issue templates.
- The landing page in `site/`, deployed on Vercel, which shows its own card and validator report.

### Changed
- Installer: writes a first card for the copied validator, never writes through a symbolic link, and prints the `cd` and virtual environment steps.
- Validator: shared YAML aliases are converted once (a small card can no longer exhaust memory, and a self-referencing alias no longer crashes); code files containing a NUL byte are still scanned; HTML and other non-prose files are scanned for network and shell calls; `.mts`, `.cts` and upper-case extensions count as code; file names are read from Git as raw bytes.
- Schema: `review.by` and `review.date` cannot be empty.
- Validator: network and shell checks skip prose files (Markdown, text), so documentation that quotes a network call is no longer reported as networked code.
- Validator: changed files with non-ASCII names are checked (`git diff -z`); files are read as UTF-8; unquoted YAML dates are accepted; a missing scope file is reported instead of crashing; covered files are scanned for secrets.
- Schema: unknown keys are refused; AI and mixed cards need at least one risk.
- Workflow template: the base branch is passed through an environment variable, never pasted into the shell.

## 0.1.0 (draft)

- Card format v0.1, JSON Schema, `AGENTS.md` and agent skill, CI validator, practical guide in English and French.
