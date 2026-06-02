from self_recognition.core.intent import IntentType
from self_recognition.core.registry import PatternConfig

DEFAULT_PATTERNS = [
    PatternConfig(
        intent_type=IntentType.GREETING,
        keywords=["你好", "嗨", "hi", "hello", "hey", "早上好", "下午好", "晚上好", "早安", "晚安"],
        regex_patterns=[
            r"^你好[！!？?。]*$",
            r"^嗨[！!]*$",
            r"^hi[！!]*$",
            r"^hello[！!]*$",
            r"^(早上好|下午好|晚上好|早安|晚安)[！!？?]*$",
        ],
    ),
    PatternConfig(
        intent_type=IntentType.WHO_ARE_YOU,
        keywords=["你是谁", "你叫什么", "你的名字", "你是什么", "who are you"],
        regex_patterns=[
            r"^你是谁[？?]*$",
            r"^你叫什么(名字)?[？?]*$",
            r"^你的名字(是)?什么[？?]*$",
            r"^你是什么(东西|人|角色)?[？?]*$",
            r"^who\s*are\s*you[？?]*$",
        ],
    ),
    PatternConfig(
        intent_type=IntentType.WHAT_CAN_YOU_DO,
        keywords=["你可以做什么", "你能做什么", "你有什么功能", "你有什么能力", "你会什么", "你的功能", "what can you do"],
        regex_patterns=[
            r"^你(可以|能)做什么[？?]*$",
            r"^你有什么(功能|能力|技能)[？?]*$",
            r"^你会什么[？?]*$",
            r"^你的(功能|能力)(是|有)什么[？?]*$",
            r"^what\s*can\s*you\s*do[？?]*$",
        ],
    ),
    PatternConfig(
        intent_type=IntentType.INTRODUCE_YOURSELF,
        keywords=["介绍一下自己", "自我介绍", "说说你自己", "介绍一下你", "说说你", "tell me about yourself"],
        regex_patterns=[
            r"^介绍一下自己[？?！!]*$",
            r"^自我介绍[一下]*[？?！!]*$",
            r"^(说说|讲讲)(你自己?|关于你)[？?]*$",
            r"^介绍一下你(自己)?[？?！!]*$",
            r"^tell\s*me\s*about\s*yourself[？?]*$",
        ],
    ),
]