import pygame
from constants import PANEL_BORDER, PANEL_COLOR, TEXT_ACCENT, TEXT_PRIMARY


class DialogueBox:
    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        font: pygame.font.Font,
        speaker_font: pygame.font.Font,
        chars_per_sec: float = 45.0,
    ) -> None:
        self.rect = pygame.Rect(x, y, width, height)
        self.font = font
        self.speaker_font = speaker_font
        self.chars_per_sec = chars_per_sec
        self.padding = 20

        self.speaker = ""
        self.mood = ""
        self.wrapped_lines: list[str] = []
        self.total_chars = 0
        self.visible_chars = 0.0

    def set_dialogue(self, speaker: str, text: str, mood: str = "") -> None:
        self.speaker = speaker
        self.mood = mood
        self.wrapped_lines = self._wrap_text(text, self.rect.width - self.padding * 2)
        self.total_chars = sum(len(line) for line in self.wrapped_lines)
        self.visible_chars = 0.0

    def _wrap_text(self, text: str, max_width: int) -> list[str]:
        words = text.split(" ")
        lines: list[str] = []
        current_line = ""

        for word in words:
            test_line = f"{current_line} {word}".strip()
            if self.font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)
        return lines

    @property
    def is_finished(self) -> bool:
        return int(self.visible_chars) >= self.total_chars

    def skip(self) -> None:
        self.visible_chars = float(self.total_chars)

    def update(self, dt: float) -> None:
        if not self.is_finished:
            self.visible_chars = min(
                float(self.total_chars),
                self.visible_chars + self.chars_per_sec * dt,
            )

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, PANEL_COLOR, self.rect, border_radius=10)
        pygame.draw.rect(surface, PANEL_BORDER, self.rect, width=2, border_radius=10)

        header = f"{self.speaker} [{self.mood}]" if self.mood else self.speaker
        header_surf = self.speaker_font.render(header, True, TEXT_ACCENT)
        surface.blit(header_surf, (self.rect.x + self.padding, self.rect.y + 14))

        remaining = int(self.visible_chars)
        line_y = self.rect.y + 52
        line_spacing = self.font.get_linesize() + 4

        for line in self.wrapped_lines:
            if remaining <= 0:
                break
            shown = line[:remaining]
            remaining -= len(shown)
            text_surf = self.font.render(shown, True, TEXT_PRIMARY)
            surface.blit(text_surf, (self.rect.x + self.padding, line_y))
            line_y += line_spacing