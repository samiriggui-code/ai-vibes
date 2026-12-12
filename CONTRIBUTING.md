# Contributing

ai-vibes is an open draft and welcomes contributions from developers and non-developers alike. [Version française plus bas](#contribuer).

## Most useful right now

- **Feedback on the card format**: open a `spec:` issue explaining what is missing, useless or unclear.
- **Real-world examples**: an anonymised card from a real project, in `examples/`.
- **Better checks**: network and command calls for your language in `scripts/validate_fiches.py`, with a test.
- **Integrations**: hooks or extensions that record the model at generation time (`origin.captured: true`).
- **Translations** of the guide and the docs.

## How

```bash
git clone https://github.com/samiriggui-code/ai-vibes.git
cd ai-vibes
git switch -c feat/my-change
pip install -r scripts/requirements.txt pytest
python -m pytest -q tests                                  # validator and installer
python scripts/validate_fiches.py --allow-pending-review   # this repository's own cards
```

1. Work on a branch and keep the pull request small: one purpose, reviewable in fifteen minutes.
2. If you change code, add or update its card in `.aivibes/fiches/`. This repository applies its own rule. AI-assisted contributions are welcome; the card says so.
3. If you change the validator, add a test in `tests/test_validator.py` that builds a small project where your rule fires, and one where it must not.
4. Leave the review of your card pending, exactly as `by: TODO`, `date: TODO`, `depth: none` (other values fail the schema): a maintainer fills it after reading your change.

## Rules

- No vendor promotion. ai-vibes stays neutral towards AI providers and tools.
- No secrets, credentials or personal data, in code or in cards.
- Be respectful: see the [code of conduct](CODE_OF_CONDUCT.md).

---

## Contribuer

Les contributions sont bienvenues, de développeurs comme de non-développeurs : retours sur le format (issue `spec:`), fiches de vrais projets anonymisées, contrôles pour ton langage avec un test, traductions. Travaille sur une branche, garde la pull request petite, ajoute la fiche de ton changement dans `.aivibes/fiches/` en laissant la relecture en attente (`by: TODO`, `date: TODO`, `depth: none`), et lance les tests avec les commandes ci-dessus. Les contributions écrites avec une IA sont bienvenues : la fiche le dit.
