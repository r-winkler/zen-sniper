# Builds the target stands and the gong plate and exports them for the game.
#
#   blender --background --python blender/targets.py
#
# Writes to assets/models/:
#   frame_steel.glb   welded A-frame stand for version 1 (Schiessstand)
#   frame_wood.glb    timber stand for version 2 (Bergtal), posts reach 0.6 m into the sloping ground
#   gong.glb          steel plate with radius 1, the game scales it to the target size
# and blender/targets.blend. Running the script again overwrites all of them, including manual changes to the .blend.
#
# Each model stands on the origin, centred in X, and faces the shooter along -Y.
# The game hangs the gong from the top bar at height PIVOT; chains, ring face and hit marks stay in code.

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Builder, export, material, reset, save

reset()
PIVOT = 2.6

STEEL = material("FrameSteel", "#5b6068", 0.6)
STEEL_DARK = material("FrameSteelDark", "#34373c", 0.7)
YELLOW = material("SafetyYellow", "#d9a514", 0.7)
TIMBER = material("Timber", "#7a5a3a", 0.85)
TIMBER_DARK = material("TimberDark", "#5c432b", 0.85)
IRON = material("Iron", "#2c2e31", 0.7)
PLATE = material("Plate", "#b9bdc2", 0.5)
PLATE_DARK = material("PlateDark", "#6d7177", 0.6)

# ---------------------------------------------------------------- steel A-frame
b = Builder()
for x in (-1.05, 1.05):
    for y in (-0.5, 0.5):
        b.beam((x, y, 0.02), (x, 0, PIVOT), 0.07, 0.07, STEEL)                            # legs
        b.box(x - 0.11, x + 0.11, y - 0.10, y + 0.10, 0.0, 0.025, STEEL_DARK)             # foot plates
    b.beam((x, -0.33, 0.9), (x, 0.33, 0.9), 0.05, 0.05, STEEL)                            # side brace
    b.box(x - 0.06, x + 0.06, -0.07, 0.07, PIVOT - 0.10, PIVOT + 0.07, STEEL_DARK)        # head joint
    b.box(x - 0.045, x + 0.045, -0.36, -0.30, 0.78, 1.02, YELLOW)                         # marker towards the shooter
b.cyl((-1.22, 0, PIVOT), (1.22, 0, PIVOT), 0.045, STEEL, verts=8)                         # top bar
b.beam((-1.05, 0.44, 0.32), (1.05, 0.44, 0.32), 0.05, 0.05, STEEL)                        # rear tie
for x in (-1.24, 1.24):
    b.cyl((x - 0.01 * (1 if x > 0 else -1), 0, PIVOT), (x, 0, PIVOT), 0.06, STEEL_DARK, verts=8)   # end caps
for x in (-0.35, 0.35):                                                                   # shackles for the chains
    b.box(x - 0.035, x + 0.035, -0.02, 0.02, PIVOT - 0.10, PIVOT - 0.04, STEEL_DARK)
frame_steel = b.join("FrameSteel")

# ---------------------------------------------------------------- timber frame
b = Builder()
for s in (-1, 1):
    x = s * 1.12
    b.box(x - 0.07, x + 0.07, -0.07, 0.07, -0.6, PIVOT + 0.20, TIMBER)                    # post
    b.cyl((x, 0, PIVOT + 0.20), (x, 0, PIVOT + 0.29), 0.099, TIMBER_DARK, r1=0.02, verts=4, spin=math.pi / 4)   # cap
    b.beam((x, 0.03, 1.95), (x, 1.05, -0.6), 0.09, 0.09, TIMBER_DARK)                     # stay to the rear
    b.beam((x - s * 0.06, -0.01, PIVOT - 0.52), (x - s * 0.50, -0.01, PIVOT - 0.06), 0.07, 0.07, TIMBER_DARK)   # corner brace
    b.box(x - 0.085, x + 0.085, -0.085, 0.085, PIVOT - 0.09, PIVOT + 0.09, IRON)          # iron strap at the joint
    b.box(x - 0.085, x + 0.085, -0.085, 0.085, 1.88, 1.98, IRON)
b.box(-1.34, 1.34, -0.055, 0.055, PIVOT - 0.065, PIVOT + 0.065, TIMBER)                   # top beam
b.beam((-1.12, 0.62, 0.42), (1.12, 0.62, 0.42), 0.06, 0.09, TIMBER_DARK)                  # tie between the stays
frame_wood = b.join("FrameWood")

# ---------------------------------------------------------------- gong plate, radius 1
# The game covers the front with the ring face (radius 1, 0.05 in front of the centre at full size),
# so only the rim, the back and the lugs show. The front stays at y = -0.04.
b = Builder()
b.cyl((0, 0.04, 0), (0, -0.04, 0), 1.0, PLATE, verts=28)                                  # plate
b.cyl((0, 0.07, 0), (0, 0.04, 0), 0.93, PLATE_DARK, r1=1.0, verts=28)                     # bevelled back
b.cyl((0, 0.10, 0), (0, 0.07, 0), 0.30, PLATE_DARK, verts=12)                             # boss on the back
for x in (-0.55, 0.55):                                                                   # lugs for the chains
    b.box(x - 0.07, x + 0.07, -0.03, 0.03, 0.76, 0.93, PLATE_DARK)
    b.cyl((x, -0.045, 0.87), (x, 0.045, 0.87), 0.035, IRON, verts=6)
gong = b.join("Gong")

save("targets.blend")
export(frame_steel, "frame_steel.glb")
export(frame_wood, "frame_wood.glb")
export(gong, "gong.glb")
