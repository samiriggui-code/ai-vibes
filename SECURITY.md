# Security policy

ai-vibes is a set of text files and one Python script. It runs in your CI with the permissions you give it.

## Reporting a vulnerability

Please do not open a public issue for a security problem. Use GitHub's private reporting: **Security** tab of this repository → **Report a vulnerability**. You will get an answer within seven days.

If that button is not there, private reporting is not enabled yet: open an issue titled `security: private contact needed`, with no detail about the problem, and a maintainer will reach you privately.

Useful things to report:

- a way to make the validator run code from a card or from a file it reads;
- a workflow template that exposes secrets or lets a pull request inject shell commands;
- a secret pattern that is missing or obviously too weak.

## What ai-vibes does not promise

A card that passes the validator is consistent with the code; it is not proof that the code is secure. The capability checks are pattern searches and can be bypassed on purpose. See [docs/en/validator.md](docs/en/validator.md#what-it-does-not-do).
