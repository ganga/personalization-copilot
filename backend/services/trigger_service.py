import json
from pathlib import Path
from typing import List, Dict, Optional

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

class TriggerService:
    def __init__(self):
        triggers_path = DATA_DIR / "triggers.json"
        with open(triggers_path, "r") as f:
            self._triggers = json.load(f)
        self._triggers_by_id = {t["id"]: t for t in self._triggers}

    def list_triggers(self) -> List[Dict]:
        return self._triggers

    def get_trigger(self, trigger_id: str) -> Optional[Dict]:
        return self._triggers_by_id.get(trigger_id)

