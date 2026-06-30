# PyStein 3D (Python, Pygame & ModernGL)

**Developer**: Ritvik

A modern 3D raycasting clone inspired by the retro aesthetics of **Wolfenstein 3D** and **DOOM**, built from the ground up using **Pygame** for window management, input, and audio, and **ModernGL** (OpenGL 3.3 Core) for high-performance GPU-accelerated rendering.

---

## 🛠 Features

1. **GPU-Accelerated Rendering**:
   - Modern OpenGL 3.3 Core profile rendering via `ModernGL`.
   - Batch instanced rendering (`InstancedQuadMesh`) for high-performance rendering of level geometry (walls, ceilings, floors), dynamic doors, static pickups, and moving NPCs.
2. **State Serialization (Pause/Resume)**:
   - Dynamic 2D-to-3D context transitions.
   - Comprehensive state serialization preserving player positions, yaw/pitch, health/ammo, inventory, active weapons, map pickup states, door animation coordinates, and guard pathfinding status.
3. **Immersive Level Design & Mechanics**:
   - Multiple gun pick-ups (Pistol & Rifle) with hotkeys and auto-equipping.
   - Interactive key-card doors, guards with pathfinding, fog visibility effects, and difficulty toggles (Normal/Hard).
4. **Interactive 2D Menus**:
   - Complete Game Lobby containing **Start Game**, **Settings** (Sensitivity adjustments, Sound/Music toggle, Difficulty toggle), **How to Play** controls, and **Exit**.

---

## 📂 Project Architecture

```
PyStein-3D-main/
│
├── run.py                 # Self-bootstrapping script (sets up virtualenv, installs pip requirements, and runs game)
├── main.py                # Main Pygame event loop & display mode transitions (2D menus <-> 3D gameplay)
├── engine.py              # Main system orchestrator (orchestrates Player, Scene, PathFinder, Renderer, Sound, etc.)
│
├── camera.py              # Camera base class (calculates view/projection matrices using PyGLM)
├── player.py              # Extends camera; manages player movement, collisions, inventory, and weapon inputs
├── settings.py            # Global constant parameters (resolution, FOV, scale factors, weapon specs, keybindings)
├── path_finding.py        # Graph representation of level grid using BFS for guard AI traversal
├── ray_casting.py         # Custom raycasting algorithm for collision detection and visibility checks
├── shader_program.py      # ModernGL shader compiler and uniform binder
├── textures.py            # Texture array loaders and OpenGL texture bindings
├── sound.py               # Sound mixer managing music, ambient tracks, and channel volume settings
├── level_map.py           # Parses Tiled TMX levels and populates floor, wall, door, item, and guard objects
│
├── game_objects/          # Behavioral scripts for active level items
│   ├── game_object.py     # Base GameObject class
│   ├── door.py            # Door sliding animations and toggle logic
│   ├── item.py            # Stationary pickups (Medkits, Ammo, weapons, keycards)
│   ├── npc.py             # Guard AI behavior, attacks, pathing, hurt states, and drops
│   └── weapon.py          # Active weapon visual framing and shooting animations
│
├── meshes/                # Vertex buffers and index layouts
│   ├── base_mesh.py       # OpenGL meshes root base
│   ├── instanced_mesh.py  # Instanced buffer packing logic (InstancedQuadMesh) for batched quad renders
│   └── weapon_mesh.py     # Single model handler for weapon overlays
│
├── shaders/               # OpenGL GLSL 3.3 Shader Programs
│   ├── level.vert/frag               # Level wall, floor, and ceiling shader with depth-fog
│   ├── instanced_billboard.vert/frag # Billboard shaders for items and sprites
│   ├── instanced_door.vert/frag      # Slidable vertical door geometry shader
│   └── instanced_hud.vert/frag       # 2D heads-up HUD mesh overlay
│
└── resources/             # Binary graphics, maps, and audio assets
    ├── levels/            # Level definitions (TMX files)
    ├── textures/          # Sprite sheets and wall tile png formats
    └── sounds/            # Sound effects and game theme music files
```

---

## 🔄 Core Application Flow

### 1. Bootstrapping
When `run.py` (or `main.py`) is run, it checks for a local Python virtual environment `.venv`. If dependencies are missing from the current interpreter, it automatically relaunches itself using the virtual environment's executable.

### 2. Main Game Loop (`main.py`)
```mermaid
flowchart TD
    Start([Launch game]) --> MainMenu[Show Main Menu]
    MainMenu --> |Start Game| InitGL[Initialize OpenGL Mode]
    MainMenu --> |Settings| SettingsMenu[Show Settings Menu]
    MainMenu --> |How to Play| HelpMenu[Show How to Play Screen]
    MainMenu --> |Exit| Exit([Close Application])
    
    InitGL --> GameLoop[Run 3D Engine Loop]
    GameLoop --> |Shift Pressed| SaveState[Serialize Game State]
    SaveState --> ExitGL[Revert to 2D Software Mode]
    ExitGL --> PauseMenu[Show Pause Menu]
    
    PauseMenu --> |Resume| ReinitGL[Re-initialize OpenGL Mode]
    ReinitGL --> RestoreState[Restore Game State]
    RestoreState --> GameLoop
    
    PauseMenu --> |Settings| SettingsMenu
    PauseMenu --> |Exit| MainMenu
```

### 3. Rendering Pipeline
Every frame of the 3D loop, `scene.py` collects the model matrices and texture GIDs of all instances.
1. The static walls, floors, and ceilings are rendered in one pass via the main `LevelMesh`.
2. The interactive doors are updated and batched via `instanced_door.vert/frag`.
3. Pick-ups, sprites, and dynamic guard billboards are batched and drawn via `instanced_billboard.vert/frag`.
4. HUD elements and active weapons are projected onto a 2D quad overlay.

---

## 🎮 How to Play

### Controls
* **W, A, S, D / W, S, Q, E**: Move & Strafe
* **Mouse / Left, Right Arrow Keys**: Look / Turn Camera
* **Left Mouse Button (Click)**: Fire weapon / Attack
* **Key 1**: Equip Knife
* **Key 2**: Equip Gun (Cycles between Pistol & Rifle if both are owned)
* **Key F**: Open or Close doors
* **Left/Right Shift**: Pause the game

### Objectives
1. Eliminate guard patrols to prevent them from sounding alarms and attacking.
2. Search corridors for Ammo, Medkits, and weapon upgrades.
3. Retrieve the level **Key** and make your way to the exit gate at the end of the map.

---

## 🚀 Installation & Running

### Requirements
* Python 3.9+
* OpenGL 3.3 compatible GPU drivers

### How to Run
Simply run the bootstrap script from your terminal:
```bash
python3 run.py
```
*Note: This script will automatically create a local virtual environment (`.venv`), install required packages (`pygame`, `moderngl`, `PyGLM`, `numpy`, `PyTMX`), and start the game.*