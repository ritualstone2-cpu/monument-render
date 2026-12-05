"""Build a polished black granite memorial with a solid rectangular base.

The camera sits slightly to the left so the right-hand thickness of the
slab and the base stays visible. Lighting is a soft sun from above-front
plus a fill. The body stays jet black; brightness is left on the polish.

Generic proportions only. No product style numbers and no client drawings.
Tested against Blender 4.2's Python API.
"""

from __future__ import annotations

from pathlib import Path

import bpy


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"
RENDER_PREVIEW = False


def clear_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in list(bpy.data.meshes):
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in list(bpy.data.materials):
        if block.users == 0:
            bpy.data.materials.remove(block)
    for block in list(bpy.data.lights):
        if block.users == 0:
            bpy.data.lights.remove(block)
    for block in list(bpy.data.cameras):
        if block.users == 0:
            bpy.data.cameras.remove(block)


def new_box(name: str, size: tuple[float, float, float], location: tuple[float, float, float]):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def polished_black_granite(name: str = "PolishedBlackGranite") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (720, 0)

    shader = nodes.new("ShaderNodeBsdfPrincipled")
    shader.location = (400, 0)
    shader.inputs["Base Color"].default_value = (0.012, 0.012, 0.013, 1.0)
    shader.inputs["Metallic"].default_value = 0.0
    shader.inputs["Roughness"].default_value = 0.08
    shader.inputs["Specular IOR Level"].default_value = 0.55
    if "Coat Weight" in shader.inputs:
        shader.inputs["Coat Weight"].default_value = 0.85
        shader.inputs["Coat Roughness"].default_value = 0.04
        shader.inputs["Coat IOR"].default_value = 1.5

    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-720, 80)

    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-500, 80)
    mapping.inputs["Scale"].default_value = (18.0, 18.0, 18.0)

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-280, 160)
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 12.0
    noise.inputs["Roughness"].default_value = 0.55
    if "Distortion" in noise.inputs:
        noise.inputs["Distortion"].default_value = 0.15

    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.location = (-280, -40)
    voronoi.feature = "F1"
    voronoi.inputs["Scale"].default_value = 40.0
    if "Randomness" in voronoi.inputs:
        voronoi.inputs["Randomness"].default_value = 0.85

    mix_grain = nodes.new("ShaderNodeMix")
    mix_grain.location = (-40, 80)
    mix_grain.data_type = "FLOAT"
    mix_grain.inputs["Factor"].default_value = 0.35

    bump = nodes.new("ShaderNodeBump")
    bump.location = (180, -160)
    bump.inputs["Strength"].default_value = 0.045
    bump.inputs["Distance"].default_value = 0.01

    links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], voronoi.inputs["Vector"])
    links.new(noise.outputs["Fac"], mix_grain.inputs["A"])
    links.new(voronoi.outputs["Distance"], mix_grain.inputs["B"])
    links.new(mix_grain.outputs["Result"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    links.new(shader.outputs["BSDF"], output.inputs["Surface"])
    return mat


def assign_material(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def build_light_rig() -> None:
    sun_data = bpy.data.lights.new(name="KeySun", type="SUN")
    sun_data.energy = 3.2
    sun_data.angle = 0.35
    sun_data.color = (1.0, 0.98, 0.94)
    sun = bpy.data.objects.new("KeySun", sun_data)
    bpy.context.collection.objects.link(sun)
    sun.location = (2.2, -3.4, 5.6)
    sun.rotation_euler = (0.7, 0.15, 0.45)

    fill_data = bpy.data.lights.new(name="SoftFill", type="AREA")
    fill_data.energy = 40.0
    fill_data.size = 3.5
    fill_data.color = (0.92, 0.95, 1.0)
    fill = bpy.data.objects.new("SoftFill", fill_data)
    bpy.context.collection.objects.link(fill)
    fill.location = (-2.8, -1.6, 3.2)
    fill.rotation_euler = (1.1, 0.0, -0.6)

    rim_data = bpy.data.lights.new(name="Rim", type="AREA")
    rim_data.energy = 18.0
    rim_data.size = 1.8
    rim_data.color = (1.0, 1.0, 1.0)
    rim = bpy.data.objects.new("Rim", rim_data)
    bpy.context.collection.objects.link(rim)
    rim.location = (2.6, 2.2, 2.4)
    rim.rotation_euler = (1.3, 0.0, 2.4)


def build_camera(target) -> bpy.types.Object:
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 85
    cam_data.dof.use_dof = False
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    # Slightly left of center, high enough to read the base top and the right end face.
    cam.location = (-1.55, -3.35, 1.55)
    direction = target.location - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def setup_world() -> None:
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    background = next(n for n in nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.86, 0.87, 0.88, 1.0)
    background.inputs["Strength"].default_value = 0.35


def setup_render() -> None:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 2000
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    if hasattr(scene.view_settings, "view_transform"):
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "Medium Contrast"


def main() -> None:
    clear_scene()
    mat = polished_black_granite()

    # Generic slab and a solid rectangular base. Units are metres, scaled for a desk-size preview.
    base = new_box("Base", size=(0.90, 0.36, 0.16), location=(0.0, 0.0, 0.08))
    slab = new_box("Monument", size=(0.70, 0.16, 1.10), location=(0.0, 0.0, 0.16 + 0.55))
    assign_material(base, mat)
    assign_material(slab, mat)

    build_light_rig()
    setup_world()
    setup_render()
    build_camera(slab)

    if RENDER_PREVIEW:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        bpy.context.scene.render.filepath = str(OUTPUT_DIR / "preview.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
