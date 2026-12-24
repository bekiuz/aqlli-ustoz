"""Bounded in-memory chat history for Aqlli Ustoz."""

from collections import OrderedDict

MAX_HISTORY = 10
MAX_ACTIVE_USERS = 2000
user_histories: OrderedDict[int, list[dict[str, str]]] = OrderedDict()


def get_user_history(user_id: int) -> list[dict[str, str]]:
    """Return a user's history and mark that user as most recently active."""
    history = user_histories.pop(user_id, [])
    user_histories[user_id] = history
    while len(user_histories) > MAX_ACTIVE_USERS:
        user_histories.popitem(last=False)
    return history


def clear_user_history(user_id: int) -> None:
    """Remove one user's history without creating an empty entry."""
    user_histories.pop(user_id, None)


def trim_user_history(user_id: int) -> None:
    """Keep at most MAX_HISTORY complete user/assistant exchanges."""
    history = user_histories.get(user_id)
    if history is not None and len(history) > MAX_HISTORY * 2:
        user_histories[user_id] = history[-(MAX_HISTORY * 2):]
