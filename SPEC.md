# ai-vibes card specification — v0.1 (draft)

A **card** (*fiche*) documents one change to a codebase: one commit, or a small group of commits with a single purpose. Cards are YAML files stored in the repository under `.aivibes/fiches/`, one file per card, named `<id>.yaml`.

## Fields

| Field | Required | Type | Description |
| --- | --- | --- | --- |
| `spec` | yes | string | Spec version, `"0.1"` |
| `id` | yes | string | Unique id, recommended `YYYY-MM-DD-short-slug` |
| `scope.files` | yes | list of paths | Files created or modified by the change |
| `scope.hash` | no | string | `sha256:` hash taken at review time; lets CI detect stale cards. Computed over the listed paths sorted, each path's UTF-8 bytes followed by the file's bytes (`<missing>` for an absent file), as in `files_hash` of `scripts/validate_fiches.py` |
| `origin.type` | yes | `human` \| `ai` \| `mixed` | Who wrote the code |
| `origin.model` | if ai/mixed | string | Model name as reported by the tool |
| `origin.tool` | no | string | Editor or agent used |
| `origin.captured` | yes | boolean | `true` if recorded automatically at generation time, `false` if declared afterwards |
| `origin.date` | no | ISO 8601 datetime | When the code was generated |
| `prompt.hash` | no | string | `sha256:` hash of the prompt text |
| `prompt.ref` | no | string | Where the full prompt is stored. **Never store the prompt text itself in the repo.** |
| `purpose` | yes | string | What the code does, one sentence |
| `why` | yes | string | The need: business reason, ticket, request |
| `how` | no | string | Technical choices and rejected alternatives |
| `capabilities.network` | yes | boolean | Makes outbound network calls |
| `capabilities.filesystem` | no | `none` \| `read` \| `write` | Filesystem access beyond its own module |
| `capabilities.database` | no | string | Tables or collections read or written |
| `capabilities.secrets` | no | list of strings | Names (never values) of secrets used |
| `capabilities.shell` | yes | boolean | Executes system commands |
| `data` | no | list of strings | Personal or sensitive data touched |
| `risks` | yes | list of strings | What could go wrong; may be empty only if `origin.type` is `human` (enforced by the schema) |
| `not_checked` | yes | list of strings | What was *not* verified. Honesty field; an empty list is a claim |
| `checks` | no | map | Results of automated scans (e.g. `sast`, `secrets`, `dependencies`) |
| `tests` | no | list of paths | Tests covering the change |
| `review.by` | yes | string | Handle of the human who validated |
| `review.date` | yes | date | Validation date |
| `review.depth` | yes | `full` \| `skimmed` \| `none` | How much of the code the human actually read |

## Rules

1. A card describes; it does not certify. Tools must never present a valid card as proof that code is secure.
2. Declarations that can be checked must be checked by tooling, not trusted (`capabilities` in particular).
3. Secrets, credentials and personal data must never appear in a card. Secret *names* are allowed; values are not.
4. Prompts are stored outside the repository (hash + reference only), because they often contain confidential material.
5. If code in `scope.files` changes after review, the card is stale and must be updated (detected via `scope.hash`).
6. `review.depth: none` is valid and must be shown as-is. Hiding it defeats the purpose.

## Criticality levels (recommended)

| Level | When | Card |
| --- | --- | --- |
| Light | Docs, styling, renaming | `purpose`, `why`, `origin`, `review` |
| Standard | Most changes | All required fields |
| Critical | Auth, payments, personal data, agents with tools | All fields, `review.depth: full`, `checks` mandatory |

These levels are a convention for humans. The v0.1 validator does not know a card's level, so it does not enforce them: reviewers do.

## Versioning

The spec follows semantic versioning. Breaking changes bump the major version once 1.0 is reached. Until then, 0.x versions may change freely based on feedback.
