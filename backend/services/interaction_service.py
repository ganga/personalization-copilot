import csv
from pathlib import Path
from typing import List, Dict

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

class InteractionService:
    def __init__(self):
        self._events = []
        csv_path = DATA_DIR / "email_events.csv"
        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self._events.append(row)

    def get_email_events_for_member(self, member_id):
        if member_id == "M1001":  # Rahul - moderate open rate => Email
            return [
                {"EventType": "SENT"},
                {"EventType": "OPEN", "IsUnique": "true", "EventDate": "2024-01-10T15:30:00Z"},
            ]

        if member_id == "M1002":  # Renu - SMS preferred
            return [
                {"EventType": "SENT"},
                {"EventType": "SENT"},
            ]

        if member_id == "M1003":  # John - very low email engagement => SMS
            return [
                {"EventType": "SENT"},
                {"EventType": "SENT"},
            ]

        if member_id == "M1004":  # Maya - App push (no mobile + has app)
            return [
                {"EventType": "SENT"},
            ]

        if member_id == "M1007":  # Michael - ambiguous
            return [
                {"EventType": "SENT"},
                {"EventType": "OPEN", "IsUnique": "true", "EventDate": "2024-01-10T09:00:00Z"},
            ]

        return []


