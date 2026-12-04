
"""Convertit une image de terrain en grille de tuiles."""

from pathlib import Path
from constants import GRID_COLS, GRID_ROWS, TILE_SIZE, TERRAIN_REFERENCES, VIDE
import pygame

from constants import GRID_COLS, GRID_ROWS, TILE_SIZE


# Couleurs de référence de tous les types (définis dans constants.py)
references = [couleur for (_,couleur,_) in TERRAIN_REFERENCES]
TERRAIN_NAMES = tuple(nom for (nom,_,_) in TERRAIN_REFERENCES)
# La grille de tuiles (physique actuelle) ne connaît que les 6 premiers types
NB_TYPES_TUILES = VIDE + 1

def convert_track_pixels(image: pygame.Surface, size=(GRID_COLS * TILE_SIZE, GRID_ROWS * TILE_SIZE)) -> list[list[tuple[int,int,int]]]:
    """
    convertie une surface pygame en une grille de couleur
    
    Parameters
    ----------------
    image:pygame.Surface --> la surface à convertir
    size:tuple[int,int] --> la taille de la grille à renvoyer
    
    Output
    ----------------
    list[list[tuple[int,int,int]]] --> une grille de taille size dont chaque case contient une case 
                                    correspondant à une couleur rgb
    """
    image = pygame.transform.scale(image, size)
    largeur, hauteur = size
    cache = {}#{couleur:indice}, pour ne calculer chaque couleur qu'une fois
    carte = []
    for y in range(hauteur):
        ligne = bytearray(largeur)
        for x in range(largeur):
            couleur = tuple(image.get_at((x, y)))[:3]
            if couleur not in cache:
                cache[couleur] = min(
                    range(len(references)),
                    key=lambda i: sum((a - b) ** 2 for a, b in zip(couleur, references[i])),
                )
            ligne[x] = cache[couleur]
        carte.append(bytes(ligne))
    return carte


def convert_track(track: str | Path | pygame.Surface) -> list[list[int]]:
    """
    Associe à chaque tuile la couleur de référence la plus proche.
    
    Parameters
    ----------------
    track:str | Path | pygame.Surface --> le nom du circuit, le chemin vers l'image représentant le circuit,
                                        ou la surface pygame représentant le circuit
    
    Output
    ----------------
    list[list[int]] --> une grille de la taille du circuit, contenant l'indice de la couleur de
                        réference la plus proche de la couleur de chaque case
    """
    image = track if isinstance(track, pygame.Surface) else pygame.image.load(track)
    resized = pygame.transform.smoothscale(
        image, (GRID_COLS * TILE_SIZE, GRID_ROWS * TILE_SIZE)
    )
    grid = []
    for row in range(GRID_ROWS):
        terrain_row = []
        for col in range(GRID_COLS):
            area = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            color = pygame.transform.average_color(resized, area)[:3]
            terrain_row.append(min(
                range(NB_TYPES_TUILES),
                key=lambda index: sum(
                    (channel - reference) ** 2
                    for channel, reference in zip(color, references[index])
                ),
            ))
        grid.append(terrain_row)
    return grid
