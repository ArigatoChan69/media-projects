void connector(bool final);
void shared() {
  field(B);
  header(7, "GRID SEMENANJUNG MALAYSIA", "Satu rangkaian bersama", B);
  vector<string> inputs = {"Solar", "Hidro", "Gas asli"}, outputs = {"Rumah", "Industri", "Bandar"};
  double q = ramp(3.7, 1.3);
  int cols[] = {A, T, M};
  for (int i = 0; i < 3; i++) {
    double y = 377 + i * 163;
    flow({{440, y}, {571, y}, {740, 540}}, t * .3, cols[i], 3);
    flow({{1180, 540}, {1351, y}, {1480, y}}, t * .3, B, 3);
    rect(108, y - 42, 330, 84, cols[i], .13, 11);
    rect(1482, y - 42, 330, 84, B, .17, 11);
    label(inputs[i], 273, y + 12, 37, W, 1, 1, 1);
    label(outputs[i], 1647, y + 12, 37, W, 1, 1, 1);
  }
  circle(960, 540, 216, B, .7, 2);
  circle(960, 540, 201, B, .11);
  for (int i = 0; i < 3; i++) {
    double a = t * .57 + i * tau / 3;
    circle(960, 540, 216, B, .9, 5, a, a + .79);
    puck(960 + 216 * cos(a + .79), 540 + 216 * sin(a + .79), B);
  }
  label("50 Hz", 960, 556, 73, W, 1, 1, 1);
  label("GRID", 960, 620, 28, T, 1, 2, 1);
  if (t < 7.3) {
    label("Aras penghantaran   /   132 kV     •     275 kV     •     500 kV", 960, 839, 38, W, 1, 0, 1);
    label("Laluan sebenar berbeza mengikut rangkaian.", 960, 894, 28, M, 1, 0, 1);
  } else
    label("Penjanaan   =   permintaan  +  kehilangan", 960, 853, 41, T, ramp(7.3), 1, 1);
}
void ladder() {
  beauty("transformer", 1 - u, .4);
  shade(true, 1.);
  chapter(8, "PENGAGIHAN   /   CONTOH LALUAN", B);
  vector<string> volt = {"132 kV", "33 kV", "11 kV", "400 / 230 V"},
                 name = {"Grid", "Pencawang masuk", "Penyulang tempatan", "Voltan rendah"};
  line(146, 258, 146, 812, W, 3, .29);
  line(146, 258, 146, 258 + 554 * sm(t / 9.), B, 4);
  puck(146, 258 + 554 * sm(t / 9.), B);
  for (int i = 0; i < 4; i++) {
    double y = 258 + i * 184.5, q = ramp(vector<double>{0., 3.1, 6.1, 8.52}[i]);
    circle(146, y, 14, B);
    circle(146, y, 7, W, q);
    label(volt[i], 216, y + 14, 61, W, .43 + .57 * q, 1);
    label(name[i], 219, y + 57, 29, M, .53 + .47 * q);
  }
}
void phases() {
  field(B);
  header(8, "TIGA FASA   /   EMPAT DAWAI", "Bekalan voltan rendah", B);
  int c[] = {B, T, 0xd5b9fc, M};
  for (int i = 0; i < 4; i++) {
    double y = 349 + i * 143;
    label(vector<string>{"L1", "L2", "L3", "N"}[i], 134, y + 11, 38, c[i], 1, 2);
    line(237, y, 1265, y, c[i], 5, .88);
    if (i < 3) {
      double ph = t * .31 - i / 3.;
      puck(477 + 198 * sin(ph * tau), y, c[i]);
    }
  }
  double q = ramp(3.84, .92);
  for (int i = 0; i < 2; i++) {
    double x = 825 + i * 320, y = i ? 778 : 492, a = i ? q : 1;
    line(x, 349, x, y, W, 3, a);
    for (double yy : {349., y})
      circle(x, yy, 9, W, a);
    double mid = (349 + y) / 2;
    rect(x - 97, mid - 39, 194, 78, 0x193456, a, 14);
    label(i ? "230 V" : "400 V", x, mid + 15, 42, W, a, 1, 1);
  }
  label("Fasa ke fasa", 1370, 387, 32, M);
  label("400 V", 1366, 457, 67, W, 1, 1);
  label("Fasa ke neutral", 1370, 582, 32, M, q);
  label("230 V", 1366, 652, 67, W, q, 1);
  label("50 Hz", 1370, 791, 38, B, 1, 1);
}
void meter() {
  field(B);
  header(9, "METER ELEKTRIK   /   CONTOH", "Kuasa dan tenaga", B);
  panel(101, 298, 1016, 543);
  label("Penggunaan selama satu jam", 148, 371, 35, W, 1, 1);
  double x = 159, y = 730;
  for (int i = 0; i < 5; i++)
    line(x, y - 73 * i, x + 895, y - 73 * i, M, 1, .18);
  auto curve = [](double a) { return 1.2 - .46 * cos(a * tau) - .09 * sin(a * 3 * tau); };
  vector<Point> p;
  for (int i = 0; i <= int(500 * u); i++)
    p.push_back({x + 895 * i / 500., y - 163 * curve(i / 500.)});
  auto last = p.back();
  auto fill = p;
  fill.push_back({last.x, y});
  fill.push_back({x, y});
  poly(fill, B, .24);
  poly(p, T, 1, 5);
  puck(last.x, last.y, T);
  label("0 min", x, 791, 26, M);
  label("60 min", 1054, 791, 26, M, 1, 0, 2);
  label("Kuasa seketika", 1225, 409, 35, M);
  label(fmt(curve(u), 2) + " kW", 1220, 503, 74, T, 1, 1);
  double kwh = 1.2 * u - .46 * sin(u * tau) / tau + .09 * (cos(3 * u * tau) - 1) / (3 * tau);
  label("Tenaga terkumpul", 1225, 658, 35, M);
  label(fmt(kwh, 2) + " kWh", 1220, 752, 74, W, 1, 1);
}
void protection() {
  field(B);
  chapter(9, "PAPAN AGIHAN", B);
  plate("board", .79 + .1 * u, 390, 15);
  vector<string> names = {"Fius perkhidmatan", "Meter tenaga",  "Suis utama",
                          "Peranti arus baki", "Pemutus litar", "Soket jenis G"};
  line(140, 237, 140, 819, W, 3, .3);
  for (int j = 0; j < 6; j++) {
    double y = 237 + j * 116, q = ramp(j * 1.36, .58);
    circle(140, y, 12, B);
    circle(140, y, 6, W, q);
    label(names[j], 202, y + 12, 40, W, .45 + .55 * q, 1);
    if (j == 3 || j == 4)
      label(j == 3 ? "RCD   /   kebocoran arus" : "MCB   /   beban lampau dan litar pintas", 204, y + 56,
            27, T, q);
  }
  puck(140, 237 + 580 * sm(t / 8.9), B);
}
void explode() {
  field(A);
  chapter(10, "PENGECAS   /   BEKALAN MOD SUIS", A);
  double a = ramp(.15, 2.64), s = .81 + .067 * u;
  plate("shell", s, 401, 63 + 223 * a);
  plate("pcb", s, 401, 35 + 14 * a);
  plate("lid", s, 401, -31 - 209 * a);
  vector<string> units = {"Perlindungan input  +  penapis EMI",
                          "Penerus jambatan  /  DC",
                          "Kapasitor voltan tinggi",
                          "Suis frekuensi tinggi",
                          "Transformer pengasingan",
                          "Penerus dan penapis keluaran",
                          "Maklum balas  /  kawalan USB-C"};
  label("230 V AC", 94, 227, 73, W, 1, 1);
  for (int j = 0; j < units.size(); j++) {
    double y = 324 + 82 * j, q = ramp(.3 + 1.21 * j, .62);
    label(num(j + 1), 102, y, 24, A, .38 + .62 * q, 2);
    label(units[j], 169, y, 32, W, .43 + .57 * q, j == 4, 0, 675);
  }
  line(96, 865, 783, 865, A, 2, .28);
  line(96, 865, 96 + 687 * u, 865, A, 4);
}
void pd() {
  field(A);
  chapter(10, "USB-C   /   POWER DELIVERY");
  label("Rundingan kuasa", 94, 226, 70, W, alpha, 1);
  label("Pengecas", 135, 394, 43, W, 1, 1);
  label("Telefon", 1775, 394, 43, W, 1, 1, 2);
  for (int i = 0; i < 3; i++) {
    double y = 337 + i * 115, a = ramp(.2 + .91 * i, .87);
    label(vector<string>{"Tawaran profil", "Permintaan 9 V", "Persetujuan"}[i], 951, y - 20, 29, M, a, 0,
          1);
    double x = i == 1 ? 1460 : 448, dx = i == 1 ? -1012 : 1012;
    line(x, y, x + dx * a, y, A, 3, a);
    puck(x + dx * a, y, A, a);
    if (a == 1) {
      puck(x + dx * fmod(t * .38, 1.), y, A, .69);
      double d = i == 1 ? -15 : 15;
      poly({{x + dx, y}, {x + dx - d, y - 11}, {x + dx - d, y + 11}}, A);
    }
  }
  label("9 V  ×  2,22 A  ≈  20 W", 952, 758, 73, A, ramp(2.57), 1, 1);
  label("Contoh had keluaran   •   bergantung pada peranti, protokol dan keadaan bateri", 955, 844, 31, M,
        ramp(2.8), 0, 1);
}
void ions() {
  field(A);
  header(10, "BATERI LITIUM-ION", "Tenaga kimia", A);
  double y = 499;
  rect(223, y, 1446, 274, 0x18303c, 1, 29);
  rect(215, y - 8, 211, 290, 0x845331, 1, 23);
  rect(1465, y - 8, 211, 290, 0x354559, 1, 23);
  for (int i = 0; i < 7; i++)
    rect(1484 + 25 * i, y + 7, 9, 259, M, .5, 5);
  for (int i = 0; i < 6; i++)
    for (int j = 0; j < 4; j++)
      circle(250 + j * 45, y + 28 + i * 43, 13, A, .5 + .22 * sin(i + t));
  rect(934, y + 3, 35, 268, T, .18, 5);
  for (int j = 0; j < 3; j++) {
    double v = fmod(.23 * t + j * .29, 1.);
    double x = 447 + 986 * v;
    circle(x, y + 54 + j * 82, 28, A, 1);
    label("Li+", x, y + 62 + j * 82, 22, K, 1, 1, 1);
  }
  flow({{317, 490}, {317, 346}, {1572, 346}, {1572, 490}}, t * .32, T, 6);
  rect(699, 297, 512, 98, 0x1c3945, 1, 18);
  label("Pengawal pengecasan", 955, 359, 33, W, 1, 1, 1);
  label("Elektron   e−", 1300, 307, 30, T);
  label("Elektrolit", 955, 465, 29, M, 1, 0, 1);
  label("Elektrod positif", 318, 845, 33, W, 1, 0, 1);
  label("Pemisah", 952, 845, 29, M, 1, 0, 1);
  label("Elektrod negatif", 1561, 845, 33, W, 1, 0, 1);
}
void network() {
  if (shot == "station") {
    beauty("station", 1 - u);
    strap(7, "PENGHANTARAN", "Pencawang grid", "Transformer kuasa   /   pemutus litar   /   bar bas", B);
  }
  if (shot == "lineup") {
    beauty("lineup", u);
    strap(7, "PERLINDUNGAN", "Pemutus litar", "Mengasingkan bahagian yang rosak", B);
  }
  if (shot == "pylons") {
    plate("pylons", 1.08 + .21 * u, 58 - 259 * u, -10 + 98 * u);
    shade(false, .86);
    strap(7, "GRID SEMENANJUNG MALAYSIA", "Talian voltan tinggi",
          "132 kV     •     275 kV     •     500 kV", B);
  }
  if (shot == "grid")
    shared();
  if (shot == "town") {
    beauty("town", u);
    strap(8, "RANGKAIAN TEMPATAN", "Ke kawasan perumahan", "Voltan diturunkan secara berperingkat", B);
  }
  if (shot == "stepdown")
    ladder();
  if (shot == "phases")
    phases();
  if (shot == "street") {
    beauty("street", u);
    strap(8, "BEKALAN SATU FASA", "230 V   /   50 Hz", "Antara fasa dan neutral", B);
  }
  if (shot == "service") {
    beauty("house", u);
    shade(true, .65);
    chapter(9, "SAMBUNGAN PERKHIDMATAN", B);
    label("Bekalan rumah", 95, 754, 74, W, alpha, 1);
    flow({{0, 349}, {750, 349}, {750, 562}, {943, 562}, {943, 703}, {1297, 703}}, t * .23, B, 3);
  }
  if (shot == "meter")
    meter();
  if (shot == "board")
    protection();
  if (shot == "socket" || shot == "adapter") {
    beauty(shot, u);
    shade(true, .53);
    strap(9, "LITAR AKHIR", shot == "socket" ? "Soket jenis G" : "Penyesuai kuasa",
          "230 V AC    /    50 Hz", B);
  }
  if (shot == "explode")
    explode();
  if (shot == "pd")
    pd();
  if (shot == "charge") {
    field(A);
    plate("chip", .91 + .12 * u, 298, 55);
    shade(true, 1.);
    chapter(10, "LITAR KAWALAN   /   ILUSTRASI");
    label("Kawalan", 95, 394, 78, W, 1, 1);
    label("pengecasan", 95, 484, 78, W, 1, 1);
    label("Voltan dan arus terkawal", 100, 562, 33, A);
    label("USB-C    →    Pengawal    →    Bateri", 100, 829, 34, W, ramp(.55));
  }
  if (shot == "ions")
    ions();
  if (shot == "resume")
    connector(true);
  if (shot == "charging") {
    double s = 1.19 - .23 * u;
    plate("phone", s);
    double x = 960, y = 540 - 30 * s;
    glow(x, y, 272, G, .18 + .051 * cos(4 * t));
    circle(x, y, 139 * s, G, .22, 4);
    circle(x, y, 139 * s, G, 1, 7, -pi / 2, -pi / 2 + tau * rest(t / 1.5));
    circle(x, y, (151 + 22 * fmod(t, 1.8)) * s, G, .28 * (1 - fmod(t, 1.8) / 1.8), 2);
    rect(x - 117 * s, 540 + 42 * s, 234 * s, 33 * s, 0x0d1517, 1, 5);
    label("Mengecas", 960, 540 + 65 * s, 24 * s, G, ramp(0, .4), 1, 1);
    plate("connector", s * .397, 0, 501 * s);
  }
  if (shot == "journey") {
    beauty("overhead", 1 - u);
    shade(false, .95);
    vector<string> nodes = {"Matahari", "Solar", "Grid", "Rumah", "Telefon"};
    for (int i = 0; i < 5; i++) {
      double x = 244 + i * 358, q = ramp(.49 * i, .49);
      int c = i < 2 ? A : i == 4 ? G : B;
      if (i)
        line(x - 350, 729, x - 350 + 340 * q, 729, c, 3, q);
      puck(x, 729, c, q);
      label(nodes[i], x, 815, 39, W, q, 1, 1);
    }
  }
  if (shot == "final") {
    plate("farm", 1.14 - .12 * u, 4, 1);
    rect(0, 0, 1920, 1080, K, .55);
    shade(false, .58);
    glow(185, 371, 593, A, .3);
    label("DARIPADA CAHAYA.", 960, 456 + 40 * (1 - reveal), 95, W, reveal, 1, 1);
    label("KE DALAM KEHIDUPAN.", 960, 570 + 40 * (1 - reveal), 95, A, ramp(.18, .72), 1, 1);
    line(748, 646, 1172, 646, W, 2, ramp(.5));
    label("THE INVISIBLE JOURNEY OF SOLAR ENERGY", 960, 727, 34, W, ramp(.57), 0, 1);
  }
}
