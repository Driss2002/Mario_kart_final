import pygame


MAPPING = {
    pygame.K_UP:     "accelerate",
}


class InputHandler:

    """
    Gère les touches pressées du clavier
    
    Attributes
    ---------------
    mapping:dict[pygame.key.key_code:str] --> l'action donnée pour chaque touche pressée
    """

    def __init__(self, mapping=None):
        self.mapping = MAPPING if mapping is None else mapping

    def get_inputs(self) -> dict:
        keys = pygame.key.get_pressed()
        p = {action: False for action in self.mapping.values()}

        for key, action in self.mapping.items():
            if keys[key]:
                p[action] = True

        return p