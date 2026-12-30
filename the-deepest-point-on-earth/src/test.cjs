const THREE = require("three"),
  cp = require("child_process"),
  { once } = require("events"),
  pp = require("puppeteer-core");
(async () => {
  const b = await pp.launch({
    executablePath: "/usr/bin/chromium",
    headless: true,
    args: [
      "--no-sandbox",
      "--enable-unsafe-swiftshader",
      "--allow-file-access-from-files",
    ],
  });
  try {
    let p = await b.newPage();
    await p.goto("file://" + process.cwd() + "/work/check.html");
    await p.evaluate(
      async (u) => {
        let T = await import(u),
          r = new T.WebGLRenderer({ antialias: true });
        r.setSize(960, 540);
        let s = new T.Scene(),
          c = new T.PerspectiveCamera(42, 16 / 9, 0.1, 100);
        c.position.z = 5;
        s.background = new T.Color(0x061727);
        let m = new T.Mesh(
          new T.TorusKnotGeometry(1, 0.24, 160, 20),
          new T.MeshStandardMaterial({
            color: 0x3ed8ff,
            metalness: 0.35,
            roughness: 0.32,
          }),
        );
        s.add(m, new T.HemisphereLight(0xffffff, 0x293952, 1.5));
        let l = new T.DirectionalLight(0xffefcf, 3);
        l.position.set(4, 2, 3);
        s.add(l);
        window.draw = (t) => {
          m.rotation.set(0.4, t * 0.025, 0);
          r.render(s, c);
          return r.domElement.toDataURL("image/jpeg", 0.93).split(",")[1];
        };
      },
      "file://" + process.cwd() + "/node_modules/three/build/three.module.js",
    );
    let enc = cp.spawn(
      "ffmpeg",
      "-v error -y -f image2pipe -framerate 60 -vcodec mjpeg -i - -vf scale=1920:1080 -preset veryfast -pix_fmt yuv420p work/test.mp4".split(
        " ",
      ),
      { stdio: ["pipe", "inherit", "inherit"] },
    );
    let a = Date.now();
    for (let i = 0; i < 60; i++)
      if (
        !enc.stdin.write(
          Buffer.from(await p.evaluate((i) => draw(i), i), "base64"),
        )
      )
        await once(enc.stdin, "drain");
    enc.stdin.end();
    await once(enc, "close");
    console.log((Date.now() - a) / 60, "ms/frame");
  } finally {
    await b.close();
  }
})();
