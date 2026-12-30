void school() {
  for (int i = 0; i < 548; i++) {
    float f = frac(r(i + 161) + u * .2), k = .29f + f * f * f * 1.6f, q = r(i + 991);
    float x = 1300 * frac(r(i + 3) - T * .064f * k) - 150;
    float sign = i % 2 ? 1 : -1,
          y = 268 + sign * (28 + q * 223) + 63 * sinf(x * .0078 + T * .81 + i / 32 * 1.4);
    y += sign * 53 * ss(342, 44, abs(x - 625)) * ss(254, 44, abs(y - 251));
    float w = (10.7 + 16 * r(i + 67)) * k;
    if (x < -w * 2 || x > 960 + w * 2 || y < -w || y > 540 + w)
      continue;
    draw(w > 39 ? "fish1" : "fish0",
         {x, y, w, .29f * sinf(i + T * 1.48), .16f * cosf(i + T),
          .27f * cosf(x * .0078 + T * .81 + i / 32 * 1.4), (f - .82f) * 1420},
         1, .42 + .74 * f, i);
  }
}
void squid() {
  float x = 0, y = 0, w = 0, a = 0;
  if (shot == 13) {
    x = 1190 - 557 * v;
    y = 210 + 61 * u;
    w = 163;
    a = .034 + .13 * v;
    cone({0, 392}, {837, 274 - 199 * sinf(u * 3)}, 145, .76);
  }
  if (shot == 14) {
    x = 1055 - 623 * ss(0, .69, u) + 131 * sm(132, 136);
    w = 360 - 224 * v;
    y = 245 + 33 * sinf(u * 3);
    a = .24 + .8 * sm(125, 131);
  }
  if (shot == 15) {
    x = 499 + 1160 * sm(138.83, 144);
    w = 562 - 448 * sm(137, 144);
    y = 275 - 214 * v;
    a = 1 - sm(141, 144.91);
  }
  Pose o{x, y, w, .075f * sinf(.58 * T), .075f, .224f + .087f * sinf(T * .6), 0, 1320};
  draw("squid", o, 1, a);
  mark = o.project({.46, .39, .21});
  V eye = o.project({-.083, .022, .685});
  for (int k : {-1, 1}) {
    float z = eye.x + w * .031 * k + sin(T) * w * .026;
    glow(z, eye.y - w * (.025 + .009 * k), w * .068, gold, .84 * a);
    glow(z, eye.y - w * (.025 + .009 * k), w * .021, white, 2 * a);
  }
}
void jelly() {
  for (int i = 15; i >= 0; i--) {
    float x = i == 0 ? 890 - 748 * v : 1040 * frac(r(i) + .017 * T) - 40,
          y = i == 0 ? 338 - 202 * v : 790 * frac(r(i + 153) - .024 * T) - 145,
          w = i == 0 ? 58 + 126 * v : 13 + 46 * r(i + 3);
    glow(x, y, w * 2.64, V{17, 134, 243}, .19);
    draw("jelly", {x, y, w, T * .23f, .21f + .18f * sinf(T), .34f * sinf(T * .53 + i), -10.f * i},
         .93, i == 0 ? 1 : .54, i);
  }
}
void deep() {
  switch (shot) {
  case 4:
    sub({695 - 213 * v, 86 + 210 * v, 59 + 39 * v, -.46f - .44f * v, -.24f, .13f}, 0);
    break;
  case 5:
    sub({622 + 49 * sinf(T * .46), 196 + 77 * v, 89 + 18 * v, -.76f - .28f * v, -.13f, .13f}, 0);
    school();
    break;
  case 6:
    if (T < 53.7) {
      for (int j = 12; j >= 0; j--) {
        float f = win(46, 53.7, .94), x = j ? 1060 * frac(r(j) + T * .028) - 48 : 755 - 452 * v,
              y = j ? 560 * r(j + 9) : 269 + 27 * sinf(T * .68),
              w = j ? 17 + 48 * r(37 + j) : 87 + 65 * v;
        glow(x, y, w * 2.75, V{39, 176, 126}, .21);
        draw("cell", {x, y, w, T * .43f, T * .16f, .22f * T, -j * 78.f}, f, j ? .48 : 1);
        if (j == 0)
          mark = {x, y - 58};
      }
    }
    if (T > 52.7)
      sub({1150 - 501 * sm(52.7, 55), 269, 91, -1.03f}, 0);
    break;
  case 7:
    sub({688 - 361 * v, 208 + 121 * v, 106 - 29 * v, -1.39f + .15f * u, .064f, .21f}, 0, 1,
        1 - .53 * v);
    break;
  case 8: {
    float f = sm(68.6, 72.6);
    match = f;
    Pose o{602 - 199 * v, 207 + 49 * v, 219 - 47 * v, .18f - .34f * v, -.24f - v * 1.03f, .08f};
    draw("fish2", o, 1, .71 + f * .53, T);
    for (int i = 0; i < 11; i++) {
      auto p = o.project({-.75f + i * .083f,
                          -1.006f * powf(sinf(PI * (.125f + i * .0415f)), .65f) *
                              (1 - (.125f + i * .0415f) * .92f),
                          .07});
      glow(p.x, p.y, 26, cold, .69 * f);
      glow(p.x, p.y, 9, white, f);
      if (i == 6)
        mark = p;
    }
    glow(o.x - 61, o.y + 45, 212, cold, .41 * f);
    break;
  }
  case 9:
    sub({558 - 237 * v, 212 - 84 * v, 119 - 95 * v, .56f + .32f * v, .32f, -.21f}, .93, 1, .68);
    break;
  case 10:
  case 11: {
    float s = sm(94.68, 94.37);
    if (s > 0) {
      cone({82, 386}, {581, 178}, 151, .42 * s);
      cone({883, 386}, {411, 166}, 158, .42 * s);
    }
    if (T > 98.14)
      snow(732, .6, sm(98.14, 102.68), 6, true);
    break;
  }
  case 12:
    snow(528, .43, .74, -11, true);
    jelly();
    break;
  case 13:
  case 14:
  case 15:
    squid();
    break;
  case 16:
  case 17:
  case 18:
    experiment();
    break;
  case 19:
    sub({204 + 153 * v, 113 + 96 * v, 24 - 12 * v, .83f, .12f, -.28f}, .87, 1, .68);
    break;
  case 20:
    cone({-48, 58}, {949, 463 - 99 * v}, 226, 1.01);
    cone({-17, 183}, {820, 385 + 48 * v}, 163, .48);
    snow(2816, 2.17, 1.28, -61);
    mark = {329 + 175 * v, 211 + 86 * v};
    glow(mark.x, mark.y, 9, white, 1.4);
    break;
  case 21: {
    float x = 678 - 167 * v, y = 257 + 25 * sinf(T * 1.3);
    draw("pod", {x, y, 107 + 15 * v, -.46f + .45f * v, .11f, -.28f});
    for (int i = 0; i < 74; i++) {
      float h = frac(r(i + 1) + T * .23);
      glow(mix(960 * r(i + 150), x - 135, h), mix(-10.f, y - 35, h), 2 + r(i + 1) * 5, white,
           1 - h * .6);
    }
    break;
  }
  case 22:
    floor3d(264, 375 + 220 * v, 164 * v, 1, .96);
    sub({185 + 217 * v, 102 + 50 * v, 53 - 21 * v, .91f, .16f, -.35f}, 1, 1, .73);
    break;
  case 23:
    plates();
    break;
  case 24:
    floor3d(257, 607 - 189 * v, 257 + 83 * v, -.84, .93);
    sub({771 - 122 * v, 159 - 58 * v, 28 - 14 * v, -.75f, .32f, .25f}, .76, -1, .8);
    break;
  case 25:
  case 26:
    peak();
    break;
  case 27:
    sub({347 + 230 * v, 78 + 267 * v, 84 - 56 * v, .63f, .4f, -.5f}, 1, 1, .74);
    break;
  case 28:
  case 29: {
    float a = sm(260, 268);
    floor3d(575 - a * 227, 474 + 56 * a, 34 * a + 9 * (T - 260), 0, .48 + 1.25 * a);
    if (shot == 28)
      sub({45 + 117 * v, 44 + 59 * v, 107 - 61 * v, .96f, .28f, -.37f}, 1.22, 1, .64);
    else
      sub({157 + 69 * v, 106 + 14 * v, 47 - 11 * v, .79f, .27f, -.32f}, 1.15, 1, .66);
    for (int i = 0; i < 104; i++) {
      float q = frac(r(i) + T * .144f), k = (i % 2 ? 1 : -1);
      glow(529 + q * k * 342, 406 - 73 * q * r(i + 1), 42 * r(i + 7) + 14, V{134, 176, 203},
           .056 * a * (1 - q));
    }
    break;
  }
  case 30:
  case 31: {
    float a = sm(285, 287.71), b = sm(287.1, 289.83);
    floor3d(275 + 131 * a, 480, 301 + 31 * sm(277, 285), 0, 1.04);
    if (T < 287.88) {
      float x = 709 - 318 * sm(277, 285), y = 305 + 9 * sinf(T * 2.6);
      float w = 122 + 56 * sm(277, 285);
      for (int j = 0; j < H; j++)
        for (int i = 0; i < W; i++) {
          float shade =
              ss(1, 0,
                 sq((i / S - x - 94 * a) / (1 + w * 1.96 * (1 - a))) +
                     sq((j / S - y - 89 * a - w * .62 * (1 - a)) / (1 + w * .26 * (1 - a))));
          img[j * W + i] = img[j * W + i] * (1 - .73 * shade);
        }
      draw("pod",
           {x + 94 * a, y + 89 * a, w * (1 - .99f * a), -.62f + .84f * sm(277, 285), .14f, .034f});
      mark = {x, y - 52};
    }
    if (T > 286.6)
      sub({-315 + 710 * b, 125, 239 - 227 * b, .87f, .33f, -.18f}, .87);
    break;
  }
  }
}
void scene() {
  fill(depth, depth + W * H, -1e8);
  brandSize = 0;
  mark = {480, 270};
  if (T >= 20.42 && T <= 22.3) {
    static V sky[W * H];
    ocean();
    memcpy(sky, img, sizeof sky);
    sea();
    for (int i = 0; i < W; i++) {
      float line = 615 - 699 * sm(20.42, 22.3) + sin(i * .016 / S + T * 5) * 18 +
                   sin(i * .042 / S + T * 7) * 9 + tex(i / S * 1.5, T * 70) * 31;
      for (int j = 0; j < H; j++) {
        float y = j / S - line;
        int k = j * W + i;
        img[k] = mix(sky[k], img[k], ss(-13, 18, y)) + cold * (.48 * ss(11, 0, abs(y)));
      }
    }
    snow(742, -8, sm(20.54, 21.9), 11, false, true);
  } else if (T < 20.42)
    ocean();
  else if (T < 289.52) {
    sea();
    deep();
    if (shot != 16 && shot != 17 && shot != 18 && shot != 23 && shot != 25 && shot != 26) {
      float a = shot == 11 ? win(97.8, 105, 3) : 1;
      snow(shot == 27 ? 2358 : 1360, shot == 27 ? -7.5 : -.61, (shot == 4 ? .51 : .32) * a, -9);
      if (shot == 3 || T < 26.7)
        snow(742, -8, win(20.54, 26.7, 1.3), 11, false, true);
    }
  } else if (T < 297)
    earth(sm(289.42, 296.6));
  else
    fill(img, img + H * W, black);
}
