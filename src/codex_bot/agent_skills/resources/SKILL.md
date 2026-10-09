---
name: codex-bot
description: Use when building or modifying a Telegram bot that depends on the codex-bot Python package.
---

# codex-bot library

Check the installed package version before following examples. Use the installed `codex_bot` source and that version's documentation for exact signatures. This skill describes the supported package surface shipped with the installed release.

- For feature modules, discovery, and project creation, read [features](references/features.md).
- For views, navigation, and FSM drafts, read [views and state](references/views-and-state.md).
- For bootstrapping middleware or optional integrations, read [runtime](references/runtime.md).

This directory is managed by `python -m codex_bot.agent_skills`; do not edit it or `.manifest.json` in a consuming project. Put bot-specific rules in a separate project-owned skill. After upgrading `codex-bot`, run `python -m codex_bot.agent_skills update --project <project-root>` to refresh this copy.
