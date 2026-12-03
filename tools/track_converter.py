# Kart-Engine v2.3
"""Convertit une image de terrain en grille de tuiles."""

from pathlib import Path

import pygame

from constants import GRID_COLS, GRID_ROWS, TILE_SIZE


references = [
    (48, 48, 48),    # Route
    (0, 255, 0),     # Herbe
    (127, 51, 0),    # Mur
    (0, 255, 255),   # Glace
    (197, 139, 67),  # Terre
    (16, 16, 37),    # Vide
]
TERRAIN_NAMES = ("Route", "Herbe", "Mur", "Glace", "Terre", "Vide")


def convert_track(track: str | Path | pygame.Surface) -> list[list[int]]:
    """Associe à chaque tuile la couleur de référence la plus proche."""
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
                range(len(references)),
                key=lambda index: sum(
                    (channel - reference) ** 2
                    for channel, reference in zip(color, references[index])
                ),
            ))
        grid.append(terrain_row)
    return grid
