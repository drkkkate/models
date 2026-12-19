"""Конвертация OBJ+MTL → GLB (trimesh)."""
from __future__ import annotations

import os
import sys

import trimesh


def obj_to_glb(obj_path: str, glb_path: str | None = None) -> str:
    obj_path = os.path.abspath(obj_path)
    if glb_path is None:
        glb_path = os.path.splitext(obj_path)[0] + ".glb"
    scene = trimesh.load(obj_path, force="scene")
    # trimesh Scene.export пишет бинарный GLB при расширении .glb
    data = scene.export(file_type="glb")
    with open(glb_path, "wb") as f:
        f.write(data)
    return glb_path


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "mushroom_disco_house.obj"
    dst = sys.argv[2] if len(sys.argv) > 2 else None
    out = obj_to_glb(src, dst)
    print(f"GLB: {out} ({os.path.getsize(out)} bytes)")
