import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from memory import config_manager


class ConfigManagerTests(unittest.TestCase):
    def _with_temp_config(self, payload: dict):
        tmp = tempfile.TemporaryDirectory()
        cfg_dir = Path(tmp.name)
        cfg_file = cfg_dir / "api_keys.json"
        cfg_file.write_text(json.dumps(payload), encoding="utf-8")
        return tmp, patch.multiple(config_manager, CONFIG_DIR=cfg_dir, CONFIG_FILE=cfg_file)

    def test_get_user_name_defaults_and_overrides_boss(self):
        tmp, p = self._with_temp_config({"user_name": "Boss"})
        with tmp, p:
            self.assertEqual(config_manager.get_user_name(), "Venu")

        tmp2, p2 = self._with_temp_config({"user_name": "Karthik"})
        with tmp2, p2:
            self.assertEqual(config_manager.get_user_name(), "Karthik")

    def test_ai_provider_and_model_read_both_key_styles(self):
        tmp, p = self._with_temp_config({"provider": "gemini", "model": "gemini-2.5-flash"})
        with tmp, p:
            self.assertEqual(config_manager.get_ai_provider(), "gemini")
            self.assertEqual(config_manager.get_ai_model(), "gemini-2.5-flash")

    def test_fallback_candidates_include_explicit_and_deduplicate(self):
        tmp, p = self._with_temp_config({
            "ai_provider": "gemini",
            "ai_model": "models/gemini-2.0-flash-exp",
            "gemini_api_key": "g-key",
            "fallback_ai_provider": "nvidia_nim",
            "fallback_ai_model": "nvidia/nemotron-3.5-lightning-30b-a3b",
            "nvidia_api_key": "nvapi-test",
        })
        with tmp, p:
            cands = config_manager.get_fallback_candidates("gemini", "models/gemini-2.0-flash-exp")
            self.assertEqual(cands[0], ("nvidia_nim", "nvidia/nemotron-3.5-lightning-30b-a3b"))
            self.assertNotIn(("gemini", "models/gemini-2.0-flash-exp"), cands)
            self.assertEqual(len(cands), len(set(cands)))

    def test_tamil_voice_profiles_and_aliases(self):
        self.assertEqual(config_manager.get_edge_voice("Ultron (Tamil)"), "ta-IN-ValluvarNeural")
        self.assertEqual(config_manager.get_edge_voice("FRIDAY (Tamil)"), "ta-IN-PallaviNeural")
        self.assertEqual(config_manager.get_edge_voice("valluvar"), "ta-IN-ValluvarNeural")
        self.assertEqual(config_manager.get_edge_voice("pallavi"), "ta-IN-PallaviNeural")


if __name__ == "__main__":
    unittest.main()

