import pygame
from constants import TILE_SIZE, DRIFT_COEFF
from tools.track_converter import references
from model.block import Block


class RoadTile:
    """
    Représente une case du circuit
    
    Attributes
    ----------------
    block:Block --> un block
    col:int --> l'indice de la colonne dans laquelle se trouve la case
    road_type:int --> le type de la case: peut être route, herbe, glace, etc.
    row:int --> l'indice de la ligne dans laquelle se trouve la tuile
    sprite:pygame.Surface --> le visuel de la tuile
    """

    def __init__(self, col: int, row: int, road_type: int | None = None):
        """
        Initie une instance de la classe
        
        Parameters
        -----------------
        col:int --> l'indice de colonne dans laquelle se trouve la tuile
        row:int --> l'indice de ligne dans laquelle se trouve la tuile
        road_type:int --> le type de terrain de la tuile. Voir dans constants.py
                            pour sa signification
        """
        self.road_type:int = road_type
        self.block:Block = None
        terrain_class = TERRAIN_CLASSES.get(road_type)
        self.terrain = terrain_class() if terrain_class else None
        self.col:int = col
        self.row:int = row
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """
        Retourne la représentation graphique de la tuile
        
        Parameters
        --------------
        tile_size:int --> la taille de la tuile
        
        Output
        --------------
        pygame.Surface --> la représentation graphique de la tuile
        """
        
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
    """
    Classe parente des différents type de terrain
    
    Attributes
    -------------
    traction:float --> le coefficient de traction
    grip:float --> le coefficient de grip (==la traction???)
    drift_friction:float --> le coefficient de dérapage, il est lié aux frottements
    """

    def __init__(self, traction:float, grip:float, drift_friction:float) -> None:
        """
        Initie une instance de la classe du terrain de type route
        
        Parameters
        ----------------
        traction:float --> le coefficitien de traction
        grip:float --> le coefficient de grip
        drift_friction:float --> le coefficient de drift
        """
        self.traction:float = traction
        self.grip:float = grip
        self.drift_friction:float = drift_friction


class Asphalt(Terrain):
    """Terrain de route"""

    def __init__(self):
        super().__init__(traction=0.85,grip=0.95,drift_friction=DRIFT_COEFF["route"])


class Grass(Terrain):
    """Terrain d'herbe"""

    def __init__(self):
        super().__init__(traction=0.65,grip=0.50,drift_friction = DRIFT_COEFF["herbe"])


class Dirt(Terrain):
    """Terrain de terre"""

    def __init__(self):
        super().__init__(traction=0.55,grip=0.35, drift_friction = DRIFT_COEFF["terre"])


class Ice(Terrain):
    """Terrain de glace"""

    def __init__(self):
        super().__init__(traction=0.25,grip=0.08,drift_friction = DRIFT_COEFF["glace"])


class Void(Terrain):
    """Terrain vide entraînant une réinitialisation"""

    def __init__(self):
        super().__init__(traction=0.0,grip=0.0,drift_friction=DRIFT_COEFF["vide"])


TERRAIN_CLASSES = { 0: Asphalt,1: Grass,2: None,   
    3: Ice,4: Dirt,5: Void}

# Une seule instance par matière, indexée comme la carte pixel (constants.PISTE, HERBE...).
# MARQUEUR (6) se comporte comme la piste. MUR (2) n'est pas dans le dict : comportement à part.
TERRAIN_INSTANCES = {
    0: Asphalt(), 1: Grass(), 3: Ice(), 4: Dirt(), 5: Void(),
    6: Asphalt(),
}