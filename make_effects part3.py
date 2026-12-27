"""Builds the two sword effects for Dummy Fight and exports them.

Writes slash.glb, burst.glb and effects.js (the same two models as base64,
which index.html loads) next to this file. Tested with Blender 5.3.

  Command line:  blender --background --python make_effects.py
  Inside Blender: Scripting tab > Open > make_effects.py > Run Script

Shapes are written in game coordinates (x = character's left, y = up,
z = forward). Colours are NOT set here: each mesh part is tagged "edge",
"fill" or "core" and the game colours it from its CONFIG object.
"""
import base64
import math
import os
import random

import bpy

TAU = math.tau


def output_folder():
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
    if not os.path.isdir(here):                     # run from Blender's text editor
        here = os.path.dirname(bpy.path.abspath(bpy.context.space_data.text.filepath))
    return here


class Shape:
    """Collects triangles for one object. uv = (position along the arc, random seed)."""

    def __init__(self):
        self.verts, self.faces, self.uvs, self.mats = [], [], [], []

    def tri(self, points, layer, uvs=((0, 0), (0, 0), (0, 0))):
        start = len(self.verts)
        for x, y, z in points:
            self.verts.append((x, -z, y))           # Blender is z-up; the exporter turns it back
        self.faces.append((start, start + 1, start + 2))
        self.uvs.append(uvs)
        self.mats.append(("edge", "fill", "core").index(layer))

    def build(self, name, collection, location=(0, 0, 0)):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        for layer in ("edge", "fill", "core"):
            mesh.materials.append(bpy.data.materials.get(layer) or bpy.data.materials.new(layer))
        uv = mesh.uv_layers.new(name="UVMap")
        for poly in mesh.polygons:
            poly.material_index = self.mats[poly.index]
            for corner, loop in enumerate(poly.loop_indices):
                uv.data[loop].uv = self.uvs[poly.index][corner]
        obj = bpy.data.objects.new(name, mesh)
        x, y, z = location
        obj.location = (x, -z, y)
        collection.objects.link(obj)
        return obj


# ---------------------------------------------------------------- swing: flat ring
SPAN = math.radians(300)        # how far the trail reaches behind its pointed head


def arc_point(u, radius):
    a = -(1.0 - u) * SPAN       # u = 1 is the head (angle 0), u = 0 is the tail
    return (radius * math.sin(a), 0.0, radius * math.cos(a))


def arc_strip(shape, u0, u1, radius, width, teeth, rng, seed):
    """A jagged, pointed streak. 'teeth' are flame-like barbs on its inner side."""
    steps = max(8, int((u1 - u0) * 110))
    rows = []
    for i in range(steps + 1):
        s = i / steps
        u = u0 + (u1 - u0) * s
        taper = min(1.0, s * 2.2) ** 0.8 * min(1.0, (1.0 - s) * 9.0)    # long thin tail, sharp head
        outer = radius + width * 0.22 * taper + (rng.uniform(0, width * 0.1) if i % 3 == 0 else 0) * taper
        barb = teeth * width * rng.uniform(0.5, 1.3) if i % 5 == 0 else 0.0
        inner = radius - width * 0.78 * taper - barb * taper
        rows.append((u, outer, inner))
    for i in range(steps):
        (ua, oa, ia), (ub, ob, ib) = rows[i], rows[i + 1]
        # black outline, grey body slightly inside it, thin white-hot line
        for layer, lo, hi in (("edge", 0.0, 1.0), ("fill", 0.12, 0.86), ("core", 0.56, 0.76)):
            ra0, ra1 = ia + (oa - ia) * lo, ia + (oa - ia) * hi
            rb0, rb1 = ib + (ob - ib) * lo, ib + (ob - ib) * hi
            p0, p1 = arc_point(ua, ra0), arc_point(ua, ra1)
            p2, p3 = arc_point(ub, rb1), arc_point(ub, rb0)
            a, b = (ua, seed), (ub, seed)
            shape.tri((p0, p1, p2), layer, (a, a, b))
            shape.tri((p0, p2, p3), layer, (a, b, b))


