# Builds the shooting stands and exports them for the game.
#
#   blender --background --python blender/stands.py
#
# Writes to assets/models/:
#   stand_range.glb    bench with a sandbag on a concrete slab for version 1 (Schiessstand)
#   stand_valley.glb   timber deck with a rifle rest for version 2 (Bergtal)
# and blender/stands.blend. Running the script again overwrites all of them, including manual changes to the .blend.
#
# The shooter's eye is above the origin and looks along +Y; Z = 0 is the ground.
# The game rests the forend of the rifle on top of the front sandbag and pivots the rifle around that point
# (makeRest in index.html). Moving a sandbag here means changing its restWorld point there.

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Builder, export, material, reset, save

reset()

PLANK_A = material("PlankA", "#8f6e48", 0.85)
PLANK_B = material("PlankB", "#7c5d3c", 0.85)
BEAM = material("Beam", "#5f462d", 0.85)
CANVAS = material("Canvas", "#b9a57c", 0.95)
CANVAS_DARK = material("CanvasDark", "#8e7d5a", 0.95)
CONCRETE = material("Concrete", "#a9a79f", 0.95)
OLIVE = material("Olive", "#5a6340", 0.7)
OLIVE_DARK = material("OliveDark", "#3f462d", 0.7)
BRASS = material("Brass", "#c29a45", 0.4)
IRON = material("Iron", "#2c2e31", 0.7)
GLASS = material("Glass", "#20384a", 0.15)

# ---------------------------------------------------------------- version 1: bench, 1.7 m wide, top at 1.155 m
b = Builder()
TOP = 1.155
b.box(-1.7, 1.7, -0.9, 1.75, 0.0, 0.035, CONCRETE)                                        # slab
b.box(-1.7, 1.7, 1.75, 1.83, 0.0, 0.06, BEAM)                                             # firing line
for i in range(5):                                                                        # planks of the top
    x0 = -0.85 + i * 0.34
    b.box(x0 + 0.004, x0 + 0.336, 0.2 - 0.012 * (i % 2), 1.3 + 0.01 * ((i + 1) % 2), TOP - 0.045, TOP, PLANK_A if i % 2 else PLANK_B)
b.box(-0.80, 0.80, 0.26, 0.31, TOP - 0.13, TOP - 0.045, BEAM)                             # apron
b.box(-0.80, 0.80, 1.19, 1.24, TOP - 0.13, TOP - 0.045, BEAM)
for x in (-0.75, 0.75):
    b.box(x - 0.025, x + 0.025, 0.31, 1.19, TOP - 0.13, TOP - 0.045, BEAM)
    for y in (0.3, 1.2):
        b.box(x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0.035, TOP - 0.045, PLANK_B)    # legs
    b.beam((x, 0.3, 0.30), (x, 1.2, 0.30), 0.04, 0.07, BEAM)                              # side stretcher
    b.beam((x, 0.34, 0.34), (x, 0.78, TOP - 0.14), 0.035, 0.05, BEAM)                     # brace
b.beam((-0.75, 0.75, 0.30), (0.75, 0.75, 0.30), 0.04, 0.07, BEAM)                         # middle stretcher
b.blob((0, 0.88, TOP + 0.090), (0.21, 0.19, 0.20), CANVAS)                                # front sandbag
b.blob((-0.085, 0.88, TOP + 0.04), (0.11, 0.17, 0.09), CANVAS_DARK)                        # its ears
b.blob((0.085, 0.88, TOP + 0.04), (0.11, 0.17, 0.09), CANVAS_DARK)
b.box(-0.62, -0.40, 0.62, 0.76, TOP, TOP + 0.085, OLIVE)                                  # ammunition box
b.box(-0.625, -0.395, 0.615, 0.765, TOP + 0.085, TOP + 0.100, OLIVE_DARK)
b.box(-0.54, -0.48, 0.612, 0.618, TOP + 0.04, TOP + 0.07, IRON)
b.box(-0.36, -0.22, 0.90, 0.98, TOP, TOP + 0.022, PLANK_A)                                # cartridge block
for i in range(5):
    for j in range(2):
        x, y = -0.345 + i * 0.0275, 0.92 + j * 0.04
        b.cyl((x, y, TOP + 0.022), (x, y, TOP + 0.040), 0.0045, BRASS, verts=6)
