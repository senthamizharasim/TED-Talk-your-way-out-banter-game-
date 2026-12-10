from array import array
import math
from pathlib import Path
import pygame


class SoundFX:
    def __init__(self) -> None:
        self.enabled = False
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
            self.enabled = True
            self._load_sounds()
        except pygame.error:
            self.enabled = False

    def _tone(self, freq: float, duration: float, volume: int = 5000, square: bool = False) -> pygame.mixer.Sound:
        sample_rate = 22050
        count = int(sample_rate * duration)
        buf = array("h")
        for i in range(count):
            t = i / sample_rate
            fade = 1.0 - (i / count)
            wave = math.sin(2.0 * math.pi * freq * t)
            if square:
                wave = 1.0 if wave >= 0 else -1.0
            buf.append(int(volume * fade * wave))
        return pygame.mixer.Sound(buffer=buf)

    def _load_sounds(self) -> None:
        defaults = {
            "blip": self._tone(520.0, 0.025, volume=2600, square=True),
            "good": self._tone(660.0, 0.16, volume=5500, square=False),
            "bad": self._tone(145.0, 0.28, volume=6500, square=True),
            "win": self._tone(880.0, 0.30, volume=6000, square=False),
        }
        for name, fallback in defaults.items():
            wav_path = Path("assets/sfx") / f"{name}.wav"
            self.sounds[name] = pygame.mixer.Sound(str(wav_path)) if wav_path.exists() else fallback

    def play(self, name: str) -> None:
        if self.enabled and name in self.sounds:
            self.sounds[name].play()