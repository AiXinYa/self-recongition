from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ResponseStyle:
    tone: str = "concise"
    detail_level: str = "brief"
    personality: str = "professional"


@dataclass
class SelfCognitionProfile:
    name: str = ""
    role: str = ""
    description: str = ""
    capabilities: list[str] = field(default_factory=list)
    greeting_templates: list[str] = field(default_factory=list)
    who_are_you_templates: list[str] = field(default_factory=list)
    what_can_you_do_templates: list[str] = field(default_factory=list)
    introduce_yourself_templates: list[str] = field(default_factory=list)
    style: ResponseStyle = field(default_factory=ResponseStyle)
    custom_fields: dict[str, str] = field(default_factory=dict)

    def get_templates_for_intent(self, intent_type_name: str) -> list[str]:
        mapping = {
            "greeting": self.greeting_templates,
            "who_are_you": self.who_are_you_templates,
            "what_can_you_do": self.what_can_you_do_templates,
            "introduce_yourself": self.introduce_yourself_templates,
        }
        return mapping.get(intent_type_name, [])

    def render_template(self, template: str) -> str:
        capabilities_str = "、".join(self.capabilities) if self.capabilities else ""
        replacements = {
            "{name}": self.name,
            "{role}": self.role,
            "{description}": self.description,
            "{capabilities}": capabilities_str,
        }
        for key, value in self.custom_fields.items():
            replacements[f"{{{key}}}"] = value

        result = template
        for placeholder, value in replacements.items():
            result = result.replace(placeholder, value)
        return result

    def build_system_prompt(self) -> str:
        capabilities_str = "、".join(self.capabilities) if self.capabilities else ""
        parts = [
            f"你叫{self.name}。",
        ]
        if self.role:
            parts.append(f"你的角色是{self.role}。")
        if self.description:
            parts.append(f"你的描述：{self.description}。")
        if capabilities_str:
            parts.append(f"你的能力包括：{capabilities_str}。")

        style_instruction = f"回答风格：{self.style.tone}，详细程度：{self.style.detail_level}，性格：{self.style.personality}。"
        parts.append(style_instruction)

        parts.append("当用户问关于你的身份、能力、自我介绍等问题时，请根据以上信息作答，简洁直白准确，不要冗长。")

        return "".join(parts)