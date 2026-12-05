import pygame
from constants import TILE_SIZE
from tools.track_converter import references


class RoadTile:
    """Représente une case du circuit avec sa position, son terrain et son éventuel bloc."""

    def __init__(self, col: int, row: int, road_type: int | None = None):
        """Enregistre la position de la tuile et initialise son terrain, sans bloc."""
        self.road_type = road_type
        self.block = None
        terrain_class = TERRAIN_CLASSES.get(road_type)
        self.terrain = terrain_class() if terrain_class else None
        self.col = col
        self.row = row
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Dessine la tuile ou réutilise son image si elle a déjà la bonne taille."""
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        color = (80, 80, 90) if self.road_type is None else references[self.road_type]
        surface.fill(color)
        border = tuple(max(0, channel - 20) for channel in color)
        pygame.draw.rect(surface, border, surface.get_rect(), 2)

        self.sprite = surface
        return self.sprite


class Terrain:
    """Classe parente des différents type de terrain"""

    def __init__(self, traction, grip, drift_friction):
        'Initie une instance de la classe du terrain de type route\n\nParameters\n----------------\ntraction:float --> le coefficitien de traction\ngrip:float --> le coefficient de grip\ndrift_friction:float --> le coefficient de drift'
        self.traction = traction
        self.grip = grip
        self.drift_friction = drift_friction


class Asphalt(Terrain):
    """Terrain de route"""

    def __init__(self):
        super().__init__(traction=1.0,grip=0.95,drift_friction=0.85)


class Grass(Terrain):
    """Terrain d'herbe"""

    def __init__(self):
        super().__init__(traction=0.65,grip=0.50,drift_friction=0.70)


class Dirt(Terrain):
    """Terrain de terre"""

    def __init__(self):
        super().__init__(traction=0.55,grip=0.35, drift_friction=0.40)


class Ice(Terrain):
    """Terrain de glace"""

    def __init__(self):
        super().__init__( traction=0.25,grip=0.08,drift_friction=0.02 )


class Void(Terrain):
    """Terrain vide entraînant une réinitialisation"""

    def __init__(self):
        super().__init__(traction=0.0,grip=0.0,drift_friction=0.0)


TERRAIN_CLASSES = { 0: Asphalt,1: Grass,2: None,   
    3: Ice,4: Dirt,5: Void}


TERRAIN_INSTANCES = {
    0: Asphalt(), 1: Grass(), 3: Ice(), 4: Dirt(), 5: Void(),
    6: Asphalt(),
}