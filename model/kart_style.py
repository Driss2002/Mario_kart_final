from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pygame


@dataclass(frozen=True)
class KartStyle:
    """
    Représente une voiture
    
    Parameters
    ---------------
    acceleration:float --> le coefficient l'accélération de la voiture
    air_drag:float --> la trainée que subie la voiture
    filename:str --> le nom du fichier contenant l'image représentant la voiture
    grip:float --> le coefficient d'accroche sur un terrain dûe à la voiture (des pneus)
    name:str --> le nom de la voiture
    steering:float --> le coefficient représentant la capacité à tourner de la voiture
    """
    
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
    """
    Dessine la voiture
    
    Parameters
    ------------
    style_index:int --> l'indice de la voiture
    player_id:int --> l'indice du joueur associé à la voiture
    
    Output
    -------------
    pygame.Surface --> la surface pygame à tracer sur l'écran qui représente la voiture
    """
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