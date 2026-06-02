import unittest
from self_recognition.core.generator import ResponseGenerator, Response
from self_recognition.core.intent import IntentType
from self_recognition.core.profile import SelfCognitionProfile


class TestResponseGenerator(unittest.TestCase):
    def setUp(self):
        self.profile = SelfCognitionProfile(
            name="小智",
            role="智能助手",
            description="一个乐于助人的AI助手",
            capabilities=["回答问题", "提供建议"],
            greeting_templates=["你好，我是{name}！有什么可以帮你的吗？"],
            who_are_you_templates=["我是{name}，{role}。我可以帮你{capabilities}。"],
            what_can_you_do_templates=["我可以帮你{capabilities}。"],
            introduce_yourself_templates=["我是{name}，{description}。"],
        )
        self.generator = ResponseGenerator()

    def test_generate_from_template(self):
        response = self.generator.generate_from_template(self.profile, "你好，我是{name}！有什么可以帮你的吗？")
        self.assertEqual(response.text, "你好，我是小智！有什么可以帮你的吗？")
        self.assertEqual(response.source, "template")

    def test_generate_fallback_greeting(self):
        response = self.generator.generate_fallback(self.profile, IntentType.GREETING)
        self.assertIn("小智", response.text)
        self.assertEqual(response.source, "fallback")

    def test_generate_fallback_who_are_you(self):
        response = self.generator.generate_fallback(self.profile, IntentType.WHO_ARE_YOU)
        self.assertIn("小智", response.text)
        self.assertIn("智能助手", response.text)

    def test_generate_fallback_what_can_you_do(self):
        response = self.generator.generate_fallback(self.profile, IntentType.WHAT_CAN_YOU_DO)
        self.assertIn("小智", response.text)

    def test_generate_from_llm_no_adapter(self):
        response = self.generator.generate_from_llm(self.profile, "你是谁")
        self.assertIsNone(response)


if __name__ == "__main__":
    unittest.main()