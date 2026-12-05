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
from random import choices
from constants import MAX_SPEED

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
        self.bananas = []
        self.bombs = []
        self.blasts = []
        self.bomb_stop_frames = [0 for _ in self.car]
        self.star_frames = [0 for _ in self.car]
        self.blue_shells = []
        self.banana_slow_frames = [0 for _ in self.car]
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
        self.fall_duration = max(1, round(0.60 * FPS))
        self.return_duration = max(1, round(0.60 * FPS))
        self.respawn_frames = [0 for _ in self.car]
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
        car.bridge_lane = self.circuit.get_bridge_lane(car.x, car.y)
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
        if self.respawn_frames[index] > 0:
            return
        if self.bomb_stop_frames[index] > 0:
            return
        if self.held_items[index] == "Étoile":
            self.star_frames[index] = 10 * FPS
            self.banana_slow_frames[index] = 0
            self.held_items[index] = None
            return
        
        if self.held_items[index] == "Carapace bleue":
            if len(self.car) < 2:
                return

            car = self.car[index]
            direction = pygame.Vector2(1, 0).rotate(car.angle)

            self.blue_shells.append({
                "position": pygame.Vector2(car.x, car.y) + direction * 24,
                "direction": direction,
                "target": 1 - index,
                "launch_frames": max(1, FPS // 8),
                "chase_frames": 2 * FPS,
            })
            self.held_items[index] = None
            return
        
        if self.held_items[index] == "Bombe":
            car = self.car[index]
            direction = pygame.Vector2(1, 0).rotate(car.angle)
            position = pygame.Vector2(car.x, car.y) - direction * 24
            lane = self.circuit.get_bridge_lane(
                position.x, position.y, car.bridge_lane
            )
            terrain = self.circuit.get_terrain_at(
                position.x, position.y, bridge_lane=lane
            )
            if terrain in (MUR, VIDE):
                return

            self.bombs.append((position, lane, round(1.2 * FPS)))
            self.held_items[index] = None
            return
        if self.held_items[index] == "Banane":
            car = self.car[index]
            direction = pygame.Vector2(1, 0).rotate(car.angle)
            position = pygame.Vector2(car.x, car.y) - direction * 18
            lane = self.circuit.get_bridge_lane(
                position.x, position.y, car.bridge_lane
            )
            terrain = self.circuit.get_terrain_at(
                position.x, position.y, bridge_lane=lane
            )
            if terrain in (MUR, VIDE):
                return

            rect = pygame.Rect(0, 0, 32, 32)
            rect.center = (round(position.x), round(position.y))
            self.bananas.append((rect, lane))
            self.held_items[index] = None
            return
        if self.held_items[index] != "Champignon":
            return

        self.held_items[index] = None
        car = self.car[index]
        car.speed = max(car.speed, 45.0)
        self.boost_frames[index] = max(self.boost_frames[index], 2 * FPS)
        self.boost_factors[index] = max(self.boost_factors[index], 1.5)


    def _update_blue_shells(self):
        """
        traite les carapaces
        """
        for shell in self.blue_shells[:]:
            if shell["launch_frames"] > 0:
                shell["position"] += shell["direction"] * (420 / FPS)
                shell["launch_frames"] -= 1
                continue

            target_index = shell["target"]
            target = self.car[target_index]
            if self.respawn_frames[target_index] > 0:
                continue

            offset = pygame.Vector2(target.x, target.y) - shell["position"]
            distance = offset.length()
            step = max(420 / FPS, distance / shell["chase_frames"])

            if distance <= step + 14:
                self.blue_shells.remove(shell)
                if self.star_frames[target_index] <= 0:
                    self.bomb_stop_frames[target_index] = 2 * FPS
                continue

            shell["direction"] = offset / distance
            shell["position"] += shell["direction"] * step
            shell["chase_frames"] -= 1


    def update(self, audio_handler=None) -> None:
        """
        Met à jour le modèle
        """
        if self.state != GameState.RACING or self.circuit is None:
            return
        if self.winner is not None:
            return
        self.blasts = [
            (position, frames - 1)
            for position, frames in self.blasts
            if frames > 1
        ]

        pending_bombs = []
        for position, lane, frames in self.bombs:
            if frames > 1:
                pending_bombs.append((position, lane, frames - 1))
                continue

            self.blasts.append((position, round(0.25 * FPS)))

            for target_index, target in enumerate(self.car):
                if self.respawn_frames[target_index] > 0 or self.star_frames[target_index] > 0:
                    continue

                target_position = pygame.Vector2(target.x, target.y)
                if (
                    target.bridge_lane == lane
                    and target_position.distance_to(position) <= 60
                ):
                    target.speed = 0.0
                    target.velocity.update(0, 0)
                    self.boost_frames[target_index] = 0
                    self.bomb_stop_frames[target_index] = 2 * FPS

        self.bombs = pending_bombs
        self._update_blue_shells()
        for index, car in enumerate(self.car):
            star_active = self.star_frames[index] > 0
            if star_active:
                self.star_frames[index] -= 1
            if self.respawn_frames[index] > 0:
                self.respawn_frames[index] -= 1
                remaining = self.respawn_frames[index]

                car.speed = 0.0
                car.velocity.update(0, 0)

                if remaining == self.return_duration:
                    self.respawn(index)

                continue
            if self.bomb_stop_frames[index] > 0:
                self.bomb_stop_frames[index] -= 1
                car.speed = 0.0
                car.velocity.update(0, 0)
                continue
            before = (int(car.x), int(car.y))
            banana_slowed = self.banana_slow_frames[index] > 0
            if banana_slowed:
                self.banana_slow_frames[index] -= 1
                speed_limit = MAX_SPEED * 0.10
                car.speed = max(-speed_limit, min(speed_limit, car.speed))
            if self.boost_frames[index] > 0:
                normal_speed = car.speed
                if car.speed > 0.0 and not banana_slowed:
                    car.speed *= self.boost_factors[index]
                self.boost_frames[index] -= 1
                try:
                    car.update_position()
                finally:
                    car.speed = normal_speed
            else:
                car.update_position()

            terrain = self.circuit.get_terrain_at(car.x, car.y, bridge_lane=car.bridge_lane)
            if terrain == VIDE:
                car.speed = 0.0
                car.velocity.update(0, 0)
                self.boost_frames[index] = 0
                self.respawn_frames[index] = (
                    self.fall_duration + self.return_duration
                )
                continue

            after = (int(car.x), int(car.y))
            for banana in self.bananas:
                rect, lane = banana
                if star_active:
                    break
                if lane == car.bridge_lane and (
                    rect.collidepoint(after) or rect.clipline(before, after)
                ):
                    car.speed *= 0.10
                    car.velocity *= 0.10
                    self.banana_slow_frames[index] = FPS
                    self.bananas.remove(banana)
                    break
            if self.held_items[index] is None:
                for item_box in self.item_boxes:
                    if not item_box.is_active:
                        continue

                    if item_box.rect.collidepoint(after) or item_box.rect.clipline(before, after):
                        item_box.is_active = False
                        item_box.respawn_player = index                    
                        self.held_items[index] = choices(
                        ("Champignon", "Banane", "Bombe", "Étoile", "Carapace bleue"),
                            weights=(35, 25, 20, 15, 10),
                                                    k=1,
                                                            )[0]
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

                for item_box in self.item_boxes:
                    item_box.is_active = True
                    item_box.respawn_player = None

                if self.completed_laps[index] >= self.circuit.laps:
                    self.winner = index + 1
                    break