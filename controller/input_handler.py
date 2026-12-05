import pygame


MAPPING = {
    pygame.K_UP:     "accelerate",
}


class InputHandler:

    def __init__(self, mapping=None):
        """Utilise les touches du joueur ou les commandes par défaut."""
        self.mapping = MAPPING if mapping is None else mapping

    def get_inputs(self) -> dict:
        """Indique quelles actions sont actives d'après les touches enfoncées."""
        keys = pygame.key.get_pressed()
        p = {action: False for action in self.mapping.values()}

        for key, action in self.mapping.items():
            if keys[key]:
                p[action] = True

        return p
