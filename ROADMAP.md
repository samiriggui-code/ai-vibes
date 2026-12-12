# Roadmap

| Version | Goal |
| --- | --- |
| v0.1 | Card format, JSON Schema, `AGENTS.md` and skill, CI validator with tests, one-command installer, docs EN/FR, landing page |
| **v0.2** (now) | Finer origins: `copied` and `unknown` for code taken from elsewhere without a known source. Computed trust levels per file (unverified, declared, checked by tools, reviewed by a human), with a second reviewer for critical code. A per-file report of what is verified and what is not. Pluggable rules: add your own checks in YAML or Python without editing the validator |
| v0.3 | `aivibes` CLI: `init`, `new` (card from a diff), `check`, `hash`; feedback-driven spec changes |
| v0.4 | Integrations that record model and prompt automatically (`origin.captured: true`); prompt vault outside the repo |
| v1.0 | Stable spec, human-readable audit report (HTML/PDF) for clients and auditors |

Out of scope: a new programming language, automatic "was this written by AI?" detection, official certification.

Ideas and disagreements are welcome in issues.
