---
name: vocabulary-skill
description: Opens an interactive visual dictionary of frontend, backend, design and AI terms. Use when the user asks to open the vocabulary or the dictionary of development terms.
allowed-tools: Bash(open "${CLAUDE_SKILL_DIR}/index.html")
---

# Vocabulary

Show the user the file `index.html` that sits next to this SKILL.md. It is a finished page: do not read it, summarize it or rewrite it.

Use the first way that works:

1. A tool that displays a local HTML file to the user in a panel, given its path. Do not publish the page to the web.
2. The system browser. In Claude Code on macOS run exactly `open "${CLAUDE_SKILL_DIR}/index.html"`. Elsewhere use the absolute path to the file with `open` (macOS), `xdg-open` (Linux) or `start ""` (Windows). If a sandbox blocks the command, ask for permission to run it outside the sandbox.
3. Give the user the absolute path as a link and ask them to open it.

Then say in one sentence, in the user's language, that the dictionary is open.
