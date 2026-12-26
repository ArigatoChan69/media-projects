"""Stable spline-driven camera rig with TrackTo + controlled roll & depth of field."""
import math
import bpy


def build_camera_rig(scene, cam_spec: dict, clip_end: float = 1500.0):
    cam_data = bpy.data.cameras.new(name="MainCamera")
    cam_data.clip_start = 0.05
    cam_data.clip_end = clip_end
    cam_data.sensor_width = 36.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0

    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    target = bpy.data.objects.new("CameraTarget", None)
    target.empty_display_type = "SPHERE"
    target.empty_display_size = 0.5
    bpy.context.collection.objects.link(target)

    # Track-to constraint prevents gimbal flips
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    cam_data.dof.focus_object = target

    keyframes = cam_spec.get("keyframes", [])
    for kf in keyframes:
        f = int(kf["frame"])
        cam_obj.location = tuple(kf["location"])
        cam_obj.keyframe_insert(data_path="location", frame=f)

        target.location = tuple(kf["target"])
        target.keyframe_insert(data_path="location", frame=f)

        cam_data.lens = float(kf["lens_mm"])
        cam_data.keyframe_insert(data_path="lens", frame=f)

    # Smooth Bezier interpolation across all camera fcurves
    for obj in (cam_obj, target, cam_data):
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"

    return cam_obj, target
