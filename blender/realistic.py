# Prepares the realistic test assets of version 2 from Poly Haven downloads (all CC0, polyhaven.com).
#
#   blender --background --disable-autoexec --python blender/realistic.py -- <folder with the downloads>
#
# Expected in the folder (models as glTF with 1k textures, textures as 1k jpg named <id>_diff/_nor/_arm.jpg):
#   rifle/bolt_action_rifle_7_62_1k.gltf     rocks/rock_moss_set_01_1k.gltf     fir/fir_sapling_medium_1k.gltf
#   grass/grass_medium_01_1k.gltf            ammo/ammo_box_1k.gltf
#   tex/weathered_brown_planks_*.jpg         tex/hessian_230_*.jpg              tex/rusty_metal_02_*.jpg
#   tex/concrete_floor_worn_001_*.jpg        tex/fine_grained_wood_*.jpg        tex/green_metal_rust_*.jpg
# It also reads blender/stands.blend, targets.blend and rifle_smallbore.blend, so run those three scripts first.
# Writes to assets/real/:
#   rifle.glb   the rifle turned and placed like blender/rifle_smallbore.py: butt at the origin, barrel along +Y,
#               forend underside 0.252 m below the eye so it lies on the same sandbag
#   rocks.glb   six mossy rocks, reduced to about 1200 triangles each, centred, radius about 1
#   firs.png    (blender/shrink.py turns it into firs.webp) three firs rendered from the side under even light, side by side, with transparency;
#               the game draws them on crossed planes
#   stand.glb   the timber deck of stands.py with wood texture and rounded edges, a burlap sandbag
#               in the same place and a real ammunition box
#   stand_range.glb   the bench of stands.py the same way, on a concrete slab
#   rifle_smallbore.glb   the rifle of rifle_smallbore.py with a walnut stock and rounded edges
#   frame_wood.glb, frame_steel.glb, gong.glb   the target stands and plate of targets.py with wood, painted steel
#               and rusty metal textures
#   grass.png   four grass tufts rendered the same way as the firs
# sky.jpg, ground.jpg and ground_far.jpg are not written here. They are a sky photo scaled to 4096 x 2048 and two
# ground textures (grass with stones for close up, an aerial view of rocky ground for the distance), both turned
# into greyscale around middle grey so that they only add light and dark to the terrain colours.

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

SRC = sys.argv[sys.argv.index("--") + 1]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "real")
os.makedirs(OUT, exist_ok=True)


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, path))
    return [o for o in bpy.data.objects if o.type == 'MESH']


def export(name, objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name), export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_image_format='JPEG', export_image_quality=82)   # JPEG keeps the files small


def world_verts(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]


