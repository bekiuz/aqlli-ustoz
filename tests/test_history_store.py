import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bot"))

from history_store import (  # noqa: E402
    MAX_ACTIVE_USERS,
    MAX_HISTORY,
    clear_user_history,
    get_user_history,
    trim_user_history,
    user_histories,
)


class HistoryStoreTests(unittest.TestCase):
    def setUp(self):
        user_histories.clear()

    def tearDown(self):
        user_histories.clear()

    def test_new_user_gets_empty_history(self):
        self.assertEqual(get_user_history(10), [])
        self.assertIn(10, user_histories)

    def test_access_moves_user_to_most_recent_position(self):
        get_user_history(1)
        get_user_history(2)
        get_user_history(1)
        self.assertEqual(list(user_histories), [2, 1])

    def test_oldest_user_is_evicted_at_capacity(self):
        for user_id in range(MAX_ACTIVE_USERS + 1):
            get_user_history(user_id)
        self.assertEqual(len(user_histories), MAX_ACTIVE_USERS)
        self.assertNotIn(0, user_histories)
        self.assertIn(MAX_ACTIVE_USERS, user_histories)

    def test_clear_missing_user_is_safe_and_does_not_create_entry(self):
        clear_user_history(99)
        self.assertEqual(list(user_histories), [])

    def test_clear_existing_user_removes_history(self):
        get_user_history(7).append({"role": "user", "content": "salom"})
        clear_user_history(7)
        self.assertNotIn(7, user_histories)

    def test_trim_keeps_latest_complete_exchanges(self):
        history = get_user_history(3)
        history.extend(
            {"role": role, "content": str(index)}
            for index in range(MAX_HISTORY * 2 + 4)
            for role in ("user", "assistant")
        )
        trim_user_history(3)
        self.assertEqual(len(user_histories[3]), MAX_HISTORY * 2)
        self.assertEqual(user_histories[3][0]["content"], "14")

    def test_trim_missing_user_is_safe(self):
        trim_user_history(123)
        self.assertNotIn(123, user_histories)


if __name__ == "__main__":
    unittest.main()
