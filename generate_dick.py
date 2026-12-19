"""
Реалистичная (стилизованная) фаллическая модель → OBJ/MTL → GLB.
Габарит ~ длина 0.22 м (масштаб можно менять SCALE).
Запуск: python generate_dick.py
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJ_PATH = os.path.join(OUT_DIR, "powerful_dick.obj")
MTL_PATH = os.path.join(OUT_DIR, "powerful_dick.mtl")
GLB_PATH = os.path.join(OUT_DIR, "powerful_dick.glb")

# метры; SCALE=5 → длина ~1.1 м (мощный проп под сцену 1×1.5)
SCALE = 5.0
SHAFT_LEN = 0.18 * SCALE
SHAFT_R = 0.034 * SCALE
HEAD_LEN = 0.048 * SCALE
HEAD_R = 0.042 * SCALE
BALL_R = 0.030 * SCALE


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


def shaft_radius(t: float) -> float:
    """t 0 у корня → 1 у головки: лёгкая конусность + вена-утолщение."""
    base = SHAFT_R * (1.08 - 0.10 * t)
    flare = 1.0 + 0.04 * math.sin(t * math.pi)
    return base * flare


def make_shaft() -> Mesh:
    m = Mesh("Shaft", "Skin")
    rings, seg = 24, 40
    for i in range(rings + 1):
        t = i / rings
        z = t * SHAFT_LEN
        r = shaft_radius(t)
        for s in range(seg):
            a = 2 * math.pi * s / seg
            # лёгкий овал + дорсальная вена
            rx = r * (1.0 + 0.04 * math.cos(a))
            ry = r * (1.0 - 0.03 * math.cos(a))
            if abs((a - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) < 0.25:
                ry *= 1.06
            m.add_vert(rx * math.cos(a), ry * math.sin(a), z)

    for i in range(rings):
        for s in range(seg):
            a = i * seg + s
            b = i * seg + (s + 1) % seg
            c = (i + 1) * seg + (s + 1) % seg
            d = (i + 1) * seg + s
            m.add_face(a + 1, b + 1, c + 1, d + 1)

    # корень закрыт (к телу)
    bot = m.add_vert(0, 0, 0)
    for s in range(seg):
        m.add_face(bot, (s + 1) % seg + 1, s + 1)
    return m


def make_head() -> Mesh:
    """Головка: приплюснутый эллипсоид + венчик."""
    m = Mesh("Glans", "Glans")
    seg_u, seg_v = 40, 16
    z0 = SHAFT_LEN - 0.008 * SCALE

    def spot(u, v):
        # v=0 у венчика (к стволу), v=1 кончик
        th = u * 2 * math.pi
        # профиль грибовидной головки
        r_prof = HEAD_R * math.sin(v * math.pi * 0.92 + 0.08)
        # шире у венчика
        r_prof *= 0.75 + 0.35 * math.sin((1.0 - v) * math.pi * 0.5)
        # лёгкая дорсальная асимметрия
        r_prof *= 1.0 + 0.05 * math.cos(th)
        z = z0 + v * HEAD_LEN
        # уретральная щель снизу у кончика
        if v > 0.85 and abs((th - 3 * math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) < 0.35:
            r_prof *= 0.82
        return r_prof * math.cos(th), r_prof * math.sin(th), z

    grid = [[0] * (seg_u + 1) for _ in range(seg_v + 1)]
    for iv in range(seg_v + 1):
        for iu in range(seg_u + 1):
            grid[iv][iu] = m.add_vert(*spot(iu / seg_u, iv / seg_v))

    for iv in range(seg_v):
        for iu in range(seg_u):
            a, b = grid[iv][iu], grid[iv][iu + 1]
            c, d = grid[iv + 1][iu + 1], grid[iv + 1][iu]
            m.add_face(a, b, c, d)

    # венчик — торус-утолщение
    corona_z = z0 + 0.006 * SCALE
    corona_r = HEAD_R * 1.05
    corona_tube = 0.006 * SCALE
    maj, minor = 36, 10
    for i in range(maj):
        a = 2 * math.pi * i / maj
        cx, cy = corona_r * math.cos(a), corona_r * math.sin(a)
        nx, ny = math.cos(a), math.sin(a)
        for j in range(minor):
            b = 2 * math.pi * j / minor
            x = cx + corona_tube * math.cos(b) * nx
            y = cy + corona_tube * math.cos(b) * ny
            z = corona_z + corona_tube * math.sin(b) * 0.7
            m.add_vert(x, y, z)
    base = len(m.verts) - maj * minor
    for i in range(maj):
        i2 = (i + 1) % maj
        for j in range(minor):
            j2 = (j + 1) % minor
            a = base + i * minor + j + 1
            b = base + i2 * minor + j + 1
            c = base + i2 * minor + j2 + 1
            d = base + i * minor + j2 + 1
            m.add_face(a, b, c, d)
    return m


def make_ball(name: str, cx: float, cy: float, cz: float) -> Mesh:
    m = Mesh(name, "Balls")
    seg_u, seg_v = 24, 16
    for iv in range(seg_v + 1):
        v = iv / seg_v
        phi = v * math.pi
        for iu in range(seg_u):
            th = 2 * math.pi * iu / seg_u
            # слегка приплюснутый эллипсоид
            x = cx + BALL_R * 0.95 * math.sin(phi) * math.cos(th)
            y = cy + BALL_R * 1.05 * math.sin(phi) * math.sin(th)
            z = cz + BALL_R * 0.90 * math.cos(phi)
            m.add_vert(x, y, z)
    for iv in range(seg_v):
        for iu in range(seg_u):
            a = iv * seg_u + iu + 1
            b = iv * seg_u + (iu + 1) % seg_u + 1
            c = (iv + 1) * seg_u + (iu + 1) % seg_u + 1
            d = (iv + 1) * seg_u + iu + 1
            m.add_face(a, b, c, d)
    return m


def make_sac() -> Mesh:
    """Мошонка — мягкая оболочка вокруг двух шаров."""
    m = Mesh("Scrotum", "Balls")
    seg_u, seg_v = 28, 12
    for iv in range(seg_v + 1):
        v = iv / seg_v
        for iu in range(seg_u):
            th = 2 * math.pi * iu / seg_u
            # восьмёрка в XY + капля по Z
            figure = 1.0 + 0.22 * math.cos(2 * th)
            r = BALL_R * 1.55 * figure * math.sin(v * math.pi * 0.95 + 0.05)
            x = r * math.cos(th)
            y = r * math.sin(th) * 0.85 - 0.01 * SCALE
            z = -BALL_R * 0.3 - v * BALL_R * 1.6
            m.add_vert(x, y, z)
    for iv in range(seg_v):
        for iu in range(seg_u):
            a = iv * seg_u + iu + 1
            b = iv * seg_u + (iu + 1) % seg_u + 1
            c = (iv + 1) * seg_u + (iu + 1) % seg_u + 1
            d = (iv + 1) * seg_u + iu + 1
            m.add_face(a, b, c, d)
    return m


def write_mtl(path: str):
    open(path, "w", encoding="utf-8").write(
        """# powerful dick materials — glossy skin
