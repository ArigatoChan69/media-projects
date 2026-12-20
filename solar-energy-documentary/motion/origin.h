// Orthographic layers share the same optical axis in the opening and the final connection.
void connector(bool final) {
  double p = final ? 1 : ramp(.18, 3.74);
  double z = 1 + .105 * p;
  plate("plug", z);
  double dy = (1 - p) * 536 + 82 - (final ? 115 * ramp(.35, 1.46) : 0);
  cairo_save(ctx);
  cairo_rectangle(ctx, 0, 540 - 72 * z, 1920, 900);
  cairo_clip(ctx);
  plate("connector", z, 0, dy * z);
  cairo_restore(ctx);
  glow(492 + p * 528, 405, 90, A, .07 + .22 * pow(p, 7));
  double glint = final ? 1193 + 163 * t : 350 + 168.6 * t;
  glow(glint, 415, 98, 0xffde9a, .24);
  line(glint - 27, 413, glint + 24, 413, 0xffdb9a, 1.7, .46);
  if (final && t > 1.8)
    glow(960, 136, 430, G, .15 * ramp(1.8));
}
void stars() {
  static Surf space;
  if (!space) {
    space = cairo_image_surface_create(CAIRO_FORMAT_RGB24, width, height);
    auto old = ctx;
    ctx = cairo_create(space);
    cairo_scale(ctx, scale, scale);
    rect(0, 0, 1920, 1080, 0x03070f);
    mt19937 rng(712);
    for (int i = 0; i < 1900; i++) {
      double x = rng() % 1920, y = rng() % 1080;
      circle(x, y, (1 + rng() % 13) * .1, M, .08 + (rng() % 55) / 100.);
    }
    cairo_destroy(ctx);
    ctx = old;
  }
  sprite(space, 960 + 10 * u, 540, 1.02 / scale);
}
double hash2(int a, int b) {
  unsigned h = unsigned(a) * 33204017u + unsigned(b) * 19477u;
  h = (h ^ (h >> 13)) * 1746763537u;
  return ((h >> 4) & 65535) / 65535.;
}
double noise(double x, double y) {
  int i = floor(x), j = floor(y);
  double a = sm(x - i), b = sm(y - j);
  return mix(mix(hash2(i, j), hash2(i + 1, j), a), mix(hash2(i, j + 1), hash2(i + 1, j + 1), a), b);
}
void sunDisc(double cx, double cy, double r) {
  static Surf sun;
  if (!sun) {
    int n = 1420;
    sun = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, n, n);
    auto d = (uint32_t *)cairo_image_surface_get_data(sun);
    for (int j = 0; j < n; j++)
      for (int i = 0; i < n; i++) {
        double x = (i - n * .5) / (n * .495), y = (j - n * .5) / (n * .495), z = 1. - x * x - y * y;
        if (z <= 0)
          continue;
        z = sqrt(z);
        double a = 1.1 + x / (z + .68), b = 1.1 + y / (z + .68);
        a += .031 * noise(26 * a, 26 * b);
        b += .028 * noise(21 * b, 21 * a);
        double v = 0;
        for (int k = 0; k < 7; k++)
          v += (noise((12 << k) * a, (12 << k) * b) - .5) * .42;
        double h = (1.05 + v) * (.5 + .64 * z);
        d[j * n + i] = 0xff000000 | (int(lim(.61 + h * .55) * 255) << 16) |
                       (int(lim(.04 + h * .45) * 255) << 8) | int(lim(h * .25 - .195) * 255);
      }
    cairo_surface_mark_dirty(sun);
  }
  glow(cx, cy, r * 2.7, 0xf85809, .9);
  glow(cx, cy, r * 1.45, A, .82);
  for (int j = 0; j < 95; j++) {
    double a = j * 2.398, b = a + .08 + hash2(j, 7) * .073;
    double l = r * (1.074 + .078 * sin(3 * j + clockTime * .78));
    cairo_move_to(ctx, cx + r * .98 * cos(a), cy + r * .98 * sin(a));
    cairo_curve_to(ctx, cx + l * cos(a), cy + l * sin(a), cx + l * cos(b), cy + l * sin(b),
                   cx + .99 * r * cos(b), cy + .99 * r * sin(b));
    ink(0xff6521, .42);
    cairo_set_line_width(ctx, .8 + hash2(j, 2) * 1.65);
    cairo_stroke(ctx);
  }
  sprite(sun, cx, cy, r / 702.9, 1, clockTime * .009);
  glow(cx - r * .51, cy - r * .17, r * .89, A, .35 + .075 * sin(clockTime));
}
void planet(double cx, double cy, double radius, double longitude) {
  // Rasterise a lit, rotating sphere. Precompute camera-space latitudes and longitudes.
  static Surf earth;
  static vector<float> lo;
  static vector<int> lat;
  static vector<float> li, rim;
  static int n = width <= 720 ? 496 : 1280;
  if (!earth) {
    earth = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, n, n);
    lo.resize(n * n);
    lat.resize(n * n, -1);
    li.resize(n * n);
    rim.resize(n * n);
    for (int j = 0; j < n; j++)
      for (int i = 0; i < n; i++) {
        int k = j * n + i;
        double a = (2. * i - n) / (n - 3.), b = (2. * j - n) / (n - 3.), d = 1 - a * a - b * b;
        if (d <= 0)
          continue;
        double z = sqrt(d);
        lo[k] = atan2(a, z) * 2048 / tau + 1024;
        lat[k] = int(512 + asin(b) * 1024 / pi);
        li[k] = .05 + 1.06 * sm((z * .64 - a * .71 - b * .28 + .18) * 1.17);
        rim[k] = pow(1 - z, 3.6);
      }
  }
  auto raw = (uint32_t *)cairo_image_surface_get_data(png("blender/assets/map.png")),
       cl = (uint32_t *)cairo_image_surface_get_data(png("blender/assets/clouds.png"));
  auto pix = (uint32_t *)cairo_image_surface_get_data(earth);
  float dx = longitude * 2048 / 360.;
  for (int k = 0; k < n * n; k++)
    if (lat[k] >= 0) {
      float x = lo[k] + dx;
      int i = int(x) & 2047;
      float w = x - floor(x);
      auto a = raw[lat[k] * 2048 + i], b = raw[lat[k] * 2048 + ((i + 1) & 2047)];
      float l = li[k], v = rim[k];
      float cloud = ((cl[(lat[k] / 2) * 1024 + i / 2]) & 255) * .78f;
      auto channel = [&](int s, float add) {
        int j = (a >> s) & 255, m = (b >> s) & 255;
        return min(255, int((j + (m - j) * w + cloud) * l + v * add));
      };
      pix[k] = 0xff000000 | (channel(16, 68) << 16) | (channel(8, 165) << 8) | channel(0, 245);
    }
  cairo_surface_mark_dirty(earth);
  glow(cx, cy, radius * 1.48, B, .66);
  sprite(earth, cx, cy, 2 * radius / (n - 3));
}
Point iso(double x, double y, double z, double s = 1) {
  double a = -.47 + .09 * u;
  return {1120 + s * (x * cos(a) - y * sin(a)), 570 + s * ((x * sin(a) + y * cos(a)) * .45 - z)};
}
void isoTile(double x, double y, double z, double w, double h, int color, double op = 1,
             bool grid = false) {
  auto P = [=](double a, double b) { return iso(x + w * a, y + h * b, z); };
  auto a = P(0, 0), b = P(1, 0), c = P(1, 1), d = P(0, 1);
  poly({d, c, {c.x, c.y + 9}, {d.x, d.y + 9}}, 0x718591, op);
  poly({a, d, {d.x, d.y + 9}, {a.x, a.y + 9}}, 0x425266, op);
  poly({a, b, c, d}, color, op);
  poly({a, b, c, d, a}, M, .85 * op, 2);
  if (grid) {
    for (int i = 1; i < 18; i++) {
      double p = i / 18.;
      poly({P(p, 0), P(p, 1)}, M, .52, 1.4);
    }
    for (int j = 1; j < 7; j++) {
      double p = j / 7.;
      poly({P(0, p), P(1, p)}, M, .57, 1.4);
    }
  }
}
void build() {
  field(A);
  chapter(3, "PEMBINAAN   /   ILUSTRASI");
  bool finish = shot == "install";
  double a = finish ? 1 : ramp(0, 2.4);
  vector<string> tags =
      finish ? vector<string>{"Modul fotovolta", "Kabel DC", "Inverter", "Transformer", "Ujian operasi"}
             : vector<string>{"Penyediaan tanah", "Saliran", "Cerucuk", "Rangka keluli", "Rel aluminium"};
  label("Struktur sokongan", 92, 217, 60, W, 1, 1);
  for (int j = 0; j < 5; j++) {
    double q = ramp(finish ? j * 1.52 : j * 1.32, .64);
    label(num(j + (finish ? 6 : 1)), 100, 347 + j * 90, 25, A, .48 + .52 * q, 2);
    label(tags[j], 164, 347 + j * 90, 34, W, .36 + .64 * q);
    circle(490, 336 + j * 90, 8, q > .95 ? G : M, .28 + .72 * q);
  }
  isoTile(-468, -343, -196, 930, 726, 0x3d463c);
  for (int j = 0; j < 2; j++) {
    for (int k = 0; k < 4; k++) {
      double x = -366 + k * 245, y = -185 + j * 370;
      double elev = (finish ? 1 : ramp(1.8 + .32 * k, 1.1)) * (222 - j * 84);
      poly({iso(x, y, -196), iso(x, y, -196 + elev)}, 0x94a4b6, 1, 14);
      if (elev > 5)
        poly({iso(x, y, -196), iso(x, y, -196 + elev)}, W, .41, 3);
    }
    if (finish || t > 3.65) {
      double step = finish ? 1 : ramp(3.65, .95);
      poly({iso(-445, -185 + j * 370, 30 - j * 84), iso(-445 + step * 883, -185 + j * 370, 30 - j * 84)}, M,
           1, 12);
    }
  }
  for (int k = 0; k < 7; k++) {
    double x = -418 + 138 * k, q = finish ? 1 : ramp(4.87 + k * .152, .85);
    if (q > 0)
      poly({iso(x, -241, 52), iso(x, -241 + q * 482, 52 - q * 110)}, 0xcad7e3, 1, 9);
  }
  if (finish) {
    for (int j = 0; j < 6; j++) {
      double v = ramp(j * .29, .95), z = 255 * (1 - v) + 73;
      if (v > .01) {
        double x = j * 138 - 418, y = -237;
        auto P = [&](double a, double b) { return iso(x + a * 134, y + b * 472, z - b * 108); };
        poly({P(0, 0), P(1, 0), P(1, 1), P(0, 1)}, 0x123762, v);
        poly({P(0, 0), P(1, 0), P(1, 1), P(0, 1), P(0, 0)}, W, v, 3);
        for (int i = 1; i < 12; i++)
          poly({P(0, i / 12.), P(1, i / 12.)}, M, .6 * v, 1);
        for (int i = 1; i < 6; i++)
          poly({P(i / 6., 0), P(i / 6., 1)}, M, .5 * v, 1);
      }
    }
    if (t > 2.7)
      flow({iso(300, 236, -46), iso(300, 244, -136), iso(460, 245, -149), {1635, 707}}, .35 * t, A, 3);
    if (t > 3)
      for (int j = 0; j < 2; j++) {
        double z = ramp(3.05 + j * 1.45);
        rect(1550 + 112 * j, 650 + 60 * (1 - z), 88, 110, 0xb3c0c4, z, 6);
        for (int l = 0; l < 6; l++)
          rect(1561 + 112 * j, 671 + l * 9, 66, 3, K, z);
      }
  }
}
void layers() {
  field(A);
  chapter(4, "MODUL FOTOVOLTA");
  double v = ramp(.05, 2.68);
  label("Struktur modul", 92, 207, 63, W, 1, 1);
  vector<string> names = {"Kaca terbaja",        "Enkapsulan",    "Sel silikon",
                          "Enkapsulan belakang", "Kaca belakang", "Kotak simpang  +  penyambung"};
  for (int i = 5; i >= 0; --i) {
    double z = (2.5 - i) * (10 + 88 * v);
    if (i == 5) {
      isoTile(-90, -80, z, 180, 160, 0x223141);
      for (int k : {-1, 1})
        poly({iso(0, 0, z), iso(177 * k, 26, z - 30), iso(269 * k, 0, z - 45)}, k == 1 ? A : W, 1, 6);
    } else
      isoTile(-425, -201, z, 850, 402,
              i == 2   ? 0x1e508a
              : i == 0 ? 0x79cfe8
              : i == 4 ? 0x395466
                       : 0xf2f6f8,
              i == 2 ? 1 : .32, i == 2);
  }
  for (int i = 0; i < 6; i++) {
    double y = 313 + 101 * i;
    double q = ramp(.35 + i * .276, .61);
    label(num(i + 1), 100, y, 23, A, q, 2);
    label(names[i], 158, y, 31, i == 2 ? A : W, q, i == 2, 0, 426);
    auto a = iso(i == 5 ? -90 : -425, i == 5 ? -80 : -201, (2.5 - i) * (10 + 88 * v));
    poly({{595, y - 7}, {626, y - 7}, a}, M, .7 * q, 1.6);
    circle(a.x, a.y, 5, A, q);
  }
  auto edge = iso(425, 201, 2.5 * (10 + 88 * v));
  poly({edge, {edge.x + 28, edge.y + 21}, {edge.x + 28, 788}}, M, .69, 1.6);
  label("Bingkai aluminium", 1806, 831, 27, M, alpha, 0, 2);
}
void cell() {
  bool flowMode = shot == "circuit";
  double a = clockTime - 86;
  field(A);
  header(4, "SEL SILIKON", flowMode ? "Arus terus  /  DC" : "Kesan fotovolta");
  double x = 215, y = 440;
  for (int k = 0; k < 2; k++) {
    rect(x, y + 154 * k, 1090, 150, k ? 0x6a4025 : 0x213e59, .98, 7);
    for (int j = 0; j < 3; j++)
      for (int i = 0; i < 23; i++) {
        double xx = x + 43 + i * 45, yy = y + 28 + j * 47 + k * 154;
        if (i < 22)
          line(xx, yy, xx + 45, yy, W, 1.8, .17);
        if (j < 2)
          line(xx, yy, xx, yy + 47, W, 1.8, .17);
        circle(xx, yy, 9, W, .23);
      }
    rect(x, y + (k ? 305 : -11), 1090, 10, M);
    label(k ? "p" : "n", 163, y + k * 154 + 91, 37, W, 1, 1, 1);
  }
  for (int i = 0; i < 6; i++) {
    double q = fmod(a * .44 + i * .194, 1.), px = 354 + i * 158;
    if (q < .4) {
      double h = q / .4;
      trace({px - 107, 273}, {px, 588}, A, h, 1, 1.6);
    } else {
      double h = sm((q - .4) / .6);
      circle(px + 13, 587 - 148 * h, 17, T);
      label("−", px + 13, 594 - 148 * h, 21, K, 1, 1, 1);
      circle(px - 13, 602 + 137 * h, 17, A, .95, 3);
      label("+", px - 13, 610 + 137 * h, 23, A, 1, 1, 1);
    }
  }
  if (!flowMode) {
    label("Foton", 225, 319, 31, A, 1, 1);
    label("Elektron   −", 1430, 466, 35, T, 1, 1);
    label("Lohong   +", 1430, 733, 35, A, 1, 1);
    label("Medan dalaman", 1430, 585, 30, M, ramp(4.7));
    line(1367, 524, 1367, 656, W, 3, ramp(4.7));
    poly({{1354, 649}, {1380, 649}, {1367, 672}}, W, ramp(4.7));
    label("Penyerapan cahaya menghasilkan pasangan elektron dan lohong.", 218, 846, 33, W, alpha);
  } else {
    flow({{1301, 746}, {1585, 746}, {1585, 653}, {1585, 534}, {1585, 433}, {1301, 433}}, .22 * t, A);
    circle(1585, 593, 61, 0x704017);
    circle(1585, 593, 61, A, 1, 4);
    glow(1585, 593, 173, A, .6 + .22 * sin(t * 2));
    label("×", 1585, 619, 76, W, 1, 0, 1);
    label("Beban", 1690, 605, 34, W);
    label("Arus konvensional   •   litar tertutup", 214, 839, 35, A);
  }
}
void origin() {
  if (shot == "room") {
    plate("room", 1.02 + .13 * u, 15 * u, -15 * u);
    shade(false, .36);
    glow(87 + u * 101, 218, 604, A, .18);
  }
  if (shot == "plug")
    connector(false);
  if (shot == "phone") {
    plate("phone", 1.02 + .66 * u);
    glow(1014, 340, 35 + 900 * pow(u, 4), A, .8);
    circle(1014, 340, 8 + 125 * pow(u, 6), W);
  }
  if (shot == "opening") {
    stars();
    sunDisc(1810 - 120 * u, 554, 484 + 40 * u);
    shade(true, 1);
    char fn[120];
    sprintf(fn, "/var/tmp/sun/title/%03d.png", frame - 660);
    sprite(png(fn), 690, 512, .87);
  }
  if (shot == "fusion") {
    stars();
    sunDisc(1425 - 108 * u, 548, 430 + 30 * u);
    double q = ramp(1.7, 1.28);
    circle(1380, 540, 264 * q, 0xb53210, .94);
    glow(1380, 540, 305 * q, 0xffd45f, 1);
    for (int j = 0; j < 4; j++) {
      double a = t * .35 + j * pi / 2, r = 148 - 121 * ramp(5.88, 1.09);
      circle(1380 + r * cos(a), 540 + r * sin(a), 31 * q, 0xffedb4);
    }
    glow(1380, 540, 205, A, ramp(6.7));
    chapter(2, "MATAHARI");
    label("Pelakuran", 92, 422, 85, W, alpha, 1);
    label("nuklear", 92, 515, 85, A, alpha, 1);
    label("Hidrogen   →   Helium", 98, 641, 43, W, ramp(2));
    label("Tenaga dibebaskan di teras", 99, 704, 32, M, ramp(2.7));
  }
  if (shot == "photons") {
    stars();
    sunDisc(-70, 558, 426 - 180 * u);
    for (int j = -3; j <= 3; j++) {
      double y = 542 + j * 58;
      double x = fmod(t * .188 + .157 * (j + 5), 1.) * 1760 + 150;
      line(230, y, 1855, y + j * 32, A, 1.6, .26);
      double yy = y + j * 32 * (x - 230) / 1625;
      line(x - 121, yy, x, yy, A, 2.2, .84);
      puck(x, yy, A, 1.13);
    }
    label("149,6 juta km", 1000, 308, 87, W, alpha, 1, 1);
    label("Jarak purata Matahari ke Bumi", 1000, 372, 34, M, alpha, 0, 1);
  }
  if (shot == "earth") {
    stars();
    double z = ramp(6.4, 3.8), r = 346 + 115 * u + 1152 * z;
    double x = 1430 - 142 * u - z * 451;
    planet(x, 526 + z * 84, r, 76 + 26 * u);
    if (z > .2) {
      double dx = x + r * sin((102 - 76 - 26 * u) * pi / 180), dy = 526 + 84 * z - .052 * r;
      circle(dx, dy, 16 + 18 * fmod(t, 1.), A, z, 3);
      puck(dx, dy, A);
      label("MALAYSIA", dx + 45, dy + 8, 29, W, z, 1);
    }
    shade(true, .73 * (1 - z));
    chapter(2, "MASA PERJALANAN", A, 1 - sm(z * 2.7));
    label("8 min 20 saat", 91, 536, 91, W, alpha * (1 - sm(z * 2.7)), 1);
    label("Dari permukaan Matahari ke Bumi", 97, 616, 34, M, alpha * (1 - sm(z * 2.7)));
  }
  if (shot == "site") {
    beauty("site", u);
    strap(3, "LADANG SOLAR", "Pengukuran tapak", "Sempadan petak   /   laluan servis   /   saliran");
    for (int j = 0; j < 7; j++) {
      double x = 260 + j * 248, v = ramp(.6 + j * .22, 1.2);
      line(x, 617, x + 464 * v, 617 - 459 * v, A, 2.7, v);
      circle(x + 464 * v, 617 - 459 * v, 6, W, v);
    }
    for (int j = 0; j < 4; j++) {
      double y = 229 + j * 93;
      line(195, y, 200 + 1466 * reveal, y + 182 * reveal, W, 2, .78);
    }
  }
  if (shot == "piles" || shot == "install")
    build();
  if (shot == "macro") {
    beauty("macro", u);
    strap(4, "MODUL", "Di sebalik kaca", "Cahaya   →   tenaga elektrik");
    for (int i = 0; i < 3; i++)
      puck(1400 - 668 * u, 69 + i * 110 + 409 * u, A, .88);
  }
  if (shot == "layers")
    layers();
  if (shot == "silicon" || shot == "circuit")
    cell();
}
