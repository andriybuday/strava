"""Blender script to import an SVG and extrude it into a 3D mesh.

Run inside Blender (from shell):

blender --background --python src/strava_plugin/svg_to_blender.py -- --svg out/track.svg --out out/track.blend --extrude 2.0

The script expects Blender's import_svg addon to be available (usually bundled).
"""
import sys
import os
import argparse


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Import SVG into Blender and extrude")
    parser.add_argument("--svg", required=True, help="Path to SVG file")
    parser.add_argument("--out", required=True, help="Output .blend file to write")
    parser.add_argument("--extrude", type=float, default=1.0, help="Extrude depth in Blender units")
    return parser.parse_args(argv)


def main(argv):
    # This script is run inside Blender's Python interpreter which provides `bpy`.
    try:
        import bpy
    except Exception as e:
        print("This script must be run inside Blender (bpy not available).", file=sys.stderr)
        raise

    args = parse_args(argv)
    svg_path = os.path.abspath(args.svg)
    out_path = os.path.abspath(args.out)

    if not os.path.exists(svg_path):
        raise FileNotFoundError(f"SVG not found: {svg_path}")

    # Remove default objects
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Import the SVG as curves
    print(f"Importing SVG: {svg_path}")
    try:
        bpy.ops.import_curve.svg(filepath=svg_path)
    except Exception as e:
        print("Failed to import SVG. Ensure the import_curves addon is enabled in Blender.")
        raise

    # Select all imported curves and convert to mesh with extrusion
    # Imported curves are placed as curve objects; extrude by setting geometry.extrude
    for obj in bpy.context.selected_objects:
        if obj.type == 'CURVE':
            obj.data.extrude = args.extrude
            # Optionally convert to mesh for further operations
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.convert(target='MESH')

    # Save the .blend file
    out_dir = os.path.dirname(out_path)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    bpy.ops.wm.save_mainfile(filepath=out_path)
    print(f"Saved Blender file: {out_path}")


if __name__ == '__main__':
    # Blender passes its own args; we expect the user to pass ours after `--`.
    if "--" in sys.argv:
        idx = sys.argv.index("--")
        our_args = sys.argv[idx + 1 :]
    else:
        our_args = []
    main(our_args)
