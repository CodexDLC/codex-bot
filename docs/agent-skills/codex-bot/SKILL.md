---
name: codex-bot-project
description: Use when changing codex-bot source, templates, or public API in this repository.
---

# codex-bot project work

This is the canonical source of the `codex-bot` Python package. Read the relevant implementation and tests before changing behavior. Library usage instructions for consumers live in `src/codex_bot/agent_skills/resources/`; installed copies in other projects are managed outputs.

- For feature scaffolding or CLI changes, read [feature workflow](references/feature-workflow.md).
- For routing, orchestration, DTOs, or sender changes, read [runtime contracts](references/runtime-contracts.md).
- For agent-skill delivery changes, read [skill delivery](references/skill-delivery.md).

Run focused tests for changed behavior. The project configuration is `pyproject.toml`; the source package is under `src/codex_bot`. Follow the root `AGENTS.md` graphify instructions after code changes.
