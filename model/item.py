import random
import pygame
from controller.audio_controller import AudioController




class ItemBox:
    """Représente une boîte à objets avec une zone de collision et un état de disponibilité."""
    def __init__(self, x: float, y: float, size=32):
        """Centre la zone de collision en (x, y) et charge l'image de la boîte."""
        self.rect = pygame.Rect(x, y, size, size)
        self.rect.center = (int(x), int(y))   

        
        self.is_active = True   
        self.respawn_player = None        
        self.respawn_delay = 5000 

        
        image = pygame.image.load("assets/items/sprite_cube.png").convert_alpha()
        ratio = 38 / max(image.get_size())
        self.image_itembox = pygame.transform.smoothscale(
            image,
            (round(image.get_width() * ratio), round(image.get_height() * ratio)),
        )

    def collision(self, player, audio_controller=None) -> None:
        """Désactive la boîte, joue le bruitage si possible et fixe le délai de réapparition."""
        
        if not self.is_active:
            return

        
        self.is_active = False

         
        if audio_controller:
            audio_controller.play_sound("get_item")

        
        self.respawn_time = pygame.time.get_ticks() + self.respawn_delay

        

    def update(self) -> None:
        """ Vérifie si le délai est écoulé pour faire réapparaître le cube """
        
        if not self.is_active:
            current_time = pygame.time.get_ticks()
            if current_time >= self.respawn_time:
                
                self.is_active = True
    
    def draw(self, surface: pygame.Surface) -> None:
        """Dessine la boîte au centre de sa zone de collision si elle est active."""
        if self.is_active:
            sprite_rect = self.image_itembox.get_rect(center=self.rect.center)
            surface.blit(self.image_itembox, sprite_rect)