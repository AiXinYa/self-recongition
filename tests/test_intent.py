import unittest
from self_recognition.core.intent import IntentDetector, IntentType, IntentResult
from self_recognition.config.default_patterns import DEFAULT_PATTERNS


class TestIntentDetector(unittest.TestCase):
    def setUp(self):
        self.detector = IntentDetector()
        for config in DEFAULT_PATTERNS:
            if config.keywords:
                self.detector.register_keywords(config.intent_type, config.keywords)
            if config.regex_patterns:
                self.detector.register_regex(config.intent_type, config.regex_patterns)

    def test_greeting_keyword(self):
        result = self.detector.detect("你好")
        self.assertEqual(result.intent_type, IntentType.GREETING)
        self.assertTrue(self.detector.is_self_cognition(result))

    def test_greeting_regex(self):
        result = self.detector.detect("你好！")
        self.assertEqual(result.intent_type, IntentType.GREETING)

    def test_who_are_you_keyword(self):
        result = self.detector.detect("你是谁")
        self.assertEqual(result.intent_type, IntentType.WHO_ARE_YOU)

    def test_who_are_you_regex(self):
        result = self.detector.detect("你是谁？")
        self.assertEqual(result.intent_type, IntentType.WHO_ARE_YOU)

    def test_what_can_you_do_keyword(self):
        result = self.detector.detect("你可以做什么")
        self.assertEqual(result.intent_type, IntentType.WHAT_CAN_YOU_DO)

    def test_introduce_yourself_keyword(self):
        result = self.detector.detect("介绍一下自己")
        self.assertEqual(result.intent_type, IntentType.INTRODUCE_YOURSELF)

    def test_other_input(self):
        result = self.detector.detect("今天天气怎么样")
        self.assertEqual(result.intent_type, IntentType.OTHER)
        self.assertFalse(self.detector.is_self_cognition(result))

    def test_empty_input(self):
        result = self.detector.detect("")
        self.assertEqual(result.intent_type, IntentType.OTHER)
        self.assertEqual(result.confidence, 0.0)

    def test_english_greeting(self):
        result = self.detector.detect("hello")
        self.assertEqual(result.intent_type, IntentType.GREETING)
        self.assertTrue(self.detector.is_self_cognition(result))

    def test_english_who_are_you(self):
        result = self.detector.detect("who are you")
        self.assertEqual(result.intent_type, IntentType.WHO_ARE_YOU)


if __name__ == "__main__":
    unittest.main()