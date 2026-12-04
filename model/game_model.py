from pathlib import Path
from constants import FPS,GameState, GRID_ROWS, GRID_COLS, TILE_SIZE, MAP_1, MAP_2,VIDE,MUR
from model.menu import Menu,MainMenu, TrackMenu, PauseMenu, KartMenu
import pygame
from model.kart_style import KART_STYLES, draw_kart
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile
from tools.track_converter import TERRAIN_NAMES, convert_track,convert_track_pixels
from model.item import ItemBox

DEFAULT_TRACK = Path(__file__).resolve().parents[1] / "assets/tracks/03_mushroom_valley.png"


class GameModel:
    """
    Représente la gestion d'une course : quel circuit on a choisi, quelle voiture, où elle commence, etc.
    
    Attributes
    ----------------
    car:Car --> la voiture choisie
    circuit:Circuit --> le circuit choisi
    circuit_texture:pygame.Surface --> la texture du terrain du circuit ?
                                    pourquoi c'est pas dans le circuit ?
    debug_terrain:bool --> ???
    keybinds: list[dict[pygame.key.keycode: str]] --> les touches allouées à chaque joueur pour jouer
    kart_choices:tuple[int,int] --> le type de voiture de chaque joueur
    menu:Menu --> le menu actuel, peut être le principal si pas encore dans une partie, 
                le menu des choix de circuit, le menu de la partie,...
    state:str --> La page du jeu à laquelle on se trouve : peut être "Menu", "Loading", "Pause", 
                        ou autres (voir constants.py classe GameState)
    """

    def __init__(self):
        """
        Initialise une instance de la classe
        """
        self.car: list[Car] = []
        self.circuit: Circuit | None = None
        self.circuit_texture: pygame.Surface | None = None
        self.debug_terrain:bool =False
        self.keybinds:tuple[dict[pygame.key.key_code:str],dict[pygame.key.key_code:str]] = (MAP_1, MAP_2)
        self.kart_choices:tuple[int,int] = (2, 2)
        self.menu:Menu | None = None
        self.state:GameState | None = None
        self.change_state(GameState.MENU)

    def change_state(self,state:GameState) -> None:
        """
        choisit le menu correspondant à l'état du jeu
        
        Parameters
        -----------------
        state:GameState --> le nouvel état du jeu
        """
        
        self.state = state
        menu_classes = {
            GameState.MENU: MainMenu,
            GameState.TRACK_SELECT: TrackMenu,
            GameState.PAUSE: PauseMenu,
        }
        menu_class = menu_classes.get(state)
        self.menu = menu_class(self) if menu_class else None

    def choose_karts(self, track_menu: TrackMenu) -> None:
        """
        Met en place le menu de choix des voitures
        
        Parameters
        ----------------
        track_menu:TrackMenu --> le menu correspond au choix des voitures
        """
        self.state = GameState.KART_SELECT
        self.menu = KartMenu(track_menu)

    def load_circuit(self, track_path: str | Path = DEFAULT_TRACK) -> None:
        """
        Met en place le circuit choisi à partir d'un chemin vers une image le représentant
        
        Parameters
        ------------------
        track_path:str | Path --> le chemin vers l'image représentant le circuit
        """
        track_path = Path(track_path)
        image = pygame.image.load(track_path)
        terrain_grid = convert_track(image)
        if track_path.stem == "04_desert_canyon":
            terrain_grid = [
                [4 if terrain_id == 2 else terrain_id for terrain_id in row]
                for row in terrain_grid
            ]
        grid = [
            [RoadTile(col, row, terrain_grid[row][col]) for col in range(GRID_COLS)]
            for row in range(GRID_ROWS)
        ]
        circuit = Circuit(grid)
       
        # Carte des terrains pixel par pixel : on prend l'image détaillée si elle existe
        detail = track_path.with_name(f"{track_path.stem}_terrain_detail.png")
        image_terrain = pygame.image.load(detail) if detail.is_file() else image
        circuit.terrain_map = convert_track_pixels(image_terrain)
        config = track_path.with_suffix(".json")
        
        if config.is_file():
            circuit.load_blocks(config, image.get_size())
        texture = track_path.with_name(f"{track_path.stem}_texture.png")
        self.circuit_texture = (
            pygame.transform.smoothscale(
                pygame.image.load(texture), (circuit.pixel_width(), circuit.pixel_height())
            )
            if texture.is_file()
            else None
        )
        
        self.circuit = circuit
        self.item_boxes = [
            ItemBox(x, y, size=26)
            for x, y in circuit.item_box_positions
        ]
        self.spawn_car()
        self.held_items = [None for _ in self.car]
        self.completed_laps = [0 for _ in self.car]
        self.passed_checkpoints = [set() for _ in self.car]
        self.winner = None
        self.special_effects = [set() for _ in self.car]
        self.special_rects = [
            (self._race_rect(block["area"]), block["effect"])
            for block in circuit.special_areas
        ]
        self.respawn_positions = [(car.x, car.y, car.angle) for car in self.car]
        self.boost_frames = [0 for _ in self.car]
        self.boost_factors = [1.0 for _ in self.car]
        self.boost_rects = [
            (self._race_rect(boost["area"]), boost["multiplier"])
            for boost in circuit.boost_areas
        ]

        self.checkpoint_rects = {
            checkpoint["id"]: self._race_rect(checkpoint["area"])
            for checkpoint in circuit.checkpoint_areas
        }
        self.finish_rect = (
            self._race_rect(circuit.finish_area) if circuit.finish_area else None
        )
        self.change_state(GameState.RACING)

    def spawn_car(self) -> None:
        """
        Initialise les voitures choisies par les joueurs dans le modèle
        """
        #position de départ
        positions = self.circuit.get_start_positions()
        self.car = []

        for player_id in (1, 2):
            x, y, angle = positions.get(
                player_id,
                ((6 + player_id) * TILE_SIZE + TILE_SIZE // 2, TILE_SIZE + TILE_SIZE // 2, 0),
            )
            #initialisation
            car = Car(int(x // TILE_SIZE), int(y // TILE_SIZE), angle, self)
            style_index = self.kart_choices[player_id - 1]
            car.kart_style = KART_STYLES[style_index]
            car.sprite = draw_kart(style_index, player_id)
            car.x, car.y = x, y
            self.car.append(car)

    
    
    def _race_rect(self, area:list[int]) -> pygame.Rect:
        """
        trouve la taille d'une zone rectangulaire
        
        Parameters
        --------------
        area:list[int] --> la zone à délimiter contenant les coordonnées des coins
                        gauche haut et droite bas du rectangle à délimiter
        
        Output
        --------------
        pygame.Rect: un rectangle pygame de la taille de la zone
        """
        left, top = self.circuit.project_point(*area[:2])
        right, bottom = self.circuit.project_point(*area[2:])
        return pygame.Rect(left, top, right - left + 1, bottom - top + 1)

    def respawn(self, index: int) -> None:
        """
        Refait aparaître la voiture à son point de départ (ou au dernier checkpoint)
        lorsqu'elle touche un terrain vide
        
        Parameters
        ---------------
        index:int --> l'index de la voiture qui a touché le terrain vide
        """
        if self.state != GameState.RACING or self.winner is not None:
            return

        car = self.car[index]
        car.x, car.y, car.angle = self.respawn_positions[index]
        car.speed = 0.0
        car.velocity.update(0, 0)
        self.boost_frames[index] = 0

    def use_held_item(self, index: int) -> None:
        """
        utilise l'item qu'un joueur a récupéré
        
        Parameters
        ----------------
        index:int --> l'index de la voiture qui possède l'objet
        """
        if self.state != GameState.RACING or self.winner is not None:
            return
        if self.held_items[index] != "Champignon":
            return

        self.held_items[index] = None
        car = self.car[index]
        car.speed = max(car.speed, 45.0)
        self.boost_frames[index] = max(self.boost_frames[index], 2 * FPS)
        self.boost_factors[index] = max(self.boost_factors[index], 1.5)

    def update(self, audio_handler=None) -> None:
        """
        Met à jour le modèle
        """
        if self.state != GameState.RACING or self.circuit is None:
            return
        if self.winner is not None:
            return
        
        for index, car in enumerate(self.car):
            under_bridge = 2 in self.passed_checkpoints[index]
            before = (int(car.x), int(car.y))

            if self.boost_frames[index] > 0:
                normal_speed = car.speed
                car.speed *= self.boost_factors[index]
                self.boost_frames[index] -= 1
                try:
                    car.update_position(under_bridge=under_bridge)
                finally:
                    car.speed = normal_speed
            else:
                car.update_position(under_bridge=under_bridge)

            terrain = self.circuit.get_terrain_at(car.x, car.y, under_bridge=under_bridge)
            if terrain == VIDE:
                self.respawn(index)
                continue

            after = (int(car.x), int(car.y))
            if self.held_items[index] is None:
                for item_box in self.item_boxes:
                    if not item_box.is_active:
                        continue

                    if item_box.rect.collidepoint(after) or item_box.rect.clipline(before, after):
                        item_box.is_active = False
                        item_box.respawn_player = index
                        self.held_items[index] = "Champignon"
                        break
            if before == after:
                continue

            effects = self.special_effects[index]
            for rect, effect in self.special_rects:
                if not rect.collidepoint(before) and rect.clipline(before, after):
                    if effect == "reset":
                        effects.clear()
                    else:
                        effects.add(effect)

            passed = self.passed_checkpoints[index]
            for checkpoint_id, rect in self.checkpoint_rects.items():
                if rect.clipline(before, after):
                    if checkpoint_id not in passed and terrain != MUR:
                        self.respawn_positions[index] = (car.x, car.y, car.angle)
                    if not rect.collidepoint(before):
                        effects.clear()
                    passed.add(checkpoint_id)

            for rect, multiplier in self.boost_rects:
                if not rect.collidepoint(before) and rect.clipline(before, after):
                    self.boost_frames[index] = FPS
                    self.boost_factors[index] = multiplier
                    break

            finish = self.finish_rect
            if (
                finish is not None
                and not finish.collidepoint(before)
                and finish.clipline(before, after)
                and passed == self.checkpoint_rects.keys()
            ):
                self.completed_laps[index] += 1
                passed.clear()
                if self.completed_laps[index] >= self.circuit.laps:
                    self.winner = index + 1
                    break