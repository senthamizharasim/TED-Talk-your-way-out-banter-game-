import json
from pathlib import Path
from typing import Any

MOOD_MATRIX: dict[tuple[str, str], float] = {
    ("SUSPICIOUS", "POP_CULTURE"): 1.5,
    ("SUSPICIOUS", "BLAME_JOHN"): 1.25,
    ("RANTING", "SINCERE"): 2.0,
    ("RANTING", "DEADPAN"): 1.5,
    ("DISTRACTED", "BLAME_JOHN"): 2.0,
    ("DISTRACTED", "POP_CULTURE"): 1.5,
    ("SOFTENED", "SINCERE"): 1.5,
}


class Encounter:
    def __init__(self, data: dict[str, Any]) -> None:
        self.encounter_id: str = data["encounter_id"]
        self.opponent_name: str = data["opponent_name"]
        self.portrait_prefix: str = data.get("portrait_prefix", "opponent")
        self.anger: int = data["starting_anger"]
        self.max_anger: int = data["max_anger"]
        self.nodes: dict[str, Any] = data["nodes"]
        self.current_node_id: str | None = data["start_node"]
        self.status: str = "ONGOING"

    @classmethod
    def from_json(cls, filepath: str | Path) -> "Encounter":
        with open(filepath, "r", encoding="utf-8") as file:
            return cls(json.load(file))

    @property
    def current_node(self) -> dict[str, Any]:
        if self.current_node_id is None:
            return {}
        return self.nodes[self.current_node_id]

    def apply_choice(self, choice_index: int, quick_bonus: int = 0) -> tuple[int, str, str, str]:
        node = self.current_node
        mood = node["speaker_mood"].upper()
        choice = node["choices"][choice_index]
        tactic = choice["tactic"].upper()

        multiplier = MOOD_MATRIX.get((mood, tactic), 1.0)
        base_delta = choice["base_anger_delta"]
        scaled_delta = round(base_delta * multiplier) + quick_bonus

        self.anger = max(0, min(self.max_anger, self.anger + scaled_delta))
        reaction_text = choice["reaction"]
        reaction_mood = choice.get("reaction_mood", mood).upper()
        self.current_node_id = choice.get("next_node")

        callout = ""
        if multiplier > 1.0:
            callout = f"BACKFIRED ({multiplier}x)! " if base_delta > 0 else f"CRITICAL DEFLECTION ({multiplier}x)! "

        self._evaluate_status()
        return scaled_delta, reaction_text, reaction_mood, callout

    def apply_timeout(self) -> tuple[int, str, str, str]:
        penalty = 20
        self.anger = min(self.max_anger, self.anger + penalty)
        self._evaluate_status()
        return penalty, "Cat got your tongue?! Don't just sit there blinking at me!", "RANTING", "FROZE UP! "

    def _evaluate_status(self) -> None:
        if self.anger >= self.max_anger:
            self.status = "GAME_OVER"
        elif self.anger <= 0 or self.current_node_id is None:
            self.status = "VICTORY"