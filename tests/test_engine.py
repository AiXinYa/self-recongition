import unittest
from self_recognition.core.engine import SelfCognitionEngine, EngineResult
from self_recognition.core.profile import SelfCognitionProfile
from self_recognition.core.intent import IntentType
from self_recognition.core.registry import PatternConfig
from self_recognition.config import DEFAULT_PROFILE, DEFAULT_PATTERNS


class TestSelfCognitionEngine(unittest.TestCase):
    def setUp(self):
        self.engine = SelfCognitionEngine(
            profile=DEFAULT_PROFILE,
            registry=None,
        )
        for config in DEFAULT_PATTERNS:
            self.engine.registry.register(config)

    def test_greeting(self):
        result = self.engine.respond("你好")
        self.assertTrue(result.is_self_cognition)
        self.assertEqual(result.intent.intent_type, IntentType.GREETING)
        self.assertIn("AI助手", result.response.text)
        self.assertGreater(result.total_latency_ms, 0)

    def test_who_are_you(self):
        result = self.engine.respond("你是谁")
        self.assertTrue(result.is_self_cognition)
        self.assertEqual(result.intent.intent_type, IntentType.WHO_ARE_YOU)
        self.assertIn("AI助手", result.response.text)

    def test_what_can_you_do(self):
        result = self.engine.respond("你可以做什么")
        self.assertTrue(result.is_self_cognition)
        self.assertEqual(result.intent.intent_type, IntentType.WHAT_CAN_YOU_DO)
        self.assertTrue(len(result.response.text) > 0)

    def test_introduce_yourself(self):
        result = self.engine.respond("介绍一下自己")
        self.assertTrue(result.is_self_cognition)
        self.assertEqual(result.intent.intent_type, IntentType.INTRODUCE_YOURSELF)

    def test_non_self_cognition(self):
        result = self.engine.respond("今天天气怎么样")
        self.assertFalse(result.is_self_cognition)

    def test_custom_profile(self):
        custom = SelfCognitionProfile(
            name="小云",
            role="云端助手",
            description="来自云端的智能助手",
            capabilities=["数据分析", "报表生成"],
            greeting_templates=["嗨，我是{name}，为你服务！"],
            who_are_you_templates=["我是{name}，{role}。"],
            what_can_you_do_templates=["我能帮你{capabilities}。"],
            introduce_yourself_templates=["我是{name}，{description}。"],
        )
        self.engine.profile = custom
        result = self.engine.respond("你好")
        self.assertIn("小云", result.response.text)

    def test_low_latency(self):
        result = self.engine.respond("你好")
        self.assertLess(result.total_latency_ms, 50)


if __name__ == "__main__":
    unittest.main()