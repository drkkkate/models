"""
Low-poly кошко-девочка → GLB
Высота 1.0 м, ширина ≈ 0.75 м, розовые волосы, двуручный меч.
Запуск: python generate_catgirl.py
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJ_PATH = os.path.join(OUT_DIR, "catgirl.obj")
MTL_PATH = os.path.join(OUT_DIR, "catgirl.mtl")
GLB_PATH = os.path.join(OUT_DIR, "catgirl.glb")

H = 1.0
W = 0.75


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


def box(name: str, mat: str, cx, cy, cz, sx, sy, sz, yaw=0.0) -> Mesh:
    m = Mesh(name, mat)
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    local = [
        (-hx, -hy, -hz),
        (hx, -hy, -hz),
        (hx, hy, -hz),
        (-hx, hy, -hz),
        (-hx, -hy, hz),
        (hx, -hy, hz),
        (hx, hy, hz),
        (-hx, hy, hz),
    ]
    c, s = math.cos(yaw), math.sin(yaw)
    for x, y, z in local:
        xr = x * c - y * s
        yr = x * s + y * c
        m.add_vert(cx + xr, cy + yr, cz + z)
    for f in (
        (1, 2, 3, 4),
        (5, 8, 7, 6),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 8, 4),
        (4, 8, 5, 1),
    ):
        m.add_face(*f)
    return m


def wedge(name: str, mat: str, cx, cy, cz, sx, sy, sz, yaw=0.0) -> Mesh:
    """Треугольное ухо / клин."""
    m = Mesh(name, mat)
    pts = [
        (-sx / 2, -sy / 2, 0),
        (sx / 2, -sy / 2, 0),
        (0, sy / 2, 0),
        (-sx / 2, -sy / 2, sz),
        (sx / 2, -sy / 2, sz),
        (0, sy / 2, sz),
    ]
    # лучше пирамидка-ухо
    pts = [
        (0, 0, sz),  # tip
        (-sx / 2, -sy / 2, 0),
        (sx / 2, -sy / 2, 0),
        (sx / 2, sy / 2, 0),
        (-sx / 2, sy / 2, 0),
    ]
    c, s = math.cos(yaw), math.sin(yaw)
    for x, y, z in pts:
        xr = x * c - y * s
        yr = x * s + y * c
        m.add_vert(cx + xr, cy + yr, cz + z)
    m.add_face(2, 3, 4, 5)  # base
    m.add_face(1, 2, 3)
    m.add_face(1, 3, 4)
    m.add_face(1, 4, 5)
    m.add_face(1, 5, 2)
    return m


def cyl(name, mat, cx, cy, cz, r, h, seg=8, axis="z") -> Mesh:
    m = Mesh(name, mat)
    for i, z in enumerate((cz - h / 2, cz + h / 2)):
        for s in range(seg):
            a = 2 * math.pi * s / seg
            x, y = r * math.cos(a), r * math.sin(a)
            if axis == "z":
                m.add_vert(cx + x, cy + y, z)
            elif axis == "x":
                m.add_vert(z, cy + y, cz + x)
            else:
                m.add_vert(cx + x, z, cz + y)
    for s in range(seg):
        a, b = s + 1, (s + 1) % seg + 1
        c, d = seg + (s + 1) % seg + 1, seg + s + 1
        m.add_face(a, b, c, d)
    # caps
    c0 = m.add_vert(cx, cy, cz - h / 2) if axis == "z" else m.add_vert(cz - h / 2, cy, cz)
    c1 = m.add_vert(cx, cy, cz + h / 2) if axis == "z" else m.add_vert(cz + h / 2, cy, cz)
    if axis == "z":
        c0 = m.add_vert(cx, cy, cz - h / 2)
        c1 = m.add_vert(cx, cy, cz + h / 2)
        for s in range(seg):
            m.add_face(c0, (s + 1) % seg + 1, s + 1)
            m.add_face(c1, seg + s + 1, seg + (s + 1) % seg + 1)
    return m


def merge(name: str, mat: str, parts: list[Mesh]) -> Mesh:
    m = Mesh(name, mat)
    off = 0
    for p in parts:
        m.verts.extend(p.verts)
        m.faces.extend([[i + off for i in f] for f in p.faces])
        off += len(p.verts)
    return m


def build_character() -> list[Mesh]:
    # пропорции low-poly chibi/teen-adult stylized, H=1
    # ноги на z=0, макушка ~1.0, ширина с руками/мечом ~0.75
    meshes: list[Mesh] = []

    # --- ноги ---
    meshes.append(box("LegL", "Skin", -0.07, 0.0, 0.18, 0.08, 0.09, 0.36))
    meshes.append(box("LegR", "Skin", 0.07, 0.0, 0.18, 0.08, 0.09, 0.36))
    meshes.append(box("BootL", "Boot", -0.07, 0.02, 0.04, 0.09, 0.14, 0.08))
    meshes.append(box("BootR", "Boot", 0.07, 0.02, 0.04, 0.09, 0.14, 0.08))

    # --- таз / торс ---
    meshes.append(box("Hips", "Cloth", 0.0, 0.0, 0.40, 0.20, 0.12, 0.10))
    meshes.append(box("Torso", "Cloth", 0.0, 0.0, 0.55, 0.18, 0.11, 0.22))
    meshes.append(box("Chest", "Cloth", 0.0, 0.01, 0.66, 0.20, 0.12, 0.10))

    # --- шея / голова ---
    meshes.append(box("Neck", "Skin", 0.0, 0.0, 0.74, 0.06, 0.06, 0.06))
    meshes.append(box("Head", "Skin", 0.0, 0.02, 0.86, 0.16, 0.16, 0.16))

    # лицо (простые детали)
    meshes.append(box("EyeL", "Eye", -0.04, 0.095, 0.88, 0.035, 0.02, 0.025))
    meshes.append(box("EyeR", "Eye", 0.04, 0.095, 0.88, 0.035, 0.02, 0.025))
    meshes.append(box("Nose", "Skin", 0.0, 0.10, 0.85, 0.02, 0.03, 0.02))
    meshes.append(box("Mouth", "Lip", 0.0, 0.095, 0.815, 0.04, 0.015, 0.012))

    # --- кошачьи уши ---
    meshes.append(wedge("EarL", "Hair", -0.07, 0.0, 0.94, 0.07, 0.04, 0.11, yaw=-0.2))
    meshes.append(wedge("EarR", "Hair", 0.07, 0.0, 0.94, 0.07, 0.04, 0.11, yaw=0.2))
    meshes.append(wedge("EarInL", "EarIn", -0.07, 0.01, 0.94, 0.04, 0.02, 0.08, yaw=-0.2))
    meshes.append(wedge("EarInR", "EarIn", 0.07, 0.01, 0.94, 0.04, 0.02, 0.08, yaw=0.2))

    # --- розовые волосы (мало полигонов) ---
    meshes.append(box("HairTop", "Hair", 0.0, -0.02, 0.94, 0.18, 0.18, 0.08))
    meshes.append(box("HairBang", "Hair", 0.0, 0.09, 0.90, 0.14, 0.04, 0.08))
    meshes.append(box("HairSideL", "Hair", -0.10, 0.02, 0.84, 0.05, 0.10, 0.18))
    meshes.append(box("HairSideR", "Hair", 0.10, 0.02, 0.84, 0.05, 0.10, 0.18))
    meshes.append(box("HairBack", "Hair", 0.0, -0.08, 0.82, 0.14, 0.06, 0.22))
    meshes.append(box("HairTwinL", "Hair", -0.12, -0.02, 0.70, 0.06, 0.06, 0.20))
    meshes.append(box("HairTwinR", "Hair", 0.12, -0.02, 0.70, 0.06, 0.06, 0.20))

    # хвост
    meshes.append(box("Tail1", "Hair", 0.0, -0.14, 0.42, 0.05, 0.18, 0.05, yaw=0.4))
    meshes.append(box("Tail2", "Hair", 0.06, -0.26, 0.48, 0.045, 0.14, 0.045, yaw=0.9))
    meshes.append(box("TailTip", "Hair", 0.12, -0.34, 0.54, 0.05, 0.08, 0.05, yaw=1.2))

    # --- руки: держат меч перед собой двумя руками ---
    # плечи
    meshes.append(box("ShoulderL", "Skin", -0.14, 0.0, 0.66, 0.08, 0.08, 0.08))
    meshes.append(box("ShoulderR", "Skin", 0.14, 0.0, 0.66, 0.08, 0.08, 0.08))
    # предплечья вытянуты вперёд-вверх к рукояти
    meshes.append(box("ArmL", "Skin", -0.12, 0.12, 0.58, 0.06, 0.16, 0.06, yaw=0.15))
    meshes.append(box("ArmR", "Skin", 0.12, 0.12, 0.58, 0.06, 0.16, 0.06, yaw=-0.15))
    meshes.append(box("HandL", "Skin", -0.06, 0.22, 0.52, 0.05, 0.06, 0.05))
    meshes.append(box("HandR", "Skin", 0.06, 0.22, 0.52, 0.05, 0.06, 0.05))

    # --- двуручный меч (перед телом, вдоль Z чуть наклонён) ---
    # рукоять между руками
    meshes.append(box("Grip", "Hilt", 0.0, 0.24, 0.52, 0.035, 0.035, 0.22))
    meshes.append(box("Pommel", "Metal", 0.0, 0.24, 0.40, 0.05, 0.05, 0.04))
    meshes.append(box("Guard", "Metal", 0.0, 0.24, 0.64, 0.22, 0.04, 0.03))
    # клинок вверх
    meshes.append(box("Blade", "Blade", 0.0, 0.24, 0.86, 0.06, 0.02, 0.42))
    meshes.append(box("BladeTip", "Blade", 0.0, 0.24, 1.08, 0.03, 0.015, 0.06))

    return meshes


def fit_bounds(meshes: list[Mesh]) -> list[Mesh]:
    """Масштаб/сдвиг: высота = 1.0, ширина (X) = 0.75, ноги на z=0."""
    all_v = [v for m in meshes for v in m.verts]
    xs, ys, zs = zip(*all_v)
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)
    w = max_x - min_x
    d = max_y - min_y
    h = max_z - min_z
    # сначала высота → 1.0
    s_h = H / h if h > 1e-8 else 1.0
    # ширина по X → 0.75 (если после scale по высоте шире — жмём)
    w2 = w * s_h
    s_w = (W / w2) if w2 > W else 1.0
    # если уже уже 0.75 — растянем по X до 0.75, Y/Z по высоте
    sx = s_h * (W / w) if w > 1e-8 else s_h
    sy = s_h
    sz = s_h
    # гарантируем ширину ровно 0.75 по X
    sx = W / w if w > 1e-8 else 1.0
    sz = H / h if h > 1e-8 else 1.0
    sy = min(sx, sz)  # глубина не раздуваем

    cx = 0.5 * (min_x + max_x)
    cy = 0.5 * (min_y + max_y)

    for m in meshes:
        m.verts = [
            ((x - cx) * sx, (y - cy) * sy, (z - min_z) * sz) for x, y, z in m.verts
        ]
    return meshes


def write_mtl(path: str):
    open(path, "w", encoding="utf-8").write(
        """# low-poly catgirl
