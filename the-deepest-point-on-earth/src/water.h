V mark, port, branding, light1, light2;
float brandSize, brandTilt;
void cone(V a, V b, float width, float gain) {
  V d = b - a;
  float l = sqrtf(sq(d.x) + sq(d.y));
  if (l < 1)
    return;
  d = d * (1 / l);
  int x0 = max(0, int((min(a.x, b.x) - width) * S)), x1 = min(W, int((max(a.x, b.x) + width) * S)),
      y0 = max(0, int((min(a.y, b.y) - width) * S)), y1 = min(H, int((max(a.y, b.y) + width) * S));
  for (int j = y0; j < y1; j++)
    for (int i = x0; i < x1; i++) {
      float x = i / S - a.x, y = j / S - a.y, w = (x * d.x + y * d.y) / l;
      if (w < 0 || w > 1)
        continue;
      float k = abs(y * d.x - x * d.y) / (4 + width * w);
      if (k >= 1)
        continue;
      float e = sq(1 - k * k) * sq(1 - w) * (.72 + .38 * tex(x + T * 4, y * 2) + .27 * ns(i, j));
      img[j * W + i] += V{189, 226, 245} * (e * gain);
    }
}
void sub(Pose o, float power, float dir = 1, float intensity = 1) {
  o.y += 4 * sinf(1.45 * T);
  o.roll += .024 * sinf(T * 1.16);
  lamp = T < 76 || T > 85 ? 1 : sm(77.74, 77.87);
  lampr = T < 76 || T > 85 ? 1 : sm(79.29, 79.45);
  draw(o.size > 128 ? "sub0" : o.size > 52 ? "sub1" : "sub2", o, 1, intensity);
  light1 = o.project({.742, -.31, 1.11});
  light2 = o.project({-.742, -.31, 1.11});
  port = o.project({0, 0, 1.59});
  mark = o.project({});
  float k = o.yaw < 0 ? 1 : -1;
  branding = o.project({.95f * k, .252, .19});
  brandSize = o.size * sat(abs(o.yaw) * 1.16);
  brandTilt = -o.roll + .15 * k;
  for (int h = 0; h < 2; h++) {
    V p = h ? light2 : light1;
    float on = (h ? lampr : lamp);
    if (p.z < o.dist + .14 * o.size)
      continue;
    if (power > 0)
      cone(p, p + V{dir * (454 + 82.f * h), 220 + 72.f * h, 0}, 112 + 35 * h, power * on);
    float w = o.size * .12f + 1.1;
    glow(p.x, p.y, w * 4.5, gold, .34 * on);
    glow(p.x, p.y, w * 1.65, white, 1.68 * on);
    glow(p.x, p.y, w * 9, cold, .094 * on);
  }
  V a = o.project({.24, 1.32, -.61});
  glow(a.x, a.y, 3 + o.size * .064, V{255, 51, 12}, sq(sat(sinf(4 * T))) * .76);
}
void snow(int count, float speed, float pop, float shift = 0, bool bio = false,
          bool bubble = false) {
  for (int i = 1; i <= count; i++) {
    float z = frac(r(i) + T * speed * .004f), f = .1 + z * z * z;
    float x = 1120 * frac(r(i + 4071) + shift * T * (f + .15) / 1110 +
                          .014 * sinf(.61 * T + 47 * i) * f) -
              80,
          y = 660 * frac(r(8411 + i) + T * speed * (.014 + .02 * r(i + 1000)) * f) - 60;
    float b = (.17 + .87 * r(i + 5)) * (.7 + .3 * sinf(T * 1.7 + i)) * pop * ss(1, .963, z) *
              ss(0, .076, z);
    float size = .56 + f * (.82 + 2 * sq(r(i + 16)));
    if (bubble) {
      size *= 2.8;
      glow(x, y, size, cold, b * .79, 1);
      glow(x - size * .4, y - size * .68, size * .46, white, b);
    } else if (bio) {
      b *= sq(sat(.44 + .57 * sinf(i * 4.7 + T * (.61 + r(i) * 1.25))));
      V col = mix(V{12, 124, 255}, V{55, 255, 196}, r(i + 5));
      glow(x, y, size * 7, col, b * .233);
      glow(x, y, size * 1.71, col, b * 2);
    } else {
      if (i % 19 == 0)
        size *= 3.32;
      glow(x, y, size, V{187, 217, 229}, b * (size > 3 ? .43 : .94));
      if (shot == 20)
        glow(x + size * .66, y + size * .34, size * .68, white, b * .74);
    }
  }
}
void ocean() {
  float h = shot == 1   ? 184 + 112 * v
            : shot == 2 ? 302
                        : 286 + 490 * sm(19.25, 22.3),
        sun = shot == 1 ? 572 - 230 * v : 342 - 70 * sm(8, 16);
  float roll = shot == 2 ? .056 * sinf(PI * u) : .012 * sin(T);
  float sunY = h - 57;
  for (int j = 0; j < H; j++)
    for (int i = 0; i < W; i++) {
      float x = i / S, y = j / S - (x - 480) * roll, k = (h - y) / 360,
            d = sq((x - sun) / 270) + sq((y - sunY) / 135);
      float f = tex(x * .97 + T * 3, y * 1.98) + .22 * tex(x * 3 + T * 3, y * 6);
      V a = mix(V{255, 171, 109}, V{19, 46, 68}, ss(-.1, .83, k));
      a = mix(a, V{47, 54, 70}, ss(.51, .77, f) * ss(0, .22, k) * .87);
      a += V{125, 75, 31} * (1 / (1 + d * 2) + ss(.019, 0, d));
      a += white * (ss(15, 12, sqrtf(sq(x - sun) + sq(y - sunY))) * .86f);
      img[j * W + i] = a;
    }
  if (shot >= 2) {
    draw("ship", {157 + 34 * v, h - 6, 36 + 6 * v, .33f, 0, -roll, -800});
    glow(180, h, 199, V{239, 179, 150}, .42);
    float w = shot == 2 ? 63 + 124 * v : 187 - 99 * v;
    sub({shot == 2 ? 810 - 169 * v : 641 + 138 * v,
         h - w * .34f + 6 * sinf(T * 2) + sm(18, 21) * 84, w, shot == 2 ? -1.03f + .51f * v : -.52f,
         .061f, -roll},
        0);
  }
  // Mirrored reflection buffer sampled at the animated projected wave slope
  static V reflect[H * W];
  memcpy(reflect, img, sizeof img);
  float cam = shot == 1 ? 13 - 11.7 * v : shot == 2 ? 1.3 - .74 * v : .56;
  const int cols = 284, rows = 161;
  P prev[cols + 1], line[cols + 1];
  for (int j = 0; j <= rows; j++) {
    float q = j / (float)rows, z = cam * 580 / (.7 + q * q * 696), g = ss(170, 2, z);
    for (int i = 0; i <= cols; i++) {
      float x = -20 + i * 1000.f / cols, X = (x - 480) * z / 580,
            Z = z + T * (shot == 1 ? -3.8 : -.44);
      float a = 1.7 * Z + .7 * X + T * 1.76, b = 3.6 * Z - X * 2 + T * 2.4,
            c = 5.1 * X + Z * 1.6 - T * 2.76;
      float n = tex(66 * X + T * 18, 66 * Z),
            w = .129 * sinf(a) + .048 * sinf(b) + .037 * sinf(c) + .137 * (n - .5);
      float slope = .22 * cosf(a) + .165 * cosf(b) + .067 * cosf(c) + .62 * (n - .5);
      w *= .52 + .48 * sm(14, 5);
      float y = h + roll * (x - 480) + (cam - w) * 580 / z;
      x += g * 11 * cosf(a);
      float dg = ss(0, 72, y - h);
      int iy = clamp(int((h - abs(slope + .17) * 220) * S), 0, H - 1),
          ix = clamp(int((x + 57 * slope) * S), 0, W - 1);
      V sky = reflect[iy * W + ix];
      V sea = mix(V{4, 27, 40}, V{20, 67, 79}, sat(slope + .21));
      sea = mix(sea, sky, .05 + .41 * ss(.15, -.41, slope));
      sea = mix(V{124, 119, 119}, sea, .58 + .42 * dg);
      float spec = ss(.23, 0, abs(slope + .17 - .26 * q)) *
                   ss(173 + q * 45, 0, abs(x - sun + 184 * (n - .5)));
      sea += V{254, 152, 64} * (spec * spec * 1.97);
      sea += V{113, 158, 164} * ss(.657, .812, w * 1.7 + n * .61);
      if (shot >= 2) {
        float band = y - h - (shot == 2 ? 10.f : 10.f - 68 * sm(18, 21)) + w * 81;
        float rr = ss(190, 14, abs(x - 659));
        int yr = clamp(int((2 * h - y + slope * 61) * S), 0, H - 1);
        if (rr > 0)
          sea = mix(sea, reflect[yr * W + ix], rr * .34 * ss(35, 115, y - h));
        line[i] = {x * S, y * S, clamp(band * 32, -565.f, 552.f), sea};
      } else
        line[i] = {x * S, y * S, -z * 160, sea};
      if (i && j) {
        tri(prev[i - 1], prev[i], line[i]);
        tri(line[i], line[i - 1], prev[i - 1]);
      }
    }
    memcpy(prev, line, sizeof line);
  }
}
void sea() {
  bool shallow = (T >= 21 && T < 85);
  float src = 431 + 125 * sinf(T * .126), amp = shallow ? 1 - sm(49, 86) : 0;
  float darkness = T >= 94 && T < 103 ? 1 - win(94.3, 99.88, .64) : 1;
  V horizon = shallow ? mix(V{4, 118, 157}, V{8, 49, 97}, sm(47, 70)) : V{9, 34, 49};
  float mist =
      (shot == 17 || shot == 16 || shot == 18 || shot == 23 || shot == 25 || shot == 26) ? 1.77 : 1;
  for (int j = 0; j < H; j++) {
    float y = j / S, h = y / 540;
    for (int i = 0; i < W; i++) {
      float x = i / S, d = sq((x - 480) / 566) + sq((y - 240) / 420), l = sat(1 - d * .72);
      float cloud = tex(x * .61 + T * 4, y * .63);
      V c = V{2, 5, 11} + horizon * (l * l * (.205 + .34 * cloud) * mist);
      if (shallow) {
        float a = (x - src) / (y + 305), sun = 1 / (1 + sq(a * 2.9) + sq(h * 2.8)),
              rays = tex(375 * a + T * 5, 300 + T * 1.35) + .31 * tex(1410 * a + T * 9, T * 2);
        float ray = ss(.52, .93, rays) * sun * (1.04 - .53 * h);
        float surf = tex(x * .96 + 17 * T, 12000 / (y + 80) * 5 + T * 9) +
                     .4 * tex(x * 3 - T * 8, y * 11 + T * 12);
        V bright = horizon * (.26 + .6 * (1 - h) + .34 * sun) +
                   V{146, 213, 229} * (ray * .83 + sun * .61) +
                   V{173, 233, 255} * (ss(.68, 1.06, surf) * ss(174, 0, y) * (.21 + .84 * sun));
        c = mix(c, bright, amp);
      }
      img[j * W + i] = c * darkness;
    }
  }
}
void floor3d(float line, float x0, float scroll, float slope, float strength) {
  const int n = 238, m = 112;
  P old[n + 1], cur[n + 1];
  for (int j = 0; j <= m; j++) {
    float f = float(j) / m, z = 226 / (f + .185), a = (1 - f) * .75;
    for (int i = 0; i <= n; i++) {
      float x = -10 + 980.f * i / n, X = (x - 480) * z / 645 + scroll, Z = z + T * 1.9;
      float e = tex(X * .99, Z * 1.5), k = tex(X * 4.12, Z * 4.32), g = tex(X * .224, Z * .247);
      float y = line + f * (810 - line) + (e - .5) * (12 + 17 * abs(slope)) + (k - .5) * 5 +
                (g - .5) * slope * 90 + slope * .19 * (x - 450) * (.35 + g) - slope * 63;
      float diffuse = sat(.51 + (tex(X * .99 - 3, Z * 1.5 - 3) - e) * 4 +
                          (tex(X * 4.12, Z * 4.32 + 4) - k) * 2.6);
      float light = 1 / (1 + sq((x - x0) / 185) + sq((y - line - 76) / 68));
      V c =
          (V{18, 36, 52} + V{108, 131, 141} * (light * strength)) * (.46 + diffuse * .81 + e * .23);
      c = mix(V{5, 15, 24}, c, ss(0, .31, f) * (.86 + .17 * g));
      cur[i] = {x * S, y * S, -z, c};
      if (i && j) {
        tri(old[i - 1], old[i], cur[i], 1, 85);
        tri(cur[i], cur[i - 1], old[i - 1], 1, 85);
      }
    }
    memcpy(old, cur, sizeof cur);
  }
}
