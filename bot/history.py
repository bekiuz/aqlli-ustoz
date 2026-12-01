"""Small, dependency-free helpers for Aqlli Ustoz conversation history."""


def trim_history(history, max_messages: int = 20) -> list:
    """Return a copy containing the latest complete user/assistant pairs."""
    if not isinstance(history, (list, tuple)):
        return []
    try:
        limit = max(0, int(max_messages))
    except (TypeError, ValueError):
        return []
    # Conversation entries are appended in user/assistant pairs. Keep that
    # boundary intact even if a caller accidentally supplies an odd limit.
    limit -= limit % 2
    if limit == 0:
        return []
    return list(history[-limit:])
