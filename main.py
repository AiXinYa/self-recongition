from self_recognition import SelfCognitionEngine
from self_recognition.core.profile import SelfCognitionProfile, ResponseStyle
from self_recognition.core.registry import PatternConfig
from self_recognition.core.intent import IntentType
from self_recognition.config import DEFAULT_PROFILE, DEFAULT_PATTERNS


def demo_default():
    engine = SelfCognitionEngine(profile=DEFAULT_PROFILE)
    for config in DEFAULT_PATTERNS:
        engine.registry.register(config)

    test_inputs = ["你好", "你是谁？", "你可以做什么", "介绍一下自己", "今天天气怎么样"]

    print("=" * 60)
    print("默认配置 Demo")
    print("=" * 60)

    for input_text in test_inputs:
        result = engine.respond(input_text)
        print(f"\n用户: {input_text}")
        if result.is_self_cognition:
            print(f"助手: {result.response.text}")
            print(f"[意图: {result.intent.intent_type.value}, 来源: {result.response.source}, "
                  f"耗时: {result.total_latency_ms:.2f}ms]")
        else:
            print(f"[非自我认知问题, 意图: OTHER, 耗时: {result.total_latency_ms:.2f}ms]")


def demo_custom():
    custom_profile = SelfCognitionProfile(
        name="小云",
        role="云端智能助手",
        description="由某某科技开发的专业AI助手",
        capabilities=["数据分析", "报表生成", "智能问答", "文档处理"],
        greeting_templates=[
            "嗨，我是{name}！随时为你效力！",
            "你好呀，{name}在这里，有什么需要帮忙的？",
        ],
        who_are_you_templates=[
            "我是{name}，{role}，由某某科技打造。我能帮你{capabilities}。",
            "我叫{name}！作为一个{role}，我擅长{capabilities}。",
        ],
        what_can_you_do_templates=[
            "我能帮你{capabilities}，告诉我你需要什么！",
            "作为{name}，我的核心能力是{capabilities}。试试看？",
        ],
        introduce_yourself_templates=[
            "我是{name}，{description}。擅长{capabilities}，随时为你服务！",
            "介绍一下：我叫{name}，{description}。我的主要技能包括{capabilities}。",
        ],
        style=ResponseStyle(
            tone="friendly",
            detail_level="moderate",
            personality="warm",
        ),
        custom_fields={"company": "某某科技", "version": "3.0"},
    )

    engine = SelfCognitionEngine(profile=custom_profile)
    for config in DEFAULT_PATTERNS:
        engine.registry.register(config)

    engine.registry.register(
        PatternConfig(
            intent_type=IntentType.GREETING,
            keywords=["嘿"],
            regex_patterns=[r"^嘿[！!]*$"],
        )
    )

    test_inputs = ["嘿", "你是谁", "你可以做什么", "介绍一下自己"]

    print("\n" + "=" * 60)
    print("自定义配置 Demo")
    print("=" * 60)

    for input_text in test_inputs:
        result = engine.respond(input_text)
        print(f"\n用户: {input_text}")
        if result.is_self_cognition:
            print(f"助手: {result.response.text}")
            print(f"[意图: {result.intent.intent_type.value}, 来源: {result.response.source}, "
                  f"耗时: {result.total_latency_ms:.2f}ms]")
        else:
            print(f"[非自我认知问题]")


if __name__ == "__main__":
    demo_default()
    demo_custom()