"""Reopen every .blend and check external media and the offline edit."""

from pathlib import Path
import bpy as b

root = Path.cwd()
for f in sorted((root / "blender/scenes").glob("*.blend")):
    b.ops.wm.open_mainfile(filepath=str(f))
    s = b.context.scene
    for im in b.data.images:
        if im.source == "FILE" and not im.packed_file:
            assert Path(b.path.abspath(im.filepath)).exists(), im.filepath
    assert s.camera and s.render.fps == 60
    print(
        "OK",
        f.name,
        len(s.objects),
        "objects,",
        len(b.data.node_groups),
        "node groups",
        flush=True,
    )
b.ops.wm.open_mainfile(filepath=str(root / "blender/Cahaya_Edit.blend"))
s = b.context.scene
cuts = sorted(
    [st for st in s.sequence_editor.sequences_all if st.type == "MOVIE"],
    key=lambda x: x.frame_final_start,
)
assert cuts[0].frame_final_start == 1 and cuts[-1].frame_final_end == 18001
assert all(a.frame_final_end == z.frame_final_start for a, z in zip(cuts, cuts[1:]))
for st in cuts:
    assert Path(b.path.abspath(st.filepath)).exists()
for st in s.sequence_editor.sequences_all:
    if st.type == "SOUND":
        assert Path(b.path.abspath(st.sound.filepath)).exists()
print("OK", len(cuts), "shots,", len(s.timeline_markers), "chapters")
s.frame_set(60 * 69)
s.render.image_settings.file_format = "PNG"
s.render.resolution_percentage = 35
s.render.filepath = str(root / "qa/conform.png")
b.ops.render.render(write_still=True)
