"""Render the hero ribbon: an inflated, grainy "Z" (as in Zata).

Like the reference, the ribbon is a still 3D render, not live WebGL: phones
only download a picture.

Usage, from the repository root:
  blender -b --factory-startup -P site/tools/render-ribbon.py -- <out.png> [scale] [samples]
  python site/tools/export-ribbon.py <out.png>      (colour grading, WebP files in site/img)

Path points are CSS pixels on a 1440px-wide page (x, y, tube radius), so the
picture can be dropped on the layout 1:1. The frame is FRAME below; keep it in
step with `.ribbon` in site/styles.css.
"""
import math
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SCALE = float(argv[1]) if len(argv) > 1 else 1.25
SAMPLES = int(argv[2]) if len(argv) > 2 else 96

FRAME = (-96, 24, 1632, 1440)  # left, top, width, height in page pixels
UNIT = 100.0                   # page pixels per Blender unit

PATH = [
    (150, 310, 110), (150, 200, 114), (164, 80, 120), (212, -32, 130), (318, -120, 146),
    (480, -172, 164), (700, -164, 192), (920, -70, 212), (1104, 78, 212), (1238, 260, 190), (1322, 440, 142),
    (1346, 590, 100), (1296, 702, 76), (1170, 742, 62), (960, 706, 54),
    (700, 636, 50), (440, 560, 50), (262, 516, 56), (146, 548, 72),
    (112, 664, 92), (176, 812, 112), (330, 984, 124), (500, 1156, 120),
    (650, 1276, 98), (780, 1322, 78), (900, 1288, 78), (1004, 1180, 98),
    (1076, 1060, 120), (1106, 990, 126),
]


def catmull_rom(points, per_segment=60):
    """Centripetal-ish Catmull-Rom through every point, radius included."""
    p = np.array(points, dtype=float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, per_segment, endpoint=False):
            a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2
                              + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-2])
    return np.array(out)


