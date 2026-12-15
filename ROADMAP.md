# Roadmap

| Version | Goal |
| --- | --- |
| v0.1 | Card format, JSON Schema, `AGENTS.md` and skill, CI validator with tests, one-command installer, docs EN/FR, landing page |
| v0.2 | Finer origins: `copied` and `unknown` for code taken from elsewhere without a known source. Computed trust levels per file (unverified, declared, checked by tools, reviewed by a human), with a second reviewer for critical code. A per-file report of what is verified and what is not. Pluggable rules: add your own checks in YAML or Python without editing the validator |
| **v0.3** (now) | Large and busy projects: glob patterns in `scope.files`, a legacy card for existing code, `sign_fiches.py` to sign many cards without editing YAML. Proofs instead of trust: the validator asks GitHub whether checks, Vercel and CodeRabbit passed and who really signed each card (`solo` or `team`), and shows them in the report |
| v0.4 | Done early: signed report (GitHub artifact attestation), protected `main`, one-click signing. Next: `aivibes` CLI (`init`, `new` from a diff, `hash`); integrations that record model and prompt automatically (`origin.captured: true`) |
| v0.5 | Team mode: `.aivibes/team.yaml`, computed escalation levels (owner, specialist, two people), outside reviewers who sign by comment with the Read role, a `team` section in the JSON report. Team app in beta (review queue, code view, team), opening an exported file. Next: the app reads GitHub directly |
| v1.0 | Stable spec, human-readable audit report (HTML/PDF) for clients and auditors |

Out of scope: a new programming language, automatic "was this written by AI?" detection, official certification.

Ideas and disagreements are welcome in issues.
