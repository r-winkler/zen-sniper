# Builds the trees and rocks and exports them for the game.
#
#   blender --background --python blender/nature.py
#
# Writes assets/models/nature.glb with the objects Pine1, Pine2, Pine3, Rock1, Rock2, Rock3
# and blender/nature.blend. Running the script again overwrites both, including manual changes to the .blend.
#
# The game scatters these as instances (swapInstanced in index.html) and gives every instance its own size and tint:
#   - A pine stands on the origin, is 1.25 high and at most 1 in radius; the game scales it to 2-3.5 m by 7-15 m.
#     The trunk reaches below the ground so it also works on slopes.
#   - A rock is centred on the origin with a radius of about 1 and gets half buried.
#   - Materials whose name starts with "Tint" are multiplied with the instance colour, so their own colour is only
#     a brightness (white = full colour, grey = darker). "Bark" keeps its colour.

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Builder, export, material, reset, save

import bpy

reset()
random.seed(7)

TINT = material("TintFoliage", "#ffffff", 0.9)
TINT_DARK = material("TintFoliageDark", "#a9a9a9", 0.9)
TINT_ROCK = material("TintRock", "#ffffff", 0.9)
TINT_ROCK_DARK = material("TintRockDark", "#c4c4c4", 0.9)
BARK = material("Bark", "#6a4a2f", 0.9)


def tier(b, z0, z1, radius, n, jitter, droop, lean=(0.0, 0.0)):
    """One layer of branches: a cone whose rim is uneven and hangs down at every other tip."""
    turn = random.uniform(0, math.tau)
    rim = []
    for i in range(n):
        a = turn + math.tau * (i + random.uniform(-0.18, 0.18)) / n
        r = radius * (1 + random.uniform(-jitter, jitter)) * (1.0 if i % 2 else 0.78)
        rim.append((math.cos(a) * r + lean[0], math.sin(a) * r + lean[1], z0 - (droop if i % 2 else -droop * 0.6) + random.uniform(-0.012, 0.012)))
    apex = (lean[0] * 0.3, lean[1] * 0.3, z1)
    under = (lean[0], lean[1], z0 + (z1 - z0) * 0.22)
    b.mesh([apex] + rim, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], TINT)
    b.mesh([under] + rim, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)], TINT_DARK)


def pine(name, tiers, n=8, jitter=0.12, droop=0.035, trunk=0.075, lean=0.0):
    b = Builder()
    b.cyl((0, 0, -0.25), (0, 0, tiers[-1][1] - 0.1), trunk, BARK, r1=0.012, verts=6)
    for z0, z1, r in tiers:
        a = random.uniform(0, math.tau)
        tier(b, z0, z1, r, n, jitter, droop, (math.cos(a) * lean * r, math.sin(a) * lean * r))
    return b.join(name)


pines = [
    # full fir
    pine("Pine1", [(0.14, 0.52, 1.00), (0.33, 0.70, 0.84), (0.52, 0.88, 0.66), (0.72, 1.05, 0.48), (0.92, 1.25, 0.30)]),
    # slim and tall
    pine("Pine2", [(0.20, 0.50, 0.70), (0.36, 0.66, 0.62), (0.52, 0.82, 0.52), (0.68, 0.97, 0.42), (0.84, 1.12, 0.31), (1.00, 1.25, 0.20)],
         n=7, droop=0.045, trunk=0.06),
    # ragged, with a long bare trunk
    pine("Pine3", [(0.30, 0.66, 0.92), (0.52, 0.86, 0.74), (0.74, 1.06, 0.52), (0.94, 1.25, 0.30)],
         n=7, jitter=0.24, droop=0.05, trunk=0.08, lean=0.10),
]


def rock(name, squash, cuts, roughness=0.16):
    """Boulder: an icosphere pushed around at random, then sliced by a few flat cuts to get hard facets."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.active_object
    me = o.data
    for v in me.vertices:
        k = 1 + random.uniform(-roughness, roughness)
        v.co.x *= k * squash[0]
        v.co.y *= k * squash[1]
        v.co.z *= k * squash[2]
    for nx, ny, nz, d in cuts:                                  # flatten everything beyond the plane n * p = d onto it
        ln = math.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = nx / ln, ny / ln, nz / ln
        for v in me.vertices:
            over = v.co.x * nx + v.co.y * ny + v.co.z * nz - d
            if over > 0:
                v.co.x -= nx * over
                v.co.y -= ny * over
                v.co.z -= nz * over
    me.update()
    me.materials.append(TINT_ROCK)
    me.materials.append(TINT_ROCK_DARK)
    for p in me.polygons:
        p.use_smooth = False
        p.material_index = 1 if p.normal.z < -0.1 or random.random() < 0.18 else 0
    # tidy up faces that the cuts collapsed
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=0.02)
    bpy.ops.mesh.dissolve_degenerate()
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    o.name = me.name = name
    return o


rocks = [
    rock("Rock1", (1.0, 0.85, 0.75), [(0.3, 0.2, 1, 0.55), (1, 0.2, 0.3, 0.7), (-0.6, 1, 0.4, 0.6)]),                      # chunky block
    rock("Rock2", (1.1, 0.9, 0.5), [(0, 0.1, 1, 0.3), (-1, 0.3, 0.5, 0.75), (0.5, -1, 0.3, 0.65)], roughness=0.12),         # flat slab
    rock("Rock3", (0.8, 0.8, 1.0), [(1, 0, 0.6, 0.5), (-0.7, 0.7, 0.5, 0.55), (-0.2, -1, 0.7, 0.6)], roughness=0.2),        # pointed
]

save("nature.blend")
bpy.ops.object.select_all(action='DESELECT')
for o in pines + rocks:
    o.select_set(True)
    print(o.name, "faces:", len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "models", "nature.glb"),
                          export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
