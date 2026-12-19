"""
Домик-гриб с розовой диско-шапкой для Blender.
Габариты: диаметр шапки 1.0 м, высота 1.5 м (единицы Blender = метры).

Запуск:
  blender --background --python create_mushroom_disco_house.py
или: Scripting → Open → Run Script
"""

import math
import os

import bpy
from mathutils import Vector

# --- размеры (м): широкая шляпка-зонтик, толстая низкая ножка ---
CAP_DIAMETER = 1.0
TOTAL_HEIGHT = 1.5
STEM_HEIGHT = 0.78
CAP_HEIGHT = TOTAL_HEIGHT - STEM_HEIGHT
STEM_RADIUS_BOTTOM = 0.32
STEM_RADIUS_TOP = 0.22
DOOR_WIDTH = 0.28
DOOR_HEIGHT = 0.48
WINDOW_SIZE = 0.16

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_PATH = os.path.join(OUT_DIR, "mushroom_disco_house.blend")
GLB_PATH = os.path.join(OUT_DIR, "mushroom_disco_house.glb")
OBJ_PATH = os.path.join(OUT_DIR, "mushroom_disco_house.obj")


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for item in list(block):
            block.remove(item)


def make_material(name, *, base, metallic=0.0, roughness=0.5, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    elif emission is not None and "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = (*emission, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def assign_mat(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def set_origin_to_bottom(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    # сдвиг так, чтобы низ был на Z=0
    mw = obj.matrix_world
    verts = [mw @ v.co for v in obj.data.vertices]
    min_z = min(v.z for v in verts)
    obj.location.z -= min_z


def create_stem():
    # толстая бочкообразная ножка-домик (не тонкая палка)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=56,
        radius=STEM_RADIUS_BOTTOM,
        depth=STEM_HEIGHT,
        location=(0, 0, STEM_HEIGHT / 2),
    )
    stem = bpy.context.active_object
    stem.name = "Stem_House"

    # раздуть середину, сузить шейку
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(stem.data)
    for v in bm.verts:
        t = (v.co.z + STEM_HEIGHT / 2) / STEM_HEIGHT  # 0..1
        if t < 0.15:
            k = 1.12 - 0.12 * (t / 0.15)
        elif t < 0.75:
            k = 1.0 + 0.18 * math.sin((t - 0.15) / 0.60 * math.pi)
        else:
            k = 1.0 - 0.28 * ((t - 0.75) / 0.25)
        v.co.x *= k
        v.co.y *= k
        if t > 0.75:
            target = STEM_RADIUS_TOP / STEM_RADIUS_BOTTOM
            blend = (t - 0.75) / 0.25
            s = (1 - blend) + blend * target
            v.co.x *= s
            v.co.y *= s
    bm.to_mesh(stem.data)
    bm.free()

    bpy.ops.object.modifier_add(type="SUBSURF")
    stem.modifiers["Subdivision"].levels = 1
    stem.modifiers["Subdivision"].render_levels = 2
    bpy.ops.object.modifier_apply(modifier="Subdivision")

    # дверь — булевый вырез спереди
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, -STEM_RADIUS_BOTTOM * 0.85, DOOR_HEIGHT / 2 + 0.02),
    )
    door_cut = bpy.context.active_object
    door_cut.name = "DoorCut"
    door_cut.scale = (DOOR_WIDTH / 2, 0.35, DOOR_HEIGHT / 2)
    bpy.ops.object.transform_apply(scale=True)

    bool_mod = stem.modifiers.new(name="DoorBool", type="BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.object = door_cut
    bpy.context.view_layer.objects.active = stem
    bpy.ops.object.modifier_apply(modifier="DoorBool")
    bpy.data.objects.remove(door_cut, do_unlink=True)

    # рама двери
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, -STEM_RADIUS_BOTTOM * 0.78, DOOR_HEIGHT / 2 + 0.02),
    )
    door = bpy.context.active_object
    door.name = "Door"
    door.scale = (DOOR_WIDTH * 0.42, 0.03, DOOR_HEIGHT * 0.48)
    bpy.ops.object.transform_apply(scale=True)

    # окошко
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=WINDOW_SIZE / 2,
        depth=0.06,
        location=(STEM_RADIUS_TOP * 0.7, STEM_RADIUS_TOP * 0.55, STEM_HEIGHT * 0.62),
        rotation=(math.pi / 2, 0, math.radians(35)),
    )
    window = bpy.context.active_object
    window.name = "Window"

    # подоконник / козырёк над дверью
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, -STEM_RADIUS_BOTTOM * 0.95, DOOR_HEIGHT + 0.06),
    )
    awning = bpy.context.active_object
    awning.name = "DoorAwning"
    awning.scale = (DOOR_WIDTH * 0.55, 0.12, 0.025)
    bpy.ops.object.transform_apply(scale=True)

    return stem, door, window, awning


