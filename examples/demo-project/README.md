# Demo project

A tiny made-up shop, used to show the validator's trust report. Each file is in a different situation on purpose: reviewed by two people, tests but no review yet, no test, copied from an unknown source, origin unknown with `eval()`, critical but reviewed by only one person, and no card at all. The test files are placeholders.

Run it from this folder:

```
pip install pyyaml jsonschema
python ../../scripts/validate_fiches.py --allow-pending-review --report rapport.md
```

The output is in [rapport.md](rapport.md), [rapport.json](rapport.json) and [sortie-console.txt](sortie-console.txt). It exits with code 1: two cards have errors, as intended.

What is in `.aivibes/`:

- `fiches/`: one card per change
- `rules.yaml`: two rules without code (`pas-de-eval`, `code-copie-avec-licence`)
- `rules/tests_pour_critique.py`: a rule in Python
- `config.yaml`: built-in rule severities and when a second reviewer is required
