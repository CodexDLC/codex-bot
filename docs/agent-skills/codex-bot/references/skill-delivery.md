# Shipped agent skill

Canonical consumer instructions live in `src/codex_bot/agent_skills/resources/`. The `python -m codex_bot.agent_skills` installer copies those resources into a consuming project's `.agents/skills/codex-bot/`, records managed hashes, and adds a bounded root `AGENTS.md` pointer. Consumer copies and manifests are managed; application-specific guidance belongs in a separate project skill.

When changing the public API, inspect the corresponding consumer reference for stale examples. When changing delivery, run `tests/agent_skills/test_installer.py`, build a wheel, inspect its payload, and test the module command from an isolated install. Installation and update must not replace local edits to managed files.

The source distribution uses an explicit include list in `pyproject.toml`. When adding release assets, check both the source archive and the wheel built from it. Local agent settings, generated graphs, caches, and `project_structure.txt` must stay outside both Git tracking and release artifacts; maintained skills under `docs/agent-skills` and packaged skill resources remain versioned.
