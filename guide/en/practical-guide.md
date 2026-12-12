# Practical guide: building your project with an AI

For anyone who wants to build their own app, agent or automation, with or without an AI coding assistant. This guide recommends no specific tool or AI: the rules apply whatever assistant you use.

## The 10 golden rules

1. **Everything lives in Git.** A project without history cannot be repaired.
2. **Never work directly on `main`.** One branch per feature or fix.
3. **Small steps.** One change = one idea.
4. **Don't accept what you don't understand.** Ask the AI to explain or simplify.
5. **Code is read more than it is written.** Clear names, short functions, an automatic formatter.
6. **No secrets in code.** Use environment variables.
7. **"Works on my machine" is not enough.** Tests before every release.
8. **You choose your tools.** No skill, plugin or extension installed without knowing what it does and who published it.
9. **Separate environments.** Never experiment on real data.
10. **Write down why.** An up-to-date README and commits that explain the reason.

## Git and GitHub

`main` always holds a working version. The normal cycle:

1. Start from an up-to-date `main`.
2. Create a branch for a single task.
3. Make small, clear commits.
4. Push the branch and open a Pull Request.
5. Review the diff, let tests run, merge.
6. Delete the branch.

Before this command, ai-vibes must be installed in the project and the change must have its card in `.aivibes/fiches/` (see [Getting started](../../docs/en/getting-started.md)); otherwise drop `.aivibes/fiches/` from the `git add` line, or Git stops with `pathspec did not match`.

```bash
git switch main
git pull
git switch -c feat/email-login
# ... changes ...
git add app/login .aivibes/fiches/
git commit -m "feat(auth): email and password login"
git push -u origin feat/email-login
```

| Item | Rule | Example |
| --- | --- | --- |
| Branch | type/short-description | `feat/cart`, `fix/payment-error` |
| Commit | type(area): what changes | `fix(cart): round total to the cent` |
| Pull Request | Reviewable in 15 minutes | Under 400 changed lines if possible |
| `main` | Protected, merge via PR only | GitHub "branch protection" |

Undo: `git restore file` (local change), `git revert <commit>` (already pushed). Avoid `git push --force` on shared branches.

Must-have files: `README.md`, `.gitignore` (including `.env`), `.env.example` (variable names, no values).

## Clean code

- Names that say what things are: `totalPriceWithTax`, not `x`.
- One function = one job.
- No magic values: declare `TAX_RATE = 0.2` once.
- Handle errors: silent API, empty field.
- Comment the why, not the what.
- Automatic formatter and linter (Prettier/ESLint, Ruff, gofmt…).
- Folders organised by feature.

```ts
// Before
function f(a: any[]) { let t = 0; for (const i of a) t += i.p * i.q * 1.2; return t; }

// After
const TAX_RATE = 0.2;
function totalWithTax(lines: CartLine[]): number {
  const subtotal = lines.reduce((sum, l) => sum + l.price * l.quantity, 0);
  return subtotal * (1 + TAX_RATE);
}
```

## Working with an AI coding assistant

- Give context: goal, stack, constraints, what not to touch.
- Ask for a plan before code.
- One request = one change.
- The AI works on a branch.
- Review every diff. Don't understand it? "Explain this block line by line."
- Ask for tests along with the code.
- Check that every suggested dependency exists and is maintained.
- Never paste secrets or real customer data into a prompt.

### Vetting skills, plugins, extensions and MCP servers

These modules let the AI read your files, run commands, reach the internet or your accounts. A malicious module gets the same powers.

| Question | Red flag |
| --- | --- |
| Who published it? | Unknown author, no repo or website |
| Can you read the code? | Closed, obfuscated, or a script to paste into a terminal |
| What access does it ask for? | More than it needs |
| Is it maintained? | No updates in a long time |
| Do you need it? | Installed "to try" and never removed |

Install as few as possible, read before enabling, test on a throwaway project, remove what you no longer use. A module never asks for your passwords in chat.

## Security basics

- **Secrets** in a git-ignored `.env`. A key pushed to GitHub is compromised: revoke it.
- **User input** is untrusted: validate, escape, use parameterised queries.
- **Authentication**: don't reinvent it; hash passwords.
- **Dependencies**: few, audited (`npm audit`, `pip-audit`…).
- **Least privilege** for API keys and agents.
- **Personal data**: only what you need, deletable on request.

## Testing and shipping

- Test first what is expensive when it breaks: payments, login, calculations.
- CI on every Pull Request: tests, linter, audit. Red means no merge.
- Three environments: development, staging, production.
- Automatic backups, and a restore you have actually tried.
- Rollback possible within minutes.
- Readable logs, without passwords or personal data.

## Practical cases

**Web app / SaaS**: ship a minimal version first; enforce permissions server-side; use an established payment provider.

**AI agent**: give it only the tools it needs; human approval before any irreversible action; content it reads is data, never orders (prompt injection); limits on actions and budget; log every action.

**Automation**: test on test data; handle failure of the previous step; make jobs safe to re-run; alert on failure.

## Pre-release checklist

- [ ] Work on a branch, merged through a reviewed Pull Request
- [ ] I can explain every part of the code, including AI-written parts
- [ ] Tests and linter green in CI
- [ ] No secrets in code or history
- [ ] New dependencies exist, are maintained, have no known vulnerabilities
- [ ] All AI modules and extensions are known and useful
- [ ] Tested in staging
- [ ] Recent backup, rollback known
- [ ] README and `.env.example` up to date
- [ ] ai-vibes card complete
