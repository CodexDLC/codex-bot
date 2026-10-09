# Features and project generation

The optional CLI generates a project or feature from packaged templates:

```shell
codex-bot startproject my_bot --mode direct
codex-bot create-feature profile --type telegram
```

Run these from the intended project directory. Inspect `codex-bot startproject --help` before using `--force` on existing files. The CLI templates and actual command behavior are authoritative for the installed version.

`FeatureDiscoveryService` imports configured features by convention. Telegram features use `features.telegram.<name>.feature_setting`; Redis features use `features.redis.<name>.feature_setting`. Configure only modules present in the consuming project. Import `FeatureDiscoveryService` from `codex_bot.engine.discovery.service` and call `discover_all()` after supplying `installed_features=[...]`. Redis stream support requires the `redis` extra and its external services.
