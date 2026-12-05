import json
from pathlib import Path

from model.block import (
    Boost, BrakeLock, Checkpoint, DirectionLock, EngineCut, FinishLine,
    ResetBlock, Spawn,
)
from model.road_tile import RoadTile
from constants import MUR, PISTE, TILE_SIZE, VIDE
from model.road_tile import Terrain
from model.block import Block


class Circuit:
    """
    Représente un circuit
    
    Attributes
    -----------------
    boost_area:list[tuple(int,int)] --> liste des positions (colonne, ligne) des boost
    checkpoint_areas:list[tuple(int,int)] --> liste des positions (colonne,ligne) des checkpoints
    cols:int --> nombre de colones
    finish_area:list[int] --> les coordonnées respectivement de l'abscisse du coin haut gauche,
                                l'ordonnée du coin haut gauche, l'abscisse du coin bas droit,
                                l'ordonnée du coin bas droit de la ligne de fin
    grid:list[list[RoadTile]] --> un damier d'instances de la classe RoadTile (voir road_tile.py)
    item_box_positions:list[tuple(int,int)] --> liste des positions (colonne,ligne) des items
    laps:int --> nombre de tours à faire pour finir la partie
    name:str --> nom du circuit
    rows:int --> nombre de lignes
    source_size:tuple[int,int] --> la taille en pixels de la grille définissant le circuit
    special_area:list[tuple(int,int)] --> liste des positions (colonne, ligne) des items spéciaux
    start_positions:dict[int:tuple[int,int,int]] --> dictionnaire associant l'indice des voitures
                                                    à leurs positions de départs demandées, un tuple
                                                    (colonne de départ, ligne de départ, angle de départ)
    terrain_map:list[list[Terrain]] --> grille associant chaque pixel de l'écran de jeu le type de terrain 
    """

    def __init__(self,  grid: list[list[RoadTile]]):
        """
        Initie une instance de la classe
        
        Parameters
        --------------
        grid:list[list[RoadTile]] --> la grille qui va contenir le circuit
        """
        self.grid:list[list[RoadTile]] = grid
        self.rows:int = len(grid)
        self.cols:int = len(grid[0]) if grid else 0
        self.name:str = ""
        self.laps:int= 3
        self.checkpoint_areas:list[tuple[int,int]] = []
        self.finish_area:list[int] | None = None
        self.boost_areas:list[tuple[int,int]] = []
        self.special_areas:list[tuple[int,int]] = []
        self.item_box_positions:list[tuple[int,int]] = []
        self.start_positions = {}
        self.source_size = (self.pixel_width(), self.pixel_height())
        self.terrain_map = []   # un type de terrain par pixel écran (rempli par GameModel.load_circuit)

    def _bridge_distances(self, px:int, py:int) -> tuple[int,int]:
        """
        Mesure la distance aux axes des deux voies l'une sur l'autre de Frozen Valley
        
        Parameters
        ---------------
        px:int --> l'abscisse en pixels de la voiture
        py:int --> l'ordonnée en pixels de la voiture
        
        Output
        ---------------
        tuple[int,int] -> la position relative des deux voies
        """
        x = px * 1024 / self.pixel_width()
        y = py * 768 / self.pixel_height()
        #les valeurs viennent d'où ???
        upper = abs(171 * (y - 399) + 130 * (x - 412)) / (171**2 + 130**2)**0.5
        lower = abs(154 * (y - 288) - 142 * (x - 408)) / (154**2 + 142**2)**0.5
        return upper, lower

    def get_bridge_lane(self, px, py, previous_lane=None):
        """
        Dans Frozen Valley, onserve la voie d'entrée dans le tunnel jusqu'à sa sortie (soit en haut, soit en dessous)
        
        Parameters
        ------------------
        px:int --> l'abscisse en pixels de la voiture
        py:int --> l'ordonnée en pixels de la voiture
        """
        if self.name != "Frozen Valley":
            return None

        upper, lower = self._bridge_distances(px, py)
        if max(upper, lower) > 62:
            return None

        return previous_lane or ("upper" if upper <= lower else "lower")

    def get_terrain_at(self, px, py, *, bridge_lane=None) -> int:
        """
        Récupère le type de terrain de la tuile
        
        Parameters
        -------------
        px:int --> l'abscisse en pixels de la tuile à regarder
        py:int --> l'ordonnée en pixels de la tuile
        bridge_lane:str | None --> valeur associée à la voie du dessus ou
                                    du dessous du tunnel de Frozen Valley (si le 
                                    circuit est Frozen Valley), None sinon
        """
        x, y = int(px), int(py)
        if not (0 <= y < len(self.terrain_map) and 0 <= x < len(self.terrain_map[0])):
            return VIDE

        if bridge_lane is not None and self.name == "Frozen Valley":
            upper, lower = self._bridge_distances(px, py)
            if max(upper, lower) <= 62:
                distance = upper if bridge_lane == "upper" else lower
                return PISTE if distance <= 24 else MUR

        return self.terrain_map[y][x]

        
    
    def get_tile(self, col: int, row: int) -> RoadTile | None:
        """
        Récupération d'une tuile
        
        Parameters
        -----------------
        col:int --> la colonne de la tuile à récupérer
        row:int --> la ligne de la tuile à récupérer
        
        Output
        -----------------
        RoadTile --> si la tuile est dans la grille du circuit
        None --> sinon
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:
        """
        Récupère la case voulue tant qu'elle est dans les limite de la grille définie
        
        Parameters
        -----------------
        col:int --> la coordonnée selon x (la colone) en pixels de la case voulue
        row:int --> la coordonnée selon y (la ligne) en pixels de la case voulue
            
        Output
        -----------------
        RoadTile --> la case voulue si elle est dans la grille
        None --> si la case voulue n'est pas dans la grille du jeu
        """
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        """
        La taille en pixels de la longueur de la grille (selon x)
        
        Output
        --------------
        int --> la longueur voulue (en pixels)
        """
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """
        La hauteur de la grille en pixels (selon y)
        
        Output
        --------------
        int --> la hauteur voulue (en pixels)
        """
        return self.rows * TILE_SIZE

    def project_point(self, x: int, y: int) -> tuple[int, int]:
        """
        Convertit les pixels de la carte en coordonnées de la grille affichée
        
        Parameters
        ----------------
        x:int --> l'ascisse du pixel
        y:int --> l'ordonnée du pixel
        
        Output
        ---------------
        tuple[int,int] --> coordonnée delon la taille de la grilledu circuit
        """
        width, height = self.source_size
        return x * self.pixel_width() // width, y * self.pixel_height() // height

    def _place_area(self, area:list[int], block:Block) -> None:
        """
        met un block dans la zone marquée comme devant contenir un block
        
        Parameters
        ----------------
        area:list[int] --> une liste contenant respectivement l'abscisse du coin haut gauche,
                        l'ordonnée du coin haut gauche, l'abscisse du coin bas droit, l'ordonnée
                        du coin bas droit de la zone voulue
        block:Block --> le block à placer
        """
        x1, y1 = self.project_point(*area[:2])
        x2, y2 = self.project_point(*area[2:])
        for row in range(y1 // TILE_SIZE, y2 // TILE_SIZE + 1):
            for col in range(x1 // TILE_SIZE, x2 // TILE_SIZE + 1):
                tile = self.get_tile(col, row)
                if tile is not None:
                    tile.block = block

    def load_blocks(self, json_path: str | Path, source_size: tuple[int, int]) -> None:
        """
        Charge les départs, checkpoints, arrivée et blocs d'une carte
        
        Parameters
        -------------
        json_path:str | Path --> le chemin vers le json contenant les infos des coordonnées
                                des départs, checkpoints, arrivées, etc
        source_size:tuple[int,int] --> la taille du circuit
        """
        with Path(json_path).open(encoding="utf-8") as file:
            data = json.load(file)

        self.source_size = source_size
        self.name = data["name"]
        self.laps = data["laps"]
        self.checkpoint_areas = data["checkpoints"]
        self.finish_area = data["finish_line"]["area"]
        self.boost_areas = data["boosts"]
        self.special_areas = data.get("special_blocks", [])
        self.start_positions = {}
        self.item_box_positions = [
            self.project_point(item["x"], item["y"]) for item in data["item_boxes"]
        ]

        for row in self.grid:
            for tile in row:
                tile.block = None

        for spawn in data["spawns"]:
            x, y = self.project_point(spawn["col"], spawn["row"])
            player_id, angle = spawn["player_id"], spawn["angle"]
            self.start_positions[player_id] = (x, y, angle)
            tile = self.get_tile_at_pixel(x, y)
            if tile is not None:
                tile.block = Spawn(player_id, angle)

        for checkpoint in self.checkpoint_areas:
            self._place_area(checkpoint["area"], Checkpoint(checkpoint["id"]))
        self._place_area(self.finish_area, FinishLine())
        for boost in self.boost_areas:
            self._place_area(boost["area"], Boost(boost["multiplier"]))

        special_classes = {
            "direction_lock": DirectionLock,
            "brake_lock": BrakeLock,
            "engine_cut": EngineCut,
            "reset": ResetBlock,
        }
        for special in self.special_areas:
            self._place_area(special["area"], special_classes[special["effect"]]())

    def get_start_positions(self) -> dict[int, tuple[int, int, float]]:
        """
        Retourne les positions et angles de départ des voitures
        
        Output
        --------------
        dict[Car: tuple(int,int,float)] --> un dictionnaire mettant en correspondance une voiture
                                            avec sa position de départ, définie par 
                                            sa colonne, sa ligne, son angle
        """
        return self.start_positions.copy()

    def get_checkpoints(self) -> dict[int, list[tuple[int, int]]]:
        """
        Retourne les coordonnées des cases de chaque checkpoint

        Output
        ------------
        dict[int, list[tuple[int, int]]] --> les coordonnées des cases de chaque checkpoint
        """
        checkpoints = {}
        for row in self.grid:
            for tile in row:
                if isinstance(tile.block, Checkpoint):
                    checkpoints.setdefault(tile.block.checkpoint_id, []).append(
                        (tile.col, tile.row)
                    )
        return checkpoints

    def get_finish_line(self) -> list[tuple[int, int]]:
        """
        Retourne les coordonnées des cases de la ligne d'arrivée
        
        Output
        -----------------
        list[tuple[int, int]] --> les coordonnées des cases de la ligne d'arrivée
        """
        return [
            (tile.col, tile.row)
            for row in self.grid
            for tile in row
            if isinstance(tile.block, FinishLine)
        ]
