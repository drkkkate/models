"""
Сказочный домик-гриб: розовые диско-плитки на шляпке.
Силуэт = коттедж + зонтик-крыша (не «пробка» и не «палка»).
Ø шляпки 1.0 м, высота 1.5 м.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJ_PATH = os.path.join(OUT_DIR, "mushroom_disco_house.obj")
MTL_PATH = os.path.join(OUT_DIR, "mushroom_disco_house.mtl")

CAP_D = 1.0
H = 1.5
# Стены почти вертикальные (домик), шляпка = широкая крыша сверху
WALL_H = 0.95
WALL_R = 0.33          # диаметр стен ~0.66 м → шляпка заметно шире
ROOF_OVERHANG = 0.17   # свес крыши
CAP_R = CAP_D / 2
CAP_THICK = 0.22       # толщина «блина»-шляпки
CAP_DOME = 0.33        # высота купола над блином
# пик: WALL_H + CAP_THICK*0.3 + CAP_DOME ≈ 1.5
# подгонка: WALL_H + 0.55 = 1.5


@dataclass
class Mesh:
    name: str
    material: str
    verts: list[tuple[float, float, float]] = field(default_factory=list)
    faces: list[list[int]] = field(default_factory=list)

    def add_vert(self, x, y, z) -> int:
        self.verts.append((float(x), float(y), float(z)))
        return len(self.verts)

    def add_face(self, *idxs: int):
        self.faces.append(list(idxs))


def add_quad_facet(m: Mesh, a, b, c, d):
    """Отдельные вершины на грань — диско-блик."""
    ia = m.add_vert(*a)
    ib = m.add_vert(*b)
    ic = m.add_vert(*c)
    id_ = m.add_vert(*d)
    m.add_face(ia, ib, ic, id_)


def house_body() -> Mesh:
    """Вертикальный цилиндр-домик + плоская «крыша»-перекрытие под шляпкой."""
    m = Mesh("HouseBody", "StemCream")
    seg, rings = 48, 8
    # почти без талии: чуть шире внизу как фундамент, без «перехвата»
    for i in range(rings + 1):
        t = i / rings
        z = WALL_H * t
        if t < 0.08:
            r = WALL_R * (1.06 - 0.06 * (t / 0.08))  # маленький цоколь
        else:
            r = WALL_R  # ровные стены
        for s in range(seg):
            a = 2 * math.pi * s / seg
            m.add_vert(r * math.cos(a), r * math.sin(a), z)

    door_c, door_w = -math.pi / 2, 0.38
    for i in range(rings):
        for s in range(seg):
            if i < int(rings * 0.62):
                ang = 2 * math.pi * s / seg
                d = (ang - door_c + math.pi) % (2 * math.pi) - math.pi
                if abs(d) < door_w:
                    continue
            a = i * seg + s
            b = i * seg + (s + 1) % seg
            c = (i + 1) * seg + (s + 1) % seg
            d_ = (i + 1) * seg + s
            m.add_face(a + 1, b + 1, c + 1, d_ + 1)

    top = m.add_vert(0, 0, WALL_H)
    bot = m.add_vert(0, 0, 0)
    top0 = rings * seg
    for s in range(seg):
        m.add_face(top, top0 + s + 1, top0 + (s + 1) % seg + 1)
        m.add_face(bot, (s + 1) % seg + 1, s + 1)
    return m


def mushroom_roof() -> Mesh:
    """
    Шляпка = плоский блин + низкий купол сверху (как мухомор-крыша).
    Без узкой шейки и без грушевидной «пробки».
    """
    m = Mesh("DiscoCap", "DiscoPink")
    seg_u, seg_v = 40, 12
    z_under = WALL_H - 0.02
    z_brim = WALL_H + CAP_THICK * 0.55
    z_peak = H

    def top_spot(u: float, v: float):
        # v=0 край блина, v=1 макушка
        th = u * 2 * math.pi
        t = 1.0 - v
        # радиус: почти полный до края (крыша), резко к центру только у купола
        if v < 0.35:
            # плоские поля шляпки
            xy_r = CAP_R * (1.0 - v * 0.08)
            z = z_brim + (z_peak - z_brim) * 0.08 * (v / 0.35)
        else:
            # низкий купол в середине
            vv = (v - 0.35) / 0.65
            xy_r = CAP_R * 0.92 * (1.0 - vv ** 0.9)
            z = z_brim + 0.08 * (z_peak - z_brim) + (z_peak - z_brim - 0.08 * (z_peak - z_brim)) * (vv ** 0.45)
        # лёгкий загиб кромки вниз (карниз крыши)
        z -= 0.07 * (t ** 5)
        return xy_r * math.cos(th), xy_r * math.sin(th), z

    grid = [[0] * (seg_u + 1) for _ in range(seg_v + 1)]
    for iv in range(seg_v + 1):
        for iu in range(seg_u + 1):
            grid[iv][iu] = m.add_vert(*top_spot(iu / seg_u, iv / seg_v))

    for iv in range(seg_v):
        for iu in range(seg_u):
            a, b = grid[iv][iu], grid[iv][iu + 1]
            c, d = grid[iv + 1][iu + 1], grid[iv + 1][iu]
            add_quad_facet(m, m.verts[a - 1], m.verts[b - 1], m.verts[c - 1], m.verts[d - 1])

    # изнанка шляпки — плоский потолок (читаетcя как крыша, не как «головка»)
    uc = m.add_vert(0, 0, z_under + 0.06)
    edge = []
    for iu in range(seg_u):
        edge.append(m.add_vert(*top_spot(iu / seg_u, 0.0)))
    # опустить край изнанки
    for i, idx in enumerate(edge):
        x, y, z = m.verts[idx - 1]
        m.verts[idx - 1] = (x, y, z_under + 0.02)
    for iu in range(seg_u):
        m.add_face(uc, edge[(iu + 1) % seg_u], edge[iu])

    # вертикальный карниз (толщина блина) — квадратные диско-плитки по ободу
    brim_h = 0.11
    for iu in range(seg_u):
        u0, u1 = iu / seg_u, (iu + 1) / seg_u
        x0, y0, z0 = top_spot(u0, 0.0)
        x1, y1, z1 = top_spot(u1, 0.0)
        add_quad_facet(
            m,
            (x0, y0, z0),
            (x1, y1, z1),
            (x1, y1, z0 - brim_h),
            (x0, y0, z0 - brim_h),
        )
    return m


def box(name, mat, cx, cy, cz, sx, sy, sz) -> Mesh:
    m = Mesh(name, mat)
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    pts = [
        (cx - hx, cy - hy, cz - hz),
        (cx + hx, cy - hy, cz - hz),
        (cx + hx, cy + hy, cz - hz),
        (cx - hx, cy + hy, cz - hz),
        (cx - hx, cy - hy, cz + hz),
        (cx + hx, cy - hy, cz + hz),
        (cx + hx, cy + hy, cz + hz),
        (cx - hx, cy + hy, cz + hz),
    ]
    for p in pts:
        m.add_vert(*p)
    for f in ((1, 2, 3, 4), (5, 8, 7, 6), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 8, 4), (4, 8, 5, 1)):
        m.add_face(*f)
    return m


def chimney() -> Mesh:
    """Труба сквозь шляпку — сразу читается «домик»."""
    cx, cy = 0.18, 0.22
    z0, z1 = WALL_H + 0.08, H + 0.02
    return box("Chimney", "ChimneyBrick", cx, cy, (z0 + z1) / 2, 0.08, 0.08, z1 - z0)


def window(name, cx, cy, cz, r, yaw) -> tuple[Mesh, Mesh]:
    glass = Mesh(name, "WindowGlass")
    seg, depth = 16, 0.035
    frame = box(
        name + "Frame",
        "DoorMagenta",
        cx + 0.02 * math.sin(yaw),
        cy - 0.02 * math.cos(yaw),
        cz,
        r * 2.2,
        0.04,
        r * 2.2,
    )
    for side in (-depth / 2, depth / 2):
        for s in range(seg):
            a = 2 * math.pi * s / seg
            lx, lz = r * math.cos(a), r * math.sin(a)
            x = cx + lx * math.cos(yaw) - side * math.sin(yaw)
            y = cy + lx * math.sin(yaw) + side * math.cos(yaw)
            glass.add_vert(x, y, cz + lz)
    for s in range(seg):
        a, b = s + 1, (s + 1) % seg + 1
        c, d = seg + (s + 1) % seg + 1, seg + s + 1
        glass.add_face(a, b, c, d)
    return glass, frame


def porch_steps() -> Mesh:
    """Крыльцо — ломает любой «пробковый» контур."""
    m = Mesh("Porch", "PorchStone")
    # две ступени спереди
    s1 = box("Step1", "PorchStone", 0, -WALL_R - 0.06, 0.04, 0.34, 0.10, 0.08)
    s2 = box("Step2", "PorchStone", 0, -WALL_R - 0.11, 0.015, 0.38, 0.08, 0.03)
    m.verts = s1.verts + [(x, y, z) for x, y, z in s2.verts]
    off = len(s1.verts)
    m.faces = list(s1.faces) + [[i + off for i in f] for f in s2.faces]
    return m


def fence_posts() -> Mesh:
    """Два столбика у входа — ещё один «домовой» акцент."""
    m = Mesh("Posts", "DoorMagenta")
    parts = []
    for x in (-0.22, 0.22):
        parts.append(box("p", "DoorMagenta", x, -WALL_R - 0.02, 0.28, 0.04, 0.04, 0.55))
    # перекладина
    parts.append(box("bar", "AwningPink", 0, -WALL_R - 0.02, 0.52, 0.48, 0.03, 0.04))
    verts, faces, off = [], [], 0
    for p in parts:
        verts.extend(p.verts)
        faces.extend([[i + off for i in f] for f in p.faces])
        off += len(p.verts)
    m.verts, m.faces = verts, faces
    return m


def ground() -> Mesh:
    m = Mesh("Footprint_1m", "FootprintDim")
    seg = 64
    r, z0, z1 = CAP_R, -0.01, 0.0
    for z in (z0, z1):
        for s in range(seg):
            a = 2 * math.pi * s / seg
            m.add_vert(r * math.cos(a), r * math.sin(a), z)
    for s in range(seg):
        a, b = s + 1, (s + 1) % seg + 1
        c, d = seg + (s + 1) % seg + 1, seg + s + 1
        m.add_face(a, b, c, d)
    return m


def write_mtl(path: str):
    text = """# Glossy fairy mushroom cottage