def create_disco_cap():
    """Широкая шляпка-зонтик с диско-фасетами (не шар на палке)."""
    radius = CAP_DIAMETER / 2
    z_bottom = STEM_HEIGHT - 0.02

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=48,
        ring_count=24,
        radius=radius,
        location=(0, 0, z_bottom + CAP_HEIGHT * 0.15),
    )
    cap = bpy.context.active_object
    cap.name = "DiscoCap"

    # сильно сплющить → зонтик
    cap.scale = (1.0, 1.0, (CAP_HEIGHT * 0.95) / CAP_DIAMETER)
    bpy.ops.object.transform_apply(scale=True)

    # срезать нижнюю половину
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z_bottom - 0.55))
    cutter = bpy.context.active_object
    cutter.scale = (CAP_DIAMETER, CAP_DIAMETER, 0.7)
    bpy.ops.object.transform_apply(scale=True)

    bool_mod = cap.modifiers.new(name="CapFlat", type="BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.object = cutter
    bpy.context.view_layer.objects.active = cap
    bpy.ops.object.modifier_apply(modifier="CapFlat")
    bpy.data.objects.remove(cutter, do_unlink=True)

    # подогнать пик к TOTAL_HEIGHT и низ к z_bottom
    zs = [(cap.matrix_world @ Vector(corner)).z for corner in cap.bound_box]
    min_z, max_z = min(zs), max(zs)
    if max_z - min_z > 1e-6:
        cap.scale.z *= (TOTAL_HEIGHT - z_bottom) / (max_z - min_z)
        bpy.ops.object.transform_apply(scale=True)
        zs2 = [(cap.matrix_world @ Vector(corner)).z for corner in cap.bound_box]
        cap.location.z += z_bottom - min(zs2)

    bpy.ops.object.shade_flat()
    for poly in cap.data.polygons:
        poly.use_smooth = False

    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius * 0.48,
        minor_radius=0.028,
        major_segments=64,
        minor_segments=12,
        location=(0, 0, STEM_HEIGHT + 0.01),
    )
    rim = bpy.context.active_object
    rim.name = "CapRim"

    return cap, rim


