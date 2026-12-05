from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pygame


@dataclass(frozen=True)
class KartStyle:
    """Regroupe l'image du kart et ses réglages d'accélération, de braquage, d'adhérence et de traînée."""
    name: str
    filename: str
    acceleration: float
    steering: float
    grip: float
    air_drag: float


KART_STYLES = (
    KartStyle("Sprint", "Kart sprinteur rouge.png", 1.20, 1.00, 0.75, 0.45),
    KartStyle("Rallye", "Kart rallye orange.png", 0.90, 1.10, 1.20, 0.85),
    KartStyle("GT", "Kart GT turquoise.png", 1.00, 1.00, 1.00, 0.65),
)

KART_DIR = Path(__file__).resolve().parents[1] / "assets" / "karts"


@lru_cache(maxsize=6)
def draw_kart(style_index: int, player_id: int) -> pygame.Surface:
    """Recadre et centre l'image du kart, puis ajoute le repère du joueur."""
    style = KART_STYLES[style_index]
    image = pygame.image.load(KART_DIR / style.filename).convert_alpha()
    image = image.subsurface(image.get_bounding_rect(min_alpha=16))

    ratio = min(22 / image.get_width(), 40 / image.get_height())
    size = (
        round(image.get_width() * ratio),
        round(image.get_height() * ratio),
    )
    image = pygame.transform.smoothscale(image, size)

    sprite = pygame.Surface((22, 40), pygame.SRCALPHA)
    sprite.blit(image, image.get_rect(center=(11, 20)))
    marker = (255, 232, 144) if player_id == 1 else (108, 210, 255)
    pygame.draw.rect(sprite, marker, (8, 33, 6, 2))
    return sprite