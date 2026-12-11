# Changelog

All notable changes to ai-vibes. The card format version (`spec`) is tracked separately in [SPEC.md](SPEC.md).

## Unreleased

### Added
- `scripts/install.py`: installs ai-vibes into a project in one command, never overwrites a file, `--dry-run` and `--force`.
- `tests/`: 18 tests of the validator and the installer, run on Linux, macOS and Windows with Python 3.10 and 3.13.
- Documentation in English and French: getting started, the validator, FAQ.
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, issue templates.
- The landing page in `site/`, deployed on Vercel, which shows its own card and validator report.

### Changed
- Validator: network and shell checks only scan code files, so documentation that quotes a network call is no longer reported as networked code.
- Validator: changed files with non-ASCII names are checked (`git diff -z`); files are read as UTF-8; unquoted YAML dates are accepted; a missing scope file is reported instead of crashing; covered files are scanned for secrets.
- Schema: unknown keys are refused; AI and mixed cards need at least one risk.
- Workflow template: the base branch is passed through an environment variable, never pasted into the shell.

## 0.1.0 (draft)

- Card format v0.1, JSON Schema, `AGENTS.md` and agent skill, CI validator, practical guide in English and French.
