# Team mode: who must read what

[Version française](../fr/equipe.md) · [Back to the documentation](README.md)

With no setup, ai-vibes asks for **one** signature per card (two for a critical card). That fits a solo project. In a team, a change to payments should be read by whoever knows payments, and a network call by someone who knows security.

Team mode is turned on by one file: `.aivibes/team.yaml`. Full example: [examples/team.yaml](../../examples/team.yaml).

## The 5 levels

| Level | Who signs | When |
| --- | --- | --- |
| 0 · robots | nobody yet | tests, scans and GitHub checks run |
| 1 · one person | the author or a maintainer | every change |
| 2 · territory owner | one of the territory's `owners` | the change touches a path of a `territories` entry |
| 3 · specialist | a member with the specialty | the change touches a path or a capability (network, shell, secrets…) the specialty watches |
| 4 · two people | two different people | critical card, or critical territory |

ai-vibes computes the level itself, from the card's files and declared capabilities. Nobody picks their own level.

## What is checked

- A missing signature for a seat is an **error** (`team/escalation`) that names who can sign.
- Both signatures are proven by GitHub (`proofs.approval: solo`): the last one comes from the second person, the one before from the first.
- Members listed in `team.yaml` can sign by comment even with the Read role. The file is read from the default branch, never from the pull request: a pull request cannot add its author to the team.
- A broken `team.yaml` is an error (`team/schema`) and is ignored: it never lowers or raises a level silently.
- The report (`--report report.json`) has a `team` section: required level, reached level and seats per card.

## The team app (beta)

The page [The app](https://ai-vibes-virid.vercel.app/en/app/) shows what waits for a human, for whom, and why. It opens a file you make from your project:

```bash
python ai-vibes/scripts/export_app.py path/to/your-project --code --out equipe.json
```

Then choose "Open my file". It is read in your browser and sent nowhere. With `--code` it holds the code of the files to review: keep it as private as your project. Files that look like they hold a secret are left out, by pattern search: this is not a guarantee.

The app does not sign: signing happens on GitHub, where it is proven. It shows the project as it was when the file was made.

A "blocked" card is one that two signatures can never complete (for instance an owner, a specialist, and a first signature already given by someone else). Give two roles to one person, or split the change in two.

## Not done yet

- A direct connection between the app and GitHub.

- More than two signatures per card.
- GitHub teams (`@org/security`) instead of logins.
- Slack notifications.
