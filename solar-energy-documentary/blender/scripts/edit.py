"""Build the conform as editable shot strips, with separate audio and cue markers."""

import bpy as b, json, os
from pathlib import Path

root = Path.cwd()
timeline = json.loads((root / "data/timeline.json").read_text())
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version = 0
s = b.context.scene
s.name = "Cahaya • 60p"
s.frame_start = 1
s.frame_end = timeline["frames"]
s.render.fps = timeline["fps"]
s.render.resolution_x, s.render.resolution_y = timeline["delivery"]
s.render.resolution_percentage = 100
s.view_settings.view_transform = "Standard"
s.render.image_settings.file_format = "FFMPEG"
s.render.ffmpeg.format = "MPEG4"
s.render.ffmpeg.codec = "H264"
s.render.ffmpeg.audio_codec = "AAC"
s.render.ffmpeg.audio_mixrate = 48000
s.render.ffmpeg.audio_bitrate = 256
s.render.filepath = "//../renders/Edit_"
se = s.sequence_editor_create().sequences
film = root / "renders/Solar_Energy_Documentary_1080p60_Clean.mp4"
assert film.exists(), film
shots = timeline["shots"]
for i, (second, name) in enumerate(shots):
    start = second * 60
    end = shots[i + 1][0] * 60 if i < len(shots) - 1 else s.frame_end
    strip = se.new_movie(name, str(film), 1 + (i % 2), 1)
    assert strip.frame_duration == 18000, (name, strip.frame_duration)
    strip.frame_offset_start = start
    strip.frame_offset_end = 18000 - end
    strip.filepath = "//../renders/" + film.name
    assert strip.frame_final_start == start + 1 and strip.frame_final_end == end + 1
for i, fn in enumerate(
    ["mix.flac", "narration/voice.flac", "music/meridian.flac", "sfx/foley.flac"]
):
    a = se.new_sound(fn, str(root / "audio" / fn), i + 3, 1)
    a.mute = i > 0
    a.sound.filepath = "//../audio/" + fn
for sc in timeline["scenes"]:
    s.timeline_markers.new(f"{sc['id']:02}  {sc['title']}", frame=sc["first"] + 1)
s.frame_set(1)
for a in b.context.screen.areas:
    if a.type == "VIEW_3D":
        a.type = "SEQUENCE_EDITOR"
        a.spaces.active.view_type = "SEQUENCER_PREVIEW"
b.ops.wm.save_as_mainfile(
    filepath=str(root / "blender/Cahaya_Edit.blend"),
    compress=True,
    relative_remap=False,
)
print("Conform", len(se), "strips")
