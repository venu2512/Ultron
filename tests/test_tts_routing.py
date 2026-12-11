import unittest

from core import tts


class TTSRoutingTests(unittest.TestCase):
    def test_detect_speech_language(self):
        self.assertEqual(tts.detect_speech_language("வணக்கம் Venu, சிஸ்டம் தயாராக உள்ளது."), "ta")
        self.assertEqual(tts.detect_speech_language("vanakkam nandri eppadi irukinga"), "ta")
        self.assertEqual(tts.detect_speech_language("सभी कोर स्थिर हैं।"), "hi")
        self.assertEqual(tts.detect_speech_language("theek hai ek second ruko kya haal hai"), "hi")
        self.assertEqual(tts.detect_speech_language("Play La La Land soundtrack"), "en")

    def test_resolve_voice_for_text(self):
        self.assertEqual(tts.resolve_voice_for_text("வணக்கம்", "en-US-ChristopherNeural"), "ta-IN-ValluvarNeural")
        self.assertEqual(tts.resolve_voice_for_text("வணக்கம்", "FRIDAY"), "ta-IN-PallaviNeural")
        self.assertEqual(tts.resolve_voice_for_text("नमस्ते", "en-US-ChristopherNeural"), "hi-IN-MadhurNeural")
        self.assertEqual(tts.resolve_voice_for_text("नमस्ते", "FRIDAY"), "hi-IN-SwaraNeural")
        self.assertEqual(tts.resolve_voice_for_text("System online.", "en-US-ChristopherNeural"), "en-US-ChristopherNeural")

    def test_clean_tts_text(self):
        cleaned = tts._clean_tts_text("Ultron: **All systems** [online](https://example.com) `ok`")
        self.assertEqual(cleaned, "All systems online ok")


if __name__ == "__main__":
    unittest.main()

