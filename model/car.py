import pygame
import math as m
import os
import constants as c
#from model.tire import Tire
from model.circuit import Circuit
from model.road_tile import RoadTile
from typing import TYPE_CHECKING
from model.kart_style import KART_STYLES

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
        self.drifting = False
        self.kart_style = KART_STYLES[2]
        self.velocity = pygame.Vector2()
        self.angle: float = start_angle
        self.sprite = self.build_sprite()
        self.model: "GameModel" = model

    def accelerate(self) -> None:
        """
        Met à jour la vitesse de la voiture après accélération 
        en appuyant sur la touche du clavier correspondante
        """
        step = c.CAR_ACCELERATION * self.kart_style.acceleration
        self.speed = min(c.MAX_SPEED, self.speed + step)
    #à faire : toutes les autres actions
    
    def decelerate(self) -> None:
        brake_step = 4.0
        if self.drifting:
            brake_step *= 0.45

        self.speed = max(0.0, self.speed - brake_step)
    
    def turn_left(self) -> None:
        self.angle -= c.CAR_ANGLE * self.kart_style.steering

    def turn_right(self) -> None:
        self.angle += c.CAR_ANGLE * self.kart_style.steering
        
    def use_item(self) -> None:
        None

    def update_position(self) -> None:
        tile = self.model.circuit.get_tile_at_pixel(self.x, self.y)
        if tile is None or tile.terrain is None:
            self.velocity.update(0, 0)
            return

        terrain = tile.terrain
        angle = m.radians(self.angle)
        direction = pygame.Vector2(m.cos(angle), m.sin(angle))

        terrain_factor = terrain.traction * (1.0 - 0.25 * terrain.drift_friction)
        target_velocity = direction * (self.speed * terrain_factor)

        # Sur la glace, la vitesse suit le volant plus lentement.
        response = 0.015 + 0.40 * terrain.grip ** 2 * self.kart_style.grip
        if self.drifting:
            response *= 0.35

        self.velocity = self.velocity.lerp(target_velocity, response)

        circuit = self.model.circuit
        next_x = self.x + self.velocity.x / c.FPS
        next_y = self.y + self.velocity.y / c.FPS
        next_tile = circuit.get_tile_at_pixel(next_x, next_y)

        if next_tile is not None and next_tile.road_type == 2:
            # Petit recul, seulement si le kart reste sur un terrain roulable.
            recoil = -self.velocity.normalize() * 3.0
            back_x = self.x + recoil.x
            back_y = self.y + recoil.y
            back_tile = circuit.get_tile_at_pixel(back_x, back_y)

            if (
                back_tile is not None
                and back_tile.terrain is not None
                and back_tile.road_type != 5
            ):
                self.x, self.y = back_x, back_y

            self.speed = 0.0
            self.velocity *= -0.20
            return

        self.x, self.y = next_x, next_y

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
        
        rotated = pygame.transform.rotate(self.sprite, -self.angle - 90)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return (rotated,rect)