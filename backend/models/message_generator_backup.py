from typing import Dict

class MessageGenerator:
    def __init__(self):
        pass

    def generate(self, member: Dict, trigger: Dict, preferences: Dict) -> str:
        name = member.get("name", "there")
        tone = preferences["tone"]
        length = preferences["length"]
        motivation = preferences["motivation_style"]

        base = f"Hi {name}, "

        if trigger["id"] == "care_gap_annual_wellness":
            msg_core = "your annual wellness visit is due."
            action = "We can help you schedule a quick visit with an in-network doctor."
        elif trigger["id"] == "elevated_a1c":
            msg_core = "your recent lab results suggest your A1C is a bit higher than ideal."
            action = "A follow-up visit can help adjust your care plan."
        else:
            msg_core = trigger["description"]
            action = trigger.get("recommendedAction", "")

        if tone == "empathetic":
            base += "I hope you're doing okay. "
        elif tone == "factual":
            base += "Here's an important update about your health. "
        elif tone == "supportive":
            base += "we’re here to support you. "

        full = f"{base}{msg_core} {action}"

        if motivation == "supportive":
            full += " If you'd like, just reply YES and we’ll take care of the details."
        elif motivation == "data_driven":
            full += " Taking this step now can significantly lower your future health risk."
        elif motivation == "directive":
            full += " Please schedule this as soon as you can."

        if length == "short":
            full = full[:220]

        return full

