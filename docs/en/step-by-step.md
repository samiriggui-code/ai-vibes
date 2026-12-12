# Step by step: an AI that codes properly

This document follows one real change from start to finish: building the [ai-vibes landing page](../../site/). The page was written by an AI and shows its own card. Each step says what we expect from the AI, then what actually happened.

![The top of the page: its own card, review pending](../images/en-hero.png)

## 0. The idea

It all starts with quick messages from someone who has an idea and does not code. Real prompts stay out of the repository, as the spec asks. The page does not show the conversation: it shows the repository, the validator line by line (excerpts read from the files at build time, see [`site/lib/repo.js`](../../site/lib/repo.js)), four real cases played by [`site/tools/cas_validateur.py`](../../site/tools/cas_validateur.py) and GitHub screenshots.

## 1. A branch, never `main`

The AI creates its own branch. `main` always stays a working version. For the page: `claude/project-thread-574sn1`.

## 2. A short plan

One goal, reviewable in fifteen minutes. For the page: a Next.js landing page exported as static HTML, with Python tests.

## 3. The code

Clear names, no secrets in code, no dependency without a reason (stated in the card's `how`). For the page: `next`, `react`, `react-dom` and `yaml` only. The card and validator report are read at build time, so visitors' browsers make no network calls. Fonts are self-hosted.

## 4. The tests

Written with the code, in any language: AIs like writing tests in Python, and that is fine. [`site/tests/test_site.py`](../../site/tests/test_site.py) reads the built HTML and checks that the card, its purpose and its `not_checked` list are shown, that a pending review is shown as is, that nothing loads from another site, and that every file in `site/` is covered by a card.

```bash
pip install -r scripts/requirements.txt pytest
cd site && npm ci && python tools/cas_validateur.py && npm run build && cd ..
python -m pytest -q site/tests
```

## 5. The card

The AI fills in [`.aivibes/fiches/2026-12-11-landing-page.yaml`](../../.aivibes/fiches/2026-12-11-landing-page.yaml) and leaves the review empty. It declares `shell: true`, `network: true` and `filesystem: write` because the build (Vercel script and CI) runs commands, downloads packages and writes files, even though the page itself does none of that in the browser. It lists in `not_checked` what it did not verify: rendering on real phones, screen readers, English wording by a native speaker.

## 6. The pull request

The [PR template](../../.github/PULL_REQUEST_TEMPLATE.md) lists the ai-vibes boxes. The PR is assigned to its reviewer.

## 7. CI

[`site.yml`](../../.github/workflows/site.yml) builds the site, runs the Python tests, then validates the cards strictly. CI stays red until a human fills in `review.by` and `review.date`. That is on purpose.

First bug found thanks to the method: once the screenshots were listed in a card, the validator claimed PNG images "run commands", because it read image bytes as text. Fixed in `scripts/validate_fiches.py`, with its own card: [`2026-12-11-validator-skip-binary.yaml`](../../.aivibes/fiches/2026-12-11-validator-skip-binary.yaml).

![The page compares vibe coding with no method and the ai-vibes method](../images/en-compare.png)

## 8. Human review

A human reads the diff, then fills in the review block honestly (`full`, `skimmed` or `none`). The AI never fills it in.

## 9. Merge and release

Merge into `main`, delete the branch. Vercel rebuilds: the build runs the validator, then Next.js, and the page shows that build's report.

![The page's checks: what is done, and what is not yet](../images/en-checks.png)

## Connecting CodeRabbit

1. On coderabbit.ai, sign in with GitHub and allow the app on the `ai-vibes` repository.
2. The configuration is already in [`.coderabbit.yaml`](../../.coderabbit.yaml): reviews in French, with instructions to check that every card tells the truth about the code.
3. On the next pull request, CodeRabbit comments. Its result goes into the card's `checks` field, never into `review`, which stays reserved for a human.

## Deploying on Vercel

1. On vercel.com, **Add New… → Project**, import the `ai-vibes` repository.
2. **Root Directory**: `site`. Keep the option that includes files outside that folder in the build (the page reads `.aivibes/` and `scripts/` at the root).
3. The rest comes from [`site/vercel.json`](../../site/vercel.json).
4. Deploy. Each PR gets a preview URL; `main` is production.
