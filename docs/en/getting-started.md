# Getting started

[Version française](../fr/demarrer.md) · [Documentation](README.md)

This page takes you from zero to a pull request checked by ai-vibes. Count about ten minutes.

## What you need

- A project in a Git repository (any language).
- Python 3.10 or later, to run the validator. Check with `python --version` (or `python3 --version`).
- A coding assistant if you want the AI to write the cards for you. Any assistant that reads an `AGENTS.md` file at the root of the project works.

## 1. Install

```bash
git clone https://github.com/samiriggui-code/ai-vibes.git
python ai-vibes/scripts/install.py path/to/your-project --dry-run   # see what will be copied
python ai-vibes/scripts/install.py path/to/your-project             # copy
```

The installer only copies text files and creates `.aivibes/fiches/`. It does not run any command, does not use the network, and skips any file that already exists (use `--force` to overwrite). If your project already has an `AGENTS.md`, it is kept: copy the "Every change gets a card" section from [ai-vibes' AGENTS.md](../../AGENTS.md) into yours by hand.

Prefer to copy by hand? These are the files:

| From the ai-vibes repository | To your project |
| --- | --- |
| `AGENTS.md` | `AGENTS.md` |
| `scripts/validate_fiches.py` | `scripts/validate_fiches.py` |
| `scripts/requirements.txt` | `scripts/requirements-ai-vibes.txt` |
| `schema/fiche.schema.json` | `schema/fiche.schema.json` |
| `templates/github/workflows/ai-vibes.yml` | `.github/workflows/ai-vibes.yml` |
| `.github/PULL_REQUEST_TEMPLATE.md` | `.github/PULL_REQUEST_TEMPLATE.md` |

The validator looks for the schema in `../schema/` next to its own folder, so keep `scripts/` and `schema/` side by side.

## 2. Check that it runs

```bash
cd path/to/your-project
pip install -r scripts/requirements-ai-vibes.txt
python scripts/validate_fiches.py --allow-pending-review
```

Expected output on a project with no card yet:

```text
0 card(s) checked, 0 error(s), 0 warning(s).
```

## 3. Your first card

Work on a branch, then ask your assistant for a change, as usual:

```bash
git switch -c feat/cart-total
```

> Add a function that computes the cart total.

The assistant reads `AGENTS.md`, writes the code, and adds a card such as `.aivibes/fiches/2026-12-11-cart-total.yaml`. It leaves the `review` block as `TODO`: that block is yours. No assistant? Copy [examples/fiche-example.yaml](../../examples/fiche-example.yaml) and fill it in yourself.

Run the validator against your main branch, exactly as CI will:

```bash
python scripts/validate_fiches.py --base main
```

```text
ERROR    2026-12-11-cart-total.yaml: human review not filled in (review.by / review.date)

1 card(s) checked, 1 error(s), 0 warning(s).
```

That error is expected. Read the code, then sign the card honestly:

```yaml
review:
  by: your-name
  date: "2026-12-11"
  depth: full      # full: you read everything · skimmed: you skimmed · none: you did not read it
```

`depth: none` is allowed. The validator accepts it with a warning and the card shows it as is. What ai-vibes refuses is pretending.

## 4. The pull request

```bash
git add src/ .aivibes/fiches/
git commit -m "feat: cart total"
git push -u origin feat/cart-total
```

Open the pull request. The `ai-vibes` workflow runs the validator with `--base` set to the target branch. It turns red if a changed code file has no card, if a card under-declares network or shell access, contains something that looks like a secret, or is not signed by a human.

## Without GitHub

The validator is a plain Python script that exits with `0` (all good) or `1` (refused). Any CI can run it:

```yaml
# GitLab CI
ai-vibes:
  image: python:3.12
  script:
    - pip install -r scripts/requirements-ai-vibes.txt
    - git fetch origin "$CI_MERGE_REQUEST_TARGET_BRANCH_NAME"
    - python scripts/validate_fiches.py --base "origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME"
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

No CI at all? Run it by hand before merging, or in a Git `pre-push` hook:

```bash
#!/bin/sh
# .git/hooks/pre-push
python scripts/validate_fiches.py --base origin/main --allow-pending-review
```

## Next

- What exactly is checked, and the limits: [the validator](validator.md).
- Every field of the card: [SPEC.md](../../SPEC.md).