newmtl Skin
Ka 0.15 0.08 0.06
Kd 0.78 0.48 0.38
Ks 0.55 0.35 0.30
Ns 180
illum 2

newmtl Glans
Ka 0.18 0.06 0.08
Kd 0.85 0.42 0.45
Ks 0.70 0.40 0.42
Ns 260
illum 2

newmtl Balls
Ka 0.12 0.07 0.05
Kd 0.72 0.45 0.36
Ks 0.40 0.28 0.24
Ns 120
illum 2
"""
    )


def write_obj(path: str, meshes: list[Mesh]):
    with open(path, "w", encoding="utf-8") as f:
        f.write("# powerful dick\n")
        f.write(f"mtllib {os.path.basename(MTL_PATH)}\n")
        f.write("o PowerfulDick\n")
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
    meshes = [
        make_shaft(),
        make_head(),
        make_ball("BallL", -BALL_R * 0.75, -0.005 * SCALE, -BALL_R * 0.85),
        make_ball("BallR", BALL_R * 0.75, -0.005 * SCALE, -BALL_R * 0.85),
        make_sac(),
    ]
    write_mtl(MTL_PATH)
    write_obj(OBJ_PATH, meshes)

    from export_glb import obj_to_glb

    obj_to_glb(OBJ_PATH, GLB_PATH)

    all_v = [v for mesh in meshes for v in mesh.verts]
    xs, ys, zs = zip(*all_v)
    print(f"Saved: {GLB_PATH}")
    print(
        f"Bounds: {max(xs)-min(xs):.3f} x {max(ys)-min(ys):.3f} x {max(zs)-min(zs):.3f} m"
    )


if __name__ == "__main__":
    main()
