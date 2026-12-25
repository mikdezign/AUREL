"""AUREL watch renderer (Blender via `bpy`).

Usage: python3 watch.py JOB [JOB ...]
JOB = product:view:case:strap     e.g. p01:front:steel:bracelet
      hero:wide | hero:tall
Outputs PNGs into render/out/.
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out"); os.makedirs(OUT, exist_ok=True)
TEX = os.path.join(ROOT, "tex"); os.makedirs(TEX, exist_ok=True)
FONTS = os.path.join(ROOT, "..", "node_modules", "@fontsource")
SERIF = os.path.join(FONTS, "cormorant-garamond/files/cormorant-garamond-latin-500-normal.woff2")
SANS = os.path.join(FONTS, "jost/files/jost-latin-400-normal.woff2")
PREVIEW = float(os.environ.get("SCALE", "1"))
SAMPLES = int(os.environ.get("SAMPLES", "72"))

PRODUCTS = {
    "p01": dict(dial=(236, 234, 228), ink=(30, 30, 32), marker="baton", hands="dauphine", metal_dial=.35, date=True, second="blue"),
    "p02": dict(dial=(17, 17, 18), ink=(225, 222, 214), marker="chrono", hands="sword", metal_dial=.25, chrono=True, second="red"),
    "p03": dict(dial=(216, 190, 138), ink=(48, 34, 18), marker="roman", hands="dauphine", metal_dial=.55, second="case"),
    "p04": dict(dial=(238, 231, 214), ink=(58, 52, 44), marker="sparse", hands="stick", metal_dial=.0, second=None),
    "p05": dict(dial=(14, 62, 44), ink=(228, 226, 214), marker="baton", hands="sword", metal_dial=.55, date=True, second="case"),
    "p06": dict(dial=(40, 40, 42), ink=(225, 222, 214), marker="skeleton", hands="stick", metal_dial=.5, skeleton=True, second="blue"),
    "p07": dict(dial=(52, 50, 52), ink=(232, 208, 190), marker="royale", hands="dauphine", metal_dial=.55, second="case"),
    "p08": dict(dial=(13, 13, 14), ink=(196, 190, 176), marker="signature", hands="stick", metal_dial=.1, second=None, slim=True),
}
METALS = {"steel": (.60, .60, .59), "gold": (.83, .58, .24), "rose": (.82, .46, .33), "black": (.022, .022, .024)}
LEATHER = {"black": (.012, .011, .011), "brown": (.085, .032, .012), "tan": (.30, .135, .048), "green": (.012, .045, .028)}
DIAL_R = .845


# ---------------------------------------------------------------- materials
def lin(c):
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(x / 255) for x in c)


def mat(name, color=(.8, .8, .8), metal=0., rough=.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m


def bump(m, scale, strength, kind="noise"):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    t = nt.nodes.new("ShaderNodeTexVoronoi" if kind == "voronoi" else "ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = scale
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = .02
    nt.links.new(co.outputs["Object"], t.inputs["Vector"])
    nt.links.new(t.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


def radial_aniso(m, amount=.8):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTangent"); t.direction_type = "RADIAL"; t.axis = "Z"
    b.inputs["Anisotropic"].default_value = amount
    nt.links.new(t.outputs["Tangent"], b.inputs["Tangent"])


def tex_mat(name, path, metal, rough, aniso=0):
    m = mat(name, metal=metal, rough=rough)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(path); im.extension = "EXTEND"
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    if aniso:
        radial_aniso(m, aniso)
    return m


# ---------------------------------------------------------------- geometry
def obj(name, verts, faces, material=None, smooth=True, bevel=0, uv_r=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if uv_r:
        uv = me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (.5 + v.x / (2 * uv_r), .5 + v.y / (2 * uv_r))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if material:
        me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(35))
    if bevel:
        md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
        md.harden_normals = False
    return o


def lathe(name, profile, material, seg=180, uv_r=None, center=(0, 0)):
    verts, faces = [], []
    n = len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg; c, s = math.cos(a), math.sin(a)
        for r, z in profile:
            verts.append((center[0] + r * c, center[1] + r * s, z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    o = obj(name, verts, faces, material, uv_r=uv_r)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
    return o


def prism(name, pts, z0, z1, material, bevel=.006, axis="z", smooth=True):
    n = len(pts)
    mk = {"z": lambda p, h: (p[0], p[1], h), "x": lambda p, h: (h, p[0], p[1])}[axis]
    verts = [mk(p, z0) for p in pts] + [mk(p, z1) for p in pts]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return obj(name, verts, faces, material, smooth=smooth, bevel=bevel)


def box(name, center, size, material, rz=0, rx=0, bevel=.02):
    x, y, z = (s / 2 for s in size)
    v = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = obj(name, v, f, material, bevel=bevel)
    o.location = center; o.rotation_euler = (rx, 0, rz)
    return o


def circle(r, n=48, c=(0, 0)):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def polar(r, deg):
    """Clock angle: 0 = 12 o'clock, clockwise."""
    a = math.radians(deg)
    return (r * math.sin(a), r * math.cos(a))


