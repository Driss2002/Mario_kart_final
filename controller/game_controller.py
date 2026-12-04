import pygame
import sys
import constants as c
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler
from controller.audio_controller import AudioController


UP_KEYS = (pygame.K_UP,)
DOWN_KEYS = (pygame.K_DOWN,)

class GameController:
    """
    Représente le contrôle des voitures
    
    Attributes
    -----------------
    screen:pygame.Surface--> la fenêtre du jeu
    clock:pygame.Clock--> l'horloge du jeu
    model:GameModel --> le modèle de la partie
    view:GameView --> le visuel de la partie
    input_handler:InputHandler --> manière de répondre à une touche du clavier pressée
    audio_handler:AudioController --> gère l'audio de la partie
    running:Bool --> définie si le jeu est en cours
    """

    def __init__(self):
        """
        Initialise une instance de la classe
        """
        
        self.screen = pygame.display.set_mode((c.WINDOW_WIDTH, c.WINDOW_HEIGHT), pygame.SCALED | pygame.RESIZABLE)#SCALED : l'image s'adapte à la taille de la fenêtre
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handlers = [InputHandler(keybinds) for keybinds in self.model.keybinds]#gestion des touches pour chaque joueur
        self.audio_handler = AudioController(self.model)
        self.running = True

    def apply_input(self, car, player_input) -> None:
        """
        Applique à la voiture l'action d'une touche d'un joueur
        
        Parameters
        --------------------
        car:GameModel.car --> la voiture d'un joueur
        player_input:dict[str:bool] --> dictionnaire contenant un masque booléen pour chaque action, 
                                    la seule à True étant celle corresponant à la touche pressée
        """
        #items ? autres ?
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
      
        # elif "full_screen" in player_input and player_input["full_screen"]:
        #     try:
        #         pygame.display.toggle_fullscreen()
        #     except pygame.error:
        #         print("Plein écran non disponible")  #pour handle si pas possible de passer en plein écran sans faire crash le jeu
     

    def handle_events(self) -> None:
        """
        Défini la réponse à un pygame.event.Event, comme quit, keydown, mousemotion, etc.
        
        Output
        --------------
        None
        """
        for event in pygame.event.get():#event est un pygame.event.Event
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                print("Touche reçue :", pygame.key.name(event.key), flush=True)
                self.handle_keydown(event.key)


    def handle_keydown(self, key: int) -> None:
        """
        Défini la réponse lorsqu'une touche reste pressée longtemps
        
        Parameters
        ----------------
        key:int --> la touche qui reste pressée
            
        Output
        ----------------
        None
        """ 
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
            if key == pygame.K_F1:   # débogage : afficher / cacher la carte des terrains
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
        """
        gère les touches pressées lorsquon se trouve dans le menu
        """
        
        key = pygame.key.get_pressed()
        menu = self.model.menu
        if menu is not None:#si on a bien un menu
            self.handle_menu_key(menu, key)

    def handle_menu_key(self, menu, key: int) -> None:
        """
        Met en action la touche du menu qui est pressée
        
        Parameters
        ------------------
        key:int --> la touche du menu pressée
            
        Output
        ------------------
        None
        """
    def handle_menu_key(self, menu, key: int) -> None:
        if key in (pygame.K_UP, pygame.K_KP8, pygame.K_z):
            menu.move(-1)
        elif key in (pygame.K_DOWN, pygame.K_KP2, pygame.K_s):
            menu.move(1)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            menu.select()
        elif key == pygame.K_ESCAPE:
            menu.back()
            
    def music(self):
         self.audio_handler.update_music()
                    
    def quit(self) -> None:
        """
        Quitte le jeu
        """
        self.running = False
        pygame.quit()
        sys.exit()

    def render(self) -> None:
        """
        Dessine le modèle
        """
        self.view.draw(self.model)

    def run(self) -> None:
        """
        Met à jour le jeu en appliquant les actions prises depuis les touches du clavier
        
        Output
        -----------------
        None
        """
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.music()
            self.clock.tick(c.FPS)
    
    def update(self) -> None:
        """
        Met à jour les attributs de la voiture en fonction des touches pressées
        """
        #si dans une partie
        if self.model.state == c.GameState.RACING and self.model.winner is None:
            for index, (car, handler) in enumerate(zip(self.model.car, self.input_handlers)):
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
        
        
        #si in quitte
        if self.model.state == c.GameState.QUIT:
            self.quit()

        self.model.update(self.audio_handler)#met à jour le jeu