newmtl StemCream
Ka 0.15 0.12 0.10
Kd 0.96 0.90 0.80
Ks 0.75 0.70 0.60
Ns 260
illum 2

newmtl DoorMagenta
Ka 0.10 0.02 0.06
Kd 0.70 0.12 0.40
Ks 0.85 0.50 0.70
Ns 300
illum 2

newmtl WindowGlass
Ka 0.05 0.12 0.18
Kd 0.50 0.85 1.00
Ks 1.00 1.00 1.00
Ns 700
illum 3

newmtl AwningPink
Ka 0.18 0.06 0.12
Kd 1.00 0.50 0.78
Ks 0.95 0.75 0.90
Ns 400
illum 2

newmtl DiscoPink
Ka 0.30 0.06 0.18
Kd 1.00 0.25 0.65
Ks 1.00 1.00 1.00
Ns 1000
illum 3
Ke 0.40 0.10 0.25

newmtl ChimneyBrick
Ka 0.08 0.04 0.03
Kd 0.55 0.28 0.22
Ks 0.35 0.25 0.20
Ns 80
illum 2

newmtl PorchStone
Ka 0.06 0.06 0.06
Kd 0.45 0.43 0.40
Ks 0.25 0.25 0.22
Ns 60
illum 2

newmtl FootprintDim
Ka 0.02 0.02 0.02
Kd 0.16 0.16 0.18
Ks 0.04 0.04 0.04
Ns 5
illum 1
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def write_obj(path: str, meshes: list[Mesh]):
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Fairy mushroom cottage 1x1.5m\n")
        f.write(f"mtllib {os.path.basename(MTL_PATH)}\n")
        f.write("o MushroomDiscoHouse_1x1_5m\n")
        off = 0
        for mesh in meshes:
            f.write(f"\ng {mesh.name}\n")
            f.write(f"usemtl {mesh.material}\n")
            for x, y, z in mesh.verts:
                f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
            for face in mesh.faces:
                f.write("f " + " ".join(str(i + off) for i in face) + "\n")
            off += len(mesh.verts)


