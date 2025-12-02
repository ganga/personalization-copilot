# models/message_generator.py
from typing import Dict
from llm.base import LLMClient


class MessageGenerator:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def generate(self, member: Dict, trigger: Dict, preferences: Dict) -> str:
        name = member.get("name", "there")
        conditions = ", ".join(member.get("conditions", []))
        risk = member.get("risk_level", "unknown")

        tone = preferences["tone"]
        length = preferences["length"]
        channel = preferences["channel"]
        motivation = preferences["motivation_style"]

        trigger_desc = trigger.get("description", "")
        action = trigger.get("recommendedAction", "")

        prompt = f"""
You are helping a healthcare navigation platform craft a personalized outreach message.

Member:
- First name: {name}
- Conditions: {conditions or "not specified"}
- Risk level: {risk}

Trigger:
- {trigger_desc}
- Recommended action: {action}

Communication preferences:
- Tone: {tone}
- Length: {length}
- Channel: {channel}
- Motivation style: {motivation}

Constraints:
- Use only the first name.
- Be supportive and non-alarming.
- Do not diagnose or give clinical instructions.
- Encourage a clear, appropriate next step.
- Keep it suitable for {channel}.

Write ONE {length} message in a {tone} tone, following the preferences above.
"""

        return self.llm.generate(prompt)

