

from abc import ABC, abstractmethod


class Block(ABC):
    """Classe abstraite des blocs du circuit."""

    @abstractmethod
    def get_type(self) -> str:
        """Retourne le type du bloc."""
        pass


class Checkpoint(Block):
    """Point de passage identifié du circuit."""

    def __init__(self, checkpoint_id: int):
        "Initie une instance de la classe\n\nParameters\n----------------\ncheckpoint_id:int --> l'indice du chackpoint"
        self.checkpoint_id = checkpoint_id

    def get_type(self) -> str:
        return "checkpoint"


class FinishLine(Block):
    """Ligne de départ et d'arrivée."""

    def get_type(self) -> str:
        return "finish"


class Spawn(Block):
    """Position de départ d'un joueur."""

    def __init__(self, player_id: int, angle: float = 0.0):
        "Initie une instance de la classe\n\nParameters\n----------------\nplayer_id:int --> l'indice de la voiture (le joueur)\nangle:float --> l'angle de la voiture"
        self.player_id = player_id
        self.angle = angle

    def get_type(self) -> str:
        return "spawn"


class Boost(Block):
    """Bloc permettant d'augmenter la vitesse."""

    def __init__(self, multiplier: float = 1.5):
        "Initie une instance de la classe\n\nParameters\n-----------------\nmultiplier:float --> l'augmentation de vitesse"
        self.multiplier = multiplier

    def get_type(self) -> str:
        return "boost"

class SpecialBlock(Block):
    """Classe abstraite des blocs à effet spécial."""

    @abstractmethod
    def get_effect(self) -> str:
        pass

    def get_type(self) -> str:
        return "special"


class DirectionLock(SpecialBlock):
    """Bloque la direction du véhicule."""

    def get_effect(self) -> str:
        return "direction_lock"


class BrakeLock(SpecialBlock):
    """Désactive le freinage du véhicule."""

    def get_effect(self) -> str:
        return "brake_lock"


class EngineCut(SpecialBlock):
    """Coupe le moteur du véhicule."""

    def get_effect(self) -> str:
        return "engine_cut"


class ResetBlock(SpecialBlock):
    """Annule les effets spéciaux actifs."""

    def get_effect(self) -> str:
        return "reset"