# Feature generation and discovery

`codex_bot.cli.main` exposes `startproject`, `create-feature`, migration, and inspect commands. `startproject` renders files from `src/codex_bot/templates/project`; `create-feature` renders `telegram` or `redis` templates. Check the command implementation and template source together before changing generated output.

`FeatureDiscoveryService` in `src/codex_bot/engine/discovery/service.py` imports configured feature modules by convention. Telegram and Redis features use `features.telegram.<name>.feature_setting` and `features.redis.<name>.feature_setting`. When a feature's package layout changes, check discovery and generated templates together; tests in `tests/test_templates.py`, `tests/test_template_consistency.py`, and `tests/integration/test_templates_e2e.py` cover generated projects.

The CLI's `--force` option can overwrite existing project files. Inspect its actual merge behavior before changing it or recommending it for an existing user project.
