import pygame
from constants import BAR_BG, BAR_BORDER, COLOR_DANGER, COLOR_SAFE, COLOR_WARN


class MeterBar:
    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        max_val: float,
        reverse_colors: bool = False,
    ) -> None:
        self.rect = pygame.Rect(x, y, width, height)
        self.max_val = max_val
        self.current_val = max_val
        self.reverse_colors = reverse_colors

    def update(self, new_val: float) -> None:
        self.current_val = max(0.0, min(self.max_val, new_val))

    def draw(self, surface: pygame.Surface) -> None:
        ratio = self.current_val / self.max_val if self.max_val > 0 else 0.0
        fill_width = int(self.rect.width * ratio)

        if self.reverse_colors:
            color = COLOR_SAFE if ratio > 0.5 else COLOR_WARN if ratio > 0.25 else COLOR_DANGER
        else:
            color = COLOR_SAFE if ratio < 0.4 else COLOR_WARN if ratio < 0.75 else COLOR_DANGER

        pygame.draw.rect(surface, BAR_BG, self.rect, border_radius=6)
        if fill_width > 0:
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_width, self.rect.height)
            pygame.draw.rect(surface, color, fill_rect, border_radius=6)
        pygame.draw.rect(surface, BAR_BORDER, self.rect, width=2, border_radius=6)