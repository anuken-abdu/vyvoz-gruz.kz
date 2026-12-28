# 3D-сцены сайта vyvoz-gruz.kz (нужен пакет bpy). Запуск: python tools/scene3d.py <что> <ширина> <сэмплы> <папка>
# что: dvor (двор и машина), kabina (слой кабины поверх груза), item:<имя>, svc:<имя>
import bpy, bmesh, math, sys, random, json
from mathutils import Vector, noise, Matrix
WHAT, W, SPP, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rnd = random.Random(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in c) + (1,)
def mat(name, color, rough=.5, metal=0, coat=0, emit=0, vary=None, bump=None, stretch=None, trans=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    if emit: b.inputs["Emission Color"].default_value = lin(color); b.inputs["Emission Strength"].default_value = emit
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nt.links.new(tc.outputs["Object"], mp.inputs[0])
    if stretch: mp.inputs["Scale"].default_value = stretch
    def nz(s, d=6, r=.6):
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; n.inputs["Roughness"].default_value = r
        nt.links.new(mp.outputs[0], n.inputs["Vector"]); return n
    if vary:
        n = nz(vary[1]); r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[1].position = .68
        r.color_ramp.elements[0].color = lin(vary[0]); r.color_ramp.elements[1].color = lin(color)
        nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    if bump:
        n = nz(bump[0], 10, .65); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump[1]; bp.inputs["Distance"].default_value = .02
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m
M = dict(
  white=mat("white", "#eef0f1", .28, coat=.5), enamel=mat("enamel", "#f1f2f1", .2, coat=.6), dark=mat("dark", "#15181d", .55), rubber=mat("rubber", "#17181a", .85, bump=(60, .15)),
  glass=mat("glass", "#101820", .06, coat=1), steel=mat("steel", "#aeb4ba", .32, 1), chass=mat("chass", "#23272d", .6), orange=mat("orange", "#e67400", .34, coat=.35),
  plank=mat("plank", "#cfa877", .6, vary=("#b98f5e", 2.2), stretch=(1, 9, 9), bump=(9, .12)), oak=mat("oak", "#c79a68", .45, vary=("#b28250", 1.8), stretch=(9, 9, 1), coat=.15),
  oak2=mat("oak2", "#a97a4a", .5, vary=("#946638", 1.8), stretch=(9, 9, 1)), kraft=mat("kraft", "#d2a673", .8), tape=mat("tape", "#dcc39a", .35, coat=.4),
  bag=mat("bag", "#f4f5f3", .55, bump=(120, .12)), tie=mat("tie", "#f07a12", .6), fabric=mat("fabric", "#5f7f9f", .95, bump=(140, .35)), fabric2=mat("fabric2", "#7393b1", .95, bump=(140, .35)),
  asphalt=mat("asphalt", "#dfe4e8", .85, vary=("#d6dce1", 3)), paver=mat("paver", "#eef1f3", .8), curb=mat("curb", "#f7f8f9", .7),
  soil=mat("soil", "#ffffff", .7), panel=mat("panel", "#f4f6f7", .6), seam=mat("seam", "#d3dade", .8), plinth=mat("plinth", "#24384b", .55),
  win=mat("win", "#ffd9a0", .5, emit=2.2), wind=mat("wind", "#7fa6c4", .08, coat=1, vary=("#a9c9df", .35)), frame=mat("frame", "#24384b", .35, coat=.3), door=mat("door", "#24384b", .3, coat=.6),
  bark=mat("bark", "#8a6a4d", .85, vary=("#70533a", 6), bump=(20, .4)), leaf=mat("leaf", "#7fa653", .65, vary=("#628c3b", 5)), leafy=mat("leafy", "#c08a35", .75, vary=("#93702c", 5)), cutw=mat("cutw", "#d9b583", .7),
  brick=mat("brick", "#c9734f", .8, vary=("#b9643f", 5), bump=(30, .2)), concrete=mat("concrete", "#c3c9ce", .85, vary=("#b6bdc3", 4)), light=mat("light", "#fff3dc", .2, emit=1.2), red=mat("red", "#b3261a", .3, coat=.5), line=mat("line", "#f3f4f2", .7),
  orange2=mat("orange2", "#e67400", .4, coat=.2), steppe=mat("steppe", "#e3e9ee", .8),
  tarp=mat("tarp", "#1d3650", .42, coat=.12), blackp=mat("blackp", "#22262b", .45), screen=mat("screen", "#0d1218", .08, coat=1), green=mat("green", "#8fb562", .85, vary=("#7ba34f", 9), bump=(160, .6)))

# ---------- формы ----------
def link(me, m, name="o", smooth=False, bevel=0, seg=3):
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(M[m] if isinstance(m, str) else m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"
        for p in me.polygons: p.use_smooth = True
        o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o
def mesh(v, f, m, **k):
    me = bpy.data.meshes.new("m"); me.from_pydata(v, [], f); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return link(me, m, **k)
class G:   # группа: точка отсчёта и поворот вокруг Z
    def __init__(s, x=0, y=0, z=0, r=0): s.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, "Z")
    def put(s, o, x=0, y=0, z=0, rx=0, ry=0, rz=0):
        o.matrix_world = s.m @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X"); return o
def box(g, x, y, z, sx, sy, sz, m, bevel=.012, rx=0, ry=0, rz=0, seg=3):
    """x, y — центр, z — низ"""
    a, b, c = sx / 2, sy / 2, sz / 2; v = [(-a, -b, -c), (a, -b, -c), (a, b, -c), (-a, b, -c), (-a, -b, c), (a, -b, c), (a, b, c), (-a, b, c)]
    o = mesh(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, bevel=min(bevel, min(sx, sy, sz) * .45), seg=seg); return g.put(o, x, y, z + c, rx, ry, rz)
def cyl(g, x, y, z, r, h, m, rx=0, ry=0, rz=0, bevel=.008, n=48, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h); me = bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free()
    return g.put(link(me, m, bevel=bevel, seg=2), x, y, z, rx, ry, rz)
def torus(g, x, y, z, R, r, m, rx=90, sq=1.0):
    v, f = [], []; A, B = 64, 20
    for i in range(A):
        for j in range(B):
            a, b = 2 * math.pi * i / A, 2 * math.pi * j / B; cb = math.copysign(abs(math.cos(b)) ** .6, math.cos(b)); sb = math.copysign(abs(math.sin(b)) ** .6, math.sin(b))
            v.append(((R + r * cb) * math.cos(a), (R + r * cb) * math.sin(a), r * sb * sq))
    for i in range(A):
        for j in range(B): f.append((i*B+j, ((i+1) % A)*B+j, ((i+1) % A)*B+(j+1) % B, i*B+(j+1) % B))
    return g.put(mesh(v, f, m, smooth=True), x, y, z, rx)
def soft(g, x, y, z, sx, sy, sz, m, p=3.2, disp=.0, seed=0, rx=0, ry=0, rz=0, fr=3.0, n=5):
    """мягкое тело (суперэллипсоид) со складками; z — низ"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1)
    q = 2 / p; off = Vector((seed * 7.3, seed * 2.1, seed))
    for v in bm.verts:
        c = v.co.normalized(); k = (abs(c.x) ** p + abs(c.y) ** p + abs(c.z) ** p) ** (-1 / p)
        d = 1 + disp * noise.fractal(c * fr + off, 1, 2, 4); v.co = Vector((c.x * k * sx / 2 * d, c.y * k * sy / 2 * d, c.z * k * sz / 2 * d))
    me = bpy.data.meshes.new("s"); bm.to_mesh(me); bm.free(); return g.put(link(me, m, smooth=True), x, y, z + sz / 2, rx, ry, rz)
def tube(g, pts, r, m, res=4):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (a, b) in enumerate(zip(sp.points, pts)): a.co = (*b[:3], 1); a.radius = b[3] if len(b) > 3 else 1
    o = bpy.data.objects.new("t", cu); col.objects.link(o); cu.materials.append(M[m]); return g.put(o)
def prism(g, poly, y0, y1, m, bevel=0, fn=None, seg=4):
    """профиль (x, z), вытянутый по Y"""
    n = len(poly); v = [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
    if fn: v = [fn(*p) for p in v]
    f = [tuple(range(n)), tuple(range(2*n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return g.put(mesh(v, f, m, bevel=bevel, seg=seg))

# ---------- машина ----------
BED = (-3.45, 0.0, 1.98, .92)   # кузов: x от, x до, ширина, высота пола
def wheel(g, x, y, double=False):
    s = -1 if y < 0 else 1
    for k in ([0, .23] if double else [0]):
        yy = y - s * k
        torus(g, x, yy, .37, .27, .1, "rubber", sq=1.05); cyl(g, x, yy, .37, .215, .17, "steel", rx=90, bevel=.02)
    cyl(g, x, y + s * .075, .37, .15, .05, "chass", rx=90); cyl(g, x, y + s * .1, .37, .06, .05, "steel", rx=90)
    for i in range(6): a = math.pi * i / 3; cyl(g, x + .105 * math.cos(a), y + s * .1, .37 + .105 * math.sin(a), .013, .03, "steel", rx=90, n=8)
CW = 1.86
def taper(x, y, z): k = 1 - max(0, (z - 1.32)) * .16 - max(0, x - 1.3) * .1; return (x, y * k, z)
def headboard(g):
    x1, w, z = BED[1], BED[2], BED[3]; box(g, x1 - .045, 0, z, .04, w + .04, 1.0, "orange", .01)
    for s in (-1, 1): box(g, x1 - .05, s * (w / 2), z - .05, .07, .07, 1.08, "chass")
def cab(g):
    prof = [(.02, .46), (.02, 2.08), (.1, 2.2), (.3, 2.25), (.6, 2.24), (.8, 2.15), (1.4, 1.38), (1.72, 1.24), (1.9, 1.06), (1.96, .82), (1.96, .5), (1.86, .42), (.1, .42)]
    c = prism(g, prof, -CW / 2, CW / 2, "white", bevel=.045, fn=taper, seg=5)
    cut = cyl(g, 1.3, 0, .37, .46, 3, "dark", rx=90, bevel=0, n=64); b = c.modifiers.new("x", "BOOLEAN"); b.object = cut; b.operation = "DIFFERENCE"; c.modifiers.move(len(c.modifiers) - 1, 0); cut.hide_render = True
    cyl(g, 1.3, 0, .37, .45, CW - .5, "dark", rx=90, bevel=0)
    for s in (-1, 1):
        y = s * (CW / 2 + .004)
        def side(poly, m, t=.012, bv=.004): return prism(g, poly, y, y + s * t, m, bevel=bv, fn=taper)
        side([(.2, 1.4), (.2, 2.04), (.27, 2.1), (.66, 2.08), (1.2, 1.4)], "glass"); side([(.82, 1.38), (.82, 1.96), (.855, 1.93), (.855, 1.38)], "white", .02)
        side([(.13, .62), (.13, .635), (.84, .635), (.84, .62)], "chass", .003, 0); side([(.13, .62), (.13, 2.1), (.142, 2.1), (.142, .62)], "chass", .003, 0); side([(1.24, .84), (1.24, 1.36), (1.252, 1.36), (1.252, .84)], "chass", .003, 0)
        side([(.2, 1.2), (.2, 1.24), (.38, 1.24), (.38, 1.2)], "blackp", .025, .008); side([(.06, .5), (.06, .6), (.84, .6), (.84, .5)], "blackp", .02, .01)
        box(g, 1.3, s * (CW / 2 + .19), 1.42, .1, .2, .3, "blackp", .035); tube(g, [(1.22, s * (CW / 2 - .02), 1.45), (1.28, s * (CW / 2 + .1), 1.5)], .018, "blackp")
        box(g, 1.915, s * .66, .86, .1, .34, .17, "light", .05, ry=-14); box(g, 1.97, s * .74, .52, .03, .16, .06, "light", .012)
    # лобовое стекло, капот, решётка, бампер
    a, b2 = Vector((.86, 0, 2.11)), Vector((1.385, 0, 1.43)); L = (b2 - a).length; ang = math.degrees(math.atan2(a.z - b2.z, b2.x - a.x))
    box(g, (a.x + b2.x) / 2 + .018, 0, (a.z + b2.z) / 2 - .012 + .018, L, 1.5, .02, "glass", .008, ry=ang)
    for y in (-.38, .3): tube(g, [(1.37, y, 1.45), (1.12, y + .42, 1.79)], .009, "dark")
    box(g, 1.955, 0, .78, .03, .92, .2, "blackp", .02)
    for i in range(4): box(g, 1.972, 0, .805 + i * .045, .015, .86, .014, "steel", .003)
    box(g, 1.93, 0, .42, .16, CW * .93, .28, "blackp", .06); box(g, 2.012, 0, .5, .008, .52, .115, "line", .002)
def chassis(g):
    x0, x1, w, z = BED
    for s in (-1, 1): box(g, (x0 + .9) / 2, s * .36, .58, -x0 + .9, .08, .17, "chass")
    for x in (-3.0, -2.4, -1.5, -.6): box(g, x, 0, .72, .07, 1.7, .1, "chass")
    box(g, -1.2, -.72, .4, .75, .34, .3, "blackp", .05); cyl(g, -2.3, 0, .37, .06, 1.6, "chass", rx=90)
    for s in (-1, 1): wheel(g, -2.3, s * .84, True); wheel(g, 1.3, s * .8)
def bed(g, open_side=True, tarp=False, boards=True):
    x0, x1, w, z = BED; cx, L = (x0 + x1) / 2 - .03, x1 - x0 - .06
    box(g, cx, 0, z - .09, L, w, .06, "chass"); n = 9
    for i in range(n): box(g, cx, -w / 2 + w / n * (i + .5), z - .03, L, w / n - .008, .03, "plank", .004)
    if not boards:   # платформа: ровный пол, кант и гнёзда под ремни
        for q in (-1, 1):
            box(g, cx, q * (w / 2 + .012), z - .1, L + .02, .035, .1, "orange", .008)
            for k in range(9): box(g, x0 + .22 + k * (L - .4) / 8, q * (w / 2 + .035), z - .09, .07, .02, .075, "chass", .005)
        box(g, cx - L / 2 - .02, 0, z - .1, .035, w + .06, .1, "orange", .01); box(g, x1 - .045, 0, z, .04, w + .04, 1.0, "orange", .01)
        for k in range(5): box(g, x1 - .07, -w / 2 + .2 + k * (w - .4) / 4, z, .02, .05, 1.0, "chass", .004)
        for q in (-1, 1): box(g, x1 - .05, q * (w / 2), z - .05, .07, .07, 1.08, "chass"); box(g, x0 - .03, q * .72, .62, .04, .3, .12, "red", .02)
        return
    h = .42
    def board(y, zz, rx=0, m="orange"):
        o = box(g, cx, y, zz, L, .035, h, m, .01)
        for k in range(3): box(g, cx, y - .022, zz + .06 + k * .13, L - .06, .012, .035, m, .005)
        for k in (-1.5, -.5, .5, 1.5): box(g, cx + k * L / 4, y - .03, zz, .05, .015, h, "chass", .004)
    board(w / 2 + .02, z)
    if open_side and not tarp: board(-w / 2 - .035, z - h - .02)
    else: board(-w / 2 - .02, z)
    box(g, cx - L / 2 - .02, 0, z, .035, w + .06, h, "orange", .01)
    box(g, x1 - .045, 0, z, .04, w + .04, 1.0, "orange", .01)
    for k in range(5): box(g, x1 - .07, -w / 2 + .2 + k * (w - .4) / 4, z, .02, .05, 1.0, "chass", .004)
    for s in (-1, 1): box(g, x1 - .05, s * (w / 2 + .0), z - .05, .07, .07, 1.08, "chass"); box(g, cx - L / 2, s * (w / 2), z - .05, .07, .07, .52, "chass")
    box(g, x0 - .03, -.72, .62, .04, .3, .12, "red", .02); box(g, x0 - .03, .72, .62, .04, .3, .12, "red", .02)
    if tarp:
        prism(g, [(x0 - .02, z + h), (x0 - .02, z + 1.62), (x0 + .08, z + 1.7), (x1 - .16, z + 1.7), (x1 - .04, z + 1.62), (x1 - .04, z + h)], -w / 2 - .03, w / 2 + .03, "tarp", bevel=.05)
        for k in range(1, 6):
            xx = x0 + k * L / 6; box(g, xx, -w / 2 - .035, z + h, .035, .02, 1.24, "tarp", .008)
        for k in range(18): cyl(g, x0 + .1 + k * (L - .15) / 17, -w / 2 - .035, z + h + .06, .016, .01, "steel", rx=90, n=12, bevel=0)

# ---------- вещи: начало координат в центре низа ----------
def sack(g, x, y, z, seed=0, k=1.0, rz=0):   # гладкий мешок: корпус, горловина, завязка
    prof = [(0, 0), (.155, .0), (.2, .03), (.215, .12), (.21, .25), (.19, .36), (.14, .445), (.07, .485), (.045, .505), (.05, .53), (.085, .575), (.075, .6), (0, .585)]
    N, v, f = 56, [], []
    pts = []
    for i in range(len(prof) - 1):
        for t in range(6):
            p0, p1, p2, p3 = prof[max(0, i-1)], prof[i], prof[i+1], prof[min(len(prof)-1, i+2)]; u = t / 6
            pts.append(tuple(.5 * (2*p1[q] + (p2[q]-p0[q])*u + (2*p0[q]-5*p1[q]+4*p2[q]-p3[q])*u*u + (3*p1[q]-p0[q]-3*p2[q]+p3[q])*u**3) for q in (0, 1)))
    pts.append(prof[-1])
    for r, z0 in pts:
        for j in range(N):
            a = 2 * math.pi * j / N; w = min(1, max(0, (z0 - .3) / .15)) * (1 if z0 < .56 else .8)
            rr = max(r, .0005) * (1 + .055 * w * math.sin(9 * a + seed) + .02 * math.sin(3 * a + seed * 2.1)); sq = 1 - .1 * max(0, math.cos(4 * a)) * (1 - w) * .4
            v.append((rr * math.cos(a) * sq * k, rr * math.sin(a) * sq * k * .92, max(0, z0) * k))
    for i in range(len(pts) - 1):
        for j in range(N): f.append((i*N+j, i*N+(j+1) % N, (i+1)*N+(j+1) % N, (i+1)*N+j))
    g.put(mesh(v, f, "bag", smooth=True), x, y, z, rz=rz); torus(g, x, y, z + .507 * k, .05 * k, .013 * k, "tie", rx=0)
def bags(g, n=6, seed=1):
    P = [(-.44, -.22), (0, -.22), (.44, -.22), (-.44, .22), (0, .22), (.44, .22)]
    for i, (x, y) in enumerate(P[:n]): sack(g, x, y, 0, seed * 3 + i * 1.7, 1, (i * 37 + seed * 11) % 90)
def sofa(g):
    w = 1.78
    box(g, 0, 0, .1, w, .84, .2, "fabric", .05); soft(g, 0, .3, .22, w - .06, .3, .62, "fabric", 7, .012, 1)
    for s in (-1, 1): soft(g, s * (w / 2 - .1), -.02, .1, .23, .88, .5, "fabric", 6, .012, 2 + s)
    for s in (-1, 1): soft(g, s * .335, -.1, .27, .69, .64, .2, "fabric2", 6, .02, 5 + s); soft(g, s * .335, .14, .42, .66, .22, .42, "fabric2", 4.5, .03, 8 + s, rx=-12)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(g, sx * (w / 2 - .12), sy * .34, .05, .03, .1, "oak2", n=16)
def wardrobe(g):
    box(g, 0, 0, .06, 1.16, .54, 1.9, "oak", .012); box(g, 0, 0, 0, 1.1, .48, .08, "oak2"); box(g, 0, -.01, 1.95, 1.22, .58, .05, "oak2", .012)
    for s in (-1, 1): box(g, s * .288, -.282, .1, .56, .022, 1.82, "oak", .008); box(g, s * .288, -.296, .2, .4, .01, .62, "oak2", .006); box(g, s * .288, -.296, .98, .4, .01, .8, "oak2", .006); tube(g, [(s * .05, -.31, .92), (s * .05, -.335, .94), (s * .05, -.335, 1.1), (s * .05, -.31, 1.12)], .009, "steel")
def fridge(g):
    box(g, 0, .02, .04, .6, .58, 1.68, "enamel", .03, seg=4); box(g, 0, -.3, .06, .596, .06, 1.02, "enamel", .025, seg=4); box(g, 0, -.3, 1.1, .596, .06, .61, "enamel", .025, seg=4)
    tube(g, [(-.24, -.33, .72), (-.24, -.375, .74), (-.24, -.375, 1.02), (-.24, -.33, 1.04)], .012, "steel"); tube(g, [(-.24, -.33, 1.14), (-.24, -.375, 1.16), (-.24, -.375, 1.38), (-.24, -.33, 1.4)], .012, "steel"); box(g, 0, -.02, 0, .5, .5, .05, "dark")
def washer(g):
    box(g, 0, 0, .03, .6, .56, .82, "enamel", .025, seg=4); cyl(g, 0, -.285, .42, .2, .03, "steel", rx=90, bevel=.012); cyl(g, 0, -.3, .42, .155, .03, "glass", rx=90, bevel=.012); box(g, 0, -.282, .72, .57, .012, .1, "line", .004)
    cyl(g, .16, -.3, .77, .032, .03, "steel", rx=90); box(g, -.18, -.29, .745, .16, .012, .055, "white", .004); box(g, 0, 0, 0, .5, .46, .04, "dark"); box(g, -.02, -.29, .745, .1, .008, .04, "screen", .003)
def carton(g, x, y, z, sx, sy, sz, rz=0, tape=True):
    h = G(); h.m = g.m @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    box(h, 0, 0, 0, sx, sy, sz, "kraft", .008)
    if tape: box(h, 0, 0, sz - .001, sx + .002, .06, .003, "tape", 0); box(h, -sx / 2 - .0015, 0, sz - .12, .003, .06, .12, "tape", 0); box(h, sx / 2 + .0015, 0, sz - .12, .003, .06, .12, "tape", 0); box(h, 0, -sy / 2 - .001, sz * .52, .003, .002, sz * .48, "oak2", 0)
def boxes(g):
    carton(g, -.17, .0, 0, .44, .46, .4, 3); carton(g, .24, .02, 0, .36, .4, .34, -5); carton(g, -.14, .02, .4, .4, .4, .33, -7); carton(g, .23, .02, .34, .34, .34, .3, 9); carton(g, -.1, .0, .73, .32, .3, .25, 12)
def branch(g, base, d, L, r, rr, leaf=True, depth=0):
    p = Vector(base); d = Vector(d).normalized(); pts = []; n = 7
    for i in range(n + 1):
        pts.append((*p, 1 - .75 * i / n)); d = (d + Vector((rr.uniform(-.12, .12), rr.uniform(-.12, .12), rr.uniform(-.05, .08)))).normalized(); p = p + d * L / n
        if depth < 2 and i > 1 and rr.random() < .75: s = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(.1, 1))); branch(g, p, d * .9 + s * .7, L * .42, r * .5, rr, leaf, depth + 1)
        if leaf and depth and i > 1:
            for _ in range(4): q = p + Vector([rr.uniform(-.06, .06) for _ in range(3)]); LV.append((q, rr.uniform(.035, .06), rr))
    tube(g, pts, r, "bark", 2)
LV = []
def leaves(g, m="leaf"):
    v, f = [], []
    for q, s, rr in LV:
        a = Vector([rr.uniform(-1, 1) for _ in range(3)]).normalized(); b = a.cross(Vector((rr.random(), rr.random(), 1))).normalized(); k = len(v)
        v += [q - a * s, q + b * s * .45, q + a * s, q - b * s * .45]; f.append((k, k+1, k+2, k+3))
    if v: g.put(mesh([tuple(x) for x in v], f, m))
    LV.clear()
def branches(g, n=11, seed=3, h=1.35):
    rr = random.Random(seed)
    for i in range(n): a = 2 * math.pi * i / n; branch(g, (.1 * math.cos(a), .1 * math.sin(a), 0), (.13 * math.cos(a), .13 * math.sin(a), 1), h * rr.uniform(.8, 1.05), .02, rr)
    leaves(g)
    for z in (.32, .62): torus(g, 0, 0, z, .15 + z * .05, .014, "tie", rx=0)
ITEMS = {  # имя: (функция, место во дворе, место в кузове)
  "shkaf": (wardrobe, (-4.62, .95, 0, 0), (-1.42, .64, .92)), "holodilnik": (fridge, (-3.72, 1.0, 0, 0), (-.42, .6, .92)),
  "korobki": (boxes, (1.62, -2.3, 0, 0), (-2.42, .6, .92)), "stiralka": (washer, (-1.0, -2.25, 0, 0), (-3.06, .62, .92)),
  "divan": (sofa, (-2.55, -2.1, 0, 0), (-1.02, -.42, .92)), "meshki": (bags, (.35, -2.2, 0, 0), (-2.45, -.42, .92)), "vetki": (branches, (-4.75, -1.25, 0, 0), (-3.18, -.4, .92))}
def tree(g, x, y, h=1.5, r=.52, seed=1):
    cyl(g, x, y, h * .3, .045, h * .62, "bark", r2=.03)
    for i, (dx, dy, dz, k) in enumerate(((0, 0, 0, 1), (.24, -.12, -.16, .66), (-.24, .06, -.12, .7), (.05, .1, .3, .68))): soft(g, x + dx * r / .5, y + dy * r / .5, h * .62 + dz * r / .5, r * 2 * k, r * 2 * k, r * 1.9 * k, "leaf", 2, .1, seed * 5 + i, fr=4.5, n=5)
def yard():
    g = G(); X0, X1, Y0, Y1 = -5.6, 2.9, -3.1, 2.0
    def slab(x0, x1, y0, y1, z0, z1, m, bv=.01, seg=3): return box(g, (x0+x1)/2, (y0+y1)/2, z0, x1-x0, y1-y0, z1-z0, m, bv, seg=seg)
    slab(X0, X1, Y0, Y1 + .34, -.34, -.03, "soil", .05); slab(X0 + .02, X1 - .02, Y0 + .02, 1.2, -.05, -.006, "seam", 0)
    # крупная ровная плитка
    nx, ny = 10, 5; w, d = (X1 - X0 - .04) / nx, (1.2 - Y0 - .02) / ny
    for i in range(nx):
        for j in range(ny): x = X0 + .02 + i * w; y = Y0 + .02 + j * d; slab(x + .006, x + w - .006, y + .006, y + d - .006, -.03, 0, "asphalt", .005, 2)
    # газон вдоль дома и дорожка к двери
    D = -4.1
    slab(X0, X1, 1.2, 1.28, -.05, .06, "curb", .015); slab(D + .8, X1 - .02, 1.28, Y1, -.05, .045, "green", .01); slab(X0 + .02, D - .8, 1.28, Y1, -.05, .045, "green", .01); slab(D - .8, D + .8, 1.28, Y1, -.05, .07, "paver", .01)
    for x, sd in ((-2.55, 1), (-.85, 4)): soft(g, x, 1.66, .03, .62, .5, .42, "leaf", 2.4, .1, sd, fr=4)
    # современный дом: гладкий фасад, большие окна
    y = Y1; H = 3.3
    slab(X0, X1, y, y + .34, -.05, H, "panel", .03); slab(X0 - .0, X1 + .0, y - .02, y + .36, H - .16, H + .02, "plinth", .015)
    def window(x0, x1, z0=.55, z1=2.75, k=2):
        slab(x0, x1, y - .03, y + .05, z0, z1, "frame", .01); n = (x1 - x0 - .06) / k
        for q in range(k): slab(x0 + .05 + q * n, x0 + .01 + (q + 1) * n, y - .045, y, z0 + .05, z1 - .05, "wind", .004)
    window(-2.75, -1.15); window(-.55, 1.05); window(1.6, 2.6, k=1)
    # вход
    slab(D - .72, D + .72, y - .035, y + .05, .07, 2.55, "door", .012)
    for q in (-1, 1): slab(D + q * .335 - .3, D + q * .335 + .3, y - .06, y, .13, 2.48, "wind", .004); tube(g, [(D + q * .07, y - .12, .85), (D + q * .07, y - .12, 1.45)], .016, "steel")
    slab(D - 1.0, D + 1.0, y - .8, y + .05, 2.72, 2.84, "plinth", .02); slab(D - .95, D + .95, y - .802, y - .79, 2.745, 2.815, "orange", .004)
    tree(g, 2.25, 1.62, 1.75, .46, 2)
def bricks(g, x=0, y=0, nx=4, ny=2, nz=5):
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                if k == nz - 1 and i > 1: continue
                box(g, x + (i - (nx-1)/2) * .13 + rnd.uniform(-.008, .008), y + (j - (ny-1)/2) * .26, k * .068, .12, .25, .065, "brick", .006, rz=rnd.uniform(-2, 2))
def tyres(g, x=0, y=0, n=3):
    for i in range(n): torus(g, x + rnd.uniform(-.02, .02), y + rnd.uniform(-.02, .02), .11 + i * .2, .25, .1, "rubber", rx=0, sq=1.05)
def logs(g):
    for x, z in ((-.24, .12), (0, .12), (.24, .12), (-.12, .33), (.12, .33)):
        cyl(g, x, 0, z, .118, .8, "bark", rx=90, n=28); cyl(g, x, -.401, z, .104, .006, "cutw", rx=90, bevel=0); torus(g, x, -.404, z, .06, .003, "bark")
def olddoor(g, x=0, y=0, rz=0):
    h = G(); h.m = g.m @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(-9), 4, "X")
    box(h, 0, 0, 0, .82, .045, 2.0, "enamel", .008)
    for z, k in ((.16, .62), (.98, .82)): box(h, 0, -.026, z, .54, .012, k, "line", .01)
    cyl(h, .33, -.05, .98, .025, .05, "steel", rx=90); box(h, .28, -.085, .965, .13, .02, .025, "steel", .008)
def rubble(g, n=16, r=.55):
    for i in range(n): a = rnd.uniform(0, 6.28); q = r * rnd.random() ** .6; k = rnd.uniform(.12, .26); soft(g, q * math.cos(a), q * math.sin(a) * .7, max(0, .28 * (1 - q / r)) * rnd.random(), k, k * .8, k * .6, "concrete", 6, .12, i, rz=rnd.uniform(0, 180), rx=rnd.uniform(-20, 20), n=3)
def stove(g):
    box(g, 0, 0, .05, .6, .58, .8, "enamel", .015); box(g, 0, -.3, .18, .52, .02, .42, "glass", .015); tube(g, [(-.22, -.31, .65), (-.22, -.35, .65), (.22, -.35, .65), (.22, -.31, .65)], .011, "steel"); box(g, 0, -.295, .7, .58, .02, .12, "white", .005)
    for i in range(5): cyl(g, -.2 + i * .1, -.315, .76, .022, .03, "dark", rx=90)
    box(g, 0, 0, .85, .6, .58, .02, "dark", .006); box(g, 0, 0, 0, .54, .5, .05, "dark")
    for x in (-.14, .14):
        for y in (-.13, .13): torus(g, x, y, .885, .08, .008, "steel", rx=0)
def desk(g):
    box(g, 0, 0, .7, 1.5, .7, .035, "oak", .008); box(g, .5, .02, .05, .4, .6, .65, "plinth", .01)
    for i in range(3): box(g, .5, -.29, .08 + i * .21, .37, .015, .19, "panel", .006); box(g, .5, -.3, .2 + i * .21, .13, .015, .015, "steel", .004)
    for y in (-.3, .3): box(g, -.7, y, 0, .04, .04, .7, "dark", .006)
    box(g, -.12, .12, .735, .28, .2, .012, "dark", .004); box(g, -.12, .16, .75, .05, .03, .14, "dark", .004); box(g, -.12, .13, .84, .66, .03, .39, "dark", .01); box(g, -.12, .112, .855, .62, .004, .36, "screen", 0); box(g, -.12, -.16, .735, .42, .13, .015, "dark", .006)
def chair(g):
    for i in range(5): a = math.radians(72 * i + 20); tube(g, [(0, 0, .11), (.28 * math.cos(a), .28 * math.sin(a), .07)], .02, "blackp"); torus(g, .28 * math.cos(a), .28 * math.sin(a), .035, .022, .013, "dark")
    cyl(g, 0, 0, .27, .028, .34, "steel"); soft(g, 0, 0, .43, .52, .5, .1, "fabric", 5, .01, 3); soft(g, 0, .25, .58, .48, .09, .62, "fabric", 5, .01, 4, rx=-8); box(g, 0, .26, .4, .05, .04, .25, "blackp", .01)
    for s in (-1, 1): box(g, s * .29, 0, .66, .06, .28, .035, "blackp", .015); box(g, s * .28, .02, .45, .025, .05, .22, "blackp", .008)
def trolley(g):
    for s in (-1, 1): tube(g, [(s * .21, .22, .12), (s * .21, .3, .5), (s * .21, .42, 1.28), (s * .19, .5, 1.34), (s * .17, .56, 1.34)], .016, "tie"); torus(g, s * .26, .27, .14, .1, .042, "rubber", rx=90, sq=1); bpy.context.view_layer.objects.active = None
    for z, y in ((.35, .27), (.65, .32), (.95, .37)): tube(g, [(-.21, y, z), (.21, y, z)], .012, "tie")
    tube(g, [(-.17, .56, 1.34), (.17, .56, 1.34)], .02, "blackp"); box(g, 0, 0, .03, .46, .36, .015, "steel", .004)
    carton(g, 0, -.02, .046, .46, .38, .34); carton(g, .01, .03, .387, .44, .36, .32, 3); carton(g, -.01, .1, .708, .38, .32, .26, -4)
def strap(g, w, d, h, z0=0, x=0):
    e = .008; tube(g, [(x, -d/2 - e, z0), (x, -d/2 - e, h + e), (x, d/2 + e, h + e), (x, d/2 + e, z0)], .012, "tie")
def scene_mebel(g):
    sofa(G(-.45, -.75, 0, 6)); wardrobe(G(-.55, .55, 0, 0)); boxes(G(.95, .1, 0, -8))
SVC = {  # картинка услуги: (масштаб, центр кадра, что рисуем)
  "stroitelnyj-musor": (3.2, (.12, .6), lambda: (bags(G(-.55, -.2)), bags(G(.35, .5), 7, 5), bricks(G(.75, -.45, 0, 12)))),
  "vyvoz-mebeli": (4.1, (.15, 1.0), lambda: (wardrobe(G(-.75, .75)), sofa(G(.15, -.55, 0, 4)))),
  "vyvoz-hlama": (3.6, (.2, .62), lambda: (boxes(G(-.75, .1)), tyres(G(.15, .35), n=4), chair(G(.9, .1, 0, -35)), bags(G(.15, -.85), 3, 8))),
  "sadovyj-musor": (4.1, (.15, .92), lambda: (branches(G(-.7, .45), 13, 6, 1.5), logs(G(.55, .2, 0, 20)), bags(G(.05, -.85), 5, 9))),
  "demontazh": (4.0, (.2, 1.0), lambda: (box(G(), -.15, .62, 0, 2.5, .07, .06, "concrete"), olddoor(G(), -.75, .3), olddoor(G(), -.35, .12, -6), planks(G(.95, .1, 0, 0), 0, 0, 0, 1.5, 4, 5), bricks(G(-.35, -.8, 0, -8), nx=5))),
  "tehnika": (3.8, (.2, .92), lambda: (fridge(G(-.75, .3, 0, 0)), stove(G(.08, .2)), washer(G(.85, -.1)))),
  "gazel": (6.9, (-.55, .75), lambda: truck()),
  "pereezd": (6.9, (-.55, 1.05), lambda: (truck(), [f(G(*b)) for k, (f, a, b) in ITEMS.items() if k not in ("vetki", "meshki")], boxes(G(-2.35, -.5, .92, 20)), carton(G(), -3.0, -.5, .92, .5, .5, .42, 6))),
  "ofisnyj-pereezd": (3.8, (.2, .62), lambda: (desk(G(-.2, .25)), chair(G(-.35, -.75, 0, 200)), boxes(G(1.05, -.45, 0, -10)))),
  "perevozka-mebeli": (4.0, (.2, 1.0), lambda: (wardrobe(G(-.7, .5)), strap(G(-.7, .5), 1.22, .64, 2.0, x=-.3), strap(G(-.7, .5), 1.22, .64, 2.0, x=.3), fridge(G(.45, .45)), strap(G(.45, .45), .6, .68, 1.72), washer(G(.85, -.45)))),
  "gruzchiki": (3.3, (.2, .72), lambda: (trolley(G(-.35, .1, 0, -20)), boxes(G(.75, .1, 0, 8)))),
  "bort": (6.9, (-.55, 1.05), lambda: truck(kind="bort")), "plat": (6.9, (-.55, .95), lambda: truck(kind="plat")),
  "mezhgorod": (6.9, (-.55, .95), lambda: truck(tarp=True)),
}
def planks(g, x, y, z, L=3.1, nx=6, nz=6, m="plank"):
    for i in range(nx):
        for k in range(nz): box(g, x + rnd.uniform(-.05, .05), y + (i - (nx - 1) / 2) * .125, z + .07 + k * .052, L + rnd.uniform(-.04, .04), .118, .046, m, .005)
    for q in (-L * .36, 0, L * .36): box(g, x + q, y, z, .08, nx * .125, .07, "oak2", .006)
def pallet(g, x, y, z, nx=4, ny=3, nz=5, m="concrete"):
    for q in (-.36, 0, .36): box(g, x, y + q, z, .82, .09, .09, "plank", .006)
    for q in range(6): box(g, x - .37 + q * .148, y, z + .09, .11, .82, .022, "plank", .004)
    for k in range(nz):
        for i in range(nx):
            for j in range(ny): box(g, x + (i - (nx - 1) / 2) * .2, y + (j - (ny - 1) / 2) * .27, z + .112 + k * .125, .194, .264, .12, m, .008)
def belt(g, x, y0, y1, h, z):   # ремень поперёк груза
    tube(g, [(x, y0 - .02, z - .05), (x, y0 - .02, z + h + .012), (x, y1 + .02, z + h + .012), (x, y1 + .02, z - .05)], .016, "tie")
def load_bort(g):
    Z = BED[3]
    wardrobe(G(-.72, .62, Z)); fridge(G(-1.68, .62, Z)); boxes(G(-2.35, .55, Z, 4)); bags(G(-3.0, .5, Z), 7, 4)
    sofa(G(-1.02, -.44, Z)); bags(G(-2.42, -.42, Z), 7, 2); carton(G(), -3.08, -.5, Z, .5, .5, .42, 6); carton(G(), -3.08, -.48, Z + .42, .4, .4, .32, -8)
def load_plat(g):
    Z = BED[3]
    planks(g, -1.72, .48, Z, 3.15, 7, 8)
    for x in (-.62, -1.6, -2.6): pallet(g, x, -.46, Z)
    for x in (-.62, -1.6, -2.6): belt(g, x, -.9, -.03, .75, Z)
    for x in (-.45, -2.95): belt(g, x, .04, .92, .5, Z)
def truck(x=0, y=0, tarp=False, only=None, kind=None):
    g = G(x, y)
    if kind: chassis(g); bed(g, open_side=False, boards=kind == "bort"); cab(g); (load_bort if kind == "bort" else load_plat)(g); return
    if only != "cab": chassis(g); bed(g, tarp=tarp)
    if only != "bed": cab(g)
TX, TY = 0.0, 0.0

# ---------- камера и свет ----------
A, EL = math.radians(24), math.radians(27)
def camera(scale, center, aspect):
    d = Vector((math.sin(A) * math.cos(EL), -math.cos(A) * math.cos(EL), math.sin(EL))); r = Vector((math.cos(A), math.sin(A), 0)); u = d.cross(r)
    cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = scale; cd.clip_end = 100; o = bpy.data.objects.new("c", cd); col.objects.link(o)
    o.matrix_world = Matrix((r, u, d)).transposed().to_4x4(); o.location = r * center[0] + u * center[1] + d * 30; sc.camera = o
    sc.render.resolution_x = W; sc.render.resolution_y = round(W / aspect); return r, u
def lights(strength=1.0):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = lin("#b9cbe0"); bg.inputs[1].default_value = .95 * strength
    s = bpy.data.lights.new("s", "SUN"); s.energy = 3.0 * strength; s.angle = math.radians(16); s.color = lin("#ffe7c8")[:3]; o = bpy.data.objects.new("s", s); col.objects.link(o); o.rotation_euler = (math.radians(44), math.radians(8), math.radians(-34))
    f = bpy.data.lights.new("f", "SUN"); f.energy = .8 * strength; f.angle = 1.2; f.color = lin("#a9c8ff")[:3]; o = bpy.data.objects.new("f", f); col.objects.link(o); o.rotation_euler = (math.radians(62), 0, math.radians(70))
def plane(v): p = mesh(v, [(0, 1, 2, 3)], "concrete"); p.is_shadow_catcher = True
def catcher(x, y, z=0):
    p = mesh([(x-6, y-6, z), (x+6, y-6, z), (x+6, y+6, z), (x-6, y+6, z)], [(0, 1, 2, 3)], "concrete"); p.is_shadow_catcher = True
def render(name):
    sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 6; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    sc.render.film_transparent = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .48
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True)
SCALE, CENTER, ASP = 10.25, (-1.37, 1.44), 1.42
if WHAT == "map":   # перевод мировых координат в проценты кадра
    r = (math.cos(A), math.sin(A), 0); d = (math.sin(A)*math.cos(EL), -math.cos(A)*math.cos(EL), math.sin(EL)); u = Vector(d).cross(Vector(r)); res = {}
    for k, (_, a, b) in ITEMS.items():
        dv = Vector(b) - Vector(a[:3]); res[k] = [round(dv.dot(Vector(r)) / SCALE * 100, 3), round(-dv.dot(u) / (SCALE / ASP) * 100, 3)]
    json.dump(res, open(f"{OUT}/map.json", "w")); sys.exit()
lights()
if WHAT in ("dvor", "all"):
    camera(SCALE, CENTER, ASP); yard(); truck(TX, TY)
    if WHAT == "all":
        full = len(sys.argv) > 5
        for k, (f, a, b) in ITEMS.items(): f(G(*(b if full else a)))
    render(WHAT + ("-full" if len(sys.argv) > 5 else ""))
elif WHAT == "mashina": camera(6.6, (-.75, .62), 1.5); truck(0, 0); catcher(0, 0); render("mashina")
elif WHAT.startswith("dvor-"): camera(SCALE, CENTER, ASP); yard(); (truck(TX, TY, tarp=True) if WHAT == "dvor-tent" else truck(TX, TY, kind=WHAT[5:])); render(WHAT)
elif WHAT == "kabina": camera(SCALE, CENTER, ASP); truck(TX, TY, only="cab"); headboard(G(TX, TY)); render("kabina")
elif WHAT.startswith("item:"):   # -a: во дворе (машина вырезает закрытое), -b: в кузове
    k, side = WHAT[5:].split("-"); f, a, b = ITEMS[k]; camera(SCALE, CENTER, ASP)
    if side == "a":
        n = set(sc.objects); truck(TX, TY)
        for o in set(sc.objects) - n: o.is_holdout = True; o.visible_shadow = False
        f(G(*a)); plane([(-5.6, -3.1, .001), (2.9, -3.1, .001), (2.9, 1.25, .001), (-5.6, 1.25, .001)])
    else: f(G(b[0], b[1], b[2])); plane([(-3.44, -.98, .921), (-.06, -.98, .921), (-.06, .98, .921), (-3.44, .98, .921)])
    render(k + "-" + side)
elif WHAT == "karta":   # плита Казахстана с дорогами из Караганды: tools/kz.json
    D = json.load(open(sys.argv[5])); A, EL = math.radians(6), math.radians(52); camera(D["scale"], D["center"], D["asp"]); g = G()
    prism0 = lambda ring, z0, z1, m, bv: g.put(mesh([(x, y, z0) for x, y in ring] + [(x, y, z1) for x, y in ring], [tuple(range(len(ring))), tuple(range(2*len(ring)-1, len(ring)-1, -1))] + [(i, (i+1) % len(ring), (i+1) % len(ring) + len(ring), i + len(ring)) for i in range(len(ring))], m, bevel=bv))
    prism0(D["ring"], -.3, .0, "tarp", 0); prism0(D["ring"], 0, .035, "steppe", 0)
    for r in D["roads"]:
        tube(g, [(x, y, .036) for x, y in r], .028, "orange2")
    x, y = D["home"]; cyl(g, x, y, .05, .15, .05, "orange2"); cyl(g, x, y, .075, .075, .06, "line")
    for n, (x, y) in D["cities"].items():
        if n == "temirtau": continue
        cyl(g, x, y, .05, .07, .05, "line"); cyl(g, x, y, .06, .036, .06, "dark")
    render("karta")
elif WHAT.startswith("svc:"):
    k = WHAT[4:]; sc_, ct, f = SVC[k]; camera(sc_, ct, 1.25); f(); catcher(0, 0); render("svc-" + k)
