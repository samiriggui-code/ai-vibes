---
name: ai-vibes
description: Write an ai-vibes card (.aivibes/fiches/<id>.yaml) documenting origin, purpose, risks and review status for every code change, and follow safe AI coding rules. Use whenever you create or modify code in a repository that contains an .aivibes folder or AGENTS.md mentioning ai-vibes.
---

# ai-vibes

For every code change you make, create or update a card in `.aivibes/fiches/<id>.yaml`.

## Steps

1. Before coding: create a branch if you are on `main`, and state a short plan.
2. Make the change, small and focused, with tests.
3. Write the card using the template below. Be factual and specific.
4. Run `python scripts/validate_fiches.py --allow-pending-review` if it exists and fix any error. The pending `review` warning is expected: never fill the review yourself.
5. Tell the user that `review.by`, `review.date` and `review.depth` are theirs to fill in.

## Template

```yaml
spec: "0.1"
id: YYYY-MM-DD-short-slug
scope:
  files: []
origin:
  type: ai          # ai | mixed
  model: unknown    # your real model name if known; never guess
  tool: unknown
  captured: false
purpose: ""
why: ""
how: ""
capabilities:
  network: false
  filesystem: none  # none | read | write
  secrets: []       # names only, never values
  shell: false
data: []
risks: []
not_checked: []
tests: []
review:
  by: TODO
  date: TODO
  depth: none
```

## Hard rules

- Never write secrets, credentials, personal data or the full prompt into a card.
- Never fill in the `review` block yourself.
- Never under-declare `capabilities`.
- `not_checked` lists what you did not verify; an empty list means you claim you verified everything.
