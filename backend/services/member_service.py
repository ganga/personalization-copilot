import json
from pathlib import Path
from typing import List, Dict, Optional

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

class MemberService:
    def __init__(self):
        members_path = DATA_DIR / "members.json"
        with open(members_path, "r") as f:
            self._members = json.load(f)
        self._members_by_id = {m["id"]: m for m in self._members}

    def list_members(self) -> List[Dict]:
        return self._members

    def get_member(self, member_id: str) -> Optional[Dict]:
        return self._members_by_id.get(member_id)

