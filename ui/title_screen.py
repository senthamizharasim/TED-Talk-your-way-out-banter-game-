import math
from pathlib import Path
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


class TitleScreen:
    def __init__(
        self,
        hero_font: pygame.font.Font,
        title_font: pygame.font.Font,
        body_font: pygame.font.Font,
        badge_font: pygame.font.Font,
    ) -> None:
        self.hero_font = hero_font
        self.title_font = title_font
        self.body_font = body_font
        self.badge_font = badge_font

        self.poster_rect = pygame.Rect(55, 55, 300, 430)
        self.start_btn = pygame.Rect(395, 395, 505, 66)
        self._poster_surface = self._load_poster()

    def _find_poster_path(self) -> Path | None:
        base = Path("assets")
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            candidate = base / f"ted_poster{ext}"
            if candidate.exists():
                return candidate
        return None

    def _crop_to_aspect(self, surface: pygame.Surface, target_w: int, target_h: int) -> pygame.Surface:
        src_w, src_h = surface.get_size()
        target_ratio = target_w / target_h
        src_ratio = src_w / src_h

        if src_ratio > target_ratio:
            new_w = int(src_h * target_ratio)
            crop_rect = pygame.Rect((src_w - new_w) // 2, 0, new_w, src_h)
        else:
            new_h = int(src_w / target_ratio)
            crop_rect = pygame.Rect(0, (src_h - new_h) // 2, src_w, new_h)

        return surface.subsurface(crop_rect).copy()

    def _load_poster(self) -> pygame.Surface | None:
        path = self._find_poster_path()
        if path is None:
            return None
        raw = pygame.image.load(str(path)).convert_alpha()
        inner_w = self.poster_rect.width - 16
        inner_h = self.poster_rect.height - 16
        cropped = self._crop_to_aspect(raw, inner_w, inner_h)
        return pygame.transform.smoothscale(cropped, (inner_w, inner_h))

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.start_btn.collidepoint(event.pos) or self.poster_rect.collidepoint(event.pos):
                return True
        return False

    def _draw_fallback_poster(self, surface: pygame.Surface) -> None:
        inner = self.poster_rect.inflate(-16, -16)
        pygame.draw.rect(surface, (34, 82, 96), inner, border_radius=8)

        # 90s retro diagonal stripes
        pygame.draw.polygon(
            surface,
            (215, 155, 55),
            [(inner.left, inner.top + 85), (inner.right, inner.top + 35), (inner.right, inner.top + 75), (inner.left, inner.top + 125)],
        )
        pygame.draw.polygon(
            surface,
            (195, 70, 95),
            [(inner.left, inner.top + 125), (inner.right, inner.top + 75), (inner.right, inner.top + 105), (inner.left, inner.top + 155)],
        )

        top_tag = self.badge_font.render("ORIGINAL 1993 SITCOM EVENT", True, (255, 245, 210))
        surface.blit(top_tag, (inner.centerx - top_tag.get_width() // 2, inner.top + 12))

        # Goofy plush bear illustration
        cx, cy = inner.centerx, inner.centery + 15
        fur = (176, 122, 74)
        fur_dark = (125, 82, 46)
        muzzle = (232, 198, 158)

        # Ears
        pygame.draw.circle(surface, fur, (cx - 58, cy - 55), 26)
        pygame.draw.circle(surface, muzzle, (cx - 58, cy - 55), 14)
        pygame.draw.circle(surface, fur, (cx + 58, cy - 55), 26)
        pygame.draw.circle(surface, muzzle, (cx + 58, cy - 55), 14)

        # Head & muzzle
        pygame.draw.ellipse(surface, fur, (cx - 75, cy - 68, 150, 132))
        pygame.draw.ellipse(surface, fur_dark, (cx - 75, cy - 68, 150, 132), 3)
        pygame.draw.ellipse(surface, muzzle, (cx - 38, cy - 8, 76, 56))

        # Expressive eyebrows & eyes
        pygame.draw.line(surface, (30, 24, 20), (cx - 42, cy - 36), (cx - 16, cy - 26), 5)
        pygame.draw.line(surface, (30, 24, 20), (cx + 16, cy - 38), (cx + 42, cy - 34), 5)
        pygame.draw.circle(surface, (255, 255, 255), (cx - 26, cy - 18), 11)
        pygame.draw.circle(surface, (255, 255, 255), (cx + 26, cy - 18), 11)
        pygame.draw.circle(surface, (25, 25, 30), (cx - 23, cy - 17), 5)
        pygame.draw.circle(surface, (25, 25, 30), (cx + 29, cy - 17), 5)

        # Nose & crooked smirk
        pygame.draw.ellipse(surface, (42, 30, 24), (cx - 14, cy - 2, 28, 18))
        pygame.draw.arc(surface, (42, 30, 24), (cx - 24, cy + 12, 48, 22), 3.3, 6.1, 4)

        # Tiny red necktie
        pygame.draw.polygon(
            surface,
            COLOR_DANGER,
            [(cx - 10, cy + 62), (cx + 10, cy + 62), (cx + 16, cy + 115), (cx, cy + 132), (cx - 16, cy + 115)],
        )
        pygame.draw.rect(surface, (165, 40, 40), (cx - 11, cy + 58, 22, 12), border_radius=3)

        # Bottom VHS stamp
        stamp = self.badge_font.render("100% POLYESTER • 0% REMORSE", True, TEXT_ACCENT)
        surface.blit(stamp, (inner.centerx - stamp.get_width() // 2, inner.bottom - 28))

    def draw(self, surface: pygame.Surface, cleared_count: int, total_episodes: int) -> None:
        # Poster card on the left
        pygame.draw.rect(surface, PANEL_COLOR, self.poster_rect, border_radius=12)
        pygame.draw.rect(surface, TEXT_ACCENT, self.poster_rect, width=3, border_radius=12)

        if self._poster_surface is not None:
            surface.blit(self._poster_surface, (self.poster_rect.x + 8, self.poster_rect.y + 8))
        else:
            self._draw_fallback_poster(surface)

        # Right side title & tagline
        era_badge = self.badge_font.render("FRAMINGHAM, MA  •  1993", True, COLOR_WARN)
        surface.blit(era_badge, (395, 62))

        surface.blit(self.hero_font.render("TED:", True, TEXT_ACCENT), (395, 92))
        surface.blit(self.title_font.render("TALK YOUR WAY", True, TEXT_PRIMARY), (395, 155))
        surface.blit(self.title_font.render("OUT OF TROUBLE", True, TEXT_PRIMARY), (395, 198))

        quote_rect = pygame.Rect(395, 258, 505, 62)
        pygame.draw.rect(surface, PANEL_COLOR, quote_rect, border_radius=8)
        pygame.draw.rect(surface, PANEL_BORDER, quote_rect, width=2, border_radius=8)
        q1 = self.body_font.render('"I didn\'t do it—and even if I did,', True, TEXT_CHOICE)
        q2 = self.body_font.render('it was completely John\'s idea."', True, TEXT_CHOICE)
        surface.blit(q1, (quote_rect.x + 16, quote_rect.y + 8))
        surface.blit(q2, (quote_rect.x + 16, quote_rect.y + 32))

        progress_color = COLOR_SAFE if cleared_count == total_episodes else TEXT_PRIMARY
        progress_text = self.body_font.render(
            f"Episodes Cleared: {cleared_count} / {total_episodes}", True, progress_color
        )
        surface.blit(progress_text, (395, 344))

        # Pulsing Start Button
        pulse = (math.sin(pygame.time.get_ticks() * 0.006) + 1.0) * 0.5
        mouse_hover = self.start_btn.collidepoint(pygame.mouse.get_pos())
        btn_bg = CHOICE_HOVER if mouse_hover else PANEL_COLOR
        btn_border = COLOR_SAFE if (mouse_hover or pulse > 0.5) else TEXT_ACCENT

        pygame.draw.rect(surface, btn_bg, self.start_btn, border_radius=10)
        pygame.draw.rect(surface, btn_border, self.start_btn, width=3, border_radius=10)

        btn_label = self.title_font.render("PRESS ENTER OR CLICK TO START", True, TEXT_ACCENT)
        surface.blit(
            btn_label,
            (
                self.start_btn.centerx - btn_label.get_width() // 2,
                self.start_btn.centery - btn_label.get_height() // 2,
            ),
        )