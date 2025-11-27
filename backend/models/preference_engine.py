from typing import Dict, List
from datetime import datetime

FEATURE_COLS = [
    "age",
    "risk_level",
    "email_open_rate",
    "email_click_rate",
    "avg_open_hour",
    "total_sends",
    "total_opens",
    "total_clicks"
]

class PreferenceEngine:
    def __init__(self):
        self.channel_model = None
        self.tone_model = None
        self.send_time_model = None

    def infer(self, member: Dict, email_events: List[Dict], trigger: Dict) -> Dict:
        features = self._build_feature_vector(member, email_events, trigger)

        channel = self._infer_channel(features)
        tone = self._infer_tone(features, member)
        send_time = self._infer_send_time(features)
        length = self._infer_length(features)
        motivation_style = self._infer_motivation_style(features)

        return {
            "tone": tone,
            "length": length,
            "channel": channel,
            "send_time": send_time,
            "motivation_style": motivation_style
        }

    def _build_feature_vector(self, member: Dict, events: List[Dict], trigger: Dict) -> Dict:
        total_sends = sum(1 for e in events if e["EventType"] == "SENT")
        total_opens = sum(1 for e in events if e["EventType"] == "OPEN" and e.get("IsUnique", "true") == "true")
        total_clicks = sum(1 for e in events if e["EventType"] == "CLICK" and e.get("IsUnique", "true") == "true")

        email_open_rate = total_opens / total_sends if total_sends > 0 else 0.0
        email_click_rate = total_clicks / total_sends if total_sends > 0 else 0.0

        open_hours = []
        for e in events:
            if e["EventType"] == "OPEN":
                dt = self._parse_dt(e["EventDate"])
                open_hours.append(dt.hour)
        avg_open_hour = sum(open_hours) / len(open_hours) if open_hours else 12

        features = {
            "age": member.get("age", 0),
            "risk_level": member.get("risk_level", 1),
            "email_open_rate": email_open_rate,
            "email_click_rate": email_click_rate,
            "avg_open_hour": avg_open_hour,
            "total_sends": total_sends,
            "total_opens": total_opens,
            "total_clicks": total_clicks,
            "trigger_type": trigger.get("id")
        }
        return features

    def _parse_dt(self, s: str) -> datetime:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))

    def _infer_channel(self, features: Dict) -> str:
        return "email"

    def _infer_tone(self, features: Dict, member: Dict) -> str:
        if features["email_open_rate"] < 0.2:
            return "empathetic"
        if features["email_click_rate"] > 0.4:
            return "factual"
        return "supportive"

    def _infer_send_time(self, features: Dict) -> str:
        hour = features["avg_open_hour"]
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 18:
            return "afternoon"
        else:
            return "evening"

    def _infer_length(self, features: Dict) -> str:
        if features["email_open_rate"] < 0.2:
            return "short"
        if features["email_click_rate"] > 0.4:
            return "medium"
        return "short"

    def _infer_motivation_style(self, features: Dict) -> str:
        if features["email_click_rate"] > 0.4:
            return "data_driven"
        if features["email_open_rate"] < 0.1:
            return "directive"
        return "supportive"

