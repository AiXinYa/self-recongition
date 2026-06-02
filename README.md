# Self-Recognition

基于 Python 的 LLM 自我认知能力框架，让 AI 助手对"你好"、"你是谁"、"你可以做什么"、"介绍一下自己"等问题给出恰当、优雅、可自定义的回复。

## 核心特性

- **自我认知意图识别**：关键词 + 正则双引擎检测，极速识别 4 类自我认知意图
- **三级响应策略**：模板渲染（~0.02ms） → LLM 生成 → 兜底回复，保证低时延
- **全自定义**：身份档案、回答模板、风格偏好、意图模式均可自由注册
- **LLM 可选**：纯模板模式零依赖；接入 LLM 后可自动 fallback 生成更灵活的回答
- **非拦截式**：非自我认知问题直接 passthrough，不干扰正常对话流程

## 项目结构

```
self_recognition/
    __init__.py              # 顶层导出 SelfCognitionEngine
    core/
        intent.py            # IntentDetector - 意图检测（关键词+正则）
        profile.py           # SelfCognitionProfile - 身份档案与模板
        registry.py          # PatternRegistry - 模式注册与模板选择
        generator.py         # ResponseGenerator - 三级响应生成器
        engine.py            # SelfCognitionEngine - 主引擎
    config/
        default_profile.py   # 默认身份档案
        default_patterns.py  # 默认意图模式（中英文）
    llm/
        base.py              # BaseLLMAdapter - LLM 抽象接口
        openai_adapter.py    # OpenAIAdapter - OpenAI 适配器（可选）
tests/
    test_intent.py           # 意图检测测试
    test_profile.py          # 身份档案测试
    test_registry.py         # 模式注册测试
    test_generator.py        # 响应生成测试
    test_engine.py           # 主引擎集成测试
main.py                      # Demo 入口
```

## 快速开始

### 1. 使用默认配置

```python
from self_recognition import SelfCognitionEngine
from self_recognition.config import DEFAULT_PROFILE, DEFAULT_PATTERNS

engine = SelfCognitionEngine(profile=DEFAULT_PROFILE)
for config in DEFAULT_PATTERNS:
    engine.registry.register(config)

result = engine.respond("你好")
print(result.response.text)       # "你好，我是AI助手！有什么可以帮你的吗？"
print(result.is_self_cognition)   # True
print(result.total_latency_ms)    # ~0.02ms

result = engine.respond("你是谁？")
print(result.response.text)       # "我是AI助手，智能助手。我可以帮你回答各类问题、..."

result = engine.respond("今天天气怎么样")
print(result.is_self_cognition)   # False → passthrough，交给后续对话流程处理
```

### 2. 自定义身份档案

```python
from self_recognition import SelfCognitionEngine
from self_recognition.core.profile import SelfCognitionProfile, ResponseStyle
from self_recognition.config import DEFAULT_PATTERNS

profile = SelfCognitionProfile(
    name="小云",
    role="云端智能助手",
    description="由某某科技开发的专业AI助手",
    capabilities=["数据分析", "报表生成", "智能问答", "文档处理"],
    greeting_templates=[
        "嗨，我是{name}！随时为你效力！",
        "你好呀，{name}在这里，有什么需要帮忙的？",
    ],
    who_are_you_templates=[
        "我是{name}，{role}，由{company}打造。我能帮你{capabilities}。",
    ],
    what_can_you_do_templates=[
        "我能帮你{capabilities}，告诉我你需要什么！",
    ],
    introduce_yourself_templates=[
        "我是{name}，{description}。擅长{capabilities}，随时为你服务！",
    ],
    style=ResponseStyle(tone="friendly", detail_level="moderate", personality="warm"),
    custom_fields={"company": "某某科技", "version": "3.0"},
)

engine = SelfCognitionEngine(profile=profile)
for config in DEFAULT_PATTERNS:
    engine.registry.register(config)

result = engine.respond("你是谁")
print(result.response.text)  # "我是小云，云端智能助手，由某某科技打造。我能帮你数据分析、报表生成、智能问答、文档处理。"
```

### 3. 注册自定义意图模式

```python
from self_recognition.core.registry import PatternConfig
from self_recognition.core.intent import IntentType

engine.registry.register(
    PatternConfig(
        intent_type=IntentType.GREETING,
        keywords=["嘿", "哈喽"],
        regex_patterns=[r"^嘿[！!]*$", r"^哈喽[！!]*$"],
    )
)

result = engine.respond("嘿")
print(result.response.text)  # 从 greeting_templates 中随机选取
```

### 4. 接入 LLM（可选）

当模板不可用或需要更灵活的回答时，可接入 LLM：

```python
from self_recognition.llm.openai_adapter import OpenAIAdapter

adapter = OpenAIAdapter(
    api_key="your-api-key",
    model="gpt-4o-mini",
    base_url="https://api.openai.com/v1",  # 可选，支持兼容接口
)
engine.set_llm_adapter(adapter)

# 如果 intent 有对应模板 → 仍走模板（极速）
# 如果 intent 无对应模板 → 自动调用 LLM 生成（由 profile.build_system_prompt() 约束）
# 如果 LLM 也不可用 → 兜底硬编码回复
```

需安装 OpenAI 包：

