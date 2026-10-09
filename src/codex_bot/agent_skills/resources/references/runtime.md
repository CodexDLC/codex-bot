# Runtime and optional integrations

`BotBuilder` creates the aiogram bot and dispatcher, linking a project container when `setup_core(container)` is called. It registers container, director, and user-validation middleware before project middleware. A project container must implement `ContainerProtocol`; consult the installed protocol before wiring one.

```python
from codex_bot.engine.factory import BotBuilder

# Given a project ContainerProtocol implementation named container:
builder = BotBuilder(bot_token=token).setup_core(container)
bot, dispatcher = builder.build()
```

The snippet is an integration fragment: `token` and `container` come from the consuming project. `build()` does not start polling. Optional Redis streams, i18n, HTTP and database support need their corresponding package extras and runtime configuration. Do not infer that installing the core package starts those services.
