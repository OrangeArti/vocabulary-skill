# Vocabulary Skill

An interactive visual dictionary of frontend, backend, design and AI terms, packaged as a skill for Claude Code and Codex. Find the right word, try it live, and tell your coding agent exactly what you mean.

- About 620 terms in six sections: visible frontend, motion and animation, behind-the-scenes frontend, backend, design and working with AI.
- Not only for the web: about 40 visual styles, from ASCII art to risograph, and the words to brief a picture, each with a phrase for an image generator.
- A section on avoiding AI slop: how to spot the default look and what to ask for instead.
- Every term has a live example with its parts labelled. Drag it, click it, change its values.
- Search works by description: "the dots under a carousel" finds the term even if you do not know its name.
- Almost every card has a best practice: the numbers and habits professionals use.
- Each term comes with a ready phrase for your agent, its options with units, and what it is often confused with.
- English and Russian. One HTML file, works offline, sends nothing anywhere.

## Install

```bash
git clone https://github.com/OrangeArti/vocabulary-skill.git
```

For Claude Code:

```bash
mkdir -p ~/.claude/skills && cp -R vocabulary-skill/skills/vocabulary-skill ~/.claude/skills/
```

For Codex:

```bash
mkdir -p ~/.agents/skills && cp -R vocabulary-skill/skills/vocabulary-skill ~/.agents/skills/
```

Then type `/vocabulary-skill` in Claude Code or `$vocabulary-skill` in Codex, or just ask to open the vocabulary. You can also open `skills/vocabulary-skill/index.html` in a browser without any agent.

## Develop

Terms live in `src/terms`, one TOML file each. The guide is in [src/README.md](src/README.md) (in Russian).

```bash
uv run build.py
```

```bash
uv run check.py
```

The first command builds the page, the second one also tests it in Chrome.

Project documents, in Russian: [roadmap](ROADMAP.md), [intent](intent/001-dictionary/intent.md), [spec](intent/001-dictionary/spec.md), [plan](intent/001-dictionary/plan.md).

## License

MIT, see [LICENSE](LICENSE). The page embeds the Golos Text font under the [SIL Open Font License](src/fonts/OFL.txt).