def create_ground_marker():
    """Небольшой круг основания — для масштаба в сцене (можно удалить)."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64,
        radius=CAP_DIAMETER / 2,
        depth=0.01,
        location=(0, 0, -0.005),
    )
    ground = bpy.context.active_object
    ground.name = "Footprint_1m"
    return ground


def create_collection(name, objects):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    for obj in objects:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        col.objects.link(obj)
    return col


def setup_world_light():
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.08, 0.07, 0.12, 1.0)
        bg.inputs["Strength"].default_value = 0.6

    # key light для бликов на диско-шапке
    bpy.ops.object.light_add(type="AREA", location=(1.8, -1.2, 2.2))
    light = bpy.context.active_object
    light.name = "KeyLight"
    light.data.energy = 250
    light.data.size = 1.2
    light.data.color = (1.0, 0.85, 0.95)
    light.rotation_euler = (math.radians(50), math.radians(15), math.radians(35))

    bpy.ops.object.light_add(type="AREA", location=(-1.5, 1.0, 1.6))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 80
    fill.data.size = 2.0
    fill.data.color = (0.7, 0.85, 1.0)

    return light, fill


def parent_empty(objects):
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    root = bpy.context.active_object
    root.name = "MushroomDiscoHouse_1x1_5m"
    for obj in objects:
        obj.parent = root
    return root


def export_files():
    # выделить всю модель
    bpy.ops.object.select_all(action="DESELECT")
    root = bpy.data.objects.get("MushroomDiscoHouse_1x1_5m")
    if root:
        root.select_set(True)
        for child in root.children_recursive:
            child.select_set(True)
        bpy.context.view_layer.objects.active = root

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    # GLB
    try:
        bpy.ops.export_scene.gltf(
            filepath=GLB_PATH,
            export_format="GLB",
            use_selection=False,
        )
    except Exception as exc:
        print("GLB export skipped:", exc)

    # OBJ
    try:
        if hasattr(bpy.ops.wm, "obj_export"):
            bpy.ops.wm.obj_export(filepath=OBJ_PATH, export_selected_objects=False)
        else:
            bpy.ops.export_scene.obj(filepath=OBJ_PATH, use_selection=False)
    except Exception as exc:
        print("OBJ export skipped:", exc)


def main():
    clear_scene()

    mat_stem = make_material(
        "StemCream",
        base=(0.95, 0.88, 0.78),
        metallic=0.35,
        roughness=0.18,
    )
    mat_door = make_material(
        "DoorMagenta",
        base=(0.65, 0.10, 0.38),
        metallic=0.45,
        roughness=0.15,
    )
    mat_window = make_material(
        "WindowGlass",
        base=(0.55, 0.85, 1.0),
        metallic=0.2,
        roughness=0.02,
        emission=(0.4, 0.75, 1.0),
        emission_strength=2.0,
    )
    mat_awning = make_material(
        "AwningPink",
        base=(1.0, 0.45, 0.75),
        metallic=0.55,
        roughness=0.12,
    )
    mat_disco = make_material(
        "DiscoPink",
        base=(1.0, 0.28, 0.68),
        metallic=1.0,
        roughness=0.02,
        emission=(1.0, 0.35, 0.7),
        emission_strength=0.85,
    )
    mat_rim = make_material(
        "CapRimChrome",
        base=(1.0, 0.82, 0.94),
        metallic=1.0,
        roughness=0.01,
    )
    mat_ground = make_material(
        "FootprintDim",
        base=(0.18, 0.18, 0.20),
        metallic=0.0,
        roughness=0.95,
    )

    stem, door, window, awning = create_stem()
    cap, rim = create_disco_cap()
    ground = create_ground_marker()

    assign_mat(stem, mat_stem)
    assign_mat(door, mat_door)
    assign_mat(window, mat_window)
    assign_mat(awning, mat_awning)
    assign_mat(cap, mat_disco)
    assign_mat(rim, mat_rim)
    assign_mat(ground, mat_ground)

    parts = [stem, door, window, awning, cap, rim, ground]
    create_collection("MushroomDiscoHouse", parts)
    root = parent_empty(parts)
    setup_world_light()

    # проверка габаритов
    depsgraph = bpy.context.evaluated_depsgraph_get()
    bbox_min = Vector((1e9, 1e9, 1e9))
    bbox_max = Vector((-1e9, -1e9, -1e9))
    for obj in parts:
        if obj.type != "MESH":
            continue
        ev = obj.evaluated_get(depsgraph)
        for corner in ev.bound_box:
            w = obj.matrix_world @ Vector(corner)
            bbox_min = Vector((min(bbox_min.x, w.x), min(bbox_min.y, w.y), min(bbox_min.z, w.z)))
            bbox_max = Vector((max(bbox_max.x, w.x), max(bbox_max.y, w.y), max(bbox_max.z, w.z)))

    size = bbox_max - bbox_min
    print(f"Bounds XYZ: {size.x:.3f} x {size.y:.3f} x {size.z:.3f} m")
    print(f"Target: diameter {CAP_DIAMETER} m, height ~{TOTAL_HEIGHT} m")

    export_files()
    print("Saved:", BLEND_PATH)
    print("Also:", GLB_PATH, OBJ_PATH)


if __name__ == "__main__":
    main()