newmtl Skin
Kd 1.00 0.82 0.74
Ks 0.25 0.20 0.18
Ns 40
illum 2

newmtl Hair
Kd 1.00 0.45 0.75
Ks 0.55 0.35 0.45
Ns 80
illum 2

newmtl EarIn
Kd 1.00 0.70 0.82
Ks 0.20 0.15 0.18
Ns 30
illum 2

newmtl Cloth
Kd 0.35 0.20 0.55
Ks 0.30 0.25 0.35
Ns 50
illum 2

newmtl Boot
Kd 0.15 0.10 0.12
Ks 0.20 0.15 0.15
Ns 40
illum 2

newmtl Eye
Kd 0.15 0.55 0.85
Ks 0.80 0.80 0.90
Ns 200
illum 2

newmtl Lip
Kd 0.90 0.35 0.45
Ks 0.40 0.25 0.30
Ns 60
illum 2

newmtl Hilt
Kd 0.25 0.14 0.08
Ks 0.30 0.20 0.15
Ns 40
illum 2

newmtl Metal
Kd 0.75 0.78 0.85
Ks 0.90 0.90 0.95
Ns 300
illum 2

newmtl Blade
Kd 0.85 0.88 0.95
Ks 1.00 1.00 1.00
Ns 500
illum 2
"""
    )


def write_obj(path: str, meshes: list[Mesh]):
    with open(path, "w", encoding="utf-8") as f:
        f.write("# low-poly catgirl 1.0 x 0.75\n")
        f.write(f"mtllib {os.path.basename(MTL_PATH)}\n")
        f.write("o Catgirl\n")
        off = 0
        for mesh in meshes:
            f.write(f"\ng {mesh.name}\n")
            f.write(f"usemtl {mesh.material}\n")
            for x, y, z in mesh.verts:
                f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
            for face in mesh.faces:
                f.write("f " + " ".join(str(i + off) for i in face) + "\n")
            off += len(mesh.verts)


def count_tris(meshes: list[Mesh]) -> int:
    n = 0
    for m in meshes:
        for f in m.faces:
            n += max(len(f) - 2, 0)
    return n


def main():
    meshes = fit_bounds(build_character())
    write_mtl(MTL_PATH)
    write_obj(OBJ_PATH, meshes)

    from export_glb import obj_to_glb

    obj_to_glb(OBJ_PATH, GLB_PATH)

    all_v = [v for m in meshes for v in m.verts]
    xs, ys, zs = zip(*all_v)
    print(f"Saved: {GLB_PATH}")
    print(f"Bounds: {max(xs)-min(xs):.3f} x {max(ys)-min(ys):.3f} x {max(zs)-min(zs):.3f} m")
    print(f"Tris ≈ {count_tris(meshes)} | parts {len(meshes)}")


if __name__ == "__main__":
    main()
