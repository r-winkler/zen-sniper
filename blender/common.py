# Shared helpers for the model scripts in this folder. Not run on its own.
#
# Axes in Blender: +X right, +Z up. The glTF export maps Blender -Y to three.js +Z,
# so a part that should face the shooter faces -Y here, and a barrel points along +Y.
# Units are metres.

import math
import os

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, hex_color, roughness=0.7, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    bsdf.inputs["Base Color"].default_value = (lin(r), lin(g), lin(b), 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m


class Builder:
    """Collects simple parts and joins them into one flat-shaded object."""

    def __init__(self, offset=(0, 0, 0)):
        self.offset = Vector(offset)
        self.parts = []

    def _done(self, mat):
        o = bpy.context.active_object
        o.data.materials.append(mat)
        self.parts.append(o)
        return o

    def cyl(self, p0, p1, r0, mat, r1=None, verts=12, spin=0.0):
        """Cylinder (or cone, with r1) from p0 to p1. spin turns it around its own axis."""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r0, radius2=r0 if r1 is None else r1, depth=d.length,
                                        location=(p0 + p1) / 2 + self.offset, rotation=(0, 0, spin))
        o = self._done(mat)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        return o

    def tube(self, r0, r1, y0, y1, z, mat, x=0.0, verts=12):
        """Cylinder or cone along +Y: radius r0 at y0, r1 at y1."""
        return self.cyl((x, y0, z), (x, y1, z), r0, mat, r1=r1, verts=verts)

    def beam(self, p0, p1, w, h, mat):
        """Rectangular beam from p0 to p1, w wide and h deep."""
        o = self.cyl(p0, p1, math.sqrt(0.5), mat, verts=4, spin=math.pi / 4)
        o.scale = (w, h, 1)
        return o

    def box(self, x0, x1, y0, y1, z0, z1, mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) + self.offset)
        o = self._done(mat)
        o.scale = (x1 - x0, y1 - y0, z1 - z0)
        return o

    def ball(self, p, r, mat):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=Vector(p) + self.offset)
        return self._done(mat)

    def blob(self, p, size, mat, subdivisions=2):
        """Faceted lump, e.g. a sandbag: an icosphere squashed to size (x, y, z)."""
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=0.5, location=Vector(p) + self.offset)
        o = self._done(mat)
        o.scale = size
        return o

    def mesh(self, verts, faces, mat):
        """Free-form part from vertex positions and faces (lists of vertex indices, counter-clockwise from outside)."""
        me = bpy.data.meshes.new("Mesh")
        me.from_pydata([tuple(Vector(v) + self.offset) for v in verts], [], faces)
        me.update()
        o = bpy.data.objects.new("Mesh", me)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        return self._done(mat)

    def profile(self, points, half_width, mat, taper=None):
        """Side silhouette of (y, z) points extruded across X. taper(y) scales the width along the length."""
        me = bpy.data.meshes.new("Profile")
        bm = bmesh.new()
        w = lambda y: half_width * (taper(y) if taper else 1)
        off = self.offset
        left = [bm.verts.new((-w(y) + off.x, y + off.y, z + off.z)) for y, z in points]
        right = [bm.verts.new((w(y) + off.x, y + off.y, z + off.z)) for y, z in points]
        bm.faces.new(left)
        bm.faces.new(list(reversed(right)))
        n = len(points)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((left[j], left[i], right[i], right[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("Profile", me)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        return self._done(mat)

    def join(self, name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in self.parts:
            o.select_set(True)
        bpy.context.view_layer.objects.active = self.parts[0]
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bpy.ops.object.join()
        o = bpy.context.active_object
        bpy.context.scene.cursor.location = (0, 0, 0)          # origin at the scene origin, so the mesh data itself
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')        # carries the positions (the game instances raw geometry)
        o.name = o.data.name = name
        for p in o.data.polygons:
            p.use_smooth = False
        return o


def export(obj, glb_name):
    """Writes one object to assets/models/<glb_name>."""
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    os.makedirs(os.path.join(ROOT, "assets", "models"), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "assets", "models", glb_name), export_format='GLB',
                              use_selection=True, export_apply=True, export_yup=True)
    print(glb_name, "faces:", len(obj.data.polygons))


def save(blend_name):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", blend_name))