def bake(o, m):
    """Moves the mesh data itself, so the object keeps an identity transform."""
    o.data.transform(m @ o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.data.update()


# ---------------------------------------------------------------- rifle
meshes = load("rifle/bolt_action_rifle_7_62_1k.gltf")
body = max(meshes, key=lambda o: len(o.data.polygons))
vs = world_verts(body)
butt = min(v.x for v in vs)                                             # the source lies along +X, butt at -X
forend = min(v.z for v in vs if 0.56 < v.x - butt < 0.70)               # underside of the short forend, where it rests on the bag
m = Matrix.Translation((0, 0, -0.252 - forend)) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation((-butt, 0, 0))
for o in meshes:
    o.parent = None
for o in meshes:
    bake(o, m)
export("rifle.glb", meshes)
print("rifle: forend", round(forend, 3), "length", round(max(v.x for v in vs) - butt, 3))

# ---------------------------------------------------------------- rocks
meshes = sorted(load("rocks/rock_moss_set_01_1k.gltf"), key=lambda o: o.name)
for i, o in enumerate(meshes):
    o.parent = None
    bpy.context.view_layer.objects.active = o
    mod = o.modifiers.new("Decimate", 'DECIMATE')
    mod.ratio = min(1, 500 / (len(o.data.polygons) * 2))                # the source is in quads; 500 triangles each,
                                                                        # because the game draws hundreds of rocks
    bpy.ops.object.modifier_apply(modifier=mod.name)
    vs = world_verts(o)
    lo = Vector([min(v[k] for v in vs) for k in range(3)])
    hi = Vector([max(v[k] for v in vs) for k in range(3)])
    size = max(hi.x - lo.x, hi.y - lo.y) / 2
    bake(o, Matrix.Scale(1 / size, 4) @ Matrix.Translation(-(lo + hi) / 2))
    o.name = o.data.name = "Rock%d" % (i + 1)
    for p in o.data.polygons:
        p.use_smooth = True
    print(o.name, "triangles about", len(o.data.polygons))
export("rocks.glb", meshes)

# ---------------------------------------------------------------- firs and grass, rendered to images
def render_tiles(meshes, width, height, out_name):
    """Renders every mesh from the side under even light and puts the pictures side by side into one image with
    transparency. Each plant stands on the bottom edge of its tile, centred. The game draws the tiles on crossed planes."""
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = width, height, 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)      # even light from all around:
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0            # the game adds the sun itself
    scene.world = world
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = 'ORTHO'
    cam_data.clip_end = 200
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    everything = [o for o in bpy.data.objects if o.type == 'MESH']
    tiles = []
    for o in meshes:
        for other in everything:
            other.hide_render = other is not o
        vs = world_verts(o)
        x0, x1 = min(v.x for v in vs), max(v.x for v in vs)
        top = max(v.z for v in vs)
        frame_h = max(top * 1.02, (x1 - x0) * 1.02 * height / width)    # the frame keeps the shape of the tile
        cam_data.ortho_scale = frame_h * max(1, width / height)         # ortho_scale spans the longer side
        cam.location = ((x0 + x1) / 2, -50, frame_h / 2)
        cam.rotation_euler = (math.radians(90), 0, 0)
        path = os.path.join(bpy.app.tempdir, o.name + ".png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path)
        tiles.append(np.array(img.pixels[:], dtype=np.float32).reshape(height, width, 4))
        print(o.name, "height", round(top, 2), "frame", round(frame_h, 2))
    atlas = np.concatenate(tiles, axis=1)
    solid = atlas[..., 3] > 0.5                                         # give transparent pixels the average plant colour,
    atlas[..., :3][~solid] = atlas[..., :3][solid].mean(axis=0)         # so the edges do not turn dark when the image is scaled down
    out = bpy.data.images.new(out_name, width=atlas.shape[1], height=atlas.shape[0], alpha=True)
    out.pixels = atlas.ravel()
    out.filepath_raw = os.path.join(OUT, out_name)
    out.file_format = 'PNG'
    out.save()


render_tiles(sorted(load("fir/fir_sapling_medium_1k.gltf"), key=lambda o: o.name), 512, 1024, "firs.png")
grass = {o.name: o for o in load("grass/grass_medium_01_1k.gltf")}
render_tiles([grass["grass_medium_01_%s_LOD0" % n] for n in ("large_a", "large_b", "large_c", "small_a")], 256, 256, "grass.png")


# ================================================================ textured versions of our own models
BLEND = os.path.dirname(os.path.abspath(__file__))


def textured(name, tex, metallic=False):
    """Material with colour, normal and roughness images of a Poly Haven texture."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]

    def image(suffix, data=False):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(os.path.join(SRC, "tex", "%s_%s.jpg" % (tex, suffix)))
        if data:
            n.image.colorspace_settings.name = 'Non-Color'
        return n

    nt.links.new(image("diff").outputs["Color"], bsdf.inputs["Base Color"])
    normal = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(image("nor", True).outputs["Color"], normal.inputs["Color"])
    nt.links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
    split = nt.nodes.new("ShaderNodeSeparateColor")                     # arm image: green = roughness, blue = metal
    nt.links.new(image("arm", True).outputs["Color"], split.inputs["Color"])
    nt.links.new(split.outputs["Green"], bsdf.inputs["Roughness"])
    if metallic:
        nt.links.new(split.outputs["Blue"], bsdf.inputs["Metallic"])
    return m


def plain(name, rgb, roughness, metallic):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m


def append(blend, name):
    with bpy.data.libraries.load(os.path.join(BLEND, blend)) as (src, dst):
        dst.objects = [name]
    o = dst.objects[0]
    bpy.context.scene.collection.objects.link(o)
    return o


def activate(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def remap(o, mapping, drop=()):
    """Deletes the faces of the materials in drop and replaces the others by name prefix."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    names = [m.name for m in o.data.materials]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[f.material_index].startswith(drop)], context='FACES') if drop else None
    bm.to_mesh(o.data)
    bm.free()
    for i, n in enumerate(names):
        for prefix, mat in mapping.items():
            if n.startswith(prefix):
                o.data.materials[i] = mat


def soften(o, width, segments=2, angle=40):
    """Rounds the hard edges a little and shades smoothly, so edges catch the light."""
    activate(o)
    mod = o.modifiers.new("Bevel", 'BEVEL')
    mod.width, mod.segments, mod.limit_method, mod.angle_limit = width, segments, 'ANGLE', math.radians(angle)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
    for mod in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def box_uv(o, tile, grain=True):
    """Projects the texture from the side each face looks at. With grain, U runs along the longest side of each
    separate part (a plank, a post), which is the direction of the wood grain in the texture."""
    import bmesh
    import random
    random.seed(3)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.verify()
    seen = set()
    for start in bm.faces:
        if start in seen:
            continue
        island, todo = [], [start]
        seen.add(start)
        while todo:
            f = todo.pop()
            island.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen:
                        seen.add(g)
                        todo.append(g)
        vs = {v for f in island for v in f.verts}
        ext = [max(v.co[k] for v in vs) - min(v.co[k] for v in vs) for k in range(3)]
        long_axis = ext.index(max(ext))
        ou, ov = random.random(), random.random()
        for f in island:
            n = [abs(c) for c in f.normal]
            drop = n.index(max(n))
            axes = [k for k in range(3) if k != drop]
            if grain and long_axis in axes and axes[0] != long_axis:
                axes.reverse()
            for l in f.loops:
                l[uv].uv = (l.vert.co[axes[0]] / tile + ou, l.vert.co[axes[1]] / tile + ov)
    bm.to_mesh(o.data)
    bm.free()


def drop_faces(o, test):
    """Deletes the faces for which test(material name, face centre) is true."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    names = [m.name for m in o.data.materials]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(names[f.material_index], f.calc_center_median())], context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def sandbag(cx, cy, top, bottom, half_x, half_y, burlap):
    """Filled burlap sandbag: boxy with rounded corners, flat underside at bottom, both ends pinched flat like a sewn
    seam, the cloth bulging beside a shallow groove in the middle. The groove, where the rifle lies, is at top."""
    import random
    random.seed(11)
    step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (v - a) / (b - a))))
    bpy.ops.mesh.primitive_cube_add(size=1)
    bag = bpy.context.active_object
    bag.name = bag.data.name = "Sandbag"
    sub = bag.modifiers.new("Subdivision", 'SUBSURF')
    sub.levels = 4
    bpy.ops.object.modifier_apply(modifier=sub.name)
    half_z = (top - bottom) / 1.75
    for v in bag.data.vertices:
        d = v.co.normalized()
        x, y, z = (math.copysign(abs(c) ** 0.45, c) for c in d)         # from a ball to a box with rounded corners
        pinch = step(0.72, 1.0, abs(x))                                 # sewn ends: thin and a little wider
        z *= 1 - 0.8 * pinch
        y *= 1 + 0.08 * pinch
        if z > 0:
            z *= 1 + 0.13 * step(0.12, 0.45, abs(x)) * (1 - pinch)      # bulges left and right of the groove
        z += 0.035 * math.sin(x * 11 + y * 5) * math.sin(y * 7 - x * 3) * (1 - pinch) + random.uniform(-0.008, 0.008)   # folds
        z = max(z, -0.75)                                               # flat underside
        y *= 1 + 0.06 * step(0.2, -0.75, z)                             # sags outwards towards the bottom
        v.co = (x * half_x + cx, y * half_y + cy, top - half_z + z * half_z)
    for p in bag.data.polygons:
        p.use_smooth = True
    bag.data.materials.append(burlap)
    box_uv(bag, 0.27, grain=False)
    return bag


def ammo_box(place):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, "ammo", "ammo_box_1k.gltf"))
    ammo = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in ammo:
        o.parent = None
    for o in ammo:
        bake(o, place)
    return ammo


def fresh():
    """Empty scene with the materials shared by our own models."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return {
        "wood": textured("Wood", "weathered_brown_planks"), "burlap": textured("Burlap", "hessian_230"),
        "rusty": textured("RustyMetal", "rusty_metal_02", metallic=True), "concrete": textured("Concrete", "concrete_floor_worn_001"),
        "stock": textured("Stock", "fine_grained_wood"), "paint": textured("PaintedSteel", "green_metal_rust", metallic=True),
        "iron": plain("Iron", (0.03, 0.03, 0.035), 0.55, 0.9), "blued": plain("Blued", (0.022, 0.026, 0.035), 0.32, 0.95),
        "black": plain("Black", (0.012, 0.012, 0.013), 0.6, 0.3), "rubber": plain("Rubber", (0.09, 0.03, 0.02), 0.9, 0),
        "brass": plain("Brass", (0.55, 0.36, 0.09), 0.3, 1), "glass": plain("Glass", (0.01, 0.03, 0.06), 0.05, 0.6),
        "olive": plain("Olive", (0.09, 0.11, 0.05), 0.55, 0.2), "yellow": plain("SafetyYellow", (0.7, 0.4, 0.02), 0.6, 0.1),
    }


