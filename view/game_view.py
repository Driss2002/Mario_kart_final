import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState, TERRAIN_REFERENCES
)
from tools.track_converter import TERRAIN_NAMES
from model.game_model import GameModel
from model.kart_style import draw_kart
from math import pi, sin
from constants import FPS
class GameView:

    def __init__(self, screen: pygame.Surface):
        """Prépare les surfaces et charge les images utilisées à l'écran."""
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.title_font = pygame.font.SysFont("Arial", 52, bold=True)
        self.hint_font = pygame.font.SysFont("Arial", 17)
        self._debug_overlay = None   # image de la carte des terrains (touche F1)
        self._debug_circuit = None
        mushroom = pygame.image.load("assets/items/mushroom.png").convert_alpha()
        self.mushroom_icon = pygame.transform.smoothscale(mushroom, (24, 24))
        banana = pygame.image.load("assets/items/banana.png").convert_alpha()
        self.banana_icon = pygame.transform.smoothscale(banana, (24, 24))
        self.banana_sprite = pygame.transform.smoothscale(banana, (40, 40))
        bomb = pygame.image.load("assets/items/bomb.png").convert_alpha()
        self.bomb_icon = pygame.transform.smoothscale(bomb, (24, 24))
        self.bomb_sprite = pygame.transform.smoothscale(bomb, (40, 40))
        star_sprite = pygame.image.load("assets/items/star.png").convert_alpha()
        self.star_icon = pygame.transform.smoothscale(star_sprite, (24, 24))
        shell_image = pygame.image.load(
            "assets/items/blue_shell.png"
        ).convert_alpha()

        width, height = shell_image.get_size()
        scale = 40 / max(width, height)
        self.blue_shell_sprite = pygame.transform.smoothscale(
            shell_image, (round(width * scale), round(height * scale))
        )
        self.blue_shell_icon = pygame.transform.smoothscale(
            self.blue_shell_sprite,
            (round(width * scale * 0.6), round(height * scale * 0.6)),
        )
        self._active_menu = None
        self._menu_opened_at = 0
        self._menu_images = {}
        self._selected_preview = None
        self._preview_changed_at = 0

    def draw(self, model: GameModel) -> None:
        """Affiche l'écran correspondant à l'état actuel du jeu."""
        self.screen.fill(COLOR_BG)

        if model.state == GameState.RACING:
            self._draw_racing_fitted(model)
        elif model.state == GameState.PAUSE and model.circuit is not None:
            self._draw_racing_fitted(model)

        if model.menu is not None:
            self._draw_menu(model)
        else:
            self._active_menu = None

        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Dessine le menu actif et l'aperçu du circuit ou du kart."""
        menu = model.menu
        state = model.state
        width, height = self.screen.get_size()
        now = pygame.time.get_ticks()

        if menu is not self._active_menu:
            self._active_menu = menu
            self._menu_opened_at = now
            self._selected_preview = None

        progress = min(1.0, (now - self._menu_opened_at) / 240)
        slide = round(24 * (1 - progress) ** 3)

        choosing_track = state == GameState.TRACK_SELECT
        paused = state == GameState.PAUSE

        if paused:
            veil = pygame.Surface((width, height), pygame.SRCALPHA)
            veil.fill((9, 12, 22, 185))
            self.screen.blit(veil, (0, 0))

            panel = pygame.Rect(0, 0, 420, 312)
            panel.center = (width // 2, height // 2 + slide)
            pygame.draw.rect(self.screen, (19, 25, 39), panel)
            pygame.draw.rect(self.screen, (71, 84, 108), panel, width=2)
            left, top = panel.left + 32, panel.top + 26
            button_width = panel.width - 64
        else:
            background_path = "assets/tracks/03_mushroom_valley_texture.png"
            background = self._menu_image(background_path, (width, height))
            if background is not None:
                self.screen.blit(background, background.get_rect(
                    center=(width // 2, height // 2)
                ))

            shade = pygame.Surface((width, height), pygame.SRCALPHA)
            shade.fill((9, 12, 22, 174 if choosing_track else 65))
            pygame.draw.rect(shade, (12, 17, 29, 238), (0, 0, 410, height))
            self.screen.blit(shade, (0, 0))

            left, top = 46 - slide, 94
            button_width = 318

        accent = (255, 204, 67)
        pygame.draw.rect(self.screen, accent, (left, top, 48, 4))

        title_text = "Choix du circuit" if choosing_track else menu.title
        title_font = self.font if choosing_track else self.title_font
        title = title_font.render(title_text, True, (247, 249, 255))
        if title.get_width() > button_width:
            scale = button_width / title.get_width()
            title = pygame.transform.smoothscale(
                title, (button_width, round(title.get_height() * scale))
            )
        title.set_alpha(round(255 * progress))
        self.screen.blit(title, (left, top + 18))

        first_button_y = top + (68 if choosing_track else 88)
        for index, option in enumerate(menu.options):
            button = pygame.Rect(
                left, first_button_y + index * 56, button_width, 44
            )
            selected = index == menu.selected
            fill = (41, 52, 74) if selected else (23, 31, 48)
            border = accent if selected else (69, 82, 105)

            pygame.draw.rect(self.screen, fill, button, border_radius=4)
            pygame.draw.rect(self.screen, border, button, width=1, border_radius=4)
            if selected:
                pygame.draw.rect(
                    self.screen, accent, (button.left, button.top, 4, button.height)
                )

            label = self.font.render(option, True, (247, 249, 255))
            self.screen.blit(label, label.get_rect(midleft=(button.left + 18, button.centery)))

        if choosing_track and menu.tracks:
            preview_path = menu.preview_path()
            if preview_path != self._selected_preview:
                self._selected_preview = preview_path
                self._preview_changed_at = now

            frame = pygame.Rect(438, 72, width - 484, height - 144)
            pygame.draw.rect(self.screen, (16, 22, 35), frame)
            pygame.draw.rect(self.screen, (88, 104, 130), frame, width=2)

            preview = self._menu_image(preview_path, frame.inflate(-22, -22).size)
            if preview is not None:
                fade = min(1.0, (now - self._preview_changed_at) / 180)
                preview.set_alpha(round(255 * fade))
                self.screen.blit(preview, preview.get_rect(center=frame.center))
        if state == GameState.KART_SELECT:
            frame = pygame.Rect(438, 72, width - 484, height - 144)
            pygame.draw.rect(self.screen, (16, 22, 35), frame)
            sprite = draw_kart(menu.selected, menu.player_id)
            preview = pygame.transform.smoothscale(sprite, (110, 200))
            self.screen.blit(preview, preview.get_rect(center=frame.center))
        hint = self.hint_font.render(
            "↑ ↓ Choisir  /  Entrée Valider  /  Échap Retour",
            True,
            (191, 201, 219),
        )
        hint_y = panel.bottom - 34 if paused else height - 48
        self.screen.blit(hint, (left, hint_y))

    def _menu_image(self, path, size):
        """Charge et redimensionne une image de menu en gardant ses proportions."""
        key = (path, size)
        if key not in self._menu_images:
            try:
                image = pygame.image.load(path).convert()
            except (OSError, pygame.error):
                self._menu_images[key] = None
            else:
                bounds = pygame.Rect((0, 0), size)
                fitted_size = image.get_rect().fit(bounds).size
                self._menu_images[key] = pygame.transform.smoothscale(
                    image, fitted_size
                )
        return self._menu_images[key]

    def _draw_racing_fitted(self, model: GameModel) -> None:
        """Ajuste l'image de la course à la taille de l'écran."""
        circuit = model.circuit
        if circuit is None:
            return

        display = self.screen
        scene_size = (circuit.pixel_width(), circuit.pixel_height())

        if getattr(self, "_race_surface", None) is None or (
            self._race_surface.get_size() != scene_size
        ):
            self._race_surface = pygame.Surface(scene_size).convert()

        self.screen = self._race_surface
        try:
            self._draw_racing(model)
        finally:
            self.screen = display

        source_width, source_height = circuit.source_size
        window_width, window_height = display.get_size()
        scale = min(window_width / source_width, window_height / source_height)
        target_size = (
            round(source_width * scale),
            round(source_height * scale),
        )

        scene = pygame.transform.smoothscale(self._race_surface, target_size)
        display.blit(scene, scene.get_rect(center=display.get_rect().center))


    def _blit_star_kart(self, sprite, rect, frames):
        """Dessine le kart avec un liseré coloré tant que l'étoile est active."""
        if frames <= 0:
            self.screen.blit(sprite, rect)
            return

        colors = (
            (255, 210, 70),
            (255, 115, 195),
            (100, 220, 255),
            (185, 140, 255),
        )
        color = colors[(frames // 5) % len(colors)]

        
        silhouette = sprite.copy()
        silhouette.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
        silhouette.fill((*color, 0), special_flags=pygame.BLEND_RGBA_ADD)

        
        silhouette.set_alpha(35)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            self.screen.blit(silhouette, rect.move(dx, dy))

        
        self.screen.blit(sprite, rect)
        silhouette.set_alpha(55 + 12 * (frames % 5))
        self.screen.blit(silhouette, rect)

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine le circuit, les objets, les karts et les informations de course."""
        circuit = model.circuit
        if circuit is None:
            return
        if model.circuit_texture is None:
            for row in circuit.grid:
                for tile in row:
                    self.screen.blit(
                        tile.get_sprite(), (tile.col * TILE_SIZE, tile.row * TILE_SIZE)
                    )
        else:
            self.screen.blit(model.circuit_texture, (0, 0))
        self._draw_blocks(circuit)

        for item_box in model.item_boxes:
            item_box.draw(self.screen)

        for rect, _ in model.bananas:
            sprite_rect = self.banana_sprite.get_rect(center=rect.center)
            self.screen.blit(self.banana_sprite, sprite_rect)

        for position, _, _ in model.bombs:
            center = (round(position.x), round(position.y))
            rect = self.bomb_sprite.get_rect(center=center)
            self.screen.blit(self.bomb_sprite, rect)

        for position, frames in model.blasts:
            center = (round(position.x), round(position.y))
            radius = min(60, 16 + (15 - frames) * 4)
            pygame.draw.circle(self.screen, (255, 131, 30), center, radius, 5)
            pygame.draw.circle(self.screen, (255, 233, 124), center, radius - 5, 3)

        if model.debug_terrain:
            self._draw_terrain_debug(circuit)

        bridge = None
        if circuit.name == "Frozen Valley":
            if getattr(self, "_bridge_overlay", None) is None:
                overlay = pygame.image.load(
                    "assets/tracks/05_frozen_valley_bridge_overlay.png"
                ).convert_alpha()
                self._bridge_overlay = pygame.transform.smoothscale(
                    overlay, (circuit.pixel_width(), circuit.pixel_height())
                )
            bridge = self._bridge_overlay

        visible_karts = []
        for index, car in enumerate(model.car):
            sprite, rect = car.get_rotated_sprite()
            remaining = model.respawn_frames[index]

            if remaining > model.return_duration:
                progress = 1 - (
                    (remaining - model.return_duration) / model.fall_duration
                )
                sprite = pygame.transform.rotozoom(
                    sprite, 120 * progress, 1 - 0.75 * progress
                )
                sprite.set_alpha(round(255 * (1 - progress)))
                rect = sprite.get_rect(center=rect.center)

            elif remaining > 0:
                progress = 1 - remaining / model.return_duration
                sprite = sprite.copy()
                sprite.set_alpha(round(255 * progress))
                rect = rect.move(0, -round(18 * (1 - progress)))
            hit_frames = model.bomb_stop_frames[index]
            if hit_frames > 0:
                elapsed = (2 * FPS - hit_frames) / FPS
                progress = min(1.0, elapsed / 0.45)

                if progress < 1.0:
                    tilt = 22 * sin(4 * pi * progress) * (1 - progress)
                    lift = round(8 * sin(pi * progress))

                    sprite = pygame.transform.rotozoom(sprite, tilt, 1.0)
                    rect = sprite.get_rect(
                        center=(rect.centerx, rect.centery - lift))
            
                  
            star_frames = model.star_frames[index]
            if bridge is not None and car.bridge_lane == "lower":
                self._blit_star_kart(sprite, rect, star_frames)
            else:
                visible_karts.append((sprite, rect, star_frames))

        if bridge is not None:
            self.screen.blit(bridge, (0, 0))

        for sprite, rect, star_frames in visible_karts:
            self._blit_star_kart(sprite, rect, star_frames)


        for shell in model.blue_shells:
            angle = pygame.Vector2(1, 0).angle_to(shell["direction"])
            sprite = pygame.transform.rotate(self.blue_shell_sprite, -angle)
            x, y = shell["position"]
            rect = sprite.get_rect(center=(round(x), round(y)))
            self.screen.blit(sprite, rect)

        if circuit.name == "Village des Aurores":
            if getattr(self, "_igloo_overlay", None) is None:
                overlay = pygame.image.load(
                    "assets/tracks/06_village_des_aurores_occlusion.png"
                ).convert_alpha()
                self._igloo_overlay = pygame.transform.smoothscale(
                    overlay, (circuit.pixel_width(), circuit.pixel_height())
                )
            self.screen.blit(self._igloo_overlay, (0, 0))

        if model.debug_terrain:
            for car in model.car:
                _, rect = car.get_rotated_sprite()
                terrain = circuit.get_terrain_at(
                    car.x, car.y, bridge_lane=car.bridge_lane
                )
                label = self.hint_font.render(
                    TERRAIN_NAMES[terrain], True, (255, 255, 255), (0, 0, 0)
                )
                self.screen.blit(
                    label, (rect.centerx - label.get_width() // 2, rect.top - 22)
                )

        for index, laps in enumerate(model.completed_laps):
            label = self.font.render(
                f"J{index + 1} - Tours : {laps}/{circuit.laps}",
                True,
                COLOR_TEXT,
            )
            box = label.get_rect(topleft=(16 + 220 * index, 16)).inflate(16, 10)
            pygame.draw.rect(self.screen, COLOR_BG, box, border_radius=6)
            self.screen.blit(label, label.get_rect(center=box.center))
            item = model.held_items[index]
            icons = {
                "Champignon": self.mushroom_icon,
                "Banane": self.banana_icon,                
                "Bombe": self.bomb_icon,
                "Étoile": self.star_icon,
                "Carapace bleue": self.blue_shell_icon,
            }
            icon = icons.get(item)

            if icon is not None:
                icon_rect = icon.get_rect(
                    topleft=(box.left + 5, box.bottom + 5)
                )
                pygame.draw.rect(self.screen, COLOR_BG, icon_rect.inflate(8, 4))
                self.screen.blit(icon, icon_rect)

            

        if model.winner is not None:
            label = self.font.render(
                f"Joueur {model.winner} gagne ! Échap pour le menu pause",
                True,
                COLOR_TEXT,
            )
            box = label.get_rect(center=self.screen.get_rect().center).inflate(36, 24)
            pygame.draw.rect(self.screen, COLOR_BG, box, border_radius=8)
            self.screen.blit(label, label.get_rect(center=box.center))


    def _draw_terrain_debug(self, circuit):
        """Dessine la carte des terrains en couleurs vives semi-transparentes (touche F1)."""
        if self._debug_overlay is None or self._debug_circuit is not circuit:
            
            couleurs = [bytes(debug) + bytes([110]) for (nom, ref, debug) in TERRAIN_REFERENCES]
            donnees = bytearray()
            for ligne in circuit.terrain_map:
                for terrain in ligne:
                    donnees += couleurs[terrain]
            taille = (len(circuit.terrain_map[0]), len(circuit.terrain_map))
            self._debug_overlay = pygame.image.frombuffer(bytes(donnees), taille, "RGBA")
            self._debug_circuit = circuit
        self.screen.blit(self._debug_overlay, (0, 0))

    def _area_to_rect(self, circuit, area):
        """Convertit les coordonnées de la carte en rectangle à afficher."""
        left, top = circuit.project_point(*area[:2])
        right, bottom = circuit.project_point(*area[2:])
        return pygame.Rect(left, top, right - left + 1, bottom - top + 1)

    def _draw_finish_line(self, circuit):
        """Dessine le damier de la ligne d'arrivée."""
        if circuit.finish_area is None:
            return

        if circuit.name == "Mushroom Valley":
            return

        rect = self._area_to_rect(circuit, circuit.finish_area)
        vertical = rect.height > rect.width
        length = rect.height if vertical else rect.width
        thickness = rect.width if vertical else rect.height

       
        rows = 2
        columns = max(4, round(length / max(1, thickness / rows)))
        pattern = pygame.Surface((length, thickness))

        for row in range(rows):
            top = row * thickness // rows
            bottom = (row + 1) * thickness // rows
            for col in range(columns):
                left = col * length // columns
                right = (col + 1) * length // columns
                color = (245, 245, 238) if (row + col) % 2 == 0 else (22, 23, 28)
                pygame.draw.rect(
                    pattern, color, (left, top, right - left, bottom - top)
                )

        if vertical:
            pattern = pygame.transform.rotate(pattern, 90)

        self.screen.blit(pattern, rect.topleft)

    def _draw_flag(self, x, y, number):
        """Dessine un drapeau avec le numéro du checkpoint."""
        pygame.draw.ellipse(self.screen, (36, 34, 39), (x - 6, y - 3, 12, 6))

        banner = [
            (x + 1, y - 34),
            (x + 35, y - 34),
            (x + 28, y - 22),
            (x + 35, y - 10),
            (x + 1, y - 10),
        ]
        pygame.draw.polygon(self.screen, (255, 216, 47), banner)
        pygame.draw.polygon(self.screen, (99, 72, 18), banner, 2)
        pygame.draw.line(
            self.screen, (255, 246, 145),
            (x + 4, y - 31), (x + 29, y - 31), 2
        )
        pygame.draw.line(self.screen, (245, 236, 220), (x, y), (x, y - 35), 3)

        label = self.hint_font.render(str(number), True, (47, 25, 16))
        self.screen.blit(label, label.get_rect(center=(x + 14, y - 22)))

    def _draw_checkpoints(self, circuit):
        """Affiche les repères visuels des checkpoints du circuit."""
        for checkpoint in circuit.checkpoint_areas:
            if "line" in checkpoint:
                start, end = [
                    circuit.project_point(*point) for point in checkpoint["line"]
                ]
            else:
                rect = self._area_to_rect(circuit, checkpoint["area"])
                if rect.height >= rect.width:
                    start = (rect.centerx, rect.top)
                    end = (rect.centerx, rect.bottom - 1)
                else:
                    start = (rect.left, rect.centery)
                    end = (rect.right - 1, rect.centery)

            left = min(start[0], end[0]) - 6
            top = min(start[1], end[1]) - 6
            width = abs(end[0] - start[0]) + 13
            height = abs(end[1] - start[1]) + 13
            strip = pygame.Surface((width, height), pygame.SRCALPHA)

            pygame.draw.line(
                strip,
                (255, 218, 48, 105),
                (start[0] - left, start[1] - top),
                (end[0] - left, end[1] - top),
                9,
            )
            self.screen.blit(strip, (left, top))
            for x, y in (start, end):
                self._draw_flag(x, y, checkpoint["id"])

    def _draw_boosts(self, circuit):
        """Dessine les chevrons jaunes dans les zones de boost."""
        if not hasattr(self, "_boost_glow"):
            size = (64, 40)
            self._boost_glow = pygame.Surface(size, pygame.SRCALPHA)
            chevrons = []

            for x in (9, 24, 39):
                chevrons.append([
                    (x, 9), (x + 8, 9), (x + 18, 20),
                    (x + 8, 31), (x, 31), (x + 10, 20),
                ])

            # Du halo extérieur au cœur jaune du chevron.
            for width, alpha in ((10, 24), (7, 42), (4, 78)):
                halo = pygame.Surface(size, pygame.SRCALPHA)
                for points in chevrons:
                    pygame.draw.lines(
                        halo, (255, 178, 15, alpha), True, points, width
                    )
                self._boost_glow.blit(halo, (0, 0))

            for points in chevrons:
                pygame.draw.polygon(self._boost_glow, (255, 211, 38), points)
                pygame.draw.polygon(self._boost_glow, (255, 248, 154), points, 1)

            self._boost_rotations = {}

        for boost in circuit.boost_areas:
            if boost.get("baked"):
                continue

            angle = boost.get("angle", 0)
            if angle not in self._boost_rotations:
                self._boost_rotations[angle] = pygame.transform.rotozoom(
                    self._boost_glow, -angle, 0.85
                )

            sprite = self._boost_rotations[angle]
            rect = self._area_to_rect(circuit, boost["area"])
            self.screen.blit(sprite, sprite.get_rect(center=rect.center))

    def _draw_blocks(self, circuit):
        """Affiche les blocs visibles du circuit."""

        self._draw_finish_line(circuit)
        self._draw_checkpoints(circuit)
        self._draw_boosts(circuit)
        self._draw_special_blocks(circuit)

    def _draw_special_blocks(self, circuit):
        """Dessine les blocs à effet spécial."""

        styles = {
            "direction_lock": ((40, 120, 220), "↔"),
            "brake_lock": ((210, 50, 50), "B"),
            "engine_cut": ((140, 65, 200), "M"),
            "reset": ((35, 160, 85), "R")
        }

        for special in circuit.special_areas:

            rect = self._area_to_rect(circuit, special["area"])
            color, symbol = styles[special["effect"]]

            pygame.draw.rect(
                self.screen, color, rect,
                border_radius=4
            )

            pygame.draw.rect(
                self.screen, (255, 255, 255),
                rect, 2, border_radius=4
            )

            label = self.font.render(
                symbol, True, (255, 255, 255)
            )

            self.screen.blit(
                label,
                label.get_rect(center=rect.center)
            )
