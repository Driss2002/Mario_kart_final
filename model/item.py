import random
import pygame
from controller.audio_controller import AudioController


class ItemBox:
    
    """
    Représente les items
    
    Attributs
    --------------
    is_active:bool --> si True, l'item est effectif
    rect:pygame.Rect --> la surface de l'item
    respawn_player:None --> détermine si l'item est présent ou non sur le circuit
    respawn_delay:int --> Temps d'attente avant la réapparition de l'item après consommation (en ms)
    """
    
    def __init__(self, x: float, y: float, size=32):
        """
        Initie une instance de la classe
        
        Parameters
        -----------
        x:float --> l'abscisse de l'item
        y:float --> l'ordonnée de l'item
        size:int --> la taille en pixels de l'item (carré)
        """
        # Hitbox et positionnement (On initialise la zone géométrique puis on centre le rectangle aux coordonnées (x, y))
        self.rect = pygame.Rect(x, y, size, size)
        self.rect.center = (int(x), int(y))   

        # Gestion de l'état du cube
        self.is_active = True   
        self.respawn_player = None        # Définit sa présence ou non sur le circuit
        self.respawn_delay = 5000 # Temps d'attente avant la réapparition (en ms)

        # Chargement du sprite de l'item box et redimensionnement (convert_alpha() optimise le rendu avec transparence dans Pygame)
        image = pygame.image.load("assets/items/sprite_cube.png").convert_alpha()
        ratio = 38 / max(image.get_size())
        self.image_itembox = pygame.transform.smoothscale(
            image,
            (round(image.get_width() * ratio), round(image.get_height() * ratio)),
        )

    def collision(self, player:int, audio_controller=None) -> None:
        """ 
        Gère la collision du kart avec l'item
        
        Parameters
        -----------------
        player:int --> l'indice du joueur qui touche l'item
        audio_controller:None --> ignored
        """
        # Cube déjà récupéré
        if not self.is_active:
            return

        # Désactivation du cube 
        self.is_active = False

        # Lecture du son 
        if audio_controller:
            audio_controller.play_sound("get_item")

        # Temps avant la réapparition
        self.respawn_time = pygame.time.get_ticks() + self.respawn_delay

        # Rajouter la transmission de l'item au joueur après une sélection aléatoire

    def update(self) -> None:
        """ Vérifie si le délai est écoulé pour faire réapparaître le cube """
        # On vérifie si le cube est bien désactivé et si le temps nécessaire est écoulé
        if not self.is_active:
            current_time = pygame.time.get_ticks()
            if current_time >= self.respawn_time:
                # Réactivation du cube
                self.is_active = True
    
    def draw(self, surface: pygame.Surface) -> None:
        """
        Dessine l'item
        
        Parameters
        -----------------
        surface:surface.pygame --> la surface pygame à dessiner
        """
        if self.is_active:
            sprite_rect = self.image_itembox.get_rect(center=self.rect.center)
            surface.blit(self.image_itembox, sprite_rect)