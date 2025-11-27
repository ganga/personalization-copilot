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

    def get_email_events_for_member(self, member_id: str) -> List[Dict]:
        return [e for e in self._events if e["MemberId"] == member_id]

