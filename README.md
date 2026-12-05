# Monument Render Setup

Blender setup notes and a starter script for **polished black granite memorial** product renders.

This repository records a small, repeatable look: a jet-black polished stone, a solid rectangular base, soft natural light, and a camera that sits slightly to the left so the right-hand thickness of both the monument and the base stays visible.

It is a lighting and material setup, not a catalog and not a set of client drawings.

## Look

- **Stone:** black granite, polished. Keep the body jet black (Base Color around `0.008`). Brightness lives only in the polish reflections, not as a lifted grey wash across the face. Do not raise albedo by height or by upward-facing normals.
- **Grain:** a fine stone grain on the surface (bump, plus a very slight fleck). Not a flat matte black, and not a glossy plastic.
- **Polish:** a soft vertical sheen — a little brighter at the top, falling off gently toward the bottom. Highlights should not show a window or softbox rectangle.
- **Light:** soft natural light from above and slightly in front. Area lights shade the form by **diffuse only**. Gloss comes from a soft procedural world gradient plus large, distant, soft-edged cards. Do not use an HDRI that contains hard window sources (for example `studio_small_09`).
- **Base:** a solid rectangular block under the monument, with the same polish. The top of the base reads brighter than its front face. When the camera is off to the left, the right end of the base is a complete rectangular face with a square corner.
- **Camera:** slightly left of center (the monument turns toward the left of the frame). Do not mirror the model to fake this angle.
- **What to leave out:** no grass, no decorative strips, no watermark.

## Script

`blender/setup_granite_memorial.py` builds a simple upright slab, a rectangular base, a polished black granite material, the lighting described above, and a left-biased camera.

Typical material values in the script:

| Setting | Value |
|---|---|
| Base Color | about `(0.008, 0.008, 0.009)` |
| Roughness | about `0.22–0.36` (noise variation) |
| Coat Weight | `0.85` |
| Coat Roughness | `0.18` |

Run it in Blender 4.2 or later (empty file, Scripting workspace):

```text
blender --background --python blender/setup_granite_memorial.py
```

Or open Blender, switch to the Scripting workspace, load the file, and run the script. It writes `output/preview.png` next to the blend file when a render is requested at the bottom of the script (`RENDER_PREVIEW = True`).

The script uses generic proportions. It does not encode a product style number or a client's drawing.

## License

MIT. See [LICENSE](LICENSE).
