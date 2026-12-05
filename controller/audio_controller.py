from pathlib import Path

import pygame

from constants import GameState


MUSIC_DIR = Path(__file__).resolve().parents[1] / "assets" / "music"

MENU_TRACK = "musique_14s_boucle.mp3"
MENU_STATES = (GameState.MENU, GameState.TRACK_SELECT, GameState.KART_SELECT)

TRACK_MUSIC = {
    "Desert Canyon": "racing_music.mp3",
    "Test Track": "musique_46s_boucle.mp3",
    "Mushroom Valley": "musique_46s_boucle.mp3",
    "Frozen Valley": "musique_53s_boucle.mp3",
    "Village des Aurores": "musique_83s_fondu.mp3",
}


class AudioController:
    """Gère la musique de fond du menu et des circuits."""

    def __init__(self, model):
        """Garde une référence au modèle et mémorise la piste sélectionnée."""
        self.model = model
        self.current_track = None

    def update_music(self):
        """Change de musique quand le jeu passe du menu à la course ou inversement."""
        if pygame.mixer.get_init() is None:
            return

        state = self.model.state
        if state in MENU_STATES:
            track = MENU_TRACK
        elif state in (GameState.RACING, GameState.PAUSE):
            circuit = self.model.circuit
            track = TRACK_MUSIC.get(circuit.name) if circuit is not None else None
        else:
            track = None

        if track == self.current_track:
            return

        self.current_track = track
        pygame.mixer.music.stop()
        if track is None:
            return

        try:
            pygame.mixer.music.load(str(MUSIC_DIR / track))
            pygame.mixer.music.set_volume(0.35)
            pygame.mixer.music.play(-1)
        except (pygame.error, OSError) as exc:
            print(f"Impossible de jouer {track} : {exc}")

    def play_sound(self, sound_name):
        """Point d'entrée prévu pour les bruitages."""
        pass