# Monument Render Setup

Blender setup notes and a starter script for **polished black granite memorial** product renders.

This repository records a small, repeatable look: a jet-black polished stone, a solid rectangular base, soft natural light, and a camera that sits slightly to the left so the right-hand thickness of both the monument and the base stays visible.

It is a lighting and material setup, not a catalog and not a set of client drawings.

## Look

- **Stone:** black granite, polished. Keep the body jet black. Brightness lives only in the polish reflections, not as a lifted grey wash across the face.
- **Grain:** a fine stone grain on the surface, with soft specular highlights. Not a flat matte black, and not a glossy plastic.
- **Light:** soft natural light from above and slightly in front. The upper face is a little brighter and falls off gently toward the bottom.
- **Base:** a solid rectangular block under the monument, with the same polish. The top of the base reads brighter than its front face. When the camera is off to the left, the right end of the base is a complete rectangular face with a square corner.
- **Camera:** slightly left of center (the monument turns toward the left of the frame). Do not mirror the model to fake this angle.
- **What to leave out:** no grass, no decorative strips, no watermark.

## Script

`blender/setup_granite_memorial.py` builds a simple upright slab, a rectangular base, a polished black granite material, a sun-plus-area natural-light rig, and a left-biased camera.

Run it in Blender 4.2 or later (empty file, Scripting workspace):

```text
blender --background --python blender/setup_granite_memorial.py
```

Or open Blender, switch to the Scripting workspace, load the file, and run the script. It writes `output/preview.png` next to the blend file when a render is requested at the bottom of the script.

The script uses generic proportions. It does not encode a product style number or a client's drawing.

## License

MIT. See [LICENSE](LICENSE).
