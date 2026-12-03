import pygame
import math as m
import os
import constants as c
from model.circuit import Circuit
from model.road_tile import RoadTile
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from model.game_model import GameModel

#plus le frottement est grand, moins on avance
#plus la traction est grande, plus il est facile d'accélérer
def dx(traction,friction,angle,speed):
    angle = m.radians(angle)
    return traction*m.cos(angle)*speed*(1-friction)/c.FPS

def dy(traction,friction,angle,speed):
    angle = m.radians(angle)
    return traction*m.sin(angle)*speed*(1-friction)/c.FPS

class Car:
    """
    Représente une voiture d'un joueur
    
    Attributes
    ----------------
    x:float --> position selon l'axe des x (quelle colonne) de la voiture
    y:float --> position selon l'axe des y (quelle ligne) de la voiture
    speed:float --> la vitesse de la voiture
    angle:float --> l'angle que fait la voiture avec l'horizontal dans le sens trigonométrique
    sprite:pygame.Surface --> le visuel de la voiture
    """
    def __init__(self, start_col: int, start_row: int, start_angle: float, model: "GameModel"):
        """
        Initialisation de la voiture
        
        Parameters
        ----------------
        start_col:int --> la colonne de départ de la voiture
        start_row:int --> la ligne de départ de la voiture
        start_angle:float --> l'angle de départ en radians, angle de 0 lorsque la voiture est
                            alignée avec l'horizontale
        """
        self.x = start_col * c.TILE_SIZE + c.TILE_SIZE // 2
        self.y = start_row * c.TILE_SIZE + c.TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = start_angle
        self.sprite = self.build_sprite()
        self.model: "GameModel" = model

    def accelerate(self) -> None:
        """
        Met à jour la vitesse de la voiture après accélération 
        en appuyant sur la touche du clavier correspondante
        """
        self.speed += c.CAR_ACCELERATION if self.speed + c.CAR_ACCELERATION <= c.MAX_SPEED else 0#est positif
    #à faire : toutes les autres actions
    
    def decelerate(self) -> None :
        """
        Met à jour la vitesse de la voiture après décélération
        en appuyant sur la touche de clavier correspondante
        """
        self.speed -= c.CAR_ACCELERATION if self.speed - c.CAR_ACCELERATION > -c.MAX_SPEED else 0
    
    def turn_left(self) -> None :
        """
        Met à jour l'angle de la voiture quand le joueur tourne à gauche
        """
        self.angle += c.CAR_ANGLE
    
    def turn_right(self) -> None :
        """
        Met à jour l'angle de la voiture quand le joueur tourne à droite
        """
        self.angle -= c.CAR_ANGLE
        
    def use_item(self) -> None:
        None

    def update_position(self) -> None:
        """
        Met à jour la position de la voiture à partir de sa vitesse
        """
        
        circuit = self.model.circuit
        tile = circuit.get_tile_at_pixel(self.x, self.y)
        if tile is None or tile.terrain is None:
            return

        terrain = tile.terrain
        friction = terrain.drift_friction
        traction = terrain.traction
        drift = 1.0 - terrain.grip
        
        
        
        DX = dx(traction,friction,self.angle,self.speed)
        DY = dy(traction,friction,self.angle,self.speed)
        
        #plus le drift est grand, plus il est facile de déraper
        #on n'aligne plus le déplacement avec l'angle de la voiture, mais en fonction du drift :
        #si on tourne à gauche, on veut se déplacer comme si l'angle était plus vers la droite
        #si on tourne à droite, on veut se déplacer comme si l'angle était plus vers la gauche
        #à faire : ajouter une condition de vitesse de la voiture pour appliquer le drift
        turn_left = (DX>=0 and DY<=0) | (DY>=0 and DX<=0)
        turn_right = (DX>0 and DY>0) | (DX<0 and DY<0)
        angle=self.angle
        if self.speed >= 50:#à voir ce que ça donne et changer peut-être
            if turn_left :
                angle = (1-drift)*self.angle
            elif turn_right :
                angle = (1+drift)*self.angle
            
            self.x += dx(traction,friction,angle,self.speed)
            self.y += dy(traction,friction,angle,self.speed)
        else :
            self.x += DX
            self.y += DY
        
        if self.speed != 0:
            print(f"vitesse={self.speed:.2f} x={self.x:.2f} y={self.y:.2f}")

    def build_sprite(self) -> pygame.Surface:
        """
        Construit le visuel de la voiture
        
        Output
        ------------
        pygame.Surface --> Une surface de pygame représentant la voiture
        """
        #à faire : un joli visuel
        surf = pygame.Surface((c.CAR_WIDTH, c.CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, (255, 0, 0), (0, 0, c.CAR_WIDTH, c.CAR_HEIGHT), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """
        Oriente la voiture selon son angle (défini dans l'initialisation)
        
        Output
        ------------
        tuple:
            pygame.Surface --> surface pygame représentant la voiture orientée selon son angle
            pygame.Rect --> la place dans le damier du jeu que la voiture occupe
        """
        #à voir si la voiture est un rectangle ou pas
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return (rotated,rect)
