"""Build a polished black granite memorial with a solid rectangular base.

The camera sits slightly to the left so the right-hand thickness of the
slab and the base stays visible. The body stays jet black; brightness
lives only in the polish, as a soft vertical sheen (no window-shaped
highlights). Area lights shade the form by diffuse only. Gloss comes
from a soft procedural world gradient plus large, distant, soft-edged
cards. Do not use an HDRI with hard window sources.

Generic proportions only. No product style numbers and no client drawings.
Tested against Blender 4.2's Python API (also 4.5).
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector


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
    bev = obj.modifiers.new("edge_bevel", "BEVEL")
    bev.width = 0.0010
    bev.segments = 3
    bev.limit_method = "ANGLE"
    return obj


def polished_black_granite(name: str = "PolishedBlackGranite") -> bpy.types.Material:
    """Jet-black albedo; grain in bump and a little fleck; soft coat polish.

    Do not lift Base Color by height or upward normals — that greys the stone.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (1000, 0)

    shader = nodes.new("ShaderNodeBsdfPrincipled")
    shader.location = (680, 0)
    shader.inputs["Base Color"].default_value = (0.008, 0.008, 0.009, 1.0)
    shader.inputs["Metallic"].default_value = 0.0
    shader.inputs["Roughness"].default_value = 0.24
    if "Specular IOR Level" in shader.inputs:
        shader.inputs["Specular IOR Level"].default_value = 0.45
    if "IOR" in shader.inputs:
        shader.inputs["IOR"].default_value = 1.45
    if "Coat Weight" in shader.inputs:
        shader.inputs["Coat Weight"].default_value = 0.85
        shader.inputs["Coat Roughness"].default_value = 0.18
        shader.inputs["Coat IOR"].default_value = 1.5

    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-1000, 40)

    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-780, 40)
    mapping.inputs["Scale"].default_value = (26.0, 26.0, 26.0)

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-540, 200)
    noise.inputs["Scale"].default_value = 36.0
    noise.inputs["Detail"].default_value = 16.0
    noise.inputs["Roughness"].default_value = 0.66
    if "Distortion" in noise.inputs:
        noise.inputs["Distortion"].default_value = 0.22

    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.location = (-540, -40)
    voronoi.feature = "F1"
    voronoi.inputs["Scale"].default_value = 95.0
    if "Randomness" in voronoi.inputs:
        voronoi.inputs["Randomness"].default_value = 0.95

    # Sparse flecks — tiny albedo lift only, so the body stays black.
    fleck_ramp = nodes.new("ShaderNodeValToRGB")
    fleck_ramp.location = (-220, 140)
    fleck_ramp.color_ramp.elements[0].position = 0.50
    fleck_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    fleck_ramp.color_ramp.elements[1].position = 0.72
    fleck_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    fleck = nodes.new("ShaderNodeMix")
    fleck.location = (220, 220)
    fleck.data_type = "RGBA"
    fleck.blend_type = "MIX"
    fleck.inputs[6].default_value = (0.008, 0.008, 0.009, 1.0)
    fleck.inputs[7].default_value = (0.034, 0.034, 0.036, 1.0)

    mix_grain = nodes.new("ShaderNodeMix")
    mix_grain.location = (-220, -80)
    mix_grain.data_type = "FLOAT"
    mix_grain.inputs["Factor"].default_value = 0.45

    bump = nodes.new("ShaderNodeBump")
    bump.location = (220, -180)
    bump.inputs["Strength"].default_value = 0.085
    bump.inputs["Distance"].default_value = 0.0045

    rough_noise = nodes.new("ShaderNodeTexNoise")
    rough_noise.location = (-540, -300)
    rough_noise.inputs["Scale"].default_value = 50.0
    rough_noise.inputs["Detail"].default_value = 10.0
    rough_noise.inputs["Roughness"].default_value = 0.55

    rough_map = nodes.new("ShaderNodeMapRange")
    rough_map.location = (220, -20)
    rough_map.inputs["From Min"].default_value = 0.0
    rough_map.inputs["From Max"].default_value = 1.0
    rough_map.inputs["To Min"].default_value = 0.22
    rough_map.inputs["To Max"].default_value = 0.36

    links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], voronoi.inputs["Vector"])
    links.new(mapping.outputs["Vector"], rough_noise.inputs["Vector"])
    links.new(voronoi.outputs["Distance"], fleck_ramp.inputs["Fac"])
    links.new(fleck_ramp.outputs["Color"], fleck.inputs["Factor"])
    links.new(fleck.outputs[2], shader.inputs["Base Color"])
    links.new(noise.outputs["Fac"], mix_grain.inputs["A"])
    links.new(voronoi.outputs["Distance"], mix_grain.inputs["B"])
    links.new(mix_grain.outputs["Result"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    links.new(rough_noise.outputs["Fac"], rough_map.inputs["Value"])
    links.new(rough_map.outputs["Result"], shader.inputs["Roughness"])
    links.new(shader.outputs["BSDF"], output.inputs["Surface"])
    return mat


def assign_material(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def _radial_soft_emission(name: str, strength: float, inner: float, outer: float) -> bpy.types.Material:
    """Emission that is bright at the centre and dissolves at the edges."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    for node in list(nodes):
        nodes.remove(node)

    out = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    tex = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tex.outputs["UV"], sep.inputs["Vector"])

    sub_x = nodes.new("ShaderNodeMath")
    sub_x.operation = "SUBTRACT"
    sub_x.inputs[1].default_value = 0.5
    sub_y = nodes.new("ShaderNodeMath")
    sub_y.operation = "SUBTRACT"
    sub_y.inputs[1].default_value = 0.5
    links.new(sep.outputs["X"], sub_x.inputs[0])
    links.new(sep.outputs["Y"], sub_y.inputs[0])

    sq_x = nodes.new("ShaderNodeMath")
    sq_x.operation = "MULTIPLY"
    links.new(sub_x.outputs[0], sq_x.inputs[0])
    links.new(sub_x.outputs[0], sq_x.inputs[1])
    sq_y = nodes.new("ShaderNodeMath")
    sq_y.operation = "MULTIPLY"
    links.new(sub_y.outputs[0], sq_y.inputs[0])
    links.new(sub_y.outputs[0], sq_y.inputs[1])

    add = nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    links.new(sq_x.outputs[0], add.inputs[0])
    links.new(sq_y.outputs[0], add.inputs[1])

    radius = nodes.new("ShaderNodeMath")
    radius.operation = "POWER"
    radius.inputs[1].default_value = 0.5
    links.new(add.outputs[0], radius.inputs[0])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = inner
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position = outer
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    links.new(radius.outputs[0], ramp.inputs["Fac"])

    sep_c = nodes.new("ShaderNodeSeparateColor")
    links.new(ramp.outputs["Color"], sep_c.inputs["Color"])
    scale = nodes.new("ShaderNodeMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = strength
    links.new(sep_c.outputs["Red"], scale.inputs[0])
    links.new(scale.outputs[0], emission.inputs["Strength"])
    links.new(emission.outputs[0], out.inputs["Surface"])
    return mat


def _hide_from_camera_and_diffuse(obj: bpy.types.Object) -> None:
    obj.visible_camera = False
    obj.visible_diffuse = False
    obj.visible_glossy = True
    obj.visible_shadow = False


def soft_backdrop() -> bpy.types.Object:
    """Light-grey studio wall; hidden from glossy so it does not wash the face."""
    bpy.ops.mesh.primitive_plane_add(
        size=28, location=(0.0, 6.0, 1.5), rotation=(math.radians(90), 0.0, 0.0)
    )
    wall = bpy.context.active_object
    wall.name = "Backdrop"
    mat = bpy.data.materials.new("BackdropMat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    for node in list(nodes):
        nodes.remove(node)
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (0.90, 0.91, 0.92, 1.0)
    emission.inputs["Strength"].default_value = 1.2
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(emission.outputs[0], out.inputs["Surface"])
    wall.data.materials.append(mat)
    wall.visible_glossy = False
    return wall


def area_light(
    name: str,
    loc: tuple[float, float, float],
    rot: tuple[float, float, float],
    size: float,
    energy: float,
    color: tuple[float, float, float] = (1.0, 0.98, 0.95),
    glossy: bool = True,
    shape: str = "DISK",
) -> bpy.types.Object:
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    lamp = bpy.context.active_object
    lamp.name = name
    lamp.data.energy = energy
    lamp.data.color = color
    lamp.visible_glossy = glossy
    lamp.data.shape = shape
    lamp.data.size = size
    return lamp


def soft_gloss_card() -> bpy.types.Object:
    """Large distant card; soft radial falloff so the sheen has no hard rectangle."""
    bpy.ops.mesh.primitive_plane_add(
        size=1,
        location=(-1.0, -10.0, 4.5),
        rotation=(math.radians(55), 0.0, math.radians(-12)),
    )
    obj = bpy.context.active_object
    obj.name = "SoftGlossCard"
    obj.scale = (10.0, 14.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(_radial_soft_emission("SoftGlossCardMat", 2.2, 0.15, 0.72))
    _hide_from_camera_and_diffuse(obj)
    return obj


def soft_top_card() -> bpy.types.Object:
    """Overhead soft card for the base-top sheen — large, soft-edged, dim."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-0.1, -0.5, 6.5), rotation=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = "SoftTopCard"
    obj.scale = (8.0, 8.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(_radial_soft_emission("SoftTopCardMat", 1.4, 0.05, 0.85))
    _hide_from_camera_and_diffuse(obj)
    return obj


def build_light_rig() -> None:
    """Diffuse-only area lights plus far soft cards. No window-shaped HDRI."""
    soft_backdrop()
    soft_gloss_card()
    soft_top_card()

    area_light(
        "KeyDiff",
        loc=(-1.2, -5.5, 4.8),
        rot=(math.radians(48), 0.0, math.radians(-14)),
        size=7.0,
        energy=300.0,
        shape="DISK",
        glossy=False,
    )
    area_light(
        "Fill",
        loc=(1.2, -4.5, 1.5),
        rot=(math.radians(78), 0.0, math.radians(18)),
        size=6.0,
        energy=45.0,
        color=(0.90, 0.93, 1.0),
        glossy=False,
    )
    area_light(
        "TopDiff",
        loc=(-0.2, -1.5, 6.5),
        rot=(0.0, 0.0, 0.0),
        size=10.0,
        energy=140.0,
        shape="DISK",
        glossy=False,
    )
    area_light(
        "RimSoft",
        loc=(5.8, -1.6, 2.5),
        rot=(math.radians(90), 0.0, math.radians(78)),
        size=5.5,
        energy=22.0,
        shape="DISK",
        glossy=True,
    )


def build_camera(target) -> bpy.types.Object:
    # Slightly left of center, high enough to read the base top and the right end face.
    dist = 3.55
    yaw = math.radians(17)
    cam_loc = Vector((-dist * math.sin(yaw), -dist * math.cos(yaw), 1.02))
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 70
    cam_data.dof.use_dof = False
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = cam_loc
    aim = target.location if hasattr(target, "location") else Vector(target)
    cam.rotation_euler = (aim - cam_loc).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def setup_world() -> None:
    """Light Path split: glossy sees a soft upper-bright gradient; diffuse stays dark.

    Do not plug in an HDRI with hard window or softbox shapes.
    """
    world = bpy.data.worlds.new("WorldSoft")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputWorld")
    out.location = (700, 0)

    tex = nodes.new("ShaderNodeTexCoord")
    tex.location = (-600, 160)
    sep = nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-380, 160)
    links.new(tex.outputs["Generated"], sep.inputs["Vector"])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-160, 160)
    ramp.color_ramp.interpolation = "B_SPLINE"
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.055, 1.0)
    ramp.color_ramp.elements[1].position = 0.90
    ramp.color_ramp.elements[1].color = (0.55, 0.56, 0.58, 1.0)
    mid = ramp.color_ramp.elements.new(0.55)
    mid.color = (0.22, 0.23, 0.24, 1.0)
    mid2 = ramp.color_ramp.elements.new(0.72)
    mid2.color = (0.40, 0.41, 0.42, 1.0)
    links.new(sep.outputs["Z"], ramp.inputs["Fac"])

    bg_glossy = nodes.new("ShaderNodeBackground")
    bg_glossy.location = (120, 160)
    bg_glossy.inputs["Strength"].default_value = 1.8
    links.new(ramp.outputs["Color"], bg_glossy.inputs["Color"])

    bg_diffuse = nodes.new("ShaderNodeBackground")
    bg_diffuse.location = (120, -40)
    bg_diffuse.inputs["Color"].default_value = (0.012, 0.012, 0.013, 1.0)
    bg_diffuse.inputs["Strength"].default_value = 0.10

    bg_camera = nodes.new("ShaderNodeBackground")
    bg_camera.location = (120, -200)
    bg_camera.inputs["Color"].default_value = (0.86, 0.87, 0.88, 1.0)
    bg_camera.inputs["Strength"].default_value = 1.0

    light_path = nodes.new("ShaderNodeLightPath")
    light_path.location = (-40, 40)

    mix_glossy = nodes.new("ShaderNodeMixShader")
    mix_glossy.location = (340, 60)
    links.new(light_path.outputs["Is Glossy Ray"], mix_glossy.inputs["Fac"])
    links.new(bg_diffuse.outputs["Background"], mix_glossy.inputs[1])
    links.new(bg_glossy.outputs["Background"], mix_glossy.inputs[2])

    mix_camera = nodes.new("ShaderNodeMixShader")
    mix_camera.location = (520, 0)
    links.new(light_path.outputs["Is Camera Ray"], mix_camera.inputs["Fac"])
    links.new(mix_glossy.outputs["Shader"], mix_camera.inputs[1])
    links.new(bg_camera.outputs["Background"], mix_camera.inputs[2])
    links.new(mix_camera.outputs["Shader"], out.inputs["Surface"])


def setup_render() -> None:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 160
    # Official Blender builds ship OpenImageDenoise. Packaged builds sometimes
    # do not; assigning a missing denoiser aborts the render.
    denoiser_prop = scene.cycles.bl_rna.properties.get("denoiser")
    has_oidn = False
    if denoiser_prop is not None:
        identifiers = {item.identifier for item in denoiser_prop.enum_items}
        has_oidn = "OPENIMAGEDENOISE" in identifiers
    scene.cycles.use_denoising = has_oidn
    if has_oidn:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 2000
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    if hasattr(scene.view_settings, "view_transform"):
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "Medium High Contrast"


def main() -> None:
    clear_scene()
    mat = polished_black_granite()

    # Generic slab and a solid rectangular base. Units are metres, scaled for a desk-size preview.
    base_h = 0.16
    base = new_box("Base", size=(0.90, 0.36, base_h), location=(0.0, 0.0, base_h / 2.0))
    slab_h = 1.10
    slab = new_box("Monument", size=(0.70, 0.16, slab_h), location=(0.0, 0.0, base_h + slab_h / 2.0))
    assign_material(base, mat)
    assign_material(slab, mat)

    build_light_rig()
    setup_world()
    setup_render()
    # Aim a little below mid-slab so the base top stays in frame.
    build_camera(Vector((0.0, 0.0, base_h + slab_h * 0.42)))

    if RENDER_PREVIEW:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        bpy.context.scene.render.filepath = str(OUTPUT_DIR / "preview.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