```bash
pip install openai
```

### 5. 自定义 LLM 适配器

实现 `BaseLLMAdapter` 即可对接任意 LLM 服务：

```python
from self_recognition.llm.base import BaseLLMAdapter, LLMResponse

class MyCustomAdapter(BaseLLMAdapter):
    def chat(self, system_prompt: str, user_message: str) -> LLMResponse | None:
        # 调用你的 LLM 服务
        response_text = call_my_llm(system_prompt, user_message)
        return LLMResponse(text=response_text, latency_ms=calculated_ms)

engine.set_llm_adapter(MyCustomAdapter())
```

## 模板变量

模板中使用 `{变量名}` 占位符，渲染时自动替换：

| 变量 | 来源 | 示例 |
|------|------|------|
| `{name}` | profile.name | "小云" |
| `{role}` | profile.role | "云端智能助手" |
| `{description}` | profile.description | "由某某科技开发的专业AI助手" |
| `{capabilities}` | profile.capabilities | "数据分析、报表生成、智能问答、文档处理" |
| `{自定义key}` | profile.custom_fields | `{company}` → "某某科技" |

同一个意图类型可配置多个模板，系统随机选取，增加回复多样性。

## 四类意图类型

| IntentType | 常见触发语 | 说明 |
|------------|-----------|------|
| `GREETING` | 你好、嗨、hi、hello、早上好 | 问候类 |
| `WHO_ARE_YOU` | 你是谁、你叫什么、who are you | 身份询问 |
| `WHAT_CAN_YOU_DO` | 你可以做什么、你有什么能力、what can you do | 能力询问 |
| `INTRODUCE_YOURSELF` | 介绍一下自己、自我介绍、tell me about yourself | 自我介绍 |

## 三级响应策略（保证低时延）

```
用户输入 → IntentDetector.detect()
                │
                ├─ 非自我认知 → passthrough（不拦截，交给后续流程）
                │
                └─ 自我认知意图
                        │
                        ├─ Tier 1: Template（~0.02ms）
                        │    有模板 → 渲染返回，纯本地计算
                        │
                        ├─ Tier 2: LLM（数百ms）
                        │    无模板 + 有LLM → profile 构建约束 prompt → LLM 生成
                        │
                        └─ Tier 3: Fallback（~0.02ms）
                             无模板 + 无LLM → 硬编码兜底回复
```

- Tier 1 无任何外部依赖，延迟约 **0.02ms**
- Tier 2 由 profile 约束 LLM 输出，保证回答简洁直白准确
- Tier 3 保证任何情况下都有回复，不会空输出

## 运行 Demo

```bash
python main.py
```

输出示例：

```
============================================================
默认配置 Demo
============================================================

用户: 你好
助手: 你好，我是AI助手！有什么可以帮你的吗？
[意图: greeting, 来源: template, 耗时: 0.04ms]

用户: 你是谁？
助手: 我是AI助手，智能助手。我可以帮你回答各类问题、提供专业建议、协助完成任务、信息检索与分析。有什么需要吗？
[意图: who_are_you, 来源: template, 耗时: 0.03ms]

用户: 今天天气怎么样
[非自我认知问题, 意图: OTHER, 耗时: 0.01ms]
```

## 运行测试

```bash
python -m unittest discover -s tests -v
```

33 个测试全部通过，包括：

- 意图检测：关键词匹配、正则匹配、中英文、空输入、置信度
- 身份档案：模板渲染、变量替换、自定义字段、system prompt 构建
- 模式注册：注册/批量注册、模板选择、意图关联
- 响应生成：模板生成、兜底生成、LLM 无适配器时的处理
- 主引擎：各类意图响应、自定义 profile、非自我认知 passthrough、低时延（<50ms）

## 返回值说明

`engine.respond(user_input)` 返回 `EngineResult`：

| 字段 | 类型 | 说明 |
|------|------|------|
| `response.text` | str | 回复文本（非自我认知时为空字符串） |
| `response.source` | str | 来源："template" / "llm" / "fallback" / "passthrough" |
| `response.latency_ms` | float | 响应耗时（毫秒） |
| `intent.intent_type` | IntentType | 识别的意图类型 |
| `intent.confidence` | float | 置信度（0.0~1.0） |
| `intent.matched_pattern` | str | 匹配到的关键词或正则片段 |
| `is_self_cognition` | bool | 是否为自我认知问题 |
| `total_latency_ms` | float | 整体处理耗时（含意图检测+响应生成） |

## 扩展方向

- **语义相似度检测**：扩展 `IntentDetector`，接入 embedding 模型提升模糊匹配能力
- **更多意图类型**：新增 `PatternConfig` 定义更多自我认知子类别
- **持久化配置**：支持从 JSON/YAML 文件加载 profile 和 patterns
- **异步 LLM 调用**：扩展 `BaseLLMAdapter` 支持异步接口
- **流式输出**：适配 streaming LLM 响应
- **Web API**：集成 FastAPI/Flask 提供 HTTP 服务
- **多语言扩展**：增加日文、韩文等意图模式

## 系统要求

- Python 3.10+（使用了 `X | Y` 类型联合语法）
- 无强制外部依赖（核心模块纯 Python）
- 可选：`openai` 包（仅在使用 LLM 适配器时需要）