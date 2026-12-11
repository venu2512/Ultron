import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

if "requests" not in sys.modules:
    _stub_requests = types.ModuleType("requests")
    _stub_requests.post = MagicMock()
    _stub_requests.get = MagicMock()
    sys.modules["requests"] = _stub_requests

from core import llm_client
from memory import config_manager


class LLMClientFallbackTests(unittest.TestCase):
    def test_call_unified_falls_back_to_nvidia_nim(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg_dir = Path(tmp)
            cfg_file = cfg_dir / "api_keys.json"
            cfg_file.write_text(json.dumps({
                "ai_provider": "gemini",
                "ai_model": "gemini-2.5-flash",
                "gemini_api_key": "fake-gemini",
                "fallback_ai_provider": "nvidia_nim",
                "fallback_ai_model": "nemotron-3.5-lightning-30b-a3b",
                "nvidia_api_key": "nvapi-fake",
            }), encoding="utf-8")

            gemini_fail = MagicMock(status_code=429, text="quota exceeded")
            nim_ok = MagicMock(status_code=200)
            nim_ok.raise_for_status = MagicMock()
            nim_ok.json.return_value = {
                "choices": [{"message": {"content": "Fallback active, Venu.", "tool_calls": []}}]
            }

            captured_urls = []
            captured_models = []

            def fake_post(url, **kwargs):
                captured_urls.append(url)
                if "generativelanguage.googleapis.com" in url:
                    return gemini_fail
                captured_models.append(kwargs["json"]["model"])
                return nim_ok

            with patch.multiple(config_manager, CONFIG_DIR=cfg_dir, CONFIG_FILE=cfg_file):
                with patch("core.llm_client.requests.post", side_effect=fake_post):
                    res = llm_client.call_unified("Status report", provider="gemini", model="gemini-2.5-flash")

            self.assertEqual(res["content"], "Fallback active, Venu.")
            self.assertTrue(any("integrate.api.nvidia.com" in u for u in captured_urls))
            self.assertEqual(captured_models, ["nvidia/nemotron-3.5-lightning-30b-a3b"])


if __name__ == "__main__":
    unittest.main()
