# Changelog

All notable changes to ai-vibes. The card format version (`spec`) is tracked separately in [SPEC.md](SPEC.md).

## Unreleased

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
