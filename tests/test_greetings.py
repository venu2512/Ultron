import unittest
from unittest.mock import patch

from core import greetings


class GreetingsTests(unittest.TestCase):
    def test_pre_action_acknowledgment_multilingual(self):
        with patch("core.greetings.get_user_name", return_value="Venu"):
            ta = greetings.get_pre_action_acknowledgment("வணக்கம் வானிலை பார்க்கவும்", "weather")
            hi = greetings.get_pre_action_acknowledgment("theek hai ek second ruko market dekho", "web_search")
            en = greetings.get_pre_action_acknowledgment("check the weather forecast", "weather")

        self.assertIn("Venu", ta)
        self.assertIn("Venu", hi)
        self.assertIn("Venu", en)

    def test_build_startup_greeting_uses_user_name_not_boss(self):
        for lang in ("", "hindi", "tamil"):
            msg = greetings.build_startup_greeting("Venu", lang)
            self.assertIn("Venu", msg)
            self.assertNotIn("Boss", msg)
            self.assertNotIn("बॉस", msg)
            self.assertNotIn("பாஸ்", msg)


if __name__ == "__main__":
    unittest.main()