tripod = (0.56, 0.98)                                                                     # spotting scope on a small tripod
for dx, dy in ((-0.09, -0.07), (0.09, -0.07), (0.0, 0.10)):
    b.cyl((tripod[0] + dx, tripod[1] + dy, TOP), (tripod[0], tripod[1], TOP + 0.17), 0.006, IRON, verts=5)
b.cyl((tripod[0], tripod[1] - 0.15, TOP + 0.19), (tripod[0], tripod[1] + 0.13, TOP + 0.21), 0.026, OLIVE_DARK, verts=10)
b.cyl((tripod[0], tripod[1] + 0.13, TOP + 0.21), (tripod[0], tripod[1] + 0.20, TOP + 0.215), 0.026, OLIVE_DARK, r1=0.036, verts=10)
b.cyl((tripod[0], tripod[1] - 0.19, TOP + 0.187), (tripod[0], tripod[1] - 0.15, TOP + 0.19), 0.018, IRON, verts=8)
b.cyl((tripod[0], tripod[1] - 0.1915, TOP + 0.1869), (tripod[0], tripod[1] - 0.19, TOP + 0.187), 0.014, GLASS, verts=8)
stand_range = b.join("StandRange")

# ---------------------------------------------------------------- version 2: deck 4.2 x 4.4 m, top at 0.08 m
b = Builder()
DECK = 0.08
for i in range(7):                                                                        # planks along the line of fire
    x0 = -2.1 + i * 0.6
    b.box(x0 + 0.008, x0 + 0.592, -1.8 - 0.05 * (i % 3 == 1), 2.6 + 0.04 * (i % 2), DECK - 0.07, DECK, PLANK_A if i % 2 else PLANK_B)
for y in (-1.6, 0.4, 2.4):                                                                # joists
    b.box(-2.15, 2.15, y - 0.07, y + 0.07, DECK - 0.24, DECK - 0.07, BEAM)
for x in (-2.02, 2.02):                                                                   # side rails on posts
    for y in (-1.65, 0.4, 2.45):
        b.box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, -0.7, 1.02, BEAM)
    b.box(x - 0.045, x + 0.045, -1.75, 2.55, 0.90, 0.98, PLANK_B)
    b.box(x - 0.03, x + 0.03, -1.65, 2.45, 0.46, 0.53, PLANK_B)
for x in (-0.14, 0.46):                                                                   # rifle rest: two posts and a short beam
    b.box(x - 0.055, x + 0.055, 0.75, 0.86, DECK, 1.135, BEAM)
    b.beam((x, 0.80, 0.62), (x, 1.22, DECK), 0.06, 0.06, BEAM)
b.box(-0.24, 0.56, 0.745, 0.865, 1.135, 1.20, PLANK_A)
b.blob((0.08, 0.805, 1.255), (0.30, 0.20, 0.13), CANVAS)                                  # sandbag on the rest
b.blob((-0.04, 0.805, 1.23), (0.13, 0.19, 0.08), CANVAS_DARK)
b.blob((0.20, 0.805, 1.23), (0.13, 0.19, 0.08), CANVAS_DARK)
b.box(-1.50, -1.18, 0.55, 0.77, DECK, DECK + 0.17, OLIVE)                                 # ammunition box
b.box(-1.51, -1.17, 0.54, 0.78, DECK + 0.17, DECK + 0.195, OLIVE_DARK)
b.blob((1.35, -0.2, DECK + 0.21), (0.36, 0.30, 0.46), OLIVE_DARK, subdivisions=1)         # rucksack
b.blob((1.35, -0.03, DECK + 0.15), (0.26, 0.12, 0.24), OLIVE, subdivisions=1)
for i in range(2):                                                                        # steps at the back
    b.box(-0.6, 0.6, -2.12 - i * 0.3, -1.84 - i * 0.3, DECK - 0.20 - i * 0.16, DECK - 0.14 - i * 0.16, PLANK_A)
stand_valley = b.join("StandValley")

save("stands.blend")
export(stand_range, "stand_range.glb")
export(stand_valley, "stand_valley.glb")
