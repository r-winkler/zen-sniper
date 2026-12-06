# Builds the small-bore target rifle for version 1 (Schiessstand).
#
#   blender --background --python blender/rifle_smallbore.py
#
# Writes blender/rifle_smallbore.blend with the objects RifleSmallbore and RifleSmallboreBolt; running the script again overwrites manual changes to it.
# blender/realistic.py reads the .blend and writes the textured assets/real/rifle_smallbore.glb.
#
# A light .22 rifle fits the strong bullet drop of this version: pale beech stock, thin short barrel,
# small scope, front sight, no bipod. The butt is at the origin and the barrel points along +Y; the bore sits 0.2 m below the eye.

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Builder, material, reset, save

reset()
b = Builder(offset=(0, 0, -0.2))
tube, box, profile = b.tube, b.box, b.profile
rod = lambda p0, p1, r, mat, verts=8: b.cyl(p0, p1, r, mat, verts=verts)

BEECH = material("Beech", "#c8a06a", 0.8)
BLUED = material("Blued", "#2e3440", 0.6)
BLACK = material("Black", "#1f2124", 0.9)
RUBBER = material("Rubber", "#5a2f22", 0.95)
BRASS = material("Brass", "#b89243", 0.5)
GLASS = material("Glass", "#20384a", 0.15)

# ---------------------------------------------------------------- stock: straight sporter, slim forend
profile([
    (0.000, -0.012), (0.240, -0.016), (0.300, -0.040), (0.340, -0.042),                   # comb and wrist
    (0.385, -0.018), (0.400, -0.010), (0.790, -0.010),                                    # barrel channel
    (0.790, -0.030), (0.760, -0.042), (0.480, -0.052), (0.400, -0.060),                   # forend underside
    (0.368, -0.074), (0.335, -0.110), (0.300, -0.116), (0.270, -0.100),                   # shallow grip
    (0.180, -0.108), (0.000, -0.128),                                                     # toe line
], 0.020, BEECH, taper=lambda y: 1.0 if y < 0.45 else 1.0 - 0.3 * (y - 0.45) / 0.34)
box(-0.022, 0.022, -0.014, 0.0, -0.131, -0.010, RUBBER)                                   # butt plate
box(-0.0215, 0.0215, 0.755, 0.790, -0.044, -0.008, BLACK)                                 # forend tip

# ---------------------------------------------------------------- action
tube(0.0135, 0.0135, 0.385, 0.560, 0.0, BLUED, verts=10)                                  # receiver
box(-0.0135, 0.0135, 0.385, 0.560, -0.022, 0.0, BLUED)
# The bolt is an object of its own, so that the game can turn and pull it back after a shot.
bolt = Builder(offset=(0, 0, -0.2))
bolt.tube(0.0095, 0.0095, 0.350, 0.385, 0.0, BLUED, verts=8)                              # bolt end
bolt.cyl((0.011, 0.420, -0.002), (0.040, 0.414, -0.020), 0.0038, BLUED, verts=8)          # bolt handle
bolt.ball((0.043, 0.413, -0.022), 0.0085, BRASS)
box(-0.010, 0.010, 0.455, 0.505, -0.082, -0.050, BLACK)                                   # small magazine
box(-0.004, 0.004, 0.375, 0.450, -0.088, -0.084, BRASS)                                   # trigger guard
box(-0.004, 0.004, 0.446, 0.450, -0.088, -0.054, BRASS)
box(-0.002, 0.002, 0.405, 0.411, -0.080, -0.056, BLACK)                                   # trigger

# ---------------------------------------------------------------- barrel with front sight
tube(0.0095, 0.0075, 0.555, 1.050, 0.0, BLUED, verts=10)
tube(0.0090, 0.0090, 1.050, 1.062, 0.0, BLACK, verts=8)                                   # crown
box(-0.006, 0.006, 0.990, 1.030, 0.006, 0.014, BLUED)                                     # front sight ramp
box(-0.0012, 0.0012, 1.004, 1.016, 0.014, 0.030, BLACK)                                   # front sight post
tube(0.0118, 0.0118, 0.720, 0.735, -0.003, BLUED, verts=8)                                # barrel band

# ---------------------------------------------------------------- compact scope
SZ = 0.046
for y in (0.415, 0.530):                                                                  # rings
    box(-0.008, 0.008, y, y + 0.016, 0.012, SZ, BLACK)
    tube(0.0150, 0.0150, y, y + 0.016, SZ, BLACK, verts=10)
tube(0.0115, 0.0115, 0.360, 0.640, SZ, BLACK, verts=10)                                   # main tube
tube(0.0165, 0.0165, 0.300, 0.350, SZ, BLACK, verts=10)                                   # eyepiece
tube(0.0165, 0.0115, 0.350, 0.375, SZ, BLACK, verts=10)
tube(0.0140, 0.0140, 0.2985, 0.2995, SZ, GLASS, verts=10)                                 # ocular lens
tube(0.0115, 0.0180, 0.625, 0.660, SZ, BLACK, verts=10)                                   # objective bell
tube(0.0180, 0.0180, 0.660, 0.705, SZ, BLACK, verts=10)
tube(0.0160, 0.0160, 0.7055, 0.7065, SZ, GLASS, verts=10)                                 # objective lens
box(-0.013, 0.013, 0.468, 0.502, SZ - 0.013, SZ + 0.013, BLACK)                           # turret housing
rod((0, 0.485, SZ + 0.011), (0, 0.485, SZ + 0.030), 0.0100, BRASS)                        # elevation turret
rod((0.011, 0.485, SZ), (0.030, 0.485, SZ), 0.0095, BRASS)                                # windage turret

# ---------------------------------------------------------------- join and save
rifle = b.join("RifleSmallbore")
bolt.join("RifleSmallboreBolt")
save("rifle_smallbore.blend")
