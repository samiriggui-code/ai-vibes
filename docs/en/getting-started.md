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

The installer only copies text files, creates `.aivibes/fiches/` and writes a first card, `<date>-install-ai-vibes.yaml`, for the copied validator: code copied from elsewhere gets a card too, and you sign it once you have read the script. It does not run any command, does not use the network, and skips any file that already exists (use `--force` to overwrite). If your project already has an `AGENTS.md`, it is kept: copy the "Every change gets a card" section from [ai-vibes' AGENTS.md](../../AGENTS.md) into yours by hand.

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
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r scripts/requirements-ai-vibes.txt
python scripts/validate_fiches.py --allow-pending-review
```

A virtual environment keeps the two dependencies away from your system Python (some systems refuse `pip install` outside one). Add `.venv/` to your `.gitignore`.

Expected output right after the installation:

```text
WARNING  2026-12-11-install-ai-vibes.yaml: human review not filled in (review.by / review.date)

1 card(s) checked, 0 error(s), 1 warning(s).
```

Read `scripts/validate_fiches.py`, then sign that card (step 3 shows how). Commit the installation on a branch and open a first pull request: it is the first change checked by ai-vibes.

## 3. Your first card

Work on a branch, then ask your assistant for a change, as usual:

```bash
git switch -c feat/cart-total
```

> Add a function that computes the cart total.

The assistant reads `AGENTS.md`, writes the code, and adds a card such as `.aivibes/fiches/2026-12-11-cart-total.yaml`. It leaves the `review` block as `TODO`: that block is yours. No assistant? Copy [examples/fiche-example.yaml](../../examples/fiche-example.yaml) and fill it in yourself.

Commit on your branch, then run the validator against your main branch, exactly as CI will. The coverage check compares commits (`main...HEAD`), so a file that is not committed yet is not seen:

```bash
git add src/ .aivibes/fiches/
git commit -m "feat: cart total"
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

### Signing from the browser (a real example)

You do not need a terminal to sign. On GitHub, open the card on your branch, click the pencil ("Edit this file"), replace the three lines of the `review` block, then click **Commit changes…** and keep "Commit directly to the … branch".

That is what this repository's maintainer did on 12 December 2026 for the six cards of [PR 2](https://github.com/samiriggui-code/ai-vibes/pull/2). Here is what GitHub shows afterwards.

The signing commit, line by line: `TODO` becomes a name, a date and a review depth.

![Signing commit: by, date and depth replace TODO in the review block](../images/signature/1-diff.png)

The six signing commits. The first five keep a red cross, because some cards are still unsigned. The sixth, the last signature, turns green.

![The six signing commits in PR 2: red crosses, then a green check on the last one](../images/signature/2-commits.png)

After the last signature, every check of the pull request passes, on Linux, macOS and Windows.

![PR 2 checks green after the last signature](../images/signature/3-checks.png)

## 4. The pull request

```bash
git add .aivibes/fiches/
git commit -m "review: cart total card signed"
python scripts/validate_fiches.py --base main     # 0 error(s): ready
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
