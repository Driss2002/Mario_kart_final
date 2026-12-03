import pygame

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60#frame per second

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

#-----Voiture-----
CAR_ACCELERATION = 0.05
CAR_ANGLE = 0.1#angle de la voiture avec l'horizontale, en radians
CAR_WIDTH = 30
CAR_HEIGHT = 50

MAX_SPEED = 100#pixel par frame, vitesse maximale de la voiture

#met en correspondance une touche avec une action.
#ex : {flèche du haut : accélérer, flèche du bas : freiner, d : tourner à droite}
MAP_1 = {
    pygame.K_UP:     "accelerate",
    pygame.K_DOWN:   "decelerate",
    pygame.K_LEFT:   "left",
    pygame.K_RIGHT:  "right",
    pygame.K_SPACE:  "item",
    pygame.K_ESCAPE: "pause",
    pygame.K_F11:    "full_screen"
}

MAP_2 = {
    pygame.K_d:      "right",
    pygame.K_q:      "left",
    pygame.K_s:      "decelerate",
    pygame.K_z:      "accelerate",
    pygame.K_BREAK:  "item",
    pygame.K_ESCAPE: "pause",
    pygame.K_F11:    "full_screen"
}

class GameState:
    """
    Représente l'état du jeu : si on est sur le fenêtre du menu ("menu"), en pleine course ("racing"), 
    en pause ("pause"), etc.
    """
    MENU = "menu"
    RACING = "racing"
    TRACK_SELECT = "track_select"
    PAUSE = "pause"
    QUIT = "quit"

#----- Terrains -----
#types de terrains
GROUND_TYPES = ["route","herbe","glace","terre","mur","vide"]
#coefficients de traction pour différents types de terrain : 
# très bas pour la glace, haut pour la route où on adhère bien
#très haut pour l'herbe où il est difficile d'avancer
# compris entre 0 et 1
TRACTION_COEFF = {"route": 1., "herbe": 0.65, "terre":0.55, "glace":0.25, "vide":0., "mur":0.4}
#coefficients de dérapage pour différents types de terrain :
#très bas pour la route, très haut pour la glace
DRIFT_COEFF = {"route": 0.1, "glace": 0.92, "herbe": 0.5, "terre":0.65, "vide":0., "mur":0.05}
#coefficients de frottements pour différents types de terrains :
#très bas pour la glace où on glisse, très haut pour la route ou l'herbe
FRICTION_COEFFS = {"route":0.85 , "herbe":0.7, "mur":0.05, "glace":0.4, "terre": 0.4, "vide":0.}

#Coefficients de la Magic Tire Equation
PACEJKA_B_LONG = 10
PACEJKA_C_LONG = 1.4
PACEJKA_E_LONG = -1
PACEJKA_B_LAT = 10
PACEJKA_C_LAT = 1.3 #palier à environ 0.89 du pic
PACEJKA_E_LAT = -2.2 #place le pic à un glissement d'environ 0.15, comme en longitudinal

# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
COLOR_HINT = (150, 150, 170)