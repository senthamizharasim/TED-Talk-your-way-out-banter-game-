from typing import Any
import pygame
from constants import (
    CHOICE_HOVER,
    COLOR_DANGER,
    COLOR_SAFE,
    COLOR_WARN,
    PANEL_BORDER,
    PANEL_COLOR,
    TEXT_ACCENT,
    TEXT_CHOICE,
    TEXT_PRIMARY,
)

EPISODES: list[dict[str, Any]] = [
    {
        "id": "matty_curfew",
        "title": "Episode 1: Midnight Curfew",
        "opponent": "Matty Bennett",
        "anger": 55,
        "difficulty": "EASY",
        "premise": "It's 1:30 AM, the living room window is open, and Matty is wide awake.",
        "file": "data/encounters/matty_curfew.json",
    },
    {
        "id": "blaire_coverup",
        "title": "Episode 2: The Sticky Thesis",
        "opponent": "Blaire Bennett",
        "anger": 60,
        "difficulty": "MEDIUM",
        "premise": "Grape jelly and burnt popcorn ruined Blaire's college sociology binder.",
        "file": "data/encounters/blaire_coverup.json",
    },
    {
        "id": "principal_office",
        "title": "Episode 3: Detention Dodge",
        "opponent": "Principal Bernard",
        "anger": 65,
        "difficulty": "HARD",
        "premise": "Someone broadcast cow noises over the Framingham High PA system.",
        "file": "data/encounters/principal_office.json",
    },
]


class SelectMenu:
    def __init__(
        self,
        title_font: pygame.font.Font,
        card_title_font: pygame.font.Font,
        body_font: pygame.font.Font,
        badge_font: pygame.font.Font,
    ) -> None:
        self.title_font = title_font
        self.card_title_font = card_title_font
        self.body_font = body_font
        self.badge_font = badge_font
        self.cards: list[tuple[pygame.Rect, dict[str, Any]]] = []

        for idx, ep in enumerate(EPISODES):
            rect = pygame.Rect(80, 145 + idx * 115, 800, 96)
            self.cards.append((rect, ep))

    def handle_event(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.KEYDOWN:
            key_map = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}
            if event.key in key_map:
                return self.cards[key_map[event.key]][1]["file"]

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, ep in self.cards:
                if rect.collidepoint(event.pos):
                    return ep["file"]

        return None

    def draw(self, surface: pygame.Surface, save_data: dict[str, dict[str, Any]]) -> None:
        title = self.title_font.render("SELECT AN EPISODE", True, TEXT_ACCENT)
        subtitle = self.body_font.render(
            "Click an episode or press [1] [2] [3]  |  [ESC] Title Screen",
            True,
            TEXT_PRIMARY,
        )
        surface.blit(title, (80, 42))
        surface.blit(subtitle, (80, 88))

        diff_colors = {"EASY": COLOR_SAFE, "MEDIUM": COLOR_WARN, "HARD": COLOR_DANGER}
        mouse_pos = pygame.mouse.get_pos()

        for idx, (rect, ep) in enumerate(self.cards):
            hovered = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, CHOICE_HOVER if hovered else PANEL_COLOR, rect, border_radius=10)
            pygame.draw.rect(surface, TEXT_ACCENT if hovered else PANEL_BORDER, rect, width=2, border_radius=10)

            header = f"[{idx + 1}] {ep['title']}  —  vs. {ep['opponent']}"
            surface.blit(self.card_title_font.render(header, True, TEXT_PRIMARY), (rect.x + 18, rect.y + 14))
            surface.blit(self.body_font.render(ep["premise"], True, TEXT_CHOICE), (rect.x + 18, rect.y + 52))

            badge_label = f"{ep['difficulty']} ({ep['anger']})"
            badge_surf = self.badge_font.render(badge_label, True, (20, 22, 28))
            badge_w = badge_surf.get_width() + 14
            badge_rect = pygame.Rect(rect.right - badge_w - 14, rect.y + 14, badge_w, 26)
            pygame.draw.rect(surface, diff_colors[ep["difficulty"]], badge_rect, border_radius=6)
            surface.blit(badge_surf, (badge_rect.x + 7, badge_rect.y + 5))

            progress = save_data.get(ep["id"])
            if progress and progress.get("cleared"):
                best = progress.get("best_anger", 0)
                clear_label = f"CLEARED • BEST: {best}"
                clear_surf = self.badge_font.render(clear_label, True, (20, 22, 28))
                clear_w = clear_surf.get_width() + 14
                clear_rect = pygame.Rect(badge_rect.x - clear_w - 10, rect.y + 14, clear_w, 26)
                pygame.draw.rect(surface, COLOR_SAFE, clear_rect, border_radius=6)
                surface.blit(clear_surf, (clear_rect.x + 7, clear_rect.y + 5))