# Vampire Survivor-style Pygame project

A top-down survival shooter built around the local art and the Tiled world map.
The map defines the terrain, scenery, player and enemy starting points, and
solid collision areas. The camera follows the animated player as enemies chase
through the level. Aim with the mouse and fire with the left mouse button.
Enemies drop coins; collecting five coins earns a super power, and the coin
requirement increases with each level. Each level also spawns three new
enemies. Use an earned power with Space to clear nearby enemies. Background
music and combat sound effects play during the game.

## Run

```powershell
python -m pip install -r requirements.txt
python code\main.py
```

## Controls

- WASD or arrow keys: move
- Left mouse button: fire toward the cursor
- Space: use an earned super power
- R: restart after game over
