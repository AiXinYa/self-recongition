import unittest
from self_recognition.core.profile import SelfCognitionProfile, ResponseStyle


class TestSelfCognitionProfile(unittest.TestCase):
    def setUp(self):
        self.profile = SelfCognitionProfile(
            name="小智",
            role="智能助手",
            description="一个乐于助人的AI助手",
            capabilities=["回答问题", "提供建议", "协助完成任务"],
            greeting_templates=["你好，我是{name}！有什么可以帮你的吗？"],
            who_are_you_templates=["我是{name}，{role}。我可以帮你{capabilities}。"],
            what_can_you_do_templates=["我可以帮你{capabilities}。"],
            introduce_yourself_templates=["我是{name}，{description}。我可以帮你{capabilities}。"],
            style=ResponseStyle(tone="concise", detail_level="brief", personality="friendly"),
        )

    def test_render_template_greeting(self):
        result = self.profile.render_template("你好，我是{name}！有什么可以帮你的吗？")
        self.assertEqual(result, "你好，我是小智！有什么可以帮你的吗？")

    def test_render_template_who_are_you(self):
        result = self.profile.render_template("我是{name}，{role}。我可以帮你{capabilities}。")
        self.assertEqual(result, "我是小智，智能助手。我可以帮你回答问题、提供建议、协助完成任务。")

    def test_render_template_introduce(self):
        result = self.profile.render_template("我是{name}，{description}。我可以帮你{capabilities}。")
        self.assertEqual(result, "我是小智，一个乐于助人的AI助手。我可以帮你回答问题、提供建议、协助完成任务。")

    def test_get_templates_for_intent(self):
        templates = self.profile.get_templates_for_intent("greeting")
        self.assertEqual(len(templates), 1)
        templates = self.profile.get_templates_for_intent("who_are_you")
        self.assertEqual(len(templates), 1)

    def test_get_templates_unknown_intent(self):
        templates = self.profile.get_templates_for_intent("unknown")
        self.assertEqual(templates, [])

    def test_build_system_prompt(self):
        prompt = self.profile.build_system_prompt()
        self.assertIn("小智", prompt)
        self.assertIn("智能助手", prompt)
        self.assertIn("回答问题", prompt)

    def test_custom_fields(self):
        profile = SelfCognitionProfile(
            name="小智",
            custom_fields={"version": "V2.0", "company": "某某科技"},
        )
        result = profile.render_template("我是{name}，版本{version}，来自{company}。")
        self.assertEqual(result, "我是小智，版本V2.0，来自某某科技。")


if __name__ == "__main__":
    unittest.main()