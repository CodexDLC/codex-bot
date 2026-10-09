# Views, navigation, and FSM drafts

`ViewResultDTO` represents one message. `UnifiedViewDTO` groups content and menu with delivery metadata. Both models are frozen; derive changes with `model_copy(update=...)`.

```python
from codex_bot.base.view_dto import UnifiedViewDTO, ViewResultDTO

view = UnifiedViewDTO(content=ViewResultDTO(text="Hello"))
view = view.model_copy(update={"chat_id": 123, "session_key": "user:123"})
```

`ViewSender.send(view)` requires `chat_id` and `session_key` and stores message coordinates through `SenderManager`. The sender does not answer callback alerts; handlers must respond to `alert_text` themselves. The example above constructs a view but does not send a Telegram message.

Feature orchestrators subclass `BaseBotOrchestrator[PayloadT]` and implement async `render_content(director, payload)`. Keep per-request state out of shared orchestrator instances. `BaseStateManager(state, feature_key)` isolates drafts under `draft:<feature_key>`; call `update`, `get_payload`, and `clear` within the handler's FSM context.
