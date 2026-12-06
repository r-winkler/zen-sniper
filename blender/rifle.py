# Builds the low-poly bolt-action rifle for version 2 (Bergtal) and exports it for the game.
#
#   blender --background --python blender/rifle.py
#
# Writes assets/models/rifle.glb (loaded by index.html) and blender/rifle.blend (for editing by hand).
# Running the script again overwrites both files, including manual changes to the .blend.
#
# +Y points down the barrel, +Z is up, the butt plate sits at Y = 0. Heights are relative to the bore axis;
# the offset puts the bore 0.19 m below the eye, which is how the camera holds the rifle.

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Builder, export, material, reset, save

reset()
b = Builder(offset=(0, 0, -0.19))
tube, box, profile = b.tube, b.box, b.profile
rod = lambda p0, p1, r, mat, verts=8: b.cyl(p0, p1, r, mat, verts=verts)

WOOD = material("Wood", "#8a5a34", 0.75)
STEEL = material("Steel", "#3b3f45", 0.6)
BLACK = material("Black", "#1f2124", 0.9)
RUBBER = material("Rubber", "#141516", 0.95)
GLASS = material("Glass", "#20384a", 0.15)

# ---------------------------------------------------------------- stock
profile([
    (0.000, -0.004), (0.200, 0.004), (0.250, -0.012), (0.300, -0.044), (0.345, -0.046),   # comb and wrist
    (0.400, -0.020), (0.420, -0.012), (0.990, -0.012),                                    # barrel channel
    (0.990, -0.040), (0.930, -0.058), (0.520, -0.068), (0.405, -0.074),                   # forend underside
    (0.372, -0.086), (0.350, -0.158), (0.300, -0.162), (0.285, -0.108),                   # pistol grip
    (0.200, -0.118), (0.000, -0.142),                                                     # toe line
], 0.024, WOOD, taper=lambda y: 1.0 if y < 0.5 else 1.0 - 0.28 * (y - 0.5) / 0.49)
box(-0.026, 0.026, -0.016, 0.0, -0.146, -0.001, RUBBER)                                   # butt pad
box(-0.019, 0.019, 0.060, 0.215, 0.000, 0.022, BLACK)                                     # cheek rest
box(-0.008, 0.008, 0.955, 0.975, -0.066, -0.050, STEEL)                                   # front sling stud

# ---------------------------------------------------------------- action
tube(0.0175, 0.0175, 0.395, 0.625, 0.0, STEEL)                                            # receiver
box(-0.0175, 0.0175, 0.395, 0.625, -0.030, 0.0, STEEL)
tube(0.0125, 0.0125, 0.350, 0.395, 0.0, BLACK, verts=10)                                  # bolt shroud
rod((0.014, 0.425, -0.004), (0.058, 0.415, -0.034), 0.0048, STEEL)                        # bolt handle
b.ball((0.062, 0.414, -0.037), 0.0115, BLACK)
box(-0.015, 0.015, 0.468, 0.560, -0.118, -0.068, BLACK)                                   # magazine
box(-0.005, 0.005, 0.378, 0.466, -0.112, -0.107, STEEL)                                   # trigger guard
box(-0.005, 0.005, 0.461, 0.466, -0.112, -0.070, STEEL)
box(-0.0025, 0.0025, 0.412, 0.419, -0.100, -0.072, BLACK)                                 # trigger

# ---------------------------------------------------------------- barrel
tube(0.0130, 0.0092, 0.620, 1.245, 0.0, STEEL)
tube(0.0145, 0.0145, 1.245, 1.310, 0.0, BLACK, verts=8)                                   # muzzle brake
tube(0.0155, 0.0155, 1.262, 1.272, 0.0, STEEL, verts=8)
tube(0.0155, 0.0155, 1.284, 1.294, 0.0, STEEL, verts=8)

# ---------------------------------------------------------------- scope
SZ = 0.060                                                                                # scope axis above the bore
box(-0.011, 0.011, 0.405, 0.665, 0.0165, 0.0260, BLACK)                                   # rail
for y in (0.445, 0.625):                                                                  # rings
    box(-0.0105, 0.0105, y, y + 0.022, 0.026, SZ, BLACK)
    tube(0.0195, 0.0195, y, y + 0.022, SZ, BLACK)
tube(0.0150, 0.0150, 0.385, 0.720, SZ, BLACK)                                             # main tube
tube(0.0215, 0.0215, 0.295, 0.360, SZ, BLACK)                                             # eyepiece
tube(0.0215, 0.0150, 0.360, 0.390, SZ, BLACK)
tube(0.0230, 0.0230, 0.288, 0.297, SZ, RUBBER)
tube(0.0185, 0.0185, 0.2875, 0.2885, SZ, GLASS)                                           # ocular lens
tube(0.0150, 0.0270, 0.715, 0.765, SZ, BLACK)                                             # objective bell
tube(0.0270, 0.0270, 0.765, 0.850, SZ, BLACK)
tube(0.0240, 0.0240, 0.8505, 0.8515, SZ, GLASS)                                           # objective lens
box(-0.017, 0.017, 0.520, 0.566, SZ - 0.017, SZ + 0.017, BLACK)                           # turret housing
rod((0, 0.543, SZ + 0.015), (0, 0.543, SZ + 0.044), 0.0135, STEEL, verts=10)              # elevation turret
rod((0.015, 0.543, SZ), (0.042, 0.543, SZ), 0.0125, STEEL, verts=10)                      # windage turret

# ---------------------------------------------------------------- bipod, folded forward under the forend
box(-0.020, 0.020, 0.845, 0.875, -0.078, -0.058, BLACK)
for x in (-0.016, 0.016):
    rod((x, 0.868, -0.074), (x, 1.110, -0.062), 0.0055, STEEL, verts=6)
    rod((x, 1.105, -0.062), (x, 1.135, -0.060), 0.0075, RUBBER, verts=6)

# ---------------------------------------------------------------- join and export
rifle = b.join("Rifle")
save("rifle.blend")
export(rifle, "rifle.glb")
