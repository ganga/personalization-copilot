from typing import Dict, List
from datetime import datetime


class PreferenceEngine:
    """
    Lightweight rule-based preference engine.

    Returns:
      {
        "preferences": {
          "tone": str,
          "length": str,
          "channel": str,
          "send_time": str,
          "motivation_style": str,
        },
        "explanation": [str, ...]   # human-readable reasons
      }
    """

    def infer(self, member: Dict, email_events: List[Dict], trigger: Dict) -> Dict:
        features = self._build_feature_vector(member, email_events, trigger)

        channel, channel_reason = self._infer_channel(features, member, trigger)
        tone, tone_reason = self._infer_tone(features, member, trigger)
        send_time, send_time_reason = self._infer_send_time(features)
        length, length_reason = self._infer_length(features)
        motivation_style, motivation_reason = self._infer_motivation_style(features)

        preferences = {
            "tone": tone,
            "length": length,
            "channel": channel,
            "send_time": send_time,
            "motivation_style": motivation_style,
        }

        explanation = [
            f"Channel '{channel}': {channel_reason}",
            f"Tone '{tone}': {tone_reason}",
            f"Send time '{send_time}': {send_time_reason}",
            f"Length '{length}': {length_reason}",
            f"Motivation style '{motivation_style}': {motivation_reason}",
        ]

        return {
            "preferences": preferences,
            "explanation": explanation,
        }

    # ---------- feature engineering ----------

    def _build_feature_vector(
        self, member: Dict, events: List[Dict], trigger: Dict
    ) -> Dict:
        # Basic email behavior
        total_sends = sum(1 for e in events if e.get("EventType", "").upper() == "SENT")
        total_opens = sum(
            1
            for e in events
            if e.get("EventType", "").upper() == "OPEN"
            and str(e.get("IsUnique", "true")).lower() == "true"
        )
        total_clicks = sum(
            1
            for e in events
            if e.get("EventType", "").upper() == "CLICK"
            and str(e.get("IsUnique", "true")).lower() == "true"
        )

        email_open_rate = total_opens / total_sends if total_sends > 0 else 0.0
        email_click_rate = total_clicks / total_sends if total_sends > 0 else 0.0

        # Typical open time-of-day
        open_hours = []
        for e in events:
            if e.get("EventType", "").upper() == "OPEN":
                dt = self._parse_dt(e.get("EventDate"))
                open_hours.append(dt.hour)
        avg_open_hour = sum(open_hours) / len(open_hours) if open_hours else 12.0

        features = {
            "age": member.get("age", 0),
            "risk_level": member.get("risk_level", 1),
            "email_open_rate": email_open_rate,
            "email_click_rate": email_click_rate,
            "avg_open_hour": avg_open_hour,
            "total_sends": total_sends,
            "total_opens": total_opens,
            "total_clicks": total_clicks,
            "trigger_id": trigger.get("id"),
            "has_mobile": bool(member.get("has_mobile", False)),
            "has_app": bool(member.get("has_app", False)),
            "preferred_channel": member.get("preferred_channel"),  # may be None
        }
        return features

    def _parse_dt(self, s: str | None) -> datetime:
        if not s:
            return datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
        return datetime.fromisoformat(s.replace("Z", "+00:00"))

    # ---------- rules with reasons ----------

    def _infer_channel(self, features: Dict, member: Dict, trigger: Dict):
        """
        Decide between email / sms / app and return (channel, reason).
        """
        preferred = (features.get("preferred_channel") or "").lower()
        has_mobile = features.get("has_mobile", False)
        has_app = features.get("has_app", False)
        open_rate = features.get("email_open_rate", 0.0)
        click_rate = features.get("email_click_rate", 0.0)
        risk_level = member.get("risk_level", 1)

        # 1) Respect explicit opt-in preference if valid
        if preferred in {"email", "sms", "app"}:
            return preferred, f"Member explicitly prefers {preferred}."

        # 2) If email is clearly working, keep using it
        if open_rate >= 0.30:
            return "email", f"Strong email engagement (open rate {open_rate:.0%})."

        # 3) If email is doing poorly, consider SMS or app
        if open_rate < 0.10:
            if risk_level >= 3 and has_mobile:
                return (
                    "sms",
                    f"Very low email engagement ({open_rate:.0%}) and higher risk level; mobile available.",
                )
            if has_mobile and click_rate < 0.05:
                return (
                    "sms",
                    f"Very low email engagement ({open_rate:.0%}) and low click rate; mobile available.",
                )
            if has_app:
                return (
                    "app",
                    f"Very low email engagement ({open_rate:.0%}); member has app installed.",
                )

        # 4) Moderate engagement
        if 0.10 <= open_rate < 0.30:
            if has_app and click_rate < 0.05:
                return (
                    "app",
                    f"Moderate email engagement (open rate {open_rate:.0%}) but low clicks; app available.",
                )
            return (
                "email",
                f"Moderate email engagement (open rate {open_rate:.0%}); staying on email.",
            )

        # 5) Fallback
        return "email", "No strong signals for other channels; defaulting to email."

    def _infer_tone(self, features: Dict, member: Dict, trigger: Dict):
        risk = member.get("risk_level", 1)
        click_rate = features["email_click_rate"]

        if risk >= 3:
            return "empathetic", "Higher risk level; using empathetic tone."

        if click_rate > 0.4:
            return "factual", "High click rate; member likely responds well to factual messaging."

        return "supportive", "Defaulting to supportive tone for general reassurance."

    def _infer_send_time(self, features: Dict):
        hour = features["avg_open_hour"]

        if 5 <= hour < 12:
            return "morning", f"Member tends to open emails in the morning (avg ~{hour:.0f}h)."
        elif 12 <= hour < 18:
            return "afternoon", f"Member tends to open emails in the afternoon (avg ~{hour:.0f}h)."
        return "evening", f"Member tends to open emails in the evening (avg ~{hour:.0f}h)."

    def _infer_length(self, features: Dict):
        open_rate = features["email_open_rate"]
        click_rate = features["email_click_rate"]

        if open_rate < 0.2:
            return "short", "Low open rate; keeping message short to reduce friction."
        if click_rate > 0.4:
            return "medium", "High click rate; member engages with content, medium length is acceptable."
        return "short", "Defaulting to short message for clarity."

    def _infer_motivation_style(self, features: Dict):
        open_rate = features["email_open_rate"]
        click_rate = features["email_click_rate"]

        if click_rate > 0.4:
            return "data_driven", "High click rate; member likely responds to more detailed, data-driven nudges."
        if open_rate < 0.1:
            return "directive", "Very low open rate; using more directive style to make the next step clear."
        return "supportive", "Moderate engagement; using supportive motivation style."
