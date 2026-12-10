import json
from pathlib import Path
from typing import Any


class SaveManager:
    def __init__(self, filepath: str = "data/save_data.json") -> None:
        self.filepath = Path(filepath)
        self.data: dict[str, dict[str, Any]] = self._load()

    def _load(self) -> dict[str, dict[str, Any]]:
        if not self.filepath.exists():
            return {}
        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                loaded = json.load(file)
                return loaded if isinstance(loaded, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}

    def _save(self) -> None:
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=2)

    def record_victory(self, encounter_id: str, final_anger: int) -> bool:
        existing = self.data.get(encounter_id)
        is_new_best = existing is None or final_anger < existing.get("best_anger", 100)

        best_anger = final_anger if existing is None else min(final_anger, existing.get("best_anger", 100))
        self.data[encounter_id] = {
            "cleared": True,
            "best_anger": best_anger,
        }
        self._save()
        return is_new_best

    def get_progress(self, encounter_id: str) -> dict[str, Any] | None:
        return self.data.get(encounter_id)

    def cleared_count(self) -> int:
        return sum(1 for entry in self.data.values() if entry.get("cleared"))