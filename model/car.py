import pygame
import math as m
import os
import constants as c
#from model.tire import Tire
from model.circuit import Circuit
from model.road_tile import RoadTile , TERRAIN_INSTANCES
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
        self.bridge_lane = None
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
        if self.speed > 0.0:
            brake_step = 2.0
            if self.drifting:
                brake_step *= 0.45

            self.speed = max(0.0, self.speed - brake_step)
            return

        reverse_acceleration = 1.5
        max_reverse_speed = 45.0
        self.speed = max(-max_reverse_speed, self.speed - reverse_acceleration)
    
    def turn_left(self) -> None:
        steering = c.CAR_ANGLE * self.kart_style.steering
        if self.drifting:
            steering *= 0.70
        self.angle -= steering

    def turn_right(self) -> None:
        steering = c.CAR_ANGLE * self.kart_style.steering
        if self.drifting:
            steering *= 0.70
        self.angle += steering
        
    def use_item(self) -> None:
        None

    def update_position(self) -> None:
        circuit = self.model.circuit
        terrain = TERRAIN_INSTANCES.get(
            circuit.get_terrain_at(self.x, self.y, bridge_lane=self.bridge_lane)
        )
        if terrain is None:
            self.velocity.update(0, 0)
            return

        angle = m.radians(self.angle)
        direction = pygame.Vector2(m.cos(angle), m.sin(angle))

        terrain_factor = terrain.traction * (1.0 - 0.25 * terrain.drift_friction)
        target_velocity = direction * (self.speed * terrain_factor)

        response = 0.015 + 0.40 * terrain.grip ** 2 * self.kart_style.grip
        if self.drifting:
            response *= 0.35
        self.velocity = self.velocity.lerp(target_velocity, response)

        displacement = self.velocity / c.FPS
        # Vérifie aussi les pixels intermédiaires des murets fins.
        steps = max(1, m.ceil(displacement.length()))
        start_x, start_y = self.x, self.y

        for step in range(1, steps + 1):
            fraction = step / steps
            next_x = start_x + displacement.x * fraction
            next_y = start_y + displacement.y * fraction
            lane = circuit.get_bridge_lane(next_x, next_y, self.bridge_lane)
            terrain = circuit.get_terrain_at(next_x, next_y, bridge_lane=lane)

            if terrain == c.MUR:
                recul = 10  # Pixels dans le repère du circuit.

                if displacement.length_squared() > 0:
                    direction_recul = -displacement.normalize()

                    for _ in range(recul):
                        back_x = self.x + direction_recul.x
                        back_y = self.y + direction_recul.y
                        back_lane = circuit.get_bridge_lane(
                            back_x, back_y, self.bridge_lane
                        )
                        back_terrain = circuit.get_terrain_at(
                            back_x, back_y, bridge_lane=back_lane
                        )

                        if back_terrain in (c.MUR, c.VIDE):
                            break

                        self.x, self.y = back_x, back_y
                        self.bridge_lane = back_lane

                self.speed = 0.0
                self.velocity.update(0, 0)
                return

            self.x, self.y = next_x, next_y
            self.bridge_lane = lane
            if terrain == c.VIDE:
                return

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