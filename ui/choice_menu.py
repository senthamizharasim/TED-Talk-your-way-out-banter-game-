from typing import Any
import pygame
from constants import CHOICE_HOVER, PANEL_BORDER, PANEL_COLOR, TEXT_ACCENT, TEXT_CHOICE

TACTIC_COLORS: dict[str, tuple[int, int, int]] = {
    "DEADPAN": (105, 165, 225),
    "BLAME_JOHN": (225, 155, 85),
    "POP_CULTURE": (185, 125, 235),
    "SINCERE": (110, 205, 150),
}


class ChoiceMenu:
    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        font: pygame.font.Font,
        tag_font: pygame.font.Font,
    ) -> None:
        self.x = x
        self.y = y
        self.width = width
        self.font = font
        self.tag_font = tag_font
        self.card_height = 48
        self.gap = 12
        self.buttons: list[tuple[pygame.Rect, dict[str, Any]]] = []

    def set_choices(self, choices: list[dict[str, Any]]) -> None:
        self.buttons = []
        for idx, choice in enumerate(choices):
            rect = pygame.Rect(
                self.x,
                self.y + idx * (self.card_height + self.gap),
                self.width,
                self.card_height,
            )
            self.buttons.append((rect, choice))

    def handle_event(self, event: pygame.event.Event) -> int | None:
        if event.type == pygame.KEYDOWN:
            key_map = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}
            if event.key in key_map and key_map[event.key] < len(self.buttons):
                return key_map[event.key]

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, (rect, _) in enumerate(self.buttons):
                if rect.collidepoint(event.pos):
                    return idx

        return None

    def draw(self, surface: pygame.Surface) -> None:
        mouse_pos = pygame.mouse.get_pos()

        for idx, (rect, choice) in enumerate(self.buttons):
            hovered = rect.collidepoint(mouse_pos)
            bg = CHOICE_HOVER if hovered else PANEL_COLOR
            border = TEXT_ACCENT if hovered else PANEL_BORDER

            pygame.draw.rect(surface, bg, rect, border_radius=8)
            pygame.draw.rect(surface, border, rect, width=2, border_radius=8)

            tactic = choice.get("tactic", "DEADPAN").upper()
            badge_color = TACTIC_COLORS.get(tactic, TEXT_ACCENT)
            badge_text = self.tag_font.render(tactic.replace("_", " "), True, (20, 22, 28))
            badge_w = badge_text.get_width() + 16
            badge_rect = pygame.Rect(rect.right - badge_w - 12, rect.y + 11, badge_w, 26)
            pygame.draw.rect(surface, badge_color, badge_rect, border_radius=5)
            surface.blit(badge_text, (badge_rect.x + 8, badge_rect.y + 4))

            label = f"[{idx + 1}] {choice['text']}"
            label_surf = self.font.render(label, True, TEXT_CHOICE)
            surface.blit(label_surf, (rect.x + 14, rect.y + 12))