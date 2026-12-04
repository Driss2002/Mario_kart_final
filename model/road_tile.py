import pygame
from constants import TILE_SIZE, DRIFT_COEFF
from tools.track_converter import references


class RoadTile:

    def __init__(self, col: int, row: int, road_type: int | None = None):
        self.road_type = road_type
        self.block = None
        terrain_class = TERRAIN_CLASSES.get(road_type)
        self.terrain = terrain_class() if terrain_class else None
        self.col = col
        self.row = row
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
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

    def __init__(self, friction, grip, drift):
        self.friction = friction
        self.grip = grip
        self.drift = drift


class Asphalt(Terrain):
    """Terrain de route"""

    def __init__(self):
        super().__init__(friction=0.85,grip=0.95,drift=DRIFT_COEFF["route"])


class Grass(Terrain):
    """Terrain d'herbe"""

    def __init__(self):
        super().__init__(friction=0.65,grip=0.50,drift = DRIFT_COEFF["herbe"])


class Dirt(Terrain):
    """Terrain de terre"""

    def __init__(self):
        super().__init__(friction=0.55,grip=0.35, drift = DRIFT_COEFF["terre"])


class Ice(Terrain):
    """Terrain de glace"""

    def __init__(self):
        super().__init__(friction=0.25,grip=0.08,drift = DRIFT_COEFF["glace"])


class Void(Terrain):
    """Terrain vide entraînant une réinitialisation"""

    def __init__(self):
        super().__init__(friction=0.0,grip=0.0,drift=DRIFT_COEFF["vide"])


TERRAIN_CLASSES = { 0: Asphalt,1: Grass,2: None,   
    3: Ice,4: Dirt,5: Void}

# Une seule instance par matière, indexée comme la carte pixel (constants.PISTE, HERBE...).
# MARQUEUR (6) se comporte comme la piste. MUR (2) n'est pas dans le dict : comportement à part.
TERRAIN_INSTANCES = {
    0: Asphalt(), 1: Grass(), 3: Ice(), 4: Dirt(), 5: Void(),
    6: Asphalt(),
}