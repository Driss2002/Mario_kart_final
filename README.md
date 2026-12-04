# Jeu de course 2D (Python / pygame)

Jeu de course de voitures en 2D vu de dessus, pour **deux joueurs** sur le même clavier, développé avec [pygame](https://www.pygame.org/) dans le cadre d'un projet universitaire. Le code suit l'architecture **MVC** (Modèle – Vue – Contrôleur) : la logique du jeu, l'affichage et la gestion des entrées sont séparés dans trois dossiers distincts.

## Prérequis

- Python 3.x (développé et testé avec Python 3.12.3)
- git

## Installation

1. Cloner le dépôt :

   ```bash
   git clone https://github.com/Driss2002/Mario_kart_final.git
   cd Mario_kart_final
   ```

2. Créer l'environnement virtuel :

   ```bash
   # Windows
   python -m venv .venv

   # macOS / Linux
   python3 -m venv .venv
   ```

3. Activer l'environnement virtuel :

   ```bash
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1

   # Windows (cmd)
   .venv\Scripts\activate.bat

   # macOS / Linux
   source .venv/bin/activate
   ```

4. Installer les dépendances :

   ```bash
   python -m pip install -r requirements.txt
   ```

## Lancement

```bash
python main.py
```

## Commandes du jeu

| Action                    | Joueur 1                | Joueur 2        |
|---------------------------|-------------------------|-----------------|
| Accélérer                 | `Z`                     | `↑`             |
| Freiner / marche arrière  | `S`                     | `↓`             |
| Tourner à gauche          | `Q`                     | `←`             |
| Tourner à droite          | `D`                     | `→`             |
| Objets spéciaux           | `Espace`                | `Entrée`        |

Dans les menus : `↑` / `↓` (ou `Z` / `S`) pour choisir, `Entrée` pour valider, `Échap` pour revenir. En course, `Échap` met le jeu en pause. `F11` passe en plein écran.

## Ajouter un circuit

Déposer la carte des terrains `xx_nom.png` dans `assets/tracks/` (et, si besoin, l'image affichée `xx_nom_texture.png`) : le circuit apparaît automatiquement dans l'écran de choix, sous le nom « Nom ».

## Structure du projet



```text
.
├── .gitignore               # Fichiers et dossiers ignorés par Git
├── README.md                # Présentation, installation et commandes du jeu
├── main.py                  # Point d’entrée : initialise pygame et lance le contrôleur
├── constants.py             # Constantes partagées (fenêtre, FPS, tuiles, couleurs, états)
├── requirements.txt         # Dépendances Python du projet
├── assets/                  # Ressources du jeu
│   ├── items/               # Images des objets et de la boîte à objets
│   │   ├── banana.png
│   │   ├── blue_shell.png
│   │   ├── bomb.png
│   │   ├── mushroom.png
│   │   ├── sprite_cube.png
│   │   └── star.png
│   ├── karts/               # Images des trois karts
│   │   ├── Kart GT turquoise.png
│   │   ├── Kart rallye orange.png
│   │   └── Kart sprinteur rouge.png
│   └── tracks/               # Cartes, textures et configurations des circuits
├── model/                    # MODÈLE : état et logique du jeu
│   ├── block.py              # Blocs du jeu
│   ├── car.py                # Voiture et comportement en course
│   ├── circuit.py            # Circuit, grille de tuiles et terrains
│   ├── game_model.py         # État de la partie, progression et gestion des objets
│   ├── item.py               # Éléments du système d’objets
│   ├── kart_style.py         # Styles et caractéristiques des karts
│   ├── menu.py               # Classe abstraite Menu et menus du jeu
│   ├── player.py             # Modélisation du joueur
│   └── road_tile.py          # Tuile de terrain
├── view/                     # VUE : affichage pygame
│   └── game_view.py          # Affichage des menus, circuits, voitures et objets
├── controller/               # CONTRÔLEUR : boucle de jeu et entrées clavier
│   ├── audio_controller.py   # Gestion de l’audio
│   ├── game_controller.py    # Événements et coordination de la partie
│   └── input_handler.py      # Association des touches clavier aux actions
└── tools/                    # Utilitaires
    └── track_converter.py    # Conversion des cartes de terrain
```

## Organisation du travail



## Répartition des tâches et planning

| Membre | Contributions |
| --- | --- |
| Blandine | Voiture (`model/car.py`) et gestion des entrées (`controller/input_handler.py`) |
| Driss | Circuits et collisions, effets et affichage des objets, probabilités de tirage |


## Déclaration d'utilisation des outils d'IA


- [ ] Traduction / explication du sujet :
- [X] Conception :
- [X] Code :
- [ ] Débogage :
- [X] Commentaires et docstrings :
- [ ] Diagramme UML :

## Membres du groupe

- Blandine LUCAS - 21311222
- Driss MASSON JBILOU - 28706353