def resample(line, step):
    """Even steps along the tube, finer toward the two poles so the caps stay round."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(line[:, :2], axis=0).T))]
    r0, r1, end = line[0, 2], line[-1, 2], d[-1]
    q = np.linspace(0, math.pi / 2, 160)
    s = np.r_[r0 * (1 - np.cos(q[1:])), np.arange(r0 + step, end - r1, step), end - r1 * (1 - np.cos(q[::-1][:-1]))]
    out = np.stack([np.interp(s, d, line[:, k]) for k in range(3)], 1)
    for dist, r in ((s, r0), (end - s, r1)):
        u = np.clip(dist / r, 0, 1)
        out[:, 2] *= np.sqrt(1 - (1 - u) ** 2)
    return out


def tube_mesh(line, around):
    """Sweep a circle along the path."""
    tang = np.gradient(line[:, :2], axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    normal = np.stack([-tang[:, 1], tang[:, 0]], 1)
    r = line[:, 2]
    ang = np.linspace(0, 2 * math.pi, around, endpoint=False)
    c, z = np.cos(ang), np.sin(ang)
    v = np.empty((len(line), around, 3))
    v[..., 0] = line[:, None, 0] + normal[:, None, 0] * r[:, None] * c
    v[..., 1] = -(line[:, None, 1] + normal[:, None, 1] * r[:, None] * c)
    v[..., 2] = r[:, None] * z
    n = len(line)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(around), indexing='ij')
    k = (j + 1) % around
    faces = np.stack([i * around + j, i * around + k, (i + 1) * around + k, (i + 1) * around + j], -1)
    return v.reshape(-1, 3) / UNIT, faces.reshape(-1, 4)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

STEP = 2.4 / max(SCALE, 0.5)
PLUMP = 1.1                     # overall thickness of the tube
line = catmull_rom(PATH)
line[:, 2] *= PLUMP
line = resample(line, STEP)
verts, faces = tube_mesh(line, int(520 * max(SCALE, 0.5)))
mesh = bpy.data.meshes.new('ribbon')
mesh.from_pydata(verts, [], faces)
mesh.shade_smooth()
ribbon = bpy.data.objects.new('ribbon', mesh)
scene.collection.objects.link(ribbon)


def displace(name, kind, size, strength, **props):
    """Real displacement, so the silhouette is crumbly too and not only the shading."""
    tex = bpy.data.textures.new(name, kind)
    tex.noise_scale = size
    for key, value in props.items():
        setattr(tex, key, value)
    mod = ribbon.modifiers.new(name, 'DISPLACE')
    mod.texture = tex
    mod.texture_coords = 'GLOBAL'
    mod.strength = strength
    mod.mid_level = 0.5


displace('swell', 'CLOUDS', 1.6, 0.05)
displace('pores', 'CLOUDS', 0.055, 0.026, noise_depth=2)
displace('grit', 'VORONOI', 0.04, 0.044)

# ── Material: saturated blue foam with frosted grains where light grazes it ──
mat = bpy.data.materials.new('foam')
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def node(kind, **inputs):
    n = nt.nodes.new(kind)
    for key, value in inputs.items():
        n.inputs[key].default_value = value
    return n


coord = node('ShaderNodeTexCoord')
grain = node('ShaderNodeTexNoise', Scale=21.0, Detail=3.0, Roughness=0.6)
patch = node('ShaderNodeTexNoise', Scale=1.5, Detail=2.0, Roughness=0.5)
facing = node('ShaderNodeLayerWeight', Blend=0.42)
for tex in (grain, patch):
    nt.links.new(coord.outputs['Object'], tex.inputs['Vector'])


def math_node(op, a, b):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    for socket, value in zip(n.inputs, (a, b)):
        if isinstance(value, (int, float)):
            socket.default_value = value
        else:
            nt.links.new(value, socket)
    return n.outputs[0]


# Frost = grain, thicker toward the silhouette and in some patches.
bias = math_node('ADD', math_node('MULTIPLY', facing.outputs['Facing'], 0.36),
                 math_node('MULTIPLY', patch.outputs[0], 0.15))
frost = nt.nodes.new('ShaderNodeValToRGB')
frost.color_ramp.elements[0].position = 0.74
frost.color_ramp.elements[1].position = 0.80
nt.links.new(math_node('ADD', grain.outputs[0], bias), frost.inputs['Fac'])

body = nt.nodes.new('ShaderNodeMix')
body.data_type = 'RGBA'
body.inputs['A'].default_value = (0.000, 0.225, 0.860, 1)
body.inputs['B'].default_value = (0.300, 0.850, 1.000, 1)
nt.links.new(frost.outputs['Color'], body.inputs['Factor'])
nt.links.new(next(o for o in body.outputs if o.type == 'RGBA'), bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.55
bsdf.inputs['Specular IOR Level'].default_value = 0.35
bsdf.inputs['Sheen Weight'].default_value = 0.22
bsdf.inputs['Sheen Tint'].default_value = (0.60, 0.90, 1.0, 1)
mesh.materials.append(mat)

# ── Light: soft key from the upper left, thin rim from the right, blue sky ──


def area(name, loc, size, energy, color):
    data = bpy.data.lights.new(name, 'AREA')
    data.size, data.energy, data.color = size, energy, color
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    target = bpy.data.objects.new(name + '-target', None)
    target.location = (7.2, -7.0, 0)
    scene.collection.objects.link(obj)
    scene.collection.objects.link(target)
    c = obj.constraints.new('TRACK_TO')
    c.target, c.track_axis, c.up_axis = target, 'TRACK_NEGATIVE_Z', 'UP_Y'


area('key', (-10, 12, 8), 5, 12500, (0.92, 1.0, 1.0))
area('rim', (26, -6, 0.5), 4, 6200, (0.88, 1.0, 0.90))
area('lift', (2, -24, 8), 9, 500, (0.55, 0.82, 1.0))
world = bpy.data.worlds.new('sky')
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.45, 0.78, 1.0, 1)
bg.inputs[1].default_value = 0.27
scene.world = world

# ── Camera: orthographic, framed exactly on FRAME ──
cam_data = bpy.data.cameras.new('cam')
cam_data.type = 'ORTHO'
cam_data.sensor_fit = 'HORIZONTAL'
cam_data.ortho_scale = FRAME[2] / UNIT
cam = bpy.data.objects.new('cam', cam_data)
cam.location = ((FRAME[0] + FRAME[2] / 2) / UNIT, -(FRAME[1] + FRAME[3] / 2) / UNIT, 30)
scene.collection.objects.link(cam)
scene.camera = cam

r = scene.render
r.engine = 'CYCLES'
r.resolution_x, r.resolution_y = round(FRAME[2] * SCALE), round(FRAME[3] * SCALE)
r.resolution_percentage = 100
r.film_transparent = True
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
r.filepath = OUT
scene.view_settings.view_transform = 'Standard'
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = 'GPU'
            break
    except TypeError:
        continue
bpy.ops.render.render(write_still=True)
print('RIBBON', OUT, r.resolution_x, r.resolution_y, len(verts), 'verts')
