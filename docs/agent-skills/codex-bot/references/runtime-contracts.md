# Runtime contracts

`BaseBotOrchestrator` in `src/codex_bot/base/base_orchestrator.py` accepts a request-scoped `Director` and returns `ViewResultDTO` or `UnifiedViewDTO` from `render_content`. Keep per-request mutable data in arguments or the director, since orchestrator instances may be shared.

`ViewResultDTO` and `UnifiedViewDTO` in `src/codex_bot/base/view_dto.py` are frozen Pydantic models. Use `model_copy(update=...)` to derive a changed view. `ViewSender.send` needs `chat_id` and `session_key`; it persists message coordinates through `SenderManager`. It does not handle `alert_text`, which the callback handler must answer.

`BotBuilder` in `src/codex_bot/engine/factory/bot_builder.py` registers core middleware before project middleware. Changes to middleware registration affect request context and should be checked in `tests/engine/factory/test_bot_builder.py` and relevant middleware tests. `BaseStateManager` stores feature drafts under `draft:<feature_key>` and clears only its namespace.

`ThrottlingMiddleware` in `src/codex_bot/engine/middlewares/throttling.py` uses Redis `SET` with `nx=True` and a millisecond TTL for atomic rate limiting. Preserve that single-operation check when changing throttling; an `EXISTS` then `SET` sequence would permit concurrent requests through.
