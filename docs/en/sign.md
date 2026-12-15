# Sign a card: the button, or a comment

[Version française](../fr/signer.md) · [Back to the docs](README.md)

## With the button (simplest)

Everything happens in the pull request. CI posts a **"To sign"** table there: each card, with a link to read it on GitHub and two buttons.

1. Read the card and the code (*Files changed* tab).
2. In the table, tap **✅ Read all** or **👀 Skimmed**, whichever is true. You land under the card, still in the pull request.
3. Tap **Commit suggestion**, then **Commit changes**.

GitHub writes the signature under your account, marked *Verified*: that is the proof. When code changes, CI replaces the buttons with new ones.

With several cards, the table also has a link to sign them all at once: tap **Run workflow**, type the pull request's number, then tap the green button. GitHub records who pressed it (`Signed-by-button:` in the commit).

If a card is not visible in *Files changed*, GitHub cannot put a button on it: CI gives the link to edit it instead.

## With a comment

No setup, no file to edit, works in the GitHub iPhone app.

1. Open the pull request, read the code and the card.
2. Comment just **I read all of it** or **I skimmed it** (or **J'ai tout lu** / **J'ai survolé**).

Within a minute a 👍 appears on your comment, CI answers "✅ Signé par …" with the signing commit, and the checks run again.

## Why it is a real proof

GitHub ties every comment to its author's account. The signing commit is made by CI (`github-actions`), *Verified* by GitHub, and its message keeps the comment's link (`Signed-by-comment:`). The validator reads that comment back on GitHub and checks it is by `review.by`, on this pull request, says the card's depth, and was posted after the code it signs.

## What does not sign

- A longer sentence ("I did not read all of it"): only the phrase alone counts (emoji and punctuation around it are fine).
- A comment by someone who cannot write to the repository.
- A comment posted before the latest commits: CI asks to read them and comment again.
- A pull request from a fork.

`scripts/install.py` copies `.github/workflows/sign-by-comment.yml` into other projects; nothing else to configure.
