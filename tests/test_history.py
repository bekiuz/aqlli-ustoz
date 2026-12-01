import unittest

from bot.history import trim_history


def conversation(turns):
    messages = []
    for index in range(turns):
        messages.append({"role": "user", "content": f"question-{index}"})
        messages.append({"role": "assistant", "content": f"answer-{index}"})
    return messages


class HistoryTests(unittest.TestCase):
    def test_keeps_latest_complete_turns(self):
        messages = conversation(12)
        result = trim_history(messages, 20)
        self.assertEqual(len(result), 20)
        self.assertEqual(result[0]["content"], "question-2")
        self.assertEqual(result[-1]["content"], "answer-11")

    def test_does_not_mutate_original_history(self):
        messages = conversation(3)
        original = list(messages)
        result = trim_history(messages, 2)
        self.assertEqual(messages, original)
        self.assertIsNot(result, messages)

    def test_odd_limit_is_reduced_to_complete_pairs(self):
        self.assertEqual(len(trim_history(conversation(4), 5)), 4)

    def test_non_positive_or_invalid_limit_returns_empty_history(self):
        messages = conversation(2)
        self.assertEqual(trim_history(messages, 0), [])
        self.assertEqual(trim_history(messages, -4), [])
        self.assertEqual(trim_history(messages, "invalid"), [])

    def test_non_list_history_is_rejected(self):
        self.assertEqual(trim_history(None, 20), [])


if __name__ == "__main__":
    unittest.main()
