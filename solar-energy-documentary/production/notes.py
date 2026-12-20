from pathlib import Path
import json, csv, math, hashlib

d = json.load(open("data/timeline.json"))
shots = d["shots"]
scenes = d["scenes"]
tm = lambda sec: f"{int(sec//60):02}:{int(sec%60):02}"
notes = [
    "Start on the low battery, suspend the connector and let a reflected highlight fill the screen. The same macro set and cable return in the last chapter.",
    "Use the opening title to enter space. A procedural Sun gives way to a schematic fusion sequence and a rotating, textured Earth. The surface-to-Earth timer excludes transport through the solar interior.",
    "Move from a surveyed site to an isometric construction sequence. Reveal the simulated farm and separate its installed DC rating from current AC output and accumulated energy.",
    "Move from reflective cell metallization to the module stack and then a junction diagram. Close a load circuit and show conventional DC current.",
    "Add matched modules in series and parallel. Open the inverter cabinet, follow the peak of a changing power curve and compare DC, pulse widths and filtered AC.",
    "Separate the collection and export voltage steps. Show the laminated core, alternating flux and an ideal teaching ratio, then compare losses at fixed power.",
    "Leave the yard by way of insulators and overhead lines. Join three generating sources and three kinds of load in the shared grid graphic.",
    "Descend into a terrace-house neighbourhood. Connect the voltage ladder with phase-to-phase and phase-to-neutral measurements.",
    "Follow a schematic incoming service. Integrate a time-varying power trace, visit the board and distinguish the RCD from the MCB before cutting to a type G outlet.",
    "Separate the adapter shell and electronic assembly. Show the power contract, device control and distinct internal ion and external electron paths.",
    "Resume insertion, sound the contact and illuminate a charging ring while the number stays at 1%. Pull back to the array and resolve the title on glass.",
]
text = [
    "# From Sunlight to Your Smartphone",
    "",
    "## Conformed storyboard",
    "",
    "The original creative brief and storyboard are preserved verbatim in [brief.txt](brief.txt). This shot list describes the delivered cut. Timecode runs at 60 progressive frames per second. The end of each interval is exclusive.",
    "",
]
for i, s in enumerate(scenes):
    a = s["start"]
    b = a + s["duration"]
    text.extend(
        [
            f"## {i+1:02}  {tm(a)}–{tm(b)}  {s['title']}",
            "",
            notes[i],
            "",
            "| In | Out | Shot | Frames |",
            "|---|---|---|---:|",
        ]
    )
    for k, (tt, n) in enumerate(shots):
        end = shots[k + 1][0] if k + 1 < len(shots) else 300
        if a <= tt < b:
            text.append(f"| {tm(tt)} | {tm(end)} | {n} | {(end-tt)*60} |")
    text.extend(
        ["", "**Malaysian narration**", "", " ".join(l["ms"] for l in s["lines"]), ""]
    )
Path("documentation/storyboard.md").write_text("\n".join(text))
with open("documentation/cue_sheet.csv", "w") as file:
    w = csv.writer(file)
    w.writerow(["id", "frame_in", "exclusive_out", "seconds", "ms", "en"])
    for s in scenes:
        for v in s["lines"]:
            w.writerow(
                [
                    v["id"],
                    v["frame"],
                    v["frame"] + v["length"],
                    round(v["sec"], 4),
                    v["ms"],
                    v["en"],
                ]
            )
r = list(csv.reader(open("qa/performance.tsv"), delimiter="\t"))
for n in ["640", "1920"]:
    q = [float(v[3]) for v in r if v[0] == n]
    print(n, len(q), sum(q), 18000 / sum(q))
print(len(shots), sum(len(c["lines"]) for c in scenes))
for v in ["audio/narration", "renders/thumbnails", "blender/scenes", "blender/plates"]:
    print(v, len(list(Path(v).iterdir())))
