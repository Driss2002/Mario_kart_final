import sys

import pygame

import constants as c
from controller.audio_controller import AudioController
from controller.input_handler import InputHandler
from model.game_model import GameModel
from view.game_view import GameView


UP_KEYS = (pygame.K_UP,)
DOWN_KEYS = (pygame.K_DOWN,)


class GameController:
    """Relie les commandes des joueurs, le modèle, l'affichage et l'audio."""

    def __init__(self):
        """Ouvre la fenêtre et prépare le jeu et les commandes des deux joueurs."""
        self.screen = pygame.display.set_mode(
            (c.WINDOW_WIDTH, c.WINDOW_HEIGHT),
            pygame.SCALED | pygame.RESIZABLE,
        )
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handlers = [
            InputHandler(keybinds) for keybinds in self.model.keybinds
        ]
        self.audio_handler = AudioController(self.model)
        self.running = True

    def apply_input(self, car, player_input) -> None:
        """Applique au kart les commandes actives pendant cette image.

        Le dérapage s'active si le joueur freine, braque d'un seul côté
        et roule à une vitesse d'au moins 35.
        """
        braking = player_input.get("decelerate", False)
        left = player_input.get("left", False)
        right = player_input.get("right", False)

        car.drifting = braking and (left != right) and car.speed >= 35.0

        if braking:
            car.decelerate()
        elif player_input.get("accelerate"):
            car.accelerate()
        else:
            car.speed *= 1.0 - car.kart_style.air_drag / c.FPS

        if player_input.get("left"):
            car.turn_left()
        elif player_input.get("right"):
            car.turn_right()

        if player_input.get("item"):
            car.use_item()

    def handle_events(self) -> None:
        """Lit les événements Pygame de fermeture de fenêtre et d'appui sur une touche."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                print("Touche reçue :", pygame.key.name(event.key), flush=True)
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """Traite un appui sur une touche selon l'écran actif."""
        if self.model.state == c.GameState.RACING:
            if key == pygame.K_SPACE:
                self.model.use_held_item(0)
                return
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.model.use_held_item(1)
                return

        if self.model.menu is not None:
            self.handle_menu_key(self.model.menu, key)
        elif self.model.state == c.GameState.RACING and key == pygame.K_ESCAPE:
            self.model.change_state(c.GameState.PAUSE)
        elif self.model.state == c.GameState.RACING:
            if key == pygame.K_F1:
                self.model.debug_terrain = not self.model.debug_terrain
            elif key == pygame.K_r:
                self.model.respawn(0)
            elif key == pygame.K_BACKSPACE:
                self.model.respawn(1)
        elif key == pygame.K_SPACE:
            self.model.use_held_item(0)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.model.use_held_item(1)

    def handle_menu(self) -> None:
        """Lit l'état du clavier si un menu est ouvert."""
        key = pygame.key.get_pressed()
        menu = self.model.menu
        if menu is not None:
            self.handle_menu_key(menu, key)

    def handle_menu_key(self, menu, key: int) -> None:
        """Déplace la sélection du menu, valide le choix ou revient en arrière."""
        if key in (pygame.K_UP, pygame.K_KP8, pygame.K_z):
            menu.move(-1)
        elif key in (pygame.K_DOWN, pygame.K_KP2, pygame.K_s):
            menu.move(1)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            menu.select()
        elif key == pygame.K_ESCAPE:
            menu.back()

    def music(self):
        """Demande au contrôleur audio de mettre à jour la musique."""
        self.audio_handler.update_music()

    def quit(self) -> None:
        """Arrête la boucle de jeu et ferme Pygame."""
        self.running = False
        pygame.quit()
        sys.exit()

    def render(self) -> None:
        """Demande à la vue d'afficher l'état actuel du jeu."""
        self.view.draw(self.model)

    def run(self) -> None:
        """Lit les entrées, met à jour le jeu et règle la cadence d'affichage."""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.music()
            self.clock.tick(c.FPS)

    def update(self) -> None:
        """Applique les commandes autorisées et fait avancer le modèle.

        Les effets des blocs peuvent bloquer l'accélération, le freinage
        ou la direction avant que les commandes soient appliquées au kart.
        """
        if self.model.state == c.GameState.RACING and self.model.winner is None:
            for index, (car, handler) in enumerate(
                zip(self.model.car, self.input_handlers)
            ):
                player_input = handler.get_inputs()
                effects = self.model.special_effects[index]

                if "engine_cut" in effects:
                    player_input["accelerate"] = False
                if "brake_lock" in effects:
                    player_input["decelerate"] = False
                if "direction_lock" in effects:
                    player_input["left"] = False
                    player_input["right"] = False

                self.apply_input(car, player_input)

        if self.model.state == c.GameState.QUIT:
            self.quit()

        self.model.update(self.audio_handler)