def disc(name, c, r, z0, z1, material, bevel=.008, n=48):
    return prism(name, circle(r, n, c), z0, z1, material, bevel)


# ---------------------------------------------------------------- dial art
def dial_texture(pid, p, size=2048):
    S = size; C = S / 2
    im = Image.new("RGB", (S, S), p["dial"]); d = ImageDraw.Draw(im)
    ink = p["ink"]
    px = lambda r, deg: (C + polar(r, deg)[0] / DIAL_R * C, C - polar(r, deg)[1] / DIAL_R * C)

    def text(t, r, deg, sz, font=SERIF, tracking=0, fill=ink):
        f = ImageFont.truetype(font, sz)
        widths = [f.getlength(ch) for ch in t]
        total = sum(widths) + tracking * (len(t) - 1)
        x, y = px(r, deg); x -= total / 2
        for ch, w in zip(t, widths):
            d.text((x, y), ch, font=f, fill=fill, anchor="lm"); x += w + tracking

    # minute track
    for i in range(240):
        a = i * 1.5
        if i % 4 == 0:
            d.line([px(.775, a), px(.822, a)], fill=ink, width=6 if i % 20 == 0 else 4)
        elif p["marker"] not in ("sparse", "signature"):
            d.line([px(.803, a), px(.822, a)], fill=ink, width=2)
    if p["marker"] == "roman":
        for i, n in enumerate(["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]):
            f = ImageFont.truetype(SERIF, 150)
            tile = Image.new("RGBA", (400, 220), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((200, 110), n, font=f, fill=ink + (255,), anchor="mm")
            rot = i * 30
            if 90 < rot < 270:
                rot -= 180
            tile = tile.rotate(-rot, resample=Image.BICUBIC, center=(200, 110))
            x, y = px(.655, i * 30)
            im.paste(tile, (int(x - 200), int(y - 110)), tile)
    if p.get("chrono"):
        for cx, cy, lab in ((-.36, 0, 60), (.36, 0, 30), (0, -.38, 12)):
            X, Y = C + cx / DIAL_R * C, C - cy / DIAL_R * C
            rr = .215 / DIAL_R * C
            d.ellipse([X - rr, Y - rr, X + rr, Y + rr], fill=(34, 34, 36), outline=(150, 146, 138), width=5)
            for g in range(3, 8):
                q = rr * g / 9
                d.ellipse([X - q, Y - q, X + q, Y + q], outline=(46, 46, 48), width=2)
            for i in range(30):
                a = math.radians(i * 12); u, v = math.sin(a), -math.cos(a)
                inner = .78 if i % 5 == 0 else .87
                d.line([(X + u * rr * inner, Y + v * rr * inner), (X + u * rr * .95, Y + v * rr * .95)], fill=ink, width=3)
        text("AUREL", .36, 0, 118, tracking=14)
        text("CHRONOGRAPH", .265, 0, 40, SANS, tracking=9)
    elif p["marker"] == "skeleton":
        text("AUREL", .70, 0, 82, tracking=12)
    elif p["marker"] == "roman":
        text("AUREL", .38, 0, 116, tracking=14)
        text("HERITAGE", .29, 0, 40, SANS, tracking=11)
        text("AUTOMATIC", .33, 180, 38, SANS, tracking=9)
    else:
        text("AUREL", .40, 0, 150, tracking=20)
        sub = {"baton": "AUTOMATIC", "royale": "ROYALE", "sparse": "", "signature": ""}.get(p["marker"], "")
        if sub:
            text(sub, .36, 180, 52, SANS, tracking=13)
            if pid == "p05":
                text("ECLIPSE", .27, 180, 46, SANS, tracking=11)
    if p.get("date"):
        x, y = px(.56, 90)
        d.rectangle([x - 80, y - 62, x + 80, y + 62], fill=(236, 233, 224), outline=(120, 116, 108), width=6)
        d.text((x, y), "25", font=ImageFont.truetype(SANS, 90), fill=(20, 20, 20), anchor="mm")
    path = os.path.join(TEX, f"dial_{pid}.png"); im.save(path)
    return path


def tachy_texture():
    S = 2048; C = S / 2; R = .97
    im = Image.new("RGB", (S, S), (12, 12, 13))
    vals = [500, 400, 300, 250, 200, 180, 160, 140, 130, 120, 110, 100, 90, 80, 70, 65, 60]
    f = ImageFont.truetype(SANS, 54)
    for v in vals:
        deg = (3600 / v) * 6 % 360
        tile = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((100, 50), str(v), font=f, fill=(226, 222, 212, 255), anchor="mm")
        rot = deg if not 90 < deg < 270 else deg - 180
        tile = tile.rotate(-rot, resample=Image.BICUBIC)
        x, y = polar(.905, deg)
        im.paste(tile, (int(C + x / R * C - 100), int(C - y / R * C - 50)), tile)
    path = os.path.join(TEX, "tachy.png"); im.save(path)
    return path


# ---------------------------------------------------------------- watch parts
def strap_z(y, zs):
    """Strap centre height along |y| : drops like it is wrapping a wrist."""
    d = max(0, abs(y) - 1.02)
    return zs - .30 * d ** 1.9


def strap_w(y):
    t = min(1, max(0, (abs(y) - 1.1) / 1.6))
    return 1.04 - .17 * t


def leather(color, rubber=False):
    if color == "rubber":
        m = mat("rubber", (.012, .012, .013), 0, .55); bump(m, 55, .12)
        return m, mat("st", (.03, .03, .032), 0, .5)
    m = mat("leather", LEATHER[color], 0, .46, Coat_Weight=.12, Coat_Roughness=.35)
    bump(m, 34, .42, "voronoi")
    stitch = {"black": (.10, .095, .09), "brown": (.55, .42, .27), "tan": (.72, .60, .42), "green": (.25, .3, .22)}[color]
    return m, mat("stitch", stitch, 0, .65)


def leather_strap(color, zs):
    m, st = leather(color)
    for side in (1, -1):
        end = 2.55 if side > 0 else 2.45
        steps = 70; loop = 28
        verts, faces = [], []
        for i in range(steps + 1):
            t = i / steps
            y = .86 + (end - .86) * t
            w = strap_w(y) / 2
            tip = max(0, (y - (end - .34)) / .34)
            if side > 0:  # 12 o'clock end carries a squared buckle end; 6 o'clock is pointed
                w *= 1 - .10 * tip ** 3
            else:
                w *= max(.08, math.sqrt(max(0, 1 - tip ** 2.2)))
            z = strap_z(y, zs); h = .075 - .02 * t
            for k in range(loop):
                a = 2 * math.pi * k / loop
                ca, sa = math.cos(a), math.sin(a)
                x = w * math.copysign(abs(ca) ** .35, ca)
                zz = h * math.copysign(abs(sa) ** .8, sa) * (1.0 if sa > 0 else .65)
                verts.append((x, side * y, z + zz))
        for i in range(steps):
            for k in range(loop):
                k2 = (k + 1) % loop
                faces.append((i * loop + k, i * loop + k2, (i + 1) * loop + k2, (i + 1) * loop + k))
        faces.append(tuple(range(loop))); faces.append(tuple(range(steps * loop, (steps + 1) * loop)))
        obj("strap", verts, faces, m)
        y = 1.16
        while y < end - .28:
            w = strap_w(y) / 2 - .065
            z = strap_z(y, zs); slope = (strap_z(y + .01, zs) - z) / .01
            for sx in (-1, 1):
                box("stitch", (sx * w, side * y, z + .066 - .018 * (y - .86) / 1.9), (.016, .062, .016), st,
                    rx=side * math.atan(slope), bevel=.006)
            y += .092
    # keepers + buckle
    buckle = mat("buckle", METALS["steel"], 1, .22)
    return buckle, m


def add_buckle(metal, strap_mat, zs):
    for yk in (1.92,):
        z = strap_z(yk, zs); slope = (strap_z(yk + .01, zs) - z) / .01
        box("keeper", (0, yk, z + .03), (strap_w(yk) + .07, .15, .17), strap_mat, rx=math.atan(slope), bevel=.05)
    y = 2.57; z = strap_z(y, zs); slope = math.atan((strap_z(y + .01, zs) - z) / .01)
    w = strap_w(y) + .10
    for sx in (-1, 1):
        box("bk", (sx * w / 2, y, z + .02), (.085, .34, .09), metal, rx=slope, bevel=.035)
    for off in (-.15, .15):
        box("bk", (0, y + off, strap_z(y + off, zs) + .03), (w + .08, .075, .085), metal, rx=slope, bevel=.032)
    box("pin", (0, y - .01, z + .09), (.055, .30, .045), metal, rx=slope, bevel=.018)


def rubber_strap(zs):
    buckle, m = leather_strap_rubber(zs)
    return buckle, m


def leather_strap_rubber(zs):
    m = mat("rubber", (.011, .011, .012), 0, .5); bump(m, 70, .10)
    for side in (1, -1):
        y = .90
        while y < 2.45:
            z = strap_z(y, zs); slope = math.atan((strap_z(y + .01, zs) - z) / .01)
            box("rib", (0, side * (y + .06), strap_z(y + .06, zs)), (strap_w(y), .128, .13), m, rx=side * slope, bevel=.045)
            y += .115
    return mat("buckle", METALS["black"], 1, .3), m


def bracelet(metal_name, zs):
    pol = mat("br_pol", METALS[metal_name], 1, .11)
    bru = mat("br_bru", METALS[metal_name], 1, .33, Anisotropic=.6)
    bump(bru, 260, .025)
    for side in (1, -1):
        y = .93; i = 0
        while y < 2.42:
            yc = y + .11
            z = strap_z(yc, zs); slope = math.atan((strap_z(yc + .01, zs) - z) / .01)
            w = strap_w(yc); rx = side * slope
            # outer links, then staggered centre links
            for sx in (-1, 1):
                box("lo", (sx * w * .35, side * yc, z), (w * .29, .212, .12), bru, rx=rx, bevel=.03)
            yc2 = yc + .085
            z2 = strap_z(yc2, zs); s2 = math.atan((strap_z(yc2 + .01, zs) - z2) / .01)
            box("lc", (0, side * yc2, z2 + .012), (w * .39, .205, .15), bru, rx=side * s2, bevel=.038)
            box("lp", (0, side * yc2, z2 + .083), (w * .17, .195, .02), pol, rx=side * s2, bevel=.008)
            y += .232; i += 1
        yc = y + .1; z = strap_z(yc, zs); slope = math.atan((strap_z(yc + .01, zs) - z) / .01)
        box("clasp", (0, side * yc, z), (strap_w(yc), .24, .15), bru, rx=side * slope, bevel=.05)


def case(p, metal_name, zs):
    col = METALS[metal_name]
    rough = .28 if metal_name == "black" else .12
    pol = mat("case_pol", col, 1, rough)
    bru = mat("case_bru", col, 1, rough + .2, Anisotropic=.7); radial_aniso(bru, .7)
    thick = .22 if p.get("slim") else .30
    lathe("case", [(0, -thick), (.78, -thick), (.90, -thick + .035), (.975, -thick + .11), (1.0, -.06),
                   (1.0, .085), (.985, .12), (.955, .13)], pol)
    lathe("case_band", [(1.003, -.085), (1.003, .045)], bru)
    if p.get("chrono"):
        lathe("bezel", [(.985, .12), (.99, .19), (.965, .215), (.96, .212)], pol)
        tm = tex_mat("tachy", tachy_texture(), 0, .12)
        lathe("tachy", [(.962, .212), (.845, .236)], tm, uv_r=.97)
        lathe("bezel_in", [(.845, .236), (.832, .228), (.828, .11)], pol)
    else:
        top = .215 if p.get("slim") else .25
        lathe("bezel", [(.955, .13), (.96, .165), (.94, .19), (.895, top), (.87, top + .004), (.855, top - .012),
                        (.845, .11)], pol)
    # lugs
    for sx in (-1, 1):
        for sy in (-1, 1):
            prof = [(.60, .10), (.93, .105), (1.09, .05), (1.21, -.05), (1.26, -.14), (1.23, -.22),
                    (1.13, -.225), (1.00, -.21), (.60, -.20)]
            pts = [(sy * y, z) for y, z in prof]
            x0, x1 = (.545, .715) if sx > 0 else (-.715, -.545)
            prism("lug", pts, x0, x1, pol, bevel=.045, axis="x")
    # crown (knurled) on the 3 o'clock side
    def knurl(name, x0, x1, r, teeth, material, yc=0, zc=-.02):
        pts = []
        for i in range(teeth * 4):
            a = 2 * math.pi * i / (teeth * 4)
            rr = r if i % 4 < 2 else r * .91
            pts.append((yc + rr * math.cos(a), zc + rr * math.sin(a)))
        return prism(name, pts, x0, x1, material, bevel=.008, axis="x", smooth=False)

    knurl("stem", .97, 1.05, .085, 14, bru)
    knurl("crown", 1.04, 1.20, .155, 28, pol)
    prism("cap", circle(.10, 32, (0, -.02)), 1.19, 1.215, bru, bevel=.012, axis="x")
    if p.get("chrono"):
        for ang in (62, 118):
            x, y = polar(1.05, ang)
            a = math.radians(90 - ang)
            for nm, d0, w, ln, m in (("pst", 0, .10, .14, bru), ("psh", .10, .19, .11, pol)):
                cx, cy = polar(1.03 + d0, ang)
                box(nm, (cx, cy, -.02), (ln, w, .14), m, rz=a, bevel=.045)
    return pol, bru


def hand(name, deg, pts, z, material, thick=.014):
    """pts: (x, y) with +y toward tip; rotated clockwise by deg."""
    a = math.radians(-deg); c, s = math.cos(a), math.sin(a)
    r = [(x * c - y * s, x * s + y * c) for x, y in pts]
    return prism(name, r, z, z + thick, material, bevel=.005)


def hands(p, metal, z0):
    style = p["hands"]
    if style == "dauphine":
        hr = [(0, -.11), (.047, .03), (.004, .47), (-.004, .47), (-.047, .03)]
        mn = [(0, -.13), (.037, .04), (.003, .73), (-.003, .73), (-.037, .04)]
    elif style == "sword":
        hr = [(-.022, -.1), (.022, -.1), (.043, .34), (0, .47), (-.043, .34)]
        mn = [(-.018, -.12), (.018, -.12), (.034, .62), (0, .75), (-.034, .62)]
    else:
        hr = [(-.017, -.1), (.017, -.1), (.012, .47), (-.012, .47)]
        mn = [(-.012, -.12), (.012, -.12), (.008, .74), (-.008, .74)]
    hand("hour", 305, hr, z0, metal, .016)
    hand("min", 50, mn, z0 + .024, metal, .014)
    if p["second"]:
        col = {"blue": (.008, .035, .22), "red": (.45, .02, .012)}.get(p["second"])
        sm = mat("sec", col, .7, .25) if col else metal
        deg = 0 if p.get("chrono") else 214
        hand("sec", deg, [(-.006, -.22), (.006, -.22), (.003, .79), (-.003, .79)], z0 + .046, sm, .008)
        x, y = polar(.15, deg + 180)
        disc("cw", (x, y), .03, z0 + .046, z0 + .055, sm, .004, 24)
    disc("pin", (0, 0), .055, z0 - .02, z0 + .062, metal, .014)
    disc("pin2", (0, 0), .018, z0 + .06, z0 + .075, metal, .006, 20)


def markers(p, metal, z):
    kind = p["marker"]
    lume = mat("lume", lin((228, 228, 212)), 0, .5)

    def baton(deg, r0, r1, w, zz=z):
        a = -math.radians(deg)
        x, y = polar((r0 + r1) / 2, deg)
        box("idx", (x, y, zz + .014), (w, r1 - r0, .028), metal, rz=a, bevel=.009)

    for i in range(12):
        deg = i * 30
        if kind == "baton":
            if p.get("date") and i == 3:
                continue
            if i == 0:
                baton(-3.3, .60, .76, .032); baton(3.3, .60, .76, .032)
            else:
                baton(deg, .57 if i % 3 == 0 else .62, .765, .050)
                if p["hands"] == "sword":
                    x, y = polar(.735, deg)
                    box("lm", (x, y, z + .030), (.018, .040, .006), lume, rz=-math.radians(deg), bevel=.002)
        elif kind == "royale":
            if i % 3 == 0:
                baton(deg, .57, .76, .058)
            else:
                x, y = polar(.70, deg)
                disc("set", (x, y), .036, z, z + .018, metal, .006, 24)
                gem = mat("gem", (.92, .92, .95), 1, .02)
                lathe("gem", [(.027, z + .018), (.018, z + .034), (0, z + .038)], gem, 10, center=(x, y)).data.set_sharp_from_angle(angle=.1)
        elif kind == "sparse":
            baton(deg, .70 if i % 3 else .63, .755, .012)
        elif kind == "signature":
            if i == 0:
                baton(deg, .56, .76, .020)
            elif i % 3 == 0:
                baton(deg, .66, .76, .014)
        elif kind == "chrono":
            if i in (3, 9, 6):
                baton(deg, .70, .76, .032)
            else:
                baton(deg, .62, .755, .040)
                x, y = polar(.715, deg)
                box("lm", (x, y, z + .030), (.018, .05, .006), lume, rz=-math.radians(deg), bevel=.002)


def gear(name, c, r, teeth, z0, z1, material, spokes=5):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        rr = r if i % 4 in (1, 2) else r - min(.028, r * .14)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    n = len(pts)
    ri, ro = r * .22, r * .72
    # rim (annulus), spokes and hub
    inner = [(ro * math.cos(2 * math.pi * i / n), ro * math.sin(2 * math.pi * i / n)) for i in range(n)]
    verts = [(c[0] + x, c[1] + y, h) for h in (z0, z1) for x, y in pts + inner]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        a, b, cc, d = i, j, n + j, n + i
        faces.append((a + 2 * n, b + 2 * n, cc + 2 * n, d + 2 * n))
        faces.append((d, cc, b, a))
        faces.append((a, b, b + 2 * n, a + 2 * n))
        faces.append((d + 2 * n, cc + 2 * n, cc, d))
    obj(name, verts, faces, material, smooth=False, bevel=.003)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes + .3
        box("spoke", (c[0] + math.cos(a) * ro / 2, c[1] + math.sin(a) * ro / 2, (z0 + z1) / 2),
            (ro * 1.02, r * .10, (z1 - z0) * .8), material, rz=a, bevel=.004)
    disc("hub", c, ri, z0, z1 + .006, material, .004, 32)


def jewel(c, z, gold):
    disc("chaton", c, .045, z - .012, z + .006, gold, .004, 24)
    ruby = mat("ruby", (.35, .002, .025), .35, .06, Coat_Weight=1)
    lathe("ruby", [(.03, z + .004), (.022, z + .018), (0, z + .022)], ruby, 24, center=c)


def movement(metal):
    brass = mat("brass", (.66, .47, .20), 1, .26)
    nickel = mat("nickel", (.46, .45, .43), 1, .30, Anisotropic=.6); bump(nickel, 90, .04)
    dark = mat("plate", (.030, .030, .034), .9, .42); bump(dark, 40, .2)
    screw = mat("screw", (.012, .035, .20), 1, .18)
    lathe("floor", [(0, -.04), (.845, -.04)], dark)
    for r in (.30, .5, .7):
        lathe("groove", [(r, -.04), (r + .008, -.03), (r + .016, -.04)], nickel, 96)
    gear("g1", (-.30, .22), .36, 62, .005, .035, brass)
    gear("g2", (.24, .36), .24, 44, -.02, .008, nickel, 4)
    gear("g3", (.40, -.02), .20, 36, .012, .04, brass, 4)
    gear("g4", (-.44, -.20), .22, 40, -.022, .006, nickel)
    gear("g5", (-.10, -.04), .14, 24, .04, .062, nickel, 3)
    gear("g6", (.22, .14), .12, 20, .044, .066, brass, 3)
    # balance wheel + hairspring
    bc = (.20, -.38)
    lathe("bal", [(.27, .03), (.272, .058), (.238, .058), (.236, .03), (.27, .03)], brass, 96, center=bc)
    for a in (20, 200):
        box("arm", (bc[0] + .12 * math.cos(math.radians(a)), bc[1] + .12 * math.sin(math.radians(a)), .045),
            (.25, .024, .016), brass, rz=math.radians(a))
    cu = bpy.data.curves.new("hs", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0035
    sp = cu.splines.new("POLY"); N = 420; sp.points.add(N - 1)
    for i in range(N):
        t = i / N; a = t * 2 * math.pi * 8; r = .02 + .16 * t
        sp.points[i].co = (bc[0] + r * math.cos(a), bc[1] + r * math.sin(a), .066, 1)
    o = bpy.data.objects.new("hs", cu); bpy.context.collection.objects.link(o); cu.materials.append(screw)
    # bridges
    def bridge(pts, w, z):
        for (a, b) in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            box("br", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), (math.hypot(dx, dy), w, .028), nickel,
                rz=math.atan2(dy, dx), bevel=.008)
        for q in pts:
            disc("bre", q, w / 2, z - .015, z + .0145, nickel, .006, 32)

    bridge([(-.74, .34), (-.30, .22), (0, 0)], .085, .072)
    bridge([(.45, .68), (.24, .36), (0, 0), (.40, -.02), (.80, -.10)], .075, .074)
    bridge([(-.20, -.80), (bc[0], bc[1]), (.62, -.56)], .080, .088)
    for c in [(-.30, .22), (.24, .36), (.40, -.02), (bc[0], bc[1]), (-.44, -.20), (-.10, -.04)]:
        jewel(c, .100 if c == bc else .090 if c[1] > -.1 else .03, brass)
    for c in [(-.74, .34), (.45, .68), (.80, -.10), (-.20, -.80), (.62, -.56)]:
        disc("scr", c, .032, .08, .106, screw, .007, 24)
        box("slot", (c[0], c[1], .107), (.05, .008, .004), dark, rz=random.random() * 3, bevel=.001)
    # chapter ring
    lathe("ring", [(.655, .085), (.66, .108), (.845, .108)], metal)
    tex = dial_texture("p06", PRODUCTS["p06"])
    lathe("ringface", [(.668, .1095), (.845, .1095)], tex_mat("ringtex", tex, .4, .35), uv_r=DIAL_R)


def build(pid, case_metal, strap):
    p = PRODUCTS[pid]
    zs = -.13
    pol, bru = case(p, case_metal, zs)
    hw = mat("indices", METALS["steel" if case_metal == "black" else case_metal], 1, .14)
    if p.get("skeleton"):
        movement(pol)
        for i in range(12):
            x, y = polar(.735, i * 30)
            box("idx", (x, y, .122), (.022, .10, .02), hw, rz=-math.radians(i * 30), bevel=.006)
        hands(p, hw, .14)
    else:
        rough = {0: .55, .1: .42}.get(p["metal_dial"], .36)
        dm = tex_mat("dial", dial_texture(pid, p), p["metal_dial"], rough, .75 if p["metal_dial"] >= .25 else 0)
        lathe("dial", [(0, .11), (DIAL_R, .11)], dm, uv_r=DIAL_R)
        markers(p, hw, .111)
        if p.get("chrono"):
            for c, d in (((-.36, 0), 145), ((.36, 0), 290), ((0, -.38), 35)):
                lathe("subring", [(.215, .111), (.222, .122), (.232, .111)], hw, 72, center=c)
                h = hand("sh", d, [(-.009, -.04), (.009, -.04), (.003, .17), (-.003, .17)], .125, hw, .008)
                h.location = (c[0], c[1], 0)
                disc("subpin", c, .024, .12, .14, hw, .004, 20)
        hands(p, hw, .146)
    # faint sapphire reflection
    gm = bpy.data.materials.new("sapphire"); gm.use_nodes = True
    nt = gm.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = .03
    mix.inputs["Fac"].default_value = .022
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    crystal = lathe("crystal", [(0, .285), (.35, .280), (.62, .265), (.80, .245), (.848, .228)], gm, 96)
    crystal.visible_shadow = False

    # straps
    if strap == "bracelet":
        bracelet(case_metal, zs)
    elif strap == "rubber":
        bk, sm = leather_strap_rubber(zs); add_buckle(bk, sm, zs)
    else:
        bk, sm = leather_strap(strap, zs)
        bk = mat("buckle2", METALS["steel" if case_metal == "black" else case_metal], 1, .18)
        add_buckle(bk, sm, zs)


# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def world(strength, dark=False):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.6; noise.inputs["Detail"].default_value = 1
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = .40; e[0].color = (.012, .012, .012, 1) if dark else (.10, .095, .09, 1)
    e[1].position = .66; e[1].color = (.32, .27, .21, 1) if dark else (.95, .93, .89, 1)
    nt.links.new(co.outputs["Generated"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength


def area(loc, energy, size, color=(1, 1, 1), size_y=None, target=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = energy; l.color = color
    l.shape = "RECTANGLE"; l.size = size; l.size_y = size_y or size
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def camera(loc, target, lens=120, up="Y", ortho=None, fstop=None, shift=(0, 0)):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o)
    o.location = loc
    fwd = (Vector(target) - Vector(loc)).normalized()
    upv = Vector({"Y": (0, 1, 0), "Z": (0, 0, 1)}[up])
    right = fwd.cross(upv).normalized(); tup = right.cross(fwd).normalized()
    from mathutils import Matrix
    o.rotation_euler = Matrix((right, tup, -fwd)).transposed().to_euler()
    c.lens = lens
    if ortho:
        c.type = "ORTHO"; c.ortho_scale = ortho
    c.shift_x, c.shift_y = shift
    if fstop:
        c.dof.use_dof = True; c.dof.focus_distance = (Vector(target) - Vector(loc)).length; c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o


def render(name, w, h, transparent=True, samples=SAMPLES, exposure=0):
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.samples = max(8, int(samples * (1 if PREVIEW == 1 else .5)))
    s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 8
    s.render.resolution_x = int(w * PREVIEW); s.render.resolution_y = int(h * PREVIEW)
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = exposure
    s.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)


def studio():
    world(.62)
    area((-4, 2.5, 4), 170, 3.0, (1, .97, .93))
    area((4.5, -1, 2.2), 110, .7, (.93, .95, 1), size_y=5)
    area((1.5, 4.5, 3), 70, 2.5)
    area((-3.5, -3.5, 1.5), 45, 1.5, (1, .9, .78))


def product_job(pid, view, cm, strap):
    reset(); random.seed(7); build(pid, cm, strap); studio()
    name = f"{pid}_{view}_{cm}_{strap}"
    if view == "front":
        camera((0, .04, 20), (0, .04, 0), ortho=5.7)
        render(name, 960, 1200, exposure=.25)
    elif view == "angle":
        camera((-7.5, -11.5, 12.5), (0, -.05, -.2), lens=112)
        render(name, 960, 1200, exposure=.25)
    elif view == "side":
        area((5, 0, .5), 60, .5, size_y=5)
        camera((20, -.01, -.45), (0, -.01, -.45), up="Z", ortho=6.0)
        # roll so the strap runs vertically
        cam = bpy.context.scene.camera
        from mathutils import Matrix
        fwd = Vector((-1, 0, 0)); up = Vector((0, 1, 0)); right = fwd.cross(up).normalized()
        cam.rotation_euler = Matrix((right, up, -fwd)).transposed().to_euler()
        render(name, 960, 1200, exposure=.3)
    elif view == "macro":
        camera((2.9, -4.6, 4.6), (.42, -.12, .1), lens=130, fstop=.18)
        render(name, 960, 1200, transparent=False, exposure=.2)


def hero_job(kind):
    reset(); random.seed(3); build("p05" if kind == "story" else "p01", "steel" if kind != "story" else "steel",
                                  "bracelet" if kind == "story" else "black")
    dark = True
    world(.55, dark)
    stone = mat("stone", (.014, .013, .012), 0, .34); bump(stone, 2.2, .18);
    obj("floor", [(-40, -40, -1.12), (40, -40, -1.12), (40, 40, -1.12), (-40, 40, -1.12)], [(0, 1, 2, 3)], stone, smooth=False)
    area((-5, 3, 3.2), 330, 2.4, (1, .86, .66))
    area((4.5, 2.5, 1.2), 230, .35, (.80, .87, 1), size_y=5)
    area((.5, -1.5, 6), 60, 4)
    area((-2, -5, 1.4), 35, 1.2, (1, .93, .84))
    area((0, 6, 1.5), 120, 6, (1, .80, .56), size_y=.4)
    # turn the whole watch for a dynamic diagonal
    root = bpy.data.objects.new("root", None); bpy.context.collection.objects.link(root)
    for o in list(bpy.context.collection.objects):
        if o.type in ("MESH", "CURVE") and o.name != "floor":
            o.parent = root
    root.rotation_euler = (0, 0, math.radians(-28))
    if kind == "wide":
        camera((-1.5, -10.5, 8.6), (0, 0, -.1), lens=85, fstop=.35, shift=(-.19, 0))
        render("hero_wide", 1920, 1200, transparent=False, samples=80, exposure=.1)
    elif kind == "tall":
        camera((-1.8, -12.5, 11.5), (0, 0, -.1), lens=108, fstop=.35, shift=(0, -.06))
        render("hero_tall", 1000, 1500, transparent=False, samples=72, exposure=.1)
    else:
        camera((4.5, -7.5, 5.2), (.1, 0, -.2), lens=70, fstop=.2)
        render("story", 1200, 1500, transparent=False, samples=72, exposure=.15)


def craft_job(kind):
    reset(); random.seed(7)
    pid, cm, st = {"engineering": ("p06", "steel", "black"), "materials": ("p03", "gold", "brown"),
                   "design": ("p04", "steel", "tan")}[kind]
    build(pid, cm, st); studio()
    obj("floor", [(-40, -40, -1.12), (40, -40, -1.12), (40, 40, -1.12), (-40, 40, -1.12)], [(0, 1, 2, 3)],
        mat("paper", (.55, .50, .42) if kind != "engineering" else (.02, .019, .018), 0, .7), smooth=False)
    if kind == "engineering":
        camera((.6, -3.2, 5.4), (.04, -.12, .06), lens=120, fstop=.2)
    elif kind == "materials":
        camera((5.4, -4.2, 3.6), (.78, .10, 0), lens=95, fstop=.45)
    else:
        camera((-2.6, -4.4, 6.0), (-.1, .2, .12), lens=95, fstop=.4)
    render("craft_" + kind, 1000, 1250, transparent=False, exposure=.15)


if __name__ == "__main__":
    for job in sys.argv[1:]:
        a = job.split(":")
        if a[0] == "hero":
            hero_job(a[1])
        elif a[0] == "craft":
            craft_job(a[1])
        else:
            product_job(*a)
        print("DONE", job, flush=True)
