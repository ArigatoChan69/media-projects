#include <cairo/cairo-ft.h>
#include <ft2build.h>
#include FT_FREETYPE_H
cairo_t *cr;
FT_Library ft;
cairo_font_face_t *fonts[4];
struct Cue {
  float start, end;
  int count;
  float time[14];
  string word[14];
};
vector<Cue> cues;
void init() {
  FT_Init_FreeType(&ft);
  int i = 0;
  for (string p : {"/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", "assets/Anton.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                   "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"}) {
    FT_Face face;
    if (FT_New_Face(ft, p.c_str(), 0, &face))
      throw runtime_error(p);
    fonts[i++] = cairo_ft_font_face_create_for_ft_face(face, 0);
  }
  cairo_scale(cr, 2, 2);
  cairo_font_options_t *opt = cairo_font_options_create();
  cairo_font_options_set_hint_metrics(opt, CAIRO_HINT_METRICS_OFF);
  cairo_font_options_set_hint_style(opt, CAIRO_HINT_STYLE_NONE);
  cairo_set_font_options(cr, opt);
  ifstream in("assets/words.txt");
  Cue q;
  while (in >> q.start >> q.end >> q.count) {
    for (int i = 0; i < q.count; i++)
      in >> q.time[i] >> q.word[i];
    cues.push_back(q);
  }
}
const int ice = 0x63E6FF, wh = 0xf9fcff, amber = 0xFFD166, mint = 0x66FFD1, red = 0xff5964;
void ink(int c, float alpha) {
  cairo_set_source_rgba(cr, (c >> 16) / 255., ((c >> 8) & 255) / 255., (c & 255) / 255.,
                        sat(alpha));
}
void line(float x, float y, float a, float b, int c = wh, float alpha = 1, float w = 1) {
  cairo_new_path(cr);
  ink(c, alpha);
  cairo_move_to(cr, x, y);
  cairo_line_to(cr, a, b);
  cairo_set_line_width(cr, w);
  cairo_stroke(cr);
}
void ring(float x, float y, float r, int c, float alpha, float lw = 1) {
  ink(c, alpha);
  cairo_new_path(cr);
  cairo_arc(cr, x, y, r, 0, 6.284);
  cairo_set_line_width(cr, lw);
  cairo_stroke(cr);
}
void box(float x, float y, float w, float h, int c, float a) {
  ink(c, a);
  cairo_rectangle(cr, x, y, w, h);
  cairo_fill(cr);
}
void font(float sz, int f) {
  cairo_set_font_face(cr, fonts[f]);
  cairo_set_font_size(cr, sz);
}
float width(string s) {
  cairo_text_extents_t e;
  cairo_text_extents(cr, s.c_str(), &e);
  return e.x_advance;
}
void txt(string s, float x, float y, float sz, int c = wh, float alpha = 1, int f = 0,
         int align = 0, float tracking = 0, bool shadow = true) {
  if (alpha <= .001 || s.empty())
    return;
  font(sz, f);
  float w = width(s) + tracking * (s.size() - 1);
  x -= w * (align + 1) * .5f;
  auto write = [&](float X, float Y, int col, float a) {
    ink(col, a);
    cairo_move_to(cr, X, Y);
    if (tracking == 0)
      cairo_show_text(cr, s.c_str());
    else
      for (char k : s) {
        char ss[] = {k, 0};
        cairo_show_text(cr, ss);
        cairo_rel_move_to(cr, tracking, 0);
      }
  };
  if (shadow) {
    write(x, y + 1.6, 0x020811, alpha * .68);
    write(x + .48, y + .48, 0x020711, alpha * .51);
  }
  write(x, y, c, alpha);
}
string num(float val) {
  string s = to_string(max(0, int(roundf(val))));
  if (s.size() > 3)
    s.insert(s.size() - 3, ",");
  return s;
}
void callout(string text, float x, float y, float a = 1) {
  if (a < .001)
    return;
  bool right = x > mark.x;
  float X = mix(mark.x, x + (right ? -18 : 18), ss(.0, .8, a)),
        Y = mix(mark.y, y + 9, ss(0, .8, a));
  ring(mark.x, mark.y, 2, wh, a, 2.2);
  ring(mark.x, mark.y, 6, wh, a * .6, .6);
  line(mark.x, mark.y, X, Y, wh, a * .84, .86);
  line(X, Y, X + (right ? 74 : -74) * a, Y, wh, a, .82);
  txt(text, x, y, 16, wh, a, 3, right ? -1 : 1, 2.35);
}
void hero(string s, string t, float x, float y, float a, int align = 0, float size = 55) {
  txt(s, x, y + 10 * sq(1 - a), size, wh, a, 1, align, 1.04 + (1 - a) * 2);
  txt(t, x, y + 32, 15, ice, a, 3, align, 3.1);
}
void arrow(float x, float y, float a, float b, float w = 1.8, int c = ice, float l = 1) {
  line(x, y, a, b, c, l, w);
  float t = atan2f(b - y, a - x);
  for (int k : {1, -1})
    line(a, b, a - 11 * cosf(t + k * .48), b - 11 * sinf(t + k * .48), c, l, w);
}
float depthM() {
  float m[][2] = {{21, 0},     {40, 120},    {55, 200},    {65, 493},   {76, 743},   {85, 1000},
                  {115, 1040}, {145, 1110},  {175, 4000},  {205, 6000}, {226, 8000}, {232, 8500},
                  {253, 9000}, {260, 10500}, {268, 10935}, {300, 10935}};
  for (int j = 1; j < 16; j++)
    if (T <= m[j][0])
      return mix(m[j - 1][1], m[j][1], ss(m[j - 1][0], m[j][0], T));
  return 10935;
}
void hud(float a) {
  if (a <= .001)
    return;
  float depth = depthM();
  txt("ABYSS-01", 48, 43, 15, wh, a * .91, 3, -1, 2.12);
  line(37, 29, 37, 44, ice, a, 2.7);
  txt(num(depth) + " M", 904, 45, 22, wh, a, 2, 1, .67);
  line(921, 25, 921, 47, ice, a, 3);
  for (int j = -7; j <= 7; j++) {
    float y = 251 + 16 * (j - frac(depth / 20)), w = (int(depth / 20) + j) % 5 ? 6 : 14;
    line(925 - w, y, 925, y, wh, a * (.63 - .057 * abs(j)), .8);
  }
  line(903, 251, 926, 251, ice, a, 1.46);
  txt("EST.  " + num(1 + depth / 10) + " ATM", 39, 503, 12, wh, a * .85, 2, -1, .6);
}
void subtitles() {
  for (auto &q : cues)
    if (T >= q.start && T < q.end) {
      float a = ss(q.start, q.start + .089, T) * ss(q.end, q.end - .066, T);
      float sz = 30.7;
      float w = 0;
      int active = 0;
      font(sz, 0);
      for (int i = 0; i < q.count; i++) {
        w += width(q.word[i]) + 7.1;
        if (T >= q.time[i] - .036)
          active = i;
      }
      sz *= min(1.f, 781 / w);
      font(sz, 0);
      float x = 480 - (w - 7.1) * sz / 61.4;
      for (int i = 0; i < q.count; i++) {
        font(sz, 0);
        float z = width(q.word[i]);
        float d = T - q.time[i];
        float dy = (1 - a) * 6;
        float k = 1;
        if (i == active) {
          float p = ss(-.06, .091, d);
          k = .87 + .19 * p - .06 * ss(.091, .22, d);
          dy += (1 - p) * 5.6 - 1.9 * ss(-.04, .07, d) * ss(.21, .08, d);
        }
        int accent = T > 283 && T < 285                             ? mint
                     : (T >= 154 && T < 166 || T >= 245 && T < 255) ? amber
                                                                    : ice;
        txt(q.word[i], x + z * .5, 484 + dy, k * sz, i == active ? accent : wh, a);
        x += z + 7.1 * sz / 30.7;
      }
      break;
    }
}
void titles() {
  if (brandSize > 58 && T < 85 && shot != 9) {
    cairo_save(cr);
    cairo_translate(cr, branding.x, branding.y);
    cairo_rotate(cr, brandTilt);
    cairo_scale(cr, .54 + .37 * sat(brandSize / 159), 1);
    txt("ABYSS-01", 0, 0, brandSize * .128, 0x041320, .96, 1, 0, .12, false);
    if (brandSize > 112)
      txt("MARZUKI EXPEDITIONS", 0, brandSize * .048, brandSize * .028, 0x001427, .96, 3, 0, .15,
          false);
    cairo_restore(cr);
  }
  float a;
  if (const char *start = getenv("TEASER")) {
    float local = atof(start) + T;
    if (local < 22.7f) {
      T = local;
      subtitles();
      return;
    }
  }
  if (getenv("POSTER")) {
    txt("THE DEEPEST", 46, 108, 65, wh, 1, 1, -1, .76);
    txt("POINT ON EARTH", 46, 185, 65, wh, 1, 1, -1, .76);
    return;
  }
  if (shot == 2) {
    a = win(8.4, 16.67);
    txt("WESTERN PACIFIC OCEAN", 55, 89, 15, ice, a, 3, -1, 2.7);
    txt("MARIANA TRENCH", 52, 153, 54, wh, a, 1, -1, 1.5);
    txt("EXPEDITION 01", 55, 183, 14, wh, a, 2, -1, 2.8);
  }
  if (T > 21 && T < 23.1) {
    float y = 540 * sm(22.57, 21.02) + 18 * sinf(T * 3);
    box(0, 0, 960, 540, 0xbaf6ff, .62 * win(21.29, 22.14, .4));
  }
  if (T >= 22 && T < 25.8) {
    a = win(22, 25.52, .52);
    box(0, 0, 960, 540, 0x001526, .28 * a);
    txt("THE DEEPEST POINT", 480, 244 + 18 * (1 - a), 72, wh, a, 1, 0, 2 + (1 - a) * 5);
    txt("ON EARTH", 480, 333, 92, wh, a, 1, 0, 2.2);
    txt("A JOURNEY INTO THE UNKNOWN", 480, 379, 14, ice, a, 3, 0, 4);
  }
  if (T > 25 && T < 46)
    hud(win(25.42, 45.85));
  if (shot == 4) {
    txt("SIMULATED DIVE   /   TIME COMPRESSED", 480, 425, 12, wh, win(25.64, 30), 2, 0, 1.36);
    hero("THE SUNLIGHT ZONE", "0 - 200 METERS", 58, 214, win(30, 34.98), -1, 43);
  }
  if (shot == 6)
    callout("PHYTOPLANKTON", 202, 132, win(47, 52.4));
  if (shot == 7) {
    hud(win(55, 65));
    hero("THE TWILIGHT ZONE", "200 - 1,000 METERS", 897, 138, win(58.15, 64.8), 1, 42);
  }
  if (shot == 8)
    callout("COUNTERILLUMINATION", 546, 376, win(68.44, 75.86));
  if (shot == 9 || shot == 27) {
    hud(win(cuts[shot - 1], cuts[shot]));
    if (shot == 27)
      hero("10,000 M", "APPROX. 1,000 ATM", 65, 226, win(257.41, 259.96, .35), -1);
  }
  if (shot == 10 || shot == 11) {
    a = sm(94.91, 94.4);
    ring(480, 252, 422, 0x22475a, .28 * a, 26);
    ring(480, 252, 405, 0x92b6c9, .26 * a, 2);
    for (int i = -6; i <= 6; i++) {
      float t = i * .11;
      line(480 + 397 * sin(t), 255 + 222 * cos(t), 480 + 388 * sin(t), 255 + 217 * cos(t), ice,
           .22 * a);
    }
    hero(num(1000 * sm(85, 85.72)) + " METERS", "", 480, 267, win(85, 89.76));
    hero("THE MIDNIGHT ZONE", "SUNLIGHT LOST", 480, 247, win(89.76, 94.42), 0, 49);
  }
  if (shot == 12)
    txt("BIOLUMINESCENCE", 480, 93, 26, wh, win(103.5, 109.8), 3, 0,
        4 + 4 * (1 - win(103.5, 109.8)));
  if (shot == 13) {
    a = win(116, 124.85);
    for (int j = 0; j < 3; j++)
      ring(104, 373, 19 + 17 * j, ice, .23 * a);
    float b = frac(T * .34);
    ring(104, 373, 60 * b, ice, a * (1 - b));
    txt("SONAR", 104, 310, 10, ice, a, 2, 0, 1.81);
  }
  if (shot == 14 || shot == 15) {
    txt("CINEMATIC RECONSTRUCTION", 53, 45, 11, wh, win(125.41, 143), 2, -1, 1.78);
    if (shot == 14)
      callout("GIANT SQUID", 363, 129, win(127, 135.69));
  }
  if (shot == 16) {
    a = win(145, 154);
    txt("PRESSURE TEST   /   01", 480, 59, 15, ice, a, 2, 0, 2);
    for (int k : {-1, 1}) {
      line(290, 266 + k * 135, 370, 266 + k * 135, 0xb2d1e4, .47 * a, 5);
      line(598, 266 + k * 135, 670, 266 + k * 135, 0xb2d1e4, .47 * a, 5);
      line(480 + 190 * k, 131, 480 + 190 * k, 401, wh, .61 * a, 1.4);
    }
    mark = {405, 221};
    callout("FOAM CUP", 239, 166, a);
  }
  if (shot == 17) {
    float d = cupdepth();
    a = win(154, 166);
    txt("SURFACE", 275, 81, 16, ice, a, 3, 0, 2.37);
    txt("1 ATM", 275, 111, 19, wh, a, 2);
    txt(num(d) + " M", 668, 81, 16, ice, a, 2);
    txt(num(d >= 2000 ? d / 10 : 1 + d / 10) + " ATM", 668, 111, 19, amber, a, 2);
    for (int i : {0, 1}) {
      float x = 117 + 405 * i;
      line(x, 145, x, 366, wh, .48 * a, .7);
      for (int j = 0; j < 16; j++)
        line(x, 366 - j * 14.6, x + (j % 5 ? 5 : 13), 366 - j * 14.6, wh, .61 * a, .9);
    }
    line(190, 385, 754, 385, wh, .35 * a);
    txt("AIR POCKETS", 481, 401, 13, ice, win(162.3, 166), 3, 0, 2.5);
  }
  if (shot == 18) {
    float t = sm(166, 169.88);
    for (int s : {-1, 1})
      for (int j = -1; j <= 1; j++) {
        float p = 480 + s * (190 - 34 * t + 7 * sin(T * 6));
        arrow(p + s * 68, 262 + j * 61, p, 262 + j * 61, 2.31, red, win(166, 171));
      }
    txt("SEALED CONTAINER   /   ILLUSTRATION", 480, 58, 14, ice, win(166, 174.8), 2, 0, 1.57);
    hero("400", "ATMOSPHERES", 714, 246, win(170.67, 174.83), 0, 73);
  }
  if (shot == 19)
    hero("THE ABYSS", "4,000 METERS", 883, 259, win(175.4, 184.1, 1.01), 1, 58);
  if (shot == 20)
    callout("MARINE SNOW", 600, 133, win(187.6, 194.9));
  if (shot == 21)
    txt("DINNER IS SERVED.", 57, 109, 24, mint, win(201.35, 204.93), 3, -1, 2.31);
  if (shot == 22)
    hero("THE HADAL ZONE", "6,000 METERS", 900, 116, win(205, 211.6), 1, 43);
  if (shot == 23) {
    a = win(215, 226);
    txt("OVERRIDING PLATE", 193, 104, 16, wh, a, 3, 0, 1.46);
    txt("PACIFIC PLATE", 711, 104, 16, wh, a, 3, 0, 2.1);
    txt("MARIANA TRENCH", 480, 55, 15, ice, a, 3, 0, 1.8);
    line(480, 72, 451, 178, ice, a);
    for (int j = 0; j < 3; j++) {
      float x = 692 + 72 * j - 57 * frac(T * .39);
      arrow(x, 142, x - 44, 142, 2.4, ice, a);
    }
    txt("SUBDUCTION ZONE", 595, 377, 16, ice, a, 3, 0, 1.9);
    arrow(495, 373, 397, 328, 1.4, ice, a);
    txt("MILLIONS OF YEARS   /   SIMPLIFIED SCALE", 658, 424, 11, wh, a, 2, 0, 1.74);
  }
  if (shot == 24)
    hero(num(8000 + 500 * sm(227, 231)) + " METERS", "MARIANA TRENCH", 55, 113, win(226.4, 234.47),
         -1, 43);
  if (shot == 25)
    hero("MOUNT EVEREST", "APPROX. 8,849 M", 52, 96, win(235, 244), -1, 41);
  if (shot == 26) {
    a = win(244, 253);
    box(109, 101, 741, 326, 0x108dd3, .1 * a);
    line(109, 101, 850, 101, ice, a, 1.7);
    line(109, 163, 850, 163, wh, a * .57);
    line(109, 427, 850, 427, wh, a * .71);
    line(116, 101, 116, 427, ice, a);
    line(841, 163, 841, 427, wh, a);
    txt(num(2086 * sm(244.29, 246.45)) + " METERS OF WATER ABOVE EVEREST", 480, 74, 26, ice, a, 0,
        0, .38);
    txt("10,935 M", 143, 265, 25, wh, a, 2, -1);
    txt("CHALLENGER DEEP", 143, 291, 13, ice, a, 3, -1, 1.15);
    txt("8,849 M", 812, 265, 25, wh, a, 2, 1);
    txt("MOUNT EVEREST", 812, 291, 13, ice, a, 3, 1, 1.15);
    arrow(480, 109, 480, 157, 1.6, amber, a);
  }
  if (shot == 29)
    hero(num(10935) + " M", "CHALLENGER DEEP", 910, 95, win(268, 276.96, .83), 1, 58);
  if (shot == 30) {
    callout("AMPHIPOD", 322, 111, win(278.15, 282.09));
    txt("LIFE SURVIVES.", 480, 101, 35, mint, win(282.2, 285, .66), 3, 0, 4.41);
  }
  if (shot == 32)
    callout("CHALLENGER DEEP", 199, 134, win(292, 296.52));
  if (shot == 33) {
    a = win(297, 300, .29);
    txt("THE DEEPEST POINT ON EARTH", 480, 209, 43, wh, a, 1, 0, 1.8);
    txt("A journey into the unknown.", 480, 252, 19, ice, a, 3, 0, .67);
    txt("Created by Marzuki", 480, 339, 22, wh, a, 3);
  }
  subtitles();
}