def main():
    body = house_body()
    roof = mushroom_roof()
    door = box("Door", "DoorMagenta", 0.0, -WALL_R * 0.95, 0.32, 0.26, 0.05, 0.58)
    awning = box("DoorAwning", "AwningPink", 0.0, -WALL_R - 0.06, 0.64, 0.36, 0.18, 0.05)
    w1, f1 = window("WindowL", -WALL_R * 0.55, WALL_R * 0.75, 0.55, 0.07, math.radians(55))
    w2, f2 = window("WindowR", WALL_R * 0.75, WALL_R * 0.45, 0.58, 0.07, math.radians(-40))
    chim = chimney()
    porch = porch_steps()
    posts = fence_posts()
    gnd = ground()

    meshes = [body, roof, door, awning, w1, f1, w2, f2, chim, porch, posts, gnd]
    write_mtl(MTL_PATH)
    write_obj(OBJ_PATH, meshes)

    glb_path = os.path.join(OUT_DIR, "mushroom_disco_house.glb")
    from export_glb import obj_to_glb
    obj_to_glb(OBJ_PATH, glb_path)

    all_v = [v for mesh in meshes for v in mesh.verts]
    xs, ys, zs = zip(*all_v)
    print(f"Saved: {glb_path}")
    print(f"Bounds: {max(xs)-min(xs):.3f} x {max(ys)-min(ys):.3f} x {max(zs)-min(zs):.3f} m")
    print(f"Walls Ø{WALL_R*2:.2f}m H{WALL_H}m | Cap Ø{CAP_D}m peak {H}m — cottage+umbrella")


if __name__ == "__main__":
    main()
