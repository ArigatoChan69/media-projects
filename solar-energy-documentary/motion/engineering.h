void strings() {
  field(A);
  header(5, "SUSUNAN MODUL", "Sambungan bersiri dan selari");
  double q = ramp(5.91, .6);
  int count = min(4, 1 + int(t / .87));
  int rows = q > .7 ? 2 : 1;
  for (int j = 0; j < 2; j++) {
    double y = 300 + 277 * j;
    for (int i = 0; i < 4; i++) {
      double x = 218 + i * 223, v = ramp(i * .87 + 2.91 * j, .52);
      if (v > 0) {
        double yy = y + 125 * (1 - v);
        iconPV(x, yy, 127, 179);
        if (i)
          trace({x - 96, yy + 90}, {x, yy + 90}, A, t);
      }
    }
    if (j == 0 || q > .1) {
      double a = j == 1 ? q : 1;
      line(144, y + 90, 218, y + 90, A, 4, a);
      line(1014, y + 90, 1091, y + 90, A, 4, a);
      label("−", 144, y + 62, 32, A, a, 1, 1);
      label("+", 1091, y + 62, 32, A, a, 1, 1);
    }
  }
  if (q > 0) {
    trace({144, 390}, {144, 390 + 277 * q}, A, t * .38);
    trace({1091, 667}, {1091, 667 - 277 * q}, A, t * .38);
  }
  panel(1196, 315, 600, 478);
  label("CONTOH   /   MODUL SEPADAN", 1240, 375, 24, M, 1, 1);
  label(to_string(count * 40) + " V", 1234, 504, 94, A, 1, 1);
  label(fmt(15.5 * rows) + " A", 1234, 627, 94, W, 1, 1);
  line(1241, 681, 1741, 681, M, 1, .3);
  label(rows == 1 ? "Bersiri   •   voltan bertambah" : "Selari   •   arus bertambah", 1240, 747, 34, W);
  label("Setiap modul pada titik contoh    40 V  ×  15,5 A  =  620 W", 142, 864, 31, M);
}
void mpp() {
  field(A);
  header(5, "PENJEJAKAN   /   MPPT", "Titik kuasa maksimum");
  double a = .61 + .39 * (.5 + .5 * cos(t * 1.33));
  double v = .9 + .1 * a;
  double x0 = 195, y0 = 800;
  for (int i = 0; i <= 4; i++)
    line(x0, 340 + 115 * i, 1285, 340 + 115 * i, M, 1, .19);
  line(x0, 320, x0, y0, M, 2);
  line(x0, y0, 1287, y0, M, 2);
  auto Q = [&](double x, double k) {
    return Point{x0 + 1070 * x * (.9 + .1 * k), y0 - 549 * k * x * (1 - pow(x, 13))};
  };
  double s = pow(1. / 14, 1. / 13);
  Point top = Q(s, a);
  vector<Point> plot;
  for (int i = 0; i <= 300; i++)
    plot.push_back(Q(i / 300., 1));
  poly(plot, M, .3, 3);
  plot.clear();
  for (int i = 0; i <= int(300 * reveal); i++)
    plot.push_back(Q(i / 300., a));
  poly(plot, A, 1, 5);
  line(top.x, top.y, top.x, y0, M, 2, .6);
  puck(top.x, top.y, A, 1.6);
  label("MPP", top.x, top.y - 34, 32, A, 1, 1, 1);
  label("Kuasa", 192, 295, 30, W);
  label("Voltan", 1287, 856, 30, W, 1, 0, 2);
  label("Sinaran suria", 1367, 453, 34, M);
  label(fmt(a * 1000, 0) + " W/m²", 1362, 538, 59, W, 1, 1);
  label("Lengkung ilustrasi", 1368, 632, 28, A);
  label("Kuasa = voltan × arus", 1368, 686, 28, W);
}
void waves() {
  field(B);
  header(5, "INVERTER   /   MASA DIPERLAHAN", "Daripada DC kepada AC", B);
  int col[] = {B, T, 0xd6c4ff};
  int x0 = 447, x1 = 1774;
  double off = clockTime * .31;
  for (int j = 0; j < 3; j++) {
    double y = 326 + j * 190;
    for (int i = 0; i < 13; i++)
      line(x0 + (x1 - x0) * i / 12., y - 76, x0 + (x1 - x0) * i / 12., y + 76, M, 1, .2);
    line(x0, y, x1, y, M, 1.5, .4);
    label(vector<string>{"Input DC", "Pensuisan PWM", "Output AC"}[j], 96, y + 11, 37, W, 1, 1);
  }
  line(x0, 299, x1, 299, A, 5);
  puck(x0 + fmod(t * .3, 1.) * (x1 - x0), 299, A);
  double prev = 0;
  vector<Point> w;
  for (int i = 0; i <= 1500; i++) {
    double a = i / 1500., theta = 2 * a - off;
    double tri = 4 * abs(theta * 16 - floor(theta * 16) - .5) - 1;
    double p = 516 - (.87 * sin(tau * theta) > tri ? 57 : -57);
    if (i)
      w.push_back({x0 + a * (x1 - x0), prev});
    w.push_back({x0 + a * (x1 - x0), p});
    prev = p;
  }
  poly(w, A, ramp(.55), 2.8);
  for (int j = 0; j < 3; j++) {
    w.clear();
    double a = ramp(2.66 + .39 * j, .76);
    for (int i = 0; i <= 720; i++) {
      double v = i / 720.;
      w.push_back({x0 + v * (x1 - x0), 706 - 78 * sin(tau * (2 * v - off - j / 3.))});
    }
    poly(w, col[j], a, 4.1);
    circle(113 + j * 78, 770, 7, col[j], a);
    label(string(1, 'A' + j), 130 + j * 78, 779, 24, col[j], a, 2);
  }
  double x = 447 + 1327 * fmod(t * .149, 1.);
  line(x, 248, x, 802, W, 1.8, .48);
  label("50 Hz   /   20 ms setiap kitaran", 446, 862, 31, W, ramp(4.34));
  label("120° antara fasa", 1774, 862, 31, T, ramp(4.34), 0, 2);
}
void flux() {
  field(B);
  chapter(6, "ARUHAN ELEKTROMAGNET", B);
  label("Nisbah lilitan", 93, 246, 69, W, 1, 1);
  double s = .91 + .076 * u;
  plate("windings", s, 323, 17);
  label("Vs / Vp  =  Ns / Np", 94, 418, 54, W, 1, 1);
  label("Transformer ideal", 99, 480, 32, M);
  label("10  →  20 lilitan", 97, 645, 45, A, ramp(3.5), 1);
  label("Voltan sekunder berganda", 98, 704, 30, M, ramp(4));
  label("Fluks magnet ulang-alik", 99, 827, 30, B);
  vector<Point> wire = {{981, 765}, {981, 236}, {1559, 308}, {1559, 826}, {981, 765}};
  flow(wire, .23 * sin(t * 2.3), B, 10);
  label("Primer", 959, 911, 31, W, 1, 1, 1);
  label("Sekunder", 1547, 911, 31, W, 1, 1, 1);
}
void losses() {
  field(B);
  header(6, "PERBANDINGAN IDEAL   /   TIGA FASA", "Voltan lebih tinggi, arus lebih rendah", B);
  label("P = √3 × V × I × PF", 98, 309, 39, W);
  label("1 MW     /     PF = 1     /     R = 1 Ω setiap fasa", 1812, 308, 32, M, 1, 0, 2);
  for (int j = 0; j < 2; j++) {
    double y = 435 + 170 * j;
    double q = rest((t - j * 1.6) / 1.75), current = (1e6 / sqrt(3) / (j ? 132000 : 11000));
    int c = j ? B : A;
    label(j ? "132 kV" : "11 kV", 99, y + 15, 49, W, 1, 1);
    rect(424, y - 24, 916, 41, W, .09, 9);
    rect(424, y - 24, 916 * q / (j ? 12 : 1), 41, c, 1, 9);
    if (q > .96)
      puck(424 + 916 * q * fmod(t * .32, 1.) / (j ? 12 : 1), y - 3, c, .73);
    label(fmt(current * q, 2) + " A", 1808, y + 14, 58, c, 1, 1, 2);
  }
  panel(97, 705, 1717, 164);
  label("Kehilangan rintangan   /   I²R", 140, 767, 34, W);
  label("Jumlah tiga fasa   3I²R", 140, 821, 29, M);
  label("8 264 W    →    57,4 W", 893, 805, 44, M, ramp(5.1), 1, 1);
  label("1 / 144", 1750, 811, 74, B, ramp(6), 1, 2);
  glow(1576, 773, 185, B, .13 + .06 * sin(2 * t));
}
void engineering() {
  if (shot == "string")
    strings();
  if (shot == "mppt")
    mpp();
  if (shot == "waves")
    waves();
  if (shot == "inverter") {
    field(A);
    chapter(5, "INVERTER RENTETAN");
    plate("inverter", .91 + .13 * u, 357, 0);
    label("Inverter", 94, 260, 79, W, 1, 1);
    for (int j = 0; j < 4; j++) {
      double y = 377 + j * 133, q = ramp(j * .54, .49);
      label(vector<string>{"Penapis AC", "Suis semikonduktor", "Kapasitor pautan DC", "Input DC"}[j], 99,
            y + 9, 36, W, q, 1);
      line(526, y, 966, y - 72 + j * 50, M, 2, q);
      circle(966, y - 72 + j * 50, 7, j == 0 ? B : A, q);
    }
  }
  if (shot == "transformer") {
    beauty("transformer", u);
    chapter(6, "TRANSFORMER KUASA", B);
    shade(true, .55);
    label("Dua peringkat", 96, 333, 67, W, 1, 1);
    for (int j = 0; j < 3; j++) {
      double q = ramp(j * 1.3);
      label(vector<string>{"800 V", "33 kV", "132 kV"}[j], 96, 478 + j * 143, 73, B, q, 1);
      label(vector<string>{"Inverter", "Rangkaian pengumpulan", "Sambungan grid"}[j], 99, 519 + j * 143, 30,
            W, q);
    }
  }
  if (shot == "flux")
    flux();
  if (shot == "loss")
    losses();
}
