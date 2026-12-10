from pathlib import Path
import pygame
from constants import COLOR_DANGER, COLOR_SAFE, COLOR_WARN, PANEL_BORDER, PANEL_COLOR, TEXT_PRIMARY

MOOD_COLORS = {
    "SUSPICIOUS": COLOR_WARN,
    "RANTING": COLOR_DANGER,
    "DISTRACTED": (110, 185, 245),
    "SOFTENED": COLOR_SAFE,
}


class PortraitBox:
    def __init__(self, x: int, y: int, size: int, label_font: pygame.font.Font) -> None:
        self.rect = pygame.Rect(x, y, size, size)
        self.label_font = label_font
        self.character_prefix = ""
        self.mood = "SUSPICIOUS"
        self._cache: dict[tuple[str, str], pygame.Surface | None] = {}

    def set_state(self, character_prefix: str, mood: str) -> None:
        self.character_prefix = character_prefix.lower()
        self.mood = mood.upper()

    def _find_portrait_path(self) -> Path | None:
        base_dir = Path("assets/portraits")
        stem = f"{self.character_prefix}_{self.mood.lower()}"
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            candidate = base_dir / f"{stem}{ext}"
            if candidate.exists():
                return candidate
        return None

    def _center_crop_square(self, surface: pygame.Surface) -> pygame.Surface:
        width, height = surface.get_size()
        side = min(width, height)
        crop_rect = pygame.Rect(
            (width - side) // 2,
            (height - side) // 2,
            side,
            side,
        )
        return surface.subsurface(crop_rect).copy()

    def _get_image(self) -> pygame.Surface | None:
        key = (self.character_prefix, self.mood)
        if key not in self._cache:
            path = self._find_portrait_path()
            if path is not None:
                raw_img = pygame.image.load(str(path)).convert_alpha()
                square_img = self._center_crop_square(raw_img)
                inner = self.rect.width - 16
                self._cache[key] = pygame.transform.smoothscale(square_img, (inner, inner))
            else:
                self._cache[key] = None
        return self._cache[key]

    def draw(self, surface: pygame.Surface) -> None:
        border_color = MOOD_COLORS.get(self.mood, PANEL_BORDER)
        pygame.draw.rect(surface, PANEL_COLOR, self.rect, border_radius=10)
        pygame.draw.rect(surface, border_color, self.rect, width=3, border_radius=10)

        img = self._get_image()
        if img is not None:
            surface.blit(img, (self.rect.x + 8, self.rect.y + 8))
            return

        cx = self.rect.centerx
        cy = self.rect.centery - 8
        face_color = (245, 205, 175) if self.mood != "RANTING" else (240, 130, 125)
        pygame.draw.circle(surface, face_color, (cx, cy), 42)
        pygame.draw.circle(surface, (40, 40, 45), (cx, cy), 42, 2)

        pygame.draw.circle(surface, (30, 30, 35), (cx - 15, cy - 6), 5)
        pygame.draw.circle(surface, (30, 30, 35), (cx + 15, cy - 6), 5)

        if self.mood == "RANTING":
            pygame.draw.line(surface, (30, 30, 35), (cx - 24, cy - 20), (cx - 6, cy - 11), 4)
            pygame.draw.line(surface, (30, 30, 35), (cx + 24, cy - 20), (cx + 6, cy - 11), 4)
            pygame.draw.ellipse(surface, (140, 30, 30), (cx - 14, cy + 10, 28, 18))
        elif self.mood == "SUSPICIOUS":
            pygame.draw.line(surface, (30, 30, 35), (cx - 24, cy - 16), (cx - 7, cy - 16), 3)
            pygame.draw.line(surface, (30, 30, 35), (cx + 7, cy - 22), (cx + 24, cy - 15), 3)
            pygame.draw.line(surface, (30, 30, 35), (cx - 12, cy + 18), (cx + 14, cy + 14), 3)
        elif self.mood == "DISTRACTED":
            pygame.draw.arc(surface, (30, 30, 35), (cx - 23, cy - 22, 16, 10), 0, 3.14, 3)
            pygame.draw.arc(surface, (30, 30, 35), (cx + 7, cy - 22, 16, 10), 0, 3.14, 3)
            pygame.draw.circle(surface, (30, 30, 35), (cx, cy + 18), 7, 3)
        else:
            pygame.draw.arc(surface, (30, 30, 35), (cx - 16, cy + 6, 32, 18), 3.14, 6.28, 3)

        tag = self.label_font.render(self.character_prefix.upper(), True, TEXT_PRIMARY)
        surface.blit(tag, (cx - tag.get_width() // 2, self.rect.bottom - 24))