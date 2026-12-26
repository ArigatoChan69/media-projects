"""Headless Blender 4.3 renderer invoked by the Rust production controller."""
import argparse
import os
import sys
import time
import bpy


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["preview", "animation"], required=True)
    p.add_argument("--frame", type=int, default=0)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--end", type=int, default=0)
    p.add_argument("--samples", type=int, default=4)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def configure_eevee_next(scene, samples: int, use_motion_blur: bool):
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.render.fps_base = 1.0
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 15

    scene.eevee.taa_render_samples = samples
    scene.eevee.use_raytracing = False
    scene.eevee.use_shadows = True
    scene.eevee.shadow_resolution_scale = 0.75
    scene.eevee.use_volumetric_shadows = False
    scene.render.use_motion_blur = use_motion_blur
    if use_motion_blur:
        scene.render.motion_blur_shutter = 0.4


def main():
    args = parse_args()
    scene = bpy.context.scene

    if args.mode == "preview":
        configure_eevee_next(scene, samples=args.samples, use_motion_blur=False)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        scene.frame_set(args.frame)
        scene.render.filepath = args.out
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[render_scene] Preview frame {args.frame} -> {args.out} in {time.time() - t0:.2f}s", flush=True)
    else:
        configure_eevee_next(scene, samples=args.samples, use_motion_blur=True)
        os.makedirs(args.out, exist_ok=True)
        t_start = time.time()
        total = args.end - args.start + 1
        for idx, f in enumerate(range(args.start, args.end + 1), start=1):
            scene.frame_set(f)
            scene.render.filepath = os.path.join(args.out, f"frame_{f:06d}.png")
            bpy.ops.render.render(write_still=True)
            if idx % 30 == 0 or idx == total:
                dt = time.time() - t_start
                fps_rate = idx / max(dt, 0.001)
                print(f"[render_scene] {idx}/{total} frames ({fps_rate:.2f} f/s, elapsed {dt:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
