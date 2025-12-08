from typing import Dict, Any, List
import re

from llm.base import LLMClient


class MessageGenerator:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def generate(self, member: Dict, trigger: Dict, preferences: Dict) -> Dict[str, Any]:
        """
        Returns:
          - If channel == "email":
              {
                "subject": str,
                "body": {
                  "greeting": str,
                  "paragraphs": [str, ...],
                  "signature": [str, ...]
                }
              }
          - Otherwise:
              {
                "body": {
                  "text": str
                }
              }
        """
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
- Use only the member's first name.
- Be supportive and non-alarming.
- Do not diagnose or offer medical treatment.
- Encourage a clear, appropriate next step.
- Keep it suitable for {channel} delivery.

Write ONE {length} message in a {tone} tone, following the preferences above.
Reply only with the message content, without any explanation.
"""

        raw_text = self.llm.generate(prompt)

        if channel == "email":
            # Return subject + structured body
            return self._format_email_structured(raw_text, name, trigger)
        else:
            # For SMS / app, return flat text body that clients can format as they wish
            return {"body": {"text": self._clean_llm_output(raw_text)}}

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _clean_llm_output(self, text: str) -> str:
        """
        Removes:
          - Chat artifacts (Reply in English., Assistant:, <|im_sep|>, etc.)
          - Sample message wrappers
        """
        if not text:
            return ""

        t = text.strip()

        # Remove chat tokens like <|im_sep|>, <|im_start|>, <|im_end|>
        t = re.sub(r"<\|im_.*?\|>", "", t)

        # Remove role prefixes like "Assistant:" or "User:"
        t = re.sub(r"^(assistant|user)\s*:\s*", "", t, flags=re.IGNORECASE)

        # Remove "Reply in English." or similar
        t = re.sub(r"^Reply in [A-Za-z]+\.\s*", "", t, flags=re.IGNORECASE)

        # Remove "Here's a sample message ..." prefix if present
        t = re.sub(
            r"^here( is|'s) a sample message[^:]*:\s*",
            "",
            t,
            flags=re.IGNORECASE | re.DOTALL,
        )

        return t.strip()

    def _format_email_structured(
        self, raw_text: str, first_name: str, trigger: Dict
    ) -> Dict[str, Any]:
        """
        Build a structured email body:
        - greeting: "Hi Rahul,"
        - paragraphs: ["...", "..."]
        - signature: ["Best regards,", "The Care Team"]
        """
        cleaned = self._clean_llm_output(raw_text)

        # Split into lines and remove empty lines
        lines = [line.strip() for line in cleaned.splitlines() if line.strip()]

        # Remove any remaining chat tokens accidentally left
        lines = [re.sub(r"<\|im_.*?\|>", "", line).strip() for line in lines]

        # Remove role markers like "Assistant:" or "User:" at the start of a line
        lines = [
            re.sub(r"^(assistant|user)\s*:\s*", "", line, flags=re.IGNORECASE)
            for line in lines
        ]

        # Final cleanup: remove empty or whitespace-only lines
        lines = [line for line in lines if line]

        greeting: str | None = None
        signature_lines: List[str] = []

        # --- Detect & remove LLM greeting on first line ---
        if lines and re.match(r"^(hi|hello|dear)\b", lines[0], flags=re.IGNORECASE):
            greeting = lines[0]
            lines = lines[1:]  # Remove LLM greeting; we will use our own

        # --- Detect signatures at end ---
        if lines:
            last = lines[-1].lower()
            if any(kw in last for kw in ["regards", "sincerely", "care team"]):
                signature_lines.append(lines[-1])
                lines = lines[:-1]

        # Our greeting overrides any LLM one
        if greeting is None:
            greeting = f"Hi {first_name},"

        # Normalize signature into array
        if not signature_lines:
            signature_lines = ["Best regards,", "The Care Team"]
        else:
            # Split single-line signature if it contains newlines
            signature_lines = signature_lines[0].split("\n")

        # --- Remove any leftover lines that look like greetings inside paragraphs ---
        GREETING_PATTERN = r"^(hi|hello|dear)\b"
        lines = [
            line
            for line in lines
            if not re.match(GREETING_PATTERN, line, flags=re.IGNORECASE)
        ]

        # --- Remove any lines that start with 'Assistant:' (defensive) ---
        lines = [line for line in lines if not line.lower().startswith("assistant:")]

        paragraphs = lines[:]  # final sanitized paragraphs

        subject = self._build_subject(first_name, trigger)

        return {
            "subject": subject,
            "body": {
                "greeting": greeting,
                "paragraphs": paragraphs,
                "signature": signature_lines,
            },
        }

    def _build_subject(self, first_name: str, trigger: Dict) -> str:
        """
        Build a subject line based on trigger context.
        """
        trigger_name = (trigger.get("name") or "").lower()

        if "a1c" in trigger_name:
            return f"{first_name}, a quick follow-up on your A1C"
        if "annual wellness" in trigger_name:
            return f"{first_name}, let’s schedule your annual wellness visit"

        return f"{first_name}, a quick check-in about your health"

