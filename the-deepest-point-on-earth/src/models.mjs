import * as T from "three";
import fs from "node:fs";
const V = (...p) => new T.Vector3(...p),
  pi = Math.PI,
  tau = pi * 2;
let parts = [],
  lod = 0,
  seed = 186,
  rand = () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
function add(g, id, x = 0, y = 0, z = 0, a = 0, b = 0, c = 0) {
  g.rotateX(a);
  g.rotateY(b);
  g.rotateZ(c);
  g.translate(x, y, z);
  let { position: p, normal: n } = g.attributes;
  let at = new Float32Array(p.count * 7);
  for (let j = 0; j < p.count; j++)
    at.set(
      [p.getX(j), p.getY(j), p.getZ(j), n.getX(j), n.getY(j), n.getZ(j), id],
      7 * j,
    );
  parts.push([
    at,
    g.index?.array || Array.from({ length: p.count }, (_, i) => i),
  ]);
}
function save(name) {
  let vs = [],
    is = [],
    off = 0;
  for (let [v, i] of parts) {
    vs.push(Buffer.from(v.buffer));
    for (let a of i) is.push(off + a);
    off += v.length / 7;
  }
  fs.writeFileSync(
    "work/" + name + ".mesh",
    Buffer.concat([
      Buffer.from(new Uint32Array([off, is.length]).buffer),
      ...vs,
      Buffer.from(new Uint32Array(is).buffer),
    ]),
  );
  parts = [];
}
function orb(m, x, y, z, w, h = w, d = w, n = 18, a = 0, b = 0, c = 0) {
  add(
    new T.SphereGeometry(1, n, Math.max(4, Math.floor(n * 0.65))).scale(
      w,
      h,
      d,
    ),
    m,
    x,
    y,
    z,
    a,
    b,
    c,
  );
}
function box(m, x, y, z, w, h, d, c = 0, b = 0) {
  add(new T.BoxGeometry(w, h, d), m, x, y, z, 0, b, c);
}
function rim(m, x, y, z, r, t, n = 40, b = 0, a = 0) {
  add(new T.TorusGeometry(r, t, 6, n), m, x, y, z, a, b);
}
function tube(m, r, p, n = 8, l = 14) {
  let path =
    p.length === 2
      ? new T.LineCurve3(...p.map((q) => V(...q)))
      : new T.CatmullRomCurve3(p.map((q) => V(...q)));
  add(new T.TubeGeometry(path, p.length === 2 ? 1 : l, r, n, false), m);
}
function cyl(m, x, y, z, r, h, n = 32, a = pi / 2, b = 0, rr = r) {
  add(new T.CylinderGeometry(r, rr, h, n), m, x, y, z, a, b);
}
// UV surface, smooth normals
function uv(m, w, h, fn) {
  let ps = [],
    ix = [];
  for (let i = 0; i <= w; i++)
    for (let j = 0; j <= h; j++) {
      let k = i * (h + 1) + j;
      ps.push(...fn(i / w, (j * tau) / h, j / h));
      if (i * j) ix.push(k - h - 2, k - h - 1, k, k - h - 2, k, k - 1);
    }
  let g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(ps, 3));
  g.setIndex(ix);
  g.computeVertexNormals();
  add(g, m);
}
for (lod = 0; lod < 3; lod++) {
  let n = [56, 30, 14][lod],
    s = [24, 12, 6][lod];
  // custom pressure fairing
  uv(1, n, s * 2, (u, t) => {
    let a = (u - 0.5) * pi,
      r = Math.cos(a) ** 0.8 * (0.95 + 0.1 * Math.sin(a));
    return [r * Math.cos(t), 0.87 * r * Math.sin(t), 1.48 * Math.sin(a)];
  });
  orb(3, 0, 0, 1.045, 0.683, 0.683, 0.37, n);
  cyl(4, 0, 0, 1.26, 0.67, 0.19, n);
  rim(3, 0, 0, 1.369, 0.592, 0.076, n);
  rim(4, 0, 0, 1.43, 0.542, 0.029, n);
  orb(5, 0, 0, 1.42, 0.533, 0.533, 0.14, n);
  for (let i = 0; i < (lod == 2 ? 0 : 20); i++) {
    let t = (i * tau) / 20;
    cyl(6, 0.604 * Math.cos(t), 0.604 * Math.sin(t), 1.45, 0.026, 0.036, 6);
  }
  for (let k of [-1, 1]) {
    let X = k * 0.99;
    cyl(4, X, -0.14, 0.18, 0.346, 0.47, s);
    rim(3, X, -0.14, 0.42, 0.323, 0.027, s);
    rim(4, X, -0.14, 0.44, 0.284, 0.032, s);
    orb(3, X, -0.14, 0.5, 0.082, 0.082, 0.062, s);
    for (let j = 0; j < 6; j++) {
      let t = (j * pi) / 3;
      orb(
        k > 0 ? 10 : 11,
        X + 0.167 * Math.cos(t),
        -0.14 + 0.167 * Math.sin(t),
        0.463,
        0.126,
        0.041,
        0.018,
        8,
        0.3,
        0,
        t,
      );
    }
    let A = k * 0.742;
    box(4, A, -0.31, 0.864, 0.28, 0.28, 0.25);
    cyl(3, A, -0.31, 1, 0.141, 0.16, s);
    rim(6, A, -0.31, 1.09, 0.107, 0.022, s);
    orb(k > 0 ? 7 : 8, A, -0.31, 1.1, 0.095, 0.095, 0.045, s);
    tube(
      3,
      0.052,
      [
        [A, -0.71, -1.25],
        [A, -0.96, -1.03],
        [A, -0.99, -0.6],
        [A, -0.99, 1.12],
        [A, -0.95, 1.25],
        [A, -0.77, 1.37],
        [A, -0.51, 0.94],
      ],
      6,
      18,
    );
    for (let z of [-0.75, 0.73])
      tube(3, 0.044, [
        [k * 0.49, -0.46, z],
        [A, -0.97, z],
      ]);
    for (let z of [-0.6, 0.62]) {
      rim(4, k * 0.52, 0.667, z, 0.096, 0.026, 12);
      box(3, k * 0.53, 0.58, z, 0.24, 0.088, 0.154);
    }
    orb(12 + (k > 0), k * 0.915, 0.22, 0.11, 0.045, 0.052, 0.06, 10);
    if (lod < 2) {
      tube(4, 0.022, [
        [X, -0.34, 0.04],
        [X, -0.54, 0.11],
        [A, -0.56, 0.74],
        [A, -0.23, 0.88],
      ]);
      for (let j = 0; j < 8; j++) {
        let z = -0.84 + j * 0.205;
        orb(
          3,
          k * (0.955 - 0.22 * z * z + 0.058 * z),
          0.006,
          z,
          0.024,
          0.018,
          0.018,
          7,
        );
      }
      for (let j = 0; j < 4; j++)
        box(
          4,
          k * 0.76,
          -0.05,
          -0.84 - 0.076 * j,
          0.12,
          0.32,
          0.036,
          0.08,
          k * -0.44,
        );
      box(14, k * 0.895, 0.01, 0.5, 0.036, 0.09, 0.16, 0, k * 0.17);
    }
  }
  for (let z of [-0.93, 0.97])
    tube(3, 0.04, [
      [-0.74, -0.99, z],
      [0.74, -0.99, z],
    ]);
  cyl(4, 0, 0.825, -0.15, 0.315, 0.12, s, 0);
  cyl(3, 0, 0.906, -0.15, 0.282, 0.06, s, 0);
  cyl(4, 0, 1, -0.15, 0.104, 0.2, s, 0);
  orb(3, 0, 1.105, -0.15, 0.102, 0.048, 0.102, 12);
  tube(4, 0.018, [
    [0.24, 0.67, -0.61],
    [0.24, 1.322, -0.61],
  ]);
  orb(12, 0.24, 1.322, -0.61, 0.029, 0.029, 0.029, 8);
  box(3, -0.17, 0.84, 0.38, 0.18, 0.13, 0.16);
  cyl(5, -0.17, 0.84, 0.48, 0.048, 0.1, 10);
  tube(3, 0.054, [
    [0.27, -0.62, 0.35],
    [0.42, -0.8, 0.75],
    [0.35, -0.74, 1.18],
  ]);
  for (let k of [-1, 1])
    tube(4, 0.024, [
      [0.35, -0.74, 1.18],
      [0.35 + k * 0.099, -0.75, 1.302],
      [0.35 + k * 0.063, -0.74, 1.412],
    ]);
  save("sub" + lod);
}
// ship, bridge, mast, crane, bitts
uv(21, 24, 10, (u, t) => [
  (u - 0.5) * 6,
  0.32 * Math.sin(t),
  Math.sin(pi * u) ** 0.5 * 0.72 * Math.cos(t),
]);
for (let i = 0; i < 3; i++) {
  box(22, -0.64, 0.36 + i * 0.246, 0, 2 - i * 0.33, 0.27, 1.05);
  for (let j = 0; j < 7 - i; j++)
    box(
      23,
      -1.46 + i * 0.18 + j * 0.255,
      0.4 + i * 0.24,
      0.529,
      0.13,
      0.08,
      0.01,
    );
}
for (let i of [-1.11, -0.38]) {
  tube(21, 0.033, [
    [i, 0.97, 0],
    [i, 2.1, 0],
  ]);
  for (let j = 0; j < 4; j++)
    box(21, i, 1.26 + j * 0.206, 0, 0.8 - j * 0.133, 0.033, 0.1);
}
tube(21, 0.06, [
  [1, 0.28, 0],
  [1.93, 1.218, 0],
  [2.29, 1.218, 0],
]);
tube(21, 0.013, [
  [2.24, 1.23, 0],
  [2.24, 0.38, 0],
]);
save("ship");
for (let j = 0; j < 3; j++) {
  let a = j === 2,
    n = j === 0 ? 9 : 34;
  uv(a ? 32 : 30, n, n, (u, t) => {
    let r = Math.sin(pi * u) ** 0.65 * (1 - u * 0.92);
    return [
      (u - 0.5) * 2,
      (0.31 * Math.sin(t) - (a ? 0.24 : 0)) * r * (a ? 2 : 1),
      0.21 * r * Math.cos(t),
    ];
  });
  for (let k of [-1, 1]) {
    orb(31, 0.92, k * 0.119, 0, 0.248, 0.048, 0.019, 8, 0, 0, k * 0.615);
    orb(
      31,
      -0.02,
      k * (a ? 0.28 : 0.168) - (a ? 0.16 : 0),
      0,
      0.177,
      0.058,
      0.017,
      8,
      0,
      0,
      k * 0.33,
    );
    if (j) {
      orb(3, -0.72, a ? -0.018 : 0.064, k * 0.124, 0.099, 0.102, 0.04, 14);
      orb(5, -0.74, a ? -0.012 : 0.068, k * 0.155, 0.074, 0.077, 0.041, 14);
      orb(
        31,
        -0.23,
        -0.03,
        k * 0.16,
        0.22,
        0.044,
        0.043,
        10,
        0,
        -k * 0.53,
        -0.26,
      );
      if (a && k === -1)
        for (let h = 0; h < 11; h++)
          orb(
            33,
            -0.75 + h * 0.083,
            -0.503 *
              Math.sin(Math.PI * (0.125 + h * 0.0415)) ** 0.65 *
              (1 - (0.125 + h * 0.0415) * 0.92) *
              2,
            -0.07 * k,
            0.037,
            0.04,
            0.042,
            8,
          );
    }
  }
  save("fish" + j);
}
// Architeuthis, longitudinal axis X. Deform the arms and suckers together.
uv(40, 62, 52, (u, t) => {
  let r = 0.62 * Math.pow(Math.sin(pi * u ** 0.62), 0.61);
  return [0.24 + u * 3.25, r * Math.cos(t), r * Math.sin(t)];
});
orb(40, 0, 0, 0, 0.71, 0.536, 0.475, 48);
for (let k of [-1, 1]) {
  orb(41, 2.94, k * 0.285, 0, 0.59, 0.225, 0.063, 24, 0, 0, -k * 0.32);
  orb(41, -0.07, 0.01, k * 0.354, 0.391, 0.375, 0.212, 36);
  rim(42, -0.083, 0.022, k * 0.505, 0.281, 0.048, 50);
  orb(43, -0.083, 0.022, k * 0.507, 0.271, 0.27, 0.172, 44);
}
for (let j = 0; j < 10; j++) {
  let t = j * 0.785 + 0.17,
    L = j < 8 ? 2.65 + rand() * 1.56 : 6.25;
  let curve = new T.CatmullRomCurve3(
    Array.from({ length: 22 }, (_, i) => {
      let u = i / 21,
        r =
          0.272 + u * (1.15 + 0.38 * Math.cos(j * 2)) + 0.11 * Math.sin(5 * u);
      return V(
        -0.36 - L * u,
        r * Math.cos(t) + 0.22 * Math.sin(u * 7 + j) * u,
        r * Math.sin(t) + 0.14 * Math.cos(u * 8 + j) * u,
      );
    }),
  );
  let frames = curve.computeFrenetFrames(60, false);
  let radius = (u) =>
    j < 8
      ? 0.144 * (1 - u) ** 0.72 + 0.009
      : 0.042 + 0.048 * Math.exp(-((u - 0.92) ** 2) / 0.003);
  let pos = (u, t, f) => {
    let k = Math.round(60 * u),
      r = radius(u) * f;
    return curve
      .getPointAt(u)
      .addScaledVector(frames.normals[k], r * Math.sin(t))
      .addScaledVector(frames.binormals[k], r * Math.cos(t))
      .toArray();
  };
  uv(40, 60, 11, (u, t) => pos(u, t, 1));
  for (let i = 1; i < 26; i++) {
    let u = i / 27;
    if (j > 7 && u < 0.86) continue;
    for (let a of [-0.38, 0.38]) {
      let p = pos(u, a + (j % 2 ? pi : 0), 1),
        r = 0.265 * radius(u);
      orb(44, ...p, r, r, r, 6);
    }
  }
}
save("squid");
// medusa
uv(50, 24, 72, (u, t) => {
  let r = 0.87 * Math.sin(u * 1.75) * (1 + 0.029 * Math.cos(t * 22) * u);
  return [
    r * Math.cos(t),
    0.693 * Math.cos(u * 1.74) + 0.035 * Math.cos(22 * t) * u,
    r * Math.sin(t),
  ];
});
for (let j = 0; j < 32; j++) {
  let t = (j * pi) / 16,
    x = Math.cos(t),
    z = Math.sin(t);
  tube(
    51,
    0.009,
    Array.from({ length: 10 }, (_, i) => [
      0.88 * x * Math.sin(i * 0.194),
      0.694 * Math.cos(i * 0.194),
      0.88 * z * Math.sin(i * 0.194),
    ]),
    4,
    11,
  );
  tube(
    52,
    0.005 + rand() * 0.008,
    [
      [0.85 * x, -0.1, 0.85 * z],
      [0.81 * x, -0.43, 0.81 * z],
      [0.744 * x, -0.9, 0.744 * z],
      [0.75 * x, -1 - rand() * 1.66, 0.75 * z],
    ],
    4,
    19,
  );
}
for (let i = 0; i < 5; i++) {
  let t = (i * tau) / 5;
  uv(53, 35, 6, (u, a) => {
    let r = 0.08 * (1 + 0.5 * Math.sin(u * 48)) * (1 - u * 0.8);
    return [
      0.23 * Math.cos(t) + Math.cos(a) * r,
      0.37 - u * 1.98,
      0.23 * Math.sin(t) + Math.sin(a) * r,
    ];
  });
}
save("jelly");
// segmented amphipod
for (let i = 0; i < 13; i++) {
  let a = i * 0.201 - 0.71,
    x = -1.04 + 1.19 * Math.sin(a + 0.49),
    y = 0.87 * Math.cos(a) - 0.57,
    r = 0.28 * (1 - 0.61 * (i / 13) ** 2);
  x = (i - 6) * 0.192 - 0.03 * Math.max(0, i - 9) ** 2;
  orb(60 + (i % 2), x, y, 0, 0.21, r, r * 0.82, 20, 0, 0, -a);
  for (let k of [-1, 1]) {
    if (i < 9) {
      let d = (i - 3) * 0.088;
      tube(
        62,
        0.026,
        [
          [x, y, k * 0.13],
          [x + d, y - 0.212, k * 0.26],
          [x + d - 0.15, y - 0.48, k * 0.33],
          [x + d * 1.92 - 0.16, -0.633, k * 0.38],
        ],
        6,
        12,
      );
      tube(
        61,
        0.014,
        [
          [x, y, k * 0.135],
          [x - 0.02, y - 0.31, k * 0.22],
          [x - 0.234, y - 0.485, k * 0.16],
        ],
        5,
        8,
      );
    } else
      tube(62, 0.017, [
        [x, y, k * 0.084],
        [x + 0.18, y - 0.189, k * 0.12],
        [x + 0.39, y - 0.199, k * 0.27],
      ]);
  }
}
for (let k of [-1, 1]) {
  orb(5, -1.244, 0.16, k * 0.153, 0.05, 0.064, 0.056, 12);
  for (let j = 0; j < 2; j++)
    tube(
      63,
      0.012,
      [
        [-1.227, 0.096, k * 0.132],
        [-1.53, 0.27 - j * 0.29, k * 0.25],
        [-1.86, 0.34 - j * 0.46, k * 0.45],
        [-2.4 + j * 0.5, 0.11 - j * 0.48, k * 0.61],
      ],
      5,
      24,
    );
}
save("pod");
for (let i = 0; i < 2; i++) {
  let r = i ? 0.51 : 0.61;
  if (i) {
    for (let k of [-1, 1]) cyl(71, 0, k * 0.678, 0, r, 0.007, 64, 0);
  } else cyl(70, 0, 0, 0, r, 1.36, 64, 0, 0, 0.418);
  for (let k of [-1, 1])
    rim(
      i ? 3 : 70,
      0,
      0.682 * k,
      0,
      k == 1 ? r : i ? 0.51 : 0.416,
      0.028,
      64,
      0,
      pi / 2,
    );
  if (!i) {
    cyl(72, 0, 0.684, 0, 0.578, 0.002, 64, 0);
    for (let k = 0; k < 3; k++)
      rim(70, 0, -0.4 + k * 0.057, 0, 0.461 + 0.008 * k, 0.012, 64, 0, pi / 2);
  } else {
    uv(71, 38, 64, (u, t) => [
      0.511 * Math.sin(t),
      1.355 * (u - 0.5),
      0.511 * Math.cos(t),
    ]);
  }
  save(i ? "can" : "cup");
}
orb(81, 0, 0, 0, 0.669, 0.669, 0.669, 40);
for (let j = 0; j < 97; j++) {
  let y = (2 * (j + 0.5)) / 97 - 1,
    x = Math.cos(2.4 * j) * Math.sqrt(1 - y * y),
    z = Math.sin(j * 2.4) * Math.sqrt(1 - y * y);
  let p = (r) => [x * r, y * r, z * r];
  tube(82, 0.011, [p(0.64), p(0.866 + rand() * 0.3)], 5);
  orb(83, ...p(0.668), 0.082, 0.073, 0.073, 8);
}
save("cell");
