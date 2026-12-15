# Sign a card: the button, or a comment

[Version française](../fr/signer.md) · [Back to the docs](README.md)

## With the button (simplest)

On every pull request, CI posts a **"Sign with a button"** comment.

1. Tap **📖 Lire et signer**: a page shows the pull request's code.
2. Scroll. **👀 J'ai survolé** (skimmed) lights up at the bottom; **✅ J'ai tout lu** (read all) once every file stayed on screen long enough.
3. Tap the lit button. GitHub opens: tap **Run workflow**, then the green **Run workflow** button.

It is signed in your name within a minute, and CI answers "✅ Signé par …" on the pull request. GitHub records who pressed the button: that is the proof (`Signed-by-button:` in the commit). Scrolling shows the code was on screen, not that it was understood: knowing what is coded stays the developer's responsibility.

On iPhone, open the links in Safari (github.com): the **Run workflow** button is there.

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
