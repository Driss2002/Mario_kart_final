import pygame

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 768
FPS = 60#frame per second

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

#-----Voiture-----
CAR_ACCELERATION = 2.7# Gain de vitesse par frame
CAR_ANGLE = 2 #angle de la voiture avec l'horizontale, en radians
CAR_WIDTH = 30
CAR_HEIGHT = 50


MAX_SPEED = 180      # Vitesse avant l'effet du terrain, en pixels/seconde

#met en correspondance une touche avec une action.
#ex : {flèche du haut : accélérer, flèche du bas : freiner, d : tourner à droite}
MAP_1 = {
    pygame.K_z: "accelerate",
    pygame.K_w: "accelerate",
    pygame.K_s: "decelerate",
    pygame.K_q: "left",
    pygame.K_a: "left",
    pygame.K_d: "right",
    pygame.K_SPACE: "item",
}

MAP_2 = {
    pygame.K_UP: "accelerate",
    pygame.K_KP8: "accelerate",
    pygame.K_DOWN: "decelerate",
    pygame.K_KP2: "decelerate",
    pygame.K_LEFT: "left",
    pygame.K_KP4: "left",
    pygame.K_RIGHT: "right",
    pygame.K_KP6: "right",
    pygame.K_RETURN: "item",
    pygame.K_KP_ENTER: "item",
}

class GameState:
    """
    Représente l'état du jeu : si on est sur le fenêtre du menu ("menu"), en pleine course ("racing"), 
    en pause ("pause"), etc.
    """
    MENU = "menu"
    RACING = "racing"
    TRACK_SELECT = "track_select"
    KART_SELECT = "kart_select"
    PAUSE = "pause"
    QUIT = "quit"

#----- Terrains -----
#types de terrains
GROUND_TYPES = ["route","herbe","glace","terre","mur","vide"]
# Indices des types de terrain (même ordre que la liste TERRAIN_REFERENCES ci-dessous)
PISTE = 0
HERBE = 1
MUR = 2
GLACE = 3
TERRE = 4
VIDE = 5
MARQUEUR = 6   # rouge pur présent dans l'image du circuit 01 (marqueur de dessin)

# Pour chaque type : (nom, couleur de référence dans les images, couleur vive de débogage)
# L'indice dans cette liste = le numéro du terrain (PISTE = 0, HERBE = 1, ...)
TERRAIN_REFERENCES = [
    ("Piste",    (48, 48, 48),   (255, 255, 255)),
    ("Herbe",    (0, 255, 0),    (0, 255, 0)),
    ("Mur",      (127, 51, 0),   (255, 140, 0)),
    ("Glace",    (0, 255, 255),  (0, 200, 255)),
    ("Terre",    (197, 139, 67), (255, 255, 0)),
    ("Vide",     (16, 16, 37),   (255, 0, 255)),
    ("Marqueur", (255, 0, 0),    (255, 0, 0)),]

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