# ---------------------------------------------------------------- shooting stand of version 2 (Bergtal)
M = fresh()
stand = append("stands.blend", "StandValley")
remap(stand, {"Plank": M["wood"], "Beam": M["wood"]}, drop=("Canvas", "Olive"))
soften(stand, 0.006)
box_uv(stand, 1.8)
bag = sandbag(0.08, 0.805, 1.32, 1.2065, 0.17, 0.105, M["burlap"])      # place of the bag in stands.py; top at 1.32 m
ammo = ammo_box(Matrix.Translation((-1.34, 0.66, 0.08)) @ Matrix.Rotation(math.radians(25), 4, 'Z') @ Matrix.Scale(1.6, 4))
export("stand.glb", [stand, bag] + ammo)

# ---------------------------------------------------------------- bench of version 1 (Schiessstand)
M = fresh()
TOP = 1.155
bench = append("stands.blend", "StandRange")
drop_faces(bench, lambda name, c: name.startswith("Canvas") or (name.startswith(("Olive", "Iron")) and c.x < 0))   # bags and ammo box
remap(bench, {"Plank": M["wood"], "Beam": M["wood"], "Concrete": M["concrete"], "Olive": M["olive"], "Brass": M["brass"],
              "Iron": M["iron"], "Glass": M["glass"]})
soften(bench, 0.004)
box_uv(bench, 1.8)
bag = sandbag(0, 0.88, TOP + 0.19, TOP, 0.20, 0.11, M["burlap"])        # top as in stands.py, the rifle rests there
ammo = ammo_box(Matrix.Translation((-0.52, 0.70, TOP)) @ Matrix.Rotation(math.radians(-15), 4, 'Z'))
export("stand_range.glb", [bench, bag] + ammo)

# ---------------------------------------------------------------- small-bore rifle of version 1
M = fresh()
parts = [append("rifle_smallbore.blend", name) for name in ("RifleSmallbore", "RifleSmallboreBolt")]   # the game moves the bolt
for o in parts:
    remap(o, {"Beech": M["stock"], "Blued": M["blued"], "Black": M["black"], "Rubber": M["rubber"], "Brass": M["brass"], "Glass": M["glass"]})
    soften(o, 0.004, segments=3, angle=50)
    box_uv(o, 0.5, grain=False)
export("rifle_smallbore.glb", parts)

# ---------------------------------------------------------------- target stands and gong
M = fresh()
frame = append("targets.blend", "FrameWood")
remap(frame, {"Timber": M["wood"], "Iron": M["iron"]})
soften(frame, 0.008)
box_uv(frame, 1.8)
export("frame_wood.glb", [frame])
frame = append("targets.blend", "FrameSteel")
remap(frame, {"FrameSteel": M["paint"], "SafetyYellow": M["yellow"]})
soften(frame, 0.006)
box_uv(frame, 1.2, grain=False)
export("frame_steel.glb", [frame])
gong = append("targets.blend", "Gong")
remap(gong, {"Plate": M["rusty"], "Iron": M["iron"]})
soften(gong, 0.01)
box_uv(gong, 1.2, grain=False)
export("gong.glb", [gong])
