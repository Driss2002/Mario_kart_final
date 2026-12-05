import os
from abc import ABC, abstractmethod

from constants import GameState
from model.kart_style import KART_STYLES


TRACKS_DIRECTORY = "assets/tracks"


def texture_path(track_path: str):
    """Renvoie la texture du circuit si elle existe, sinon l'image de la carte."""
    texture = os.path.splitext(track_path)[0] + "_texture.png"
    if os.path.exists(texture):
        return texture
    return track_path


def track_name(file_name: str):
    """Transforme un nom de fichier comme 01_test_track.png en Test track."""
    name = os.path.splitext(file_name)[0]
    number, _, rest = name.partition("_")
    if number.isdigit() and rest:
        name = rest
    return name.replace("_", " ").capitalize()


class Menu(ABC):
    """Définit les commandes communes aux menus du jeu."""

    title: str = ""

    def __init__(self, game_model, options: list[str]):
        """Enregistre le modèle et les options, puis sélectionne la première."""
        self.game_model = game_model
        self.options = options
        self.selected = 0

    def move(self, delta: int):
        """Déplace la sélection en rebouclant aux extrémités de la liste."""
        self.selected = (self.selected + delta) % len(self.options)

    @abstractmethod
    def select(self):
        """Valide l'option sélectionnée."""

    @abstractmethod
    def back(self):
        """Exécute l'action associée à la touche Échap."""

    def preview_path(self):
        """Indique qu'aucune image d'aperçu n'est prévue par défaut."""
        return None


class MainMenu(Menu):
    """Menu principal pour commencer une partie ou quitter le jeu."""

    title = "Jeu de course 2D"

    def __init__(self, game_model):
        """Crée le menu avec les options Jouer et Quitter."""
        super().__init__(game_model, ["Jouer", "Quitter"])

    def select(self):
        """Ouvre le choix du circuit ou quitte le jeu selon l'option choisie."""
        if self.selected == 0:
            self.game_model.change_state(GameState.TRACK_SELECT)
        else:
            self.game_model.change_state(GameState.QUIT)

    def back(self):
        """Quitte le jeu depuis le menu principal."""
        self.game_model.change_state(GameState.QUIT)


class TrackMenu(Menu):
    """Présente les circuits disponibles dans le dossier des cartes."""

    title = "Choix du circuit"

    def __init__(self, game_model):
        """Liste les circuits qui ont une image PNG et un fichier JSON associé."""
        names = sorted(
            name
            for name in os.listdir(TRACKS_DIRECTORY)
            if name.lower().endswith(".png")
            and os.path.isfile(
                os.path.join(
                    TRACKS_DIRECTORY,
                    os.path.splitext(name)[0] + ".json",
                )
            )
        )
        self.tracks = [os.path.join(TRACKS_DIRECTORY, n) for n in names]
        super().__init__(game_model, [track_name(n) for n in names])

    def select(self):
        """Ouvre le choix des karts pour le circuit sélectionné."""
        self.game_model.choose_karts(self)

    def back(self):
        """Revient au menu principal."""
        self.game_model.change_state(GameState.MENU)

    def preview_path(self):
        """Renvoie le chemin de l'image d'aperçu du circuit sélectionné."""
        return texture_path(self.tracks[self.selected])


class KartMenu(Menu):
    """Mémorise le circuit choisi et permet aux deux joueurs de choisir leur kart à tour de rôle."""

    def __init__(self, track_menu: TrackMenu):
        """Récupère le circuit sélectionné et commence par le joueur 1."""
        super().__init__(track_menu.game_model, [style.name for style in KART_STYLES])
        self.track_menu = track_menu
        self.track_path = track_menu.tracks[track_menu.selected]
        self.player_id = 1
        self.first_choice = 0

    @property
    def title(self):
        """Indique dans le titre quel joueur choisit son kart."""
        return f"Choix du kart — J{self.player_id}"

    def select(self):
        """Mémorise le premier choix et lance la course après le second."""
        if self.player_id == 1:
            self.first_choice = self.selected
            self.player_id = 2
            self.selected = 0
            return

        self.game_model.kart_choices = (self.first_choice, self.selected)
        self.game_model.load_circuit(self.track_path)

    def back(self):
        """Revient au choix du joueur 1 ou au menu des circuits."""
        if self.player_id == 2:
            self.player_id = 1
            self.selected = self.first_choice
        else:
            self.game_model.state = GameState.TRACK_SELECT
            self.game_model.menu = self.track_menu


class PauseMenu(Menu):
    """Menu qui permet de reprendre ou de quitter la course en cours."""

    title = "Pause"

    def __init__(self, game_model):
        """Prépare les options Reprendre et Menu principal."""
        super().__init__(game_model, ["Reprendre", "Menu principal"])

    def select(self):
        """Reprend la course ou revient au menu principal selon le choix."""
        if self.selected == 0:
            self.game_model.change_state(GameState.RACING)
        else:
            self.game_model.change_state(GameState.MENU)

    def back(self):
        """Reprend la course depuis le menu de pause."""
        self.game_model.change_state(GameState.RACING)