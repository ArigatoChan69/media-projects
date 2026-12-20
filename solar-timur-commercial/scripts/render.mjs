import { bundle } from "@remotion/bundler";
import {
  selectComposition,
  renderFrames,
  openBrowser,
  renderStill,
} from "@remotion/renderer";
import {
  existsSync,
  mkdirSync,
  renameSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { spawnSync } from "node:child_process";
import os from "node:os";
import path from "node:path";
const [mode = "proof", id = "Wide", which = "60,146,350,454,850,2620"] =
  process.argv.slice(2);
const serveUrl = await bundle({
  entryPoint: path.resolve("src/index.tsx"),
  publicDir: path.resolve("assets"),
  onProgress: () => {},
});
const puppeteerInstance = await openBrowser("chrome", {
  chromiumOptions: { gl: "swangle" },
});
const base = {
  serveUrl,
  puppeteerInstance,
  inputProps: { audio: false },
  chromiumOptions: { gl: "swangle" },
  timeoutInMilliseconds: 90000,
};
const composition = await selectComposition({ ...base, id });
const scale = +(
  process.env.SCALE ||
  (mode === "proof" || mode === "draft" ? (id === "Wide" ? 1 / 3 : 0.5) : 1)
);
const args = { ...base, composition, scale };
if (mode === "final" && scale !== 1)
  throw Error(
    "Final delivery requires native scale. Use draft for reduced-size renders.",
  );
const { cuts } = JSON.parse(
  (await import("node:fs")).readFileSync("src/config/timeline.json", "utf8"),
);
const run = (bin, a) => {
  let r = spawnSync(bin, a, { stdio: "inherit" });
  if (r.error) throw r.error;
  if (r.status !== 0) throw Error(bin + " " + (r.signal || r.status));
};
const tmp = path.resolve("intermediate/" + id + "-" + mode);
mkdirSync(tmp, { recursive: true });
try {
  if (mode === "proof") {
    mkdirSync("previews", { recursive: true });
    for (const frame of which.split(",").map(Number)) {
      await renderStill({
        ...args,
        frame,
        output: "previews/" + id + frame + ".png",
        imageFormat: "png",
        overwrite: true,
      });
      console.log(id, frame);
    }
  } else {
    for (let part of which.split(",")) {
      const [lo, hi] = part.includes("-")
        ? part.split("-").map(Number)
        : [cuts[+part - 1], cuts[+part] - 1];
      const alpha = id === "Alpha",
        ext = alpha ? "png" : "jpeg",
        name = tmp + "/" + part + (alpha ? ".mov" : ".mp4"),
        temp = tmp + "/frames";
      if (existsSync(name) && !process.env.FORCE) continue;
      mkdirSync(temp, { recursive: true });
      const start = performance.now();
      await renderFrames({
        ...args,
        imageFormat: ext,
        jpegQuality: alpha ? undefined : 97,
        outputDir: null,
        frameRange: [lo, hi],
        concurrency: +(
          process.env.WORKERS || Math.min(3, os.availableParallelism())
        ),
        onFrameBuffer: async (buffer, frame) =>
          writeFileSync(temp + "/" + frame + "." + ext, buffer),
        onFrameUpdate: (n) => {
          if (n % 30 === 0 || n === hi - lo + 1)
            console.log(
              id,
              mode,
              part,
              n,
              "/",
              hi - lo + 1,
              ((performance.now() - start) / 1000).toFixed(1) + "s",
            );
        },
      });
      const full = name.replace("/" + part + ".", "/working-" + part + ".");
      const opts = alpha
        ? [
            "-c:v",
            "prores_ks",
            "-profile:v",
            "4",
            "-pix_fmt",
            "yuva444p10le",
            "-vf",
            "scale=out_color_matrix=bt709",
          ]
        : [
            "-vf",
            "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            mode === "draft" ? "ultrafast" : "veryfast",
            "-profile:v",
            "high",
            "-crf",
            mode === "draft" ? "18" : "14",
            "-g",
            "120",
            "-threads",
            "4",
          ];
      run("ffmpeg", [
        "-loglevel",
        "error",
        "-y",
        "-framerate",
        "60",
        "-start_number",
        String(lo),
        "-i",
        temp + "/%d." + ext,
        "-frames:v",
        String(hi - lo + 1),
        ...opts,
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        full,
      ]);
      renameSync(full, name);
      rmSync(temp, { recursive: true, force: true });
      console.log("Wrote", name);
    }
  }
} finally {
  await puppeteerInstance.close({ silent: true });
  rmSync(serveUrl, { recursive: true, force: true });
}
