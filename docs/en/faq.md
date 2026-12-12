# FAQ

[Version française](../fr/faq.md) · [Documentation](README.md)

### Is ai-vibes against vibe coding?

No, the opposite. AI lets people who never learned to code build what they imagine, and not knowing how to code is not a flaw. ai-vibes gives them a way to stand behind their code as equals with developers: here is where it comes from, why it exists, what it can do, and what was checked. What it refuses is not knowing what was shipped.

### Do I need to be a developer to use it?

No. If your assistant reads `AGENTS.md`, it writes the cards. Your part is the `review` block: say honestly whether you read the code. `depth: none` is a valid answer.

### Does it slow developers down?

A card is about twenty lines and the AI writes it. The validator runs in a second. If it slows a team down, it will be bypassed; that is why the format stays short.

### Can someone just lie in the card?

They can write anything, but some lies are caught: a card that says `network: false` on a covered file that calls `fetch(` is refused, and so is a changed code file with no card when CI runs with `--base`. Calls the patterns do not know, or that are built in pieces, are not caught: see [what the validator does not do](validator.md#what-it-does-not-do). The rest relies on the human who signs, and on the fact that the signature stays in Git history with their name.

### Does it detect AI-written code?

No. Nobody can do that reliably. `origin` is declared by whoever writes the card. Tools that record it at generation time can set `origin.captured: true`.

### Why YAML and not a database or a SaaS?

Because the card must live next to the code, in the same pull request, reviewed and versioned with it, readable by a human, and usable offline without an account. A text file in Git does all of that.

### How does it compare with CodeRabbit, Copilot review or other AI reviewers?

They comment on a diff during review. ai-vibes keeps a durable, structured record in the repository: origin, purpose, declared capabilities, risks, what was not checked, and how deeply a human read it. They work well together: this repository uses CodeRabbit on its own pull requests.

### Should I store the prompt in the card?

No. Prompts often contain confidential details. The spec allows a hash and a reference to where you keep it (`prompt.hash`, `prompt.ref`), never the text.

### Which languages are supported?

Anything in Git. The coverage check knows the usual code extensions; the network and shell checks know common calls in JS/TS, Python, Go, PHP and Ruby. Add your own: see [Adapting the validator](validator.md#adapting-it).

### Is it free? Can I use it at work?

Yes. Code under MIT, documentation under CC BY 4.0. Fork it, change it, use it in commercial projects.
