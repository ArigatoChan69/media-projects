unsigned char maptex[1024 * 2048 * 3];
void earth(float z) {
  float lon = 2.48 + .48 * z, lat = .195 + .1 * z, cx = 480, cy = 245,
        R = 174 + 1770 * powf(1 - z, 4);
  for (int j = 0; j < H; j++)
    for (int i = 0; i < W; i++) {
      float x = (i / S - cx) / R, y = (cy - j / S) / R, m = x * x + y * y;
      if (m > 1) {
        img[j * W + i] = V{2, 4, 10} + V{47, 146, 255} * (1 / (1 + 89 * (m - 1)));
        continue;
      }
      float a = sqrtf(1 - m), Y = y * cosf(lat) + a * sinf(lat), Z = a * cosf(lat) - y * sinf(lat),
            U = atan2f(x, Z) + lon, A = asinf(Y);
      float p = (U / PI + 1) * 1024, q = (.5f - A / PI) * 1024;
      auto k = maptex + ((int(q) & 1023) * 2048 + (int(p) & 2047)) * 3;
      float l = sat(.49 * a - .79 * x + .46 * y),
            f = tex(p * 2 + T * 1.7, q * 2) + .3 * tex(p * 8, q * 8);
      V c = mix(V{float(k[0]), float(k[1]), float(k[2])} * V{.86, 1.1, 1.5} + V{2, 23, 36},
                V{240, 248, 255}, ss(.6, .908, f) * .96);
      c = c * (.048 + 1.06 * l) + V{123, 177, 250} * (sq(1 - a) * (.41 + 1.26 * l)) +
          white * (sq(ss(.81, 1, -x * .48 + y * .27 + a * .833)) * .36);
      img[j * W + i] = c;
    }
  for (int i = 0; i < 834; i++) {
    float x = r(i) * 960 + z * 4, y = r(i + 23) * 540;
    if (sq(x - cx) + sq(y - cy) > R * R)
      glow(x, y, r(i + 44) * 1.4, white, r(86 + i) * .51);
  }
  float d = 2.487 - lon;
  mark = {cx + R * sinf(d) * cosf(.198),
          cy - R * (sinf(.198) * cosf(lat) - cosf(.198) * cosf(d) * sinf(lat)), 0};
  glow(mark.x, mark.y, 28, cold, .96);
  glow(mark.x, mark.y, 6, white, 2);
  glow(mark.x, mark.y, 12 + frac(T * .83) * 38, cold, .6 * (1 - frac(T * .83)), 1);
}
float cupdepth() {
  float ds[] = {0, 100, 500, 1000, 2000, 4000};
  float f = clamp((T - 154.34f) * .73f, 0.f, 4.99999f);
  int i = f;
  return mix(ds[i], ds[i + 1], ss(.08, .86, f - i));
}
void experiment() {
  if (shot == 16) {
    for (int k : {-1, 1})
      for (int j : {-1, 1})
        draw("can", {480 + k * 190.f, 266 + 135.f * j, 23, 0, .15, PI * .5f, -465}, 1, .65);
    draw("cup", {480 + 24 * cosf(T * .54), 258, 210 - 57 * v, .75f * v, .35f - .13f * v,
                 -.21f + .28f * v});
  } else if (shot == 17) {
    float p = cupdepth(), sh = 1 - .68 * (1 - expf(-powf(p / 1540, .65)));
    draw("cup", {275, 267, 143, 0, .254, .035});
    draw("cup", {669, 363 - sh * 96, 143 * sh, -.35, .254 + .15 * v, -.08f * v});
    if (T > 162.16) {
      float z = sm(162.16, 163.28);
      glow(477, 231, 148, cold, .17 * z);
      for (int i = 1; i <= 86; i++) {
        float x = 132 * (2 * r(i) - 1), y = 132 * (2 * r(i + 237) - 1);
        if (x * x + y * y > 14500)
          continue;
        float a = (7 + r(i + 96) * 16) * (1 - .66 * sm(163.25, 165.65));
        glow(478 + x * z, 231 + y * z, a, cold, z * .78, 1);
        glow(478 + x * z, 231 + y * z, a, white, .17 * z);
      }
    }
  } else {
    crush = sm(169.86, 170.5) * .71 + .29 * sm(170.24, 172.7);
    draw("can", {480, 264, 174, .46f + v * 1.15f, .202f, -.09f + v * .28f});
    crush = 0;
  }
}
void plates() {
  for (int k = 0; k < 2; k++) {
    P old[181], cur[181];
    int rows = 32;
    for (int j = 0; j <= rows + 6; j++) {
      float z = (min(j, rows) - rows) * 6.4, down = max(0, j - rows) * 14;
      for (int i = 0; i <= 180; i++) {
        float a = i / 180.f, x = k ? 305 + a * 641 : 37 + a * 421;
        float h =
            k ? 177 + 221 * sq(sat((556 - x) / 256)) * (.52 + .48 * v) : 145 + 69 * powf(a, 5);
        float rock = tex(x * 1.72 + v * 57 * k, z * 2.3);
        h += (rock - .5) * (k ? 22 : 57) + .19 * z;
        float sh = .65 + .4 * rock + .13 * sinf(x * .2 + down);
        V c = down == 0 ? V{87, 146, 165} * (.45 + rock * rock * 1.7)
                        : (k ? V{39, 107, 134} : V{112, 75, 63}) * sh;
        if (down == 14)
          c = c * 1.55;
        if (down > 70)
          c = c + V{144, 57, 21};
        cur[i] = {(x - z * (.21f - .16f * v)) * S, (h + down + 46) * S, z, c};
        if (i && j) {
          tri(old[i - 1], old[i], cur[i], 1, 85);
          tri(cur[i], cur[i - 1], old[i - 1], 1, 85);
        }
      }
      memcpy(old, cur, sizeof cur);
    }
  }
}
void peak() {
  bool scale = shot == 26;
  float t = scale ? 1 : v, az = scale ? 0 : -.56 + .56 * t;
  P a[203], b[203];
  for (int i = 0; i <= 136; i++) {
    for (int j = 0; j <= 202; j++) {
      float x = (j - 101) / 101.f, z = (i - 68) / 82.f, d = sqrtf(x * x + z * z);
      float q = atan2f(x, z);
      float g = fb(x * 7 + 30, z * 7, 5);
      float h = sat(1 - d * (1.12 + .18 * sinf(q * 5) + .16 * cosf(q * 8) + .42 * (g - .48)));
      h = sat(h + (g - .5f) * .54f * ss(.0, .33, d) * ss(1, .51, d));
      float y = 427 - ((scale ? 263.8 : 340) * h * (scale ? 1 : .68 + .32 * sm(235, 238))) +
                z * (scale ? 0 : 64);
      float col = sat(.52 + 2.4 * (g - .48) - .34 * sinf(q * 5) - .15 * x);
      V c = mix(V{41, 60, 75}, V{218, 233, 247}, ss(.34, .62, h + g * .74 - .27)) * col;
      if (!scale)
        c += gold * (.42 * ss(.4, .99, h) * sat(.36 - x * 1.89));
      else
        c = c * V{.63, .87, 1};
      rot(x, z, az);
      float w = scale ? 371 : 538;
      b[j] = {(480 + x * w) * S, y * S, z * 110 + h * 14, c};
      if (i && j) {
        tri(a[j - 1], a[j], b[j], 1, 85);
        tri(b[j], b[j - 1], a[j - 1], 1, 85);
      }
    }
    memcpy(a, b, sizeof b);
  }
}