def flame(shape, u, base_r, tip_r, thick, back, seed):
    """A curved barb that peels off the blade and sweeps back toward the tail."""
    steps = 8

    def rim(k, side, scale):
        t = k / steps
        radius = base_r + (tip_r - base_r) * t ** 1.4
        return arc_point(u - back * t, radius + side * thick * (1.0 - t) * scale)

    uv = ((u, seed),) * 3
    for layer, scale in (("edge", 1.0), ("fill", 0.5)):
        for k in range(steps):
            a, b = rim(k, -1, scale), rim(k, 1, scale)
            c, d = rim(k + 1, 1, scale), rim(k + 1, -1, scale)
            shape.tri((a, b, c), layer, uv)
            shape.tri((a, c, d), layer, uv)


def droplet(shape, u, radius, length, rng):
    seed = rng.random()
    du = length / SPAN
    tip, tail = arc_point(min(1, u + du), radius), arc_point(max(0, u - du), radius)
    out, inn = arc_point(u, radius + length * 0.28), arc_point(u, radius - length * 0.28)
    uv = ((u, seed),) * 3
    shape.tri((tail, out, tip), "edge", uv)
    shape.tri((tail, tip, inn), "edge", uv)
    shrink = lambda p: tuple(c * 0.55 + m * 0.45 for c, m in zip(p, arc_point(u, radius)))
    shape.tri((shrink(tail), shrink(out), shrink(tip)), "fill", uv)
    shape.tri((shrink(tail), shrink(tip), shrink(inn)), "fill", uv)


def make_slash(collection):
    rng = random.Random(4)
    shape = Shape()
    arc_strip(shape, 0.36, 1.00, 0.93, 0.25, 0.45, rng, 0.10)     # thick leading blade
    arc_strip(shape, 0.60, 0.985, 0.76, 0.15, 0.8, rng, 0.55)     # inner flames
    arc_strip(shape, 0.08, 0.55, 0.95, 0.085, 0.5, rng, 0.30)     # broken streaks toward the tail
    arc_strip(shape, 0.00, 0.30, 0.90, 0.055, 0.4, rng, 0.80)
    arc_strip(shape, 0.22, 0.47, 0.84, 0.04, 0.3, rng, 0.65)
    arc_strip(shape, 0.50, 0.88, 1.06, 0.04, 0.2, rng, 0.90)
    # flame tongues: long ones near the head, shorter toward the tail
    for u, tip_r, back in ((0.93, 0.56, 0.10), (0.86, 0.60, 0.09), (0.79, 0.57, 0.12), (0.70, 0.61, 0.10),
                           (0.61, 0.65, 0.09), (0.50, 0.70, 0.08), (0.42, 0.74, 0.07)):
        flame(shape, u, 0.82, tip_r, 0.050, back, 0.10)
    for u, tip_r, back in ((0.90, 1.14, 0.09), (0.76, 1.13, 0.10), (0.63, 1.11, 0.08), (0.47, 1.09, 0.09)):
        flame(shape, u, 0.95, tip_r, 0.036, back, 0.90)
    # arrow-head barbs flaring out from the leading end
    for tip_r, back in ((1.24, 0.095), (0.50, 0.125)):
        head, root_a, root_b = arc_point(0.995, 0.92), arc_point(0.955, 0.99), arc_point(0.955, 0.82)
        tip = arc_point(1.0 - back, tip_r)
        shape.tri((head, tip, root_a if tip_r > 1 else root_b), "edge", ((1, 0.2),) * 3)
        mid = arc_point(0.965, 0.92)
        shape.tri((head, tuple(m + (t - m) * 0.72 for t, m in zip(tip, mid)), mid), "fill", ((1, 0.2),) * 3)
    for _ in range(46):
        u = rng.random() ** 0.8
        droplet(shape, u, rng.choice((rng.uniform(1.04, 1.14), rng.uniform(0.58, 0.72))),
                rng.uniform(0.025, 0.08), rng)
    return [shape.build("slash", collection)]


# ---------------------------------------------------------------- hit: spiked burst (width = 1)
def add(*vectors):
    return tuple(sum(c) for c in zip(*vectors))


