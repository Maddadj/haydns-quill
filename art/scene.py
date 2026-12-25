"""Haydn's Quill art, built in Blender 5 (bpy). Usage: python3 scene.py hero|die [samples]"""
import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
MODE = sys.argv[1] if len(sys.argv) > 1 else "hero"
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 96
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
C = S.collection

def mat(name, base=(.1, .1, .1), rough=.6, metal=0, emit=None, es=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    return m

def obj(me, name, m=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = loc
    if m: o.data.materials.append(m)
    return o

def prim(fn, name, m, loc=(0, 0, 0), smooth=False, **kw):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); fn(bm, **kw); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return obj(me, name, m, loc)

M_DIE = mat("die", (.01, .02, .16), .1, .85, (.02, .08, .6), .22)
M_EDGE = mat("edge", (0, 0, 0), .5, 0, (.15, .75, 1), 9)
M_NUM = mat("num", (0, 0, 0), .5, 0, (.8, .75, 1), 3.2)
M_ROCK = mat("rock", (.018, .014, .035), .9)
M_STONE = mat("stone", (.03, .026, .055), .75)
M_CYAN = mat("cyan", (0, 0, 0), .5, 0, (.12, .7, 1), 7)
M_VIO = mat("vio", (0, 0, 0), .5, 0, (.45, .2, 1), 7)
M_BOLT = mat("bolt", (0, 0, 0), .5, 0, (.75, .7, 1), 22)

# ---- the d20
DIE = Vector((0, 0, 2.55)); R = 1.3
die = prim(bmesh.ops.create_icosphere, "d20", M_DIE, DIE, subdivisions=1, radius=R)
# turn one face toward the camera
cam_dir = (Vector((0, -9.5, 2.3)) - DIE).normalized() if MODE == "hero" else Vector((0, -1, 0))
f0 = max(die.data.polygons, key=lambda p: p.normal.dot(Vector((0, -1, .25)).normalized()))
die.rotation_mode = "QUATERNION"; die.rotation_quaternion = f0.normal.rotation_difference(cam_dir)
bpy.context.view_layer.update()
# make the front triangle point up
c0 = die.matrix_world @ f0.center; v0 = max((die.matrix_world @ die.data.vertices[i].co for i in f0.vertices), key=lambda v: v.z)
up = (v0 - c0); up -= up.project(cam_dir); ang = up.normalized().angle(Vector((0, 0, 1)) - Vector((0, 0, 1)).project(cam_dir))
sign = 1 if up.cross(Vector((0, 0, 1))).dot(cam_dir) > 0 else -1
die.rotation_quaternion = Matrix.Rotation(sign * ang, 4, cam_dir).to_quaternion() @ die.rotation_quaternion
bpy.context.view_layer.update()
wm = die.data.copy(); wm.materials.clear(); wire = obj(wm, "d20wire", M_EDGE, DIE); wire.rotation_mode = "QUATERNION"; wire.rotation_quaternion = die.rotation_quaternion
w = wire.modifiers.new("w", "WIREFRAME"); w.thickness = .03 if MODE == "hero" else .06; w.use_replace = True; w.offset = 1
if MODE == "hero":
    nums = [20, 2, 8, 14, 12, 6, 18, 4, 10, 16, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
    order = sorted(die.data.polygons, key=lambda p: -(die.matrix_world.to_3x3() @ p.normal).dot(cam_dir))
    for k, p in enumerate(order):
        n = (die.matrix_world.to_3x3() @ p.normal).normalized(); c = die.matrix_world @ p.center
        cu = bpy.data.curves.new("t", "FONT"); cu.body = str(nums[k]); cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = .62 if k == 0 else .4; cu.extrude = .004
        t = obj(cu, "n", M_NUM, c + n * .012)
        vz = Vector((0, 0, 1)) - Vector((0, 0, 1)).project(n)
        if vz.length < .1: vz = Vector((0, 1, 0)) - Vector((0, 1, 0)).project(n)
        y = vz.normalized(); x = y.cross(n)
        t.matrix_world = Matrix.Translation(c + n * .012) @ Matrix((x, y, n)).transposed().to_4x4()

if MODE == "hero":
    # ---- rune rings
    for rad, m, tilt in ((2.05, M_CYAN, (.32, .1, 0)), (2.45, M_VIO, (-.2, -.28, 0))):
        me = bpy.data.meshes.new("ring"); bm = bmesh.new()
        bmesh.ops.create_circle(bm, segments=96, radius=rad); bm.to_mesh(me); bm.free()
        o = obj(me, "ring", m, DIE); o.rotation_euler = tilt
        sk = o.modifiers.new("s", "SKIN"); [setattr(v, "radius", (.011, .011)) for v in o.data.skin_vertices[0].data]
        for i in range(30):
            a = i / 30 * math.tau; h = random.choice((.1, .16, .22))
            g = prim(bmesh.ops.create_cube, "glyph", m, size=1); g.scale = (.035, .018, h); g.parent = o
            g.location = (math.cos(a) * (rad + .16), math.sin(a) * (rad + .16), 0); g.rotation_euler = (math.pi / 2, random.uniform(-.5, .5), a)
    # ---- ground, pedestal, standing stones, shards
    g = prim(bmesh.ops.create_grid, "ground", M_ROCK, x_segments=120, y_segments=120, size=30)
    tex = bpy.data.textures.new("n", "CLOUDS"); tex.noise_scale = 2.2; tex.noise_depth = 4
    d = g.modifiers.new("d", "DISPLACE"); d.texture = tex; d.strength = 1.4; d.mid_level = .62
    for p in g.data.polygons: p.use_smooth = True
    for r1, h, z in ((1.25, .5, .25), (1.65, .22, .0), (.95, .16, .58)):
        pd = prim(bmesh.ops.create_cone, "ped", M_STONE, (0, 0, z), cap_ends=True, segments=10, radius1=r1, radius2=r1 * .92, depth=h)
    glow = prim(bmesh.ops.create_circle, "padglow", M_CYAN, (0, 0, .67), cap_ends=True, segments=10, radius=.7)
    for i in range(9):
        a = i / 9 * math.tau + .35; rr = random.uniform(5.2, 7.5); h = random.uniform(2.6, 5.2)
        if abs(math.sin(a)) > .2 and math.sin(a) < 0 and abs(math.cos(a)) < .5: continue
        s = prim(bmesh.ops.create_cube, "menhir", M_STONE, (math.cos(a) * rr, math.sin(a) * rr + 2.5, h / 2 - .4), size=1)
        s.scale = (random.uniform(.6, .95), random.uniform(.45, .7), h); s.rotation_euler = (random.uniform(-.1, .1), random.uniform(-.1, .1), a + random.uniform(-.4, .4))
        bv = s.modifiers.new("b", "BEVEL"); bv.width = .08
        for k in range(3):
            r = prim(bmesh.ops.create_cube, "rune", random.choice((M_CYAN, M_VIO)), size=1); r.parent = s
            r.scale = (.28, .02 / s.scale.y * .5, .035); r.location = (random.uniform(-.1, .1), -.5, .22 - k * .16); r.rotation_euler = (0, random.choice((0, .5, -.5, 1.57)), 0)
    tex2 = bpy.data.textures.new("n2", "VORONOI"); tex2.noise_scale = .6
    for i in range(26):
        a = random.uniform(0, math.tau); rr = random.uniform(3.3, 7); z = random.uniform(.9, 5.6)
        s = prim(bmesh.ops.create_icosphere, "shard", M_ROCK, (math.cos(a) * rr, math.sin(a) * rr * .6 + .5, z), subdivisions=2, radius=random.uniform(.08, .32))
        s.scale = (1, random.uniform(.5, 1), random.uniform(.6, 1.9)); s.rotation_euler = [random.uniform(0, 3) for _ in "xyz"]
        dd = s.modifiers.new("d", "DISPLACE"); dd.texture = tex2; dd.strength = .12
    # ---- lightning
    def bolt(a, b, jit, n=14, depth=.016, branch=True):
        pts = [a.lerp(b, i / n) + Vector([random.uniform(-jit, jit) for _ in "xyz"]) * (0 if i in (0, n) else 1) for i in range(n + 1)]
        cu = bpy.data.curves.new("bolt", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = depth
        sp = cu.splines.new("POLY"); sp.points.add(n)
        for p, q in zip(sp.points, pts): p.co = (*q, 1)
        obj(cu, "bolt", M_BOLT)
        if branch:
            for k in (4, 8):
                bolt(pts[k], pts[k] + Vector((random.uniform(-2, 2), random.uniform(-.5, 1.5), random.uniform(-2.6, -1))), jit * .6, 6, depth * .6, False)
    bolt(Vector((-4.6, 2.5, 9)), DIE + Vector((-.9, 0, .95)), .32)
    bolt(Vector((4.2, 3, 9)), DIE + Vector((.95, .1, .9)), .3)
    bolt(Vector((-7.5, 8, 9.5)), Vector((-6.5, 6, .4)), .45, 16, .013)
    bolt(Vector((8, 9, 9.5)), Vector((7.2, 7, .5)), .45, 16, .013)
    # ---- lights
    for loc, col, e in (((0, 0, 1.2), (.2, .75, 1), 160), ((-4.5, 3, 4.5), (.45, .2, 1), 700), ((4.5, 2, 1.5), (1, .15, .65), 380), ((0, -6, 4.5), (.3, .4, 1), 50), ((-3.4, 1, 6), (.75, .7, 1), 200), ((3.2, 1.5, 6), (.75, .7, 1), 200), ((-2.2, -2.5, 3.4), (.3, .6, 1), 55)):
        l = bpy.data.lights.new("l", "POINT"); l.energy = e; l.color = col; l.shadow_soft_size = .4; obj(l, "l", loc=loc)
else:
    for loc, col, e in (((-3.5, -2, 3.2), (.5, .3, 1), 420), ((3.5, -1.5, -2.2), (1, .25, .75), 330), ((2.5, -2.5, 3.5), (.3, .7, 1), 160)):
        l = bpy.data.lights.new("l", "POINT"); l.energy = e; l.color = col; obj(l, "l", loc=DIE + Vector(loc) - Vector((0, 0, 2.5)))

# ---- world: nebula and stars
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; nt = W.node_tree; N = nt.nodes; L = nt.links
bg = N["Background"]; tc = N.new("ShaderNodeTexCoord")
n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.2; n1.inputs["Detail"].default_value = 8
r1 = N.new("ShaderNodeValToRGB"); e = r1.color_ramp.elements; e[0].position = .38; e[0].color = (.004, .003, .02, 1); e[1].position = .78; e[1].color = (.16, .05, .42, 1)
m_ = r1.color_ramp.elements.new(.6); m_.color = (.02, .04, .2, 1)
n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.6; n2.inputs["Detail"].default_value = 6
r2 = N.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position = .6; r2.color_ramp.elements[0].color = (0, 0, 0, 1); r2.color_ramp.elements[1].position = .85; r2.color_ramp.elements[1].color = (.3, .03, .28, 1)
vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260
r3 = N.new("ShaderNodeValToRGB"); r3.color_ramp.elements[0].position = 0; r3.color_ramp.elements[0].color = (3, 3, 3.4, 1); r3.color_ramp.elements[1].position = .035; r3.color_ramp.elements[1].color = (0, 0, 0, 1)
a1 = N.new("ShaderNodeMixRGB"); a1.blend_type = "ADD"; a1.inputs[0].default_value = 1
a2 = N.new("ShaderNodeMixRGB"); a2.blend_type = "ADD"; a2.inputs[0].default_value = 1
for n in (n1, n2, vo): L.new(tc.outputs["Generated"], n.inputs["Vector"])
L.new(n1.outputs[0], r1.inputs[0]); L.new(n2.outputs[0], r2.inputs[0]); L.new(vo.outputs["Distance"], r3.inputs[0])
L.new(r1.outputs[0], a1.inputs[1]); L.new(r2.outputs[0], a1.inputs[2]); L.new(a1.outputs[0], a2.inputs[1]); L.new(r3.outputs[0], a2.inputs[2]); L.new(a2.outputs[0], bg.inputs["Color"])
bg.inputs["Strength"].default_value = .42 if MODE == "hero" else .2

# ---- camera and render
cd = bpy.data.cameras.new("cam"); cam = obj(cd, "cam"); S.camera = cam
if MODE == "hero":
    cam.location = (0, -9.5, 2.3); cd.lens = 32; target = Vector((0, 0, 1.75)); S.render.resolution_x, S.render.resolution_y = 1600, 900
else:
    cam.location = DIE + Vector((0, -6.2, 0)); cd.lens = 70; target = DIE; S.render.resolution_x = S.render.resolution_y = 512; S.render.film_transparent = True
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 5
S.view_settings.view_transform = "Filmic" if "Filmic" in [i.identifier for i in type(S.view_settings).bl_rna.properties["view_transform"].enum_items] else S.view_settings.view_transform
S.render.image_settings.file_format = "PNG"; S.render.filepath = f"./{MODE}_raw.png"
bpy.context.view_layer.update()
p = world_to_camera_view(S, cam, DIE); print("DIE_AT", round(p.x, 4), round(1 - p.y, 4))
bpy.ops.render.render(write_still=True)
