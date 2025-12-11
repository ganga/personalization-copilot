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
        full_name = member.get("name", "there")
        conditions = ", ".join(member.get("conditions", []))
        risk = member.get("risk_level", 1)

        tone = preferences["tone"]
        length = preferences["length"]
        channel = preferences["channel"]
        motivation = preferences["motivation_style"]

        trigger_desc = trigger.get("description", "")
        action = trigger.get("recommendedAction", "")

        # Strong, instruction-style prompt for open-source LLMs
        prompt = f"""
You are an assistant helping a healthcare navigation platform craft a personalized outreach message.

### MEMBER
First name: {full_name}
Conditions: {conditions or "None"}
Risk level: {risk}

### TRIGGER
Description: {trigger_desc}
Recommended action: {action}

### PREFERENCES
Tone: {tone}
Length: {length}
Channel: {channel}
Motivation style: {motivation}

### CONSTRAINTS
- Use only the member's first name.
- Be supportive and non-alarming.
- Do not diagnose or offer medical treatment.
- Encourage a clear, appropriate next step.
- Keep it suitable for {channel} delivery.

### OUTPUT
Write ONE {length} message in a {tone} tone, following the preferences above.
Reply ONLY with the final message text, without any explanation, labels, markdown, or code.
"""

        raw_text = self.llm.generate(prompt)

        if channel == "email":
            return self._format_email_structured(
                raw_text,
                full_name=full_name,
                trigger=trigger,
                trigger_desc=trigger_desc,
                action=action,
            )
        else:
            cleaned = self._clean_llm_output(
                raw_text,
                full_name=full_name,
                trigger_desc=trigger_desc,
                action=action,
            )
            return {"body": {"text": cleaned}}

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _clean_llm_output(
        self,
        text: str,
        full_name: str,
        trigger_desc: str,
        action: str,
    ) -> str:
        """
        Aggressively cleans LLM output:
          - Removes code blocks and headings like '### MESSAGE'
          - Strips 'Subject:' lines
          - Removes duplicate greetings / signatures (we add our own)
          - If there are multiple email-like blocks, keep the last
        """
        if not text:
            return ""

        t = text.strip()
        first_name = (full_name or "").split()[0] or "there"

        # 1) Remove code blocks ```...```
        t = re.sub(r"```.*?```", "", t, flags=re.DOTALL).strip()

        # 2) Remove chat tokens like <|im_sep|>, <|im_start|>, <|im_end|>
        t = re.sub(r"<\|im_.*?\|>", "", t)

        # 3) Remove headings like "### MESSAGE ..."
        t = re.sub(
            r"^#+\s*message\b[:\s-]*",
            "",
            t,
            flags=re.IGNORECASE,
        ).strip()

        # 4) Remove leading role prefixes like "Assistant:" or "User:"
        t = re.sub(r"^(assistant|user)\s*:\s*", "", t, flags=re.IGNORECASE)

        # 5) Remove "Reply in English." or similar boilerplate
        t = re.sub(r"^Reply in [A-Za-z]+\.\s*", "", t, flags=re.IGNORECASE)

        # 6) Remove "Here's a sample message ..." wrappers
        t = re.sub(
            r"^here( is|'s) a sample message[^:]*:\s*",
            "",
            t,
            flags=re.IGNORECASE | re.DOTALL,
        )

        # 7) Remove all Subject: lines (sometimes it prints multiple emails)
        t = re.sub(r"(?i)^subject:.*$", "", t, flags=re.MULTILINE).strip()

        # 8) If the model used a "Message:" label, keep only what comes after it
        if re.search(r"(?i)message\s*:", t):
            parts = re.split(r"(?i)message\s*:\s*", t, maxsplit=1)
            t = parts[-1].strip()

        # 9) Split into blocks by blank lines; if multiple, keep the last block
        blocks = [b.strip() for b in re.split(r"\n\s*\n", t) if b.strip()]
        if blocks:
            t = blocks[-1]

        # 10) Remove greeting inside the text (we add our own greeting)
        greeting_re = rf"(?i)^hi\s+{re.escape(first_name)}[,\s!]*"
        t = re.sub(greeting_re, "", t).strip()

        # 11) Remove common sign-offs the model may have added
        signoff_patterns = [
            r"(?i)best regards,?",
            r"(?i)best,",
            r"(?i)sincerely,?",
            r"(?i)thanks,?",
            r"(?i)thank you,?",
        ]
        for pat in signoff_patterns:
            t = re.sub(pat, "", t).strip()

        # 12) Collapse excessive blank lines
        t = re.sub(r"\n{3,}", "\n\n", t).strip()

        return t

    def _format_email_structured(
        self,
        raw_text: str,
        full_name: str,
        trigger: Dict,
        trigger_desc: str,
        action: str,
    ) -> Dict[str, Any]:
        """
        Build a structured email body:
        - greeting: "Hi <first name>,"
        - paragraphs: ["...", ...]
        - signature: ["Best regards,", "The Care Team"]
        """
        cleaned = self._clean_llm_output(
            raw_text,
            full_name=full_name,
            trigger_desc=trigger_desc,
            action=action,
        )

        if not cleaned:
            # Very defensive fallback if the model returns nothing usable
            cleaned = (
                "I wanted to follow up on your recent results and suggest scheduling "
                "a visit with your doctor to review your care plan."
            )

        # Split into paragraphs by blank lines
        parts = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if p.strip()]
        if not parts:
            parts = [cleaned.strip()]

        # If there are multiple blocks, keep only the first as main paragraph
        paragraphs = [parts[0]]

        # Remove embedded greeting from first paragraph if still present
        first_name = (full_name or "").split()[0] or "there"
        greeting_re = rf"(?i)^hi\s+{re.escape(first_name)}[,\s!]*"
        paragraphs = [re.sub(greeting_re, "", p).strip() for p in paragraphs]

        greeting = f"Hi {first_name},"
        signature_lines = ["Best regards,", "The Care Team"]
        subject = self._build_subject(full_name, trigger)

        return {
            "subject": subject,
            "body": {
                "greeting": greeting,
                "paragraphs": paragraphs,
                "signature": signature_lines,
            },
        }

    def _build_subject(self, full_name: str, trigger: Dict) -> str:
        """
        Build a subject line based on trigger context.
        Uses first name for personalization.
        """
        first_name = (full_name or "").split()[0] or "There"
        trigger_name = (trigger.get("name") or "").lower()

        if "a1c" in trigger_name:
            return f"{first_name}, a quick follow-up on your A1C"
        if "annual wellness" in trigger_name:
            return f"{first_name}, let’s schedule your annual wellness visit"

        return f"{first_name}, a quick check-in about your health"