def mul(v, k):
    return tuple(c * k for c in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return mul(v, 1.0 / n)


def needle(shape, direction, start, length, width, layers):
    """A spike made of two crossed blades, so it has thickness from every side."""
    d = unit(direction)
    side_a = unit(cross(d, (0, 0, 1)))
    side_b = unit(cross(d, side_a))
    for side in (side_a, side_b):
        for layer, wide, long in layers:
            base = mul(d, start)
            shoulder = mul(d, start + length * long * 0.3)
            tip = mul(d, start + length * long)
            left, right = add(shoulder, mul(side, width * wide)), add(shoulder, mul(side, -width * wide))
            shape.tri((base, left, tip), layer)
            shape.tri((base, tip, right), layer)


def make_burst(collection):
    rng = random.Random(11)
    spikes = Shape()
    body = (("edge", 1.0, 1.0), ("fill", 0.66, 0.9), ("core", 0.17, 0.5))
    # The long spikes, placed by hand after the reference: (x, y) is where each tip ends up.
    major = ((0.00, 0.43), (-0.50, 0.37), (0.35, 0.37), (0.49, 0.21), (0.46, 0.03), (0.40, -0.17),
             (0.14, -0.27), (-0.12, -0.20), (-0.50, -0.15), (-0.47, 0.03), (-0.45, 0.19))
    for x, y in major:
        needle(spikes, (x, y, rng.uniform(-0.08, 0.08)), 0.02, math.hypot(x, y), 0.062, body)
    for i in range(34):                                          # shorter spikes filling the gaps
        a = TAU * i / 34 + rng.uniform(-0.06, 0.06)
        x, y = math.cos(a), math.sin(a) * (0.66 if math.sin(a) > 0 else 0.46)
        length = math.hypot(x, y) * rng.uniform(0.2, 0.34)
        needle(spikes, (x, y, rng.uniform(-0.25, 0.25)), 0.03, length, 0.038, body)
    for i in range(10):                                          # spikes poking out in depth
        a = TAU * i / 10
        needle(spikes, (math.cos(a) * 0.5, math.sin(a) * 0.4, 1 if i % 2 else -1), 0.02,
               rng.uniform(0.18, 0.3), 0.036, body)
    for i in range(18):                                          # white-hot centre
        a = TAU * i / 18
        needle(spikes, (math.cos(a), math.sin(a) * 0.65, rng.uniform(-0.2, 0.2)), 0.0,
               rng.uniform(0.11, 0.2) * (1.0 if i % 2 else 0.65), 0.03, (("core", 1.0, 1.0),))
    objects = [spikes.build("spikes", collection)]

    for i in range(30):                                          # loose shards, one object each
        a = rng.uniform(0, TAU)
        dist = rng.uniform(0.28, 0.52)
        centre = (math.cos(a) * dist, math.sin(a) * dist * 0.65, rng.uniform(-0.15, 0.15))
        d = unit(centre)
        side = unit(cross(d, (0, 0, 1)))
        size = rng.uniform(0.025, 0.055)
        shard = Shape()
        for layer, k in (("edge", 1.0), ("fill", 0.62)):
            tip, tail = mul(d, size * 1.6 * k), mul(d, -size * k)
            for s in (side, unit(cross(d, side))):
                shard.tri((tail, mul(s, size * 0.45 * k), tip), layer)
                shard.tri((tail, tip, mul(s, -size * 0.45 * k)), layer)
        objects.append(shard.build(f"shard_{i:02d}", collection, centre))
    return objects


# ---------------------------------------------------------------- export
def export(name, builder, folder):
    collection = bpy.data.collections.new(name + "_export")   # leaves your own scene untouched
    bpy.context.scene.collection.children.link(collection)
    objects = builder(collection)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    path = os.path.join(folder, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_normals=False, export_animations=False)
    for obj in objects:
        mesh = obj.data
        bpy.data.objects.remove(obj)
        bpy.data.meshes.remove(mesh)
    bpy.data.collections.remove(collection)
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def main():
    folder = output_folder()
    models = {"slash": export("slash", make_slash, folder), "burst": export("burst", make_burst, folder)}
    with open(os.path.join(folder, "effects.js"), "w", encoding="ascii") as f:
        f.write("// Generated by make_effects.py. Do not edit by hand.\n")
        f.write("window.SWORD_EFFECTS = {\n")
        for name, data in models.items():
            f.write(f'  {name}: "{data}",\n')
        f.write("};\n")
    print("Wrote slash.glb, burst.glb and effects.js to", folder)


main()
