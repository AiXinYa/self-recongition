import unittest
from self_recognition.core.registry import PatternRegistry, PatternConfig
from self_recognition.core.intent import IntentType
from self_recognition.core.profile import SelfCognitionProfile


class TestPatternRegistry(unittest.TestCase):
    def setUp(self):
        self.registry = PatternRegistry()
        self.profile = SelfCognitionProfile(
            name="小智",
            greeting_templates=["你好，我是{name}！"],
            who_are_you_templates=["我是{name}。"],
        )

    def test_register_and_detect(self):
        config = PatternConfig(
            intent_type=IntentType.GREETING,
            keywords=["你好"],
        )
        self.registry.register(config)
        result = self.registry.detector.detect("你好")
        self.assertEqual(result.intent_type, IntentType.GREETING)

    def test_pick_template_greeting(self):
        config = PatternConfig(
            intent_type=IntentType.GREETING,
            keywords=["你好"],
        )
        self.registry.register(config)
        template = self.registry.pick_template(self.profile, IntentType.GREETING)
        self.assertEqual(template, "你好，我是{name}！")

    def test_pick_template_no_match(self):
        config = PatternConfig(
            intent_type=IntentType.GREETING,
            keywords=["你好"],
        )
        self.registry.register(config)
        template = self.registry.pick_template(self.profile, IntentType.WHAT_CAN_YOU_DO)
        self.assertIsNone(template)

    def test_register_many(self):
        configs = [
            PatternConfig(intent_type=IntentType.GREETING, keywords=["你好"]),
            PatternConfig(intent_type=IntentType.WHO_ARE_YOU, keywords=["你是谁"]),
        ]
        self.registry.register_many(configs)
        result1 = self.registry.detector.detect("你好")
        self.assertEqual(result1.intent_type, IntentType.GREETING)
        result2 = self.registry.detector.detect("你是谁")
        self.assertEqual(result2.intent_type, IntentType.WHO_ARE_YOU)


if __name__ == "__main__":
    unittest.main()