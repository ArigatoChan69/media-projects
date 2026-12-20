#include <bits/stdc++.h>
#include <cairo/cairo.h>
using namespace std;
using Surf = cairo_surface_t *;
using Col = int;
const double pi = M_PI, tau = pi * 2;
const int W = 0xf8fafc, A = 0xFFB547, B = 0x459bff, G = 0x43e994, M = 0xcbd5e1, K = 0x0a1019, T = 0x72d9de;
int width, height, frame;
double scale, t, u, pathStep, alpha, reveal, clockTime, phase[3];
string shot;
cairo_t *ctx;
Surf target;
struct Point {
  double x, y;
};
double lim(double a) {
  return max(0., min(1., a));
}
double sm(double a) {
  a = lim(a);
  return a * a * (3 - 2 * a);
}
double ramp(double a, double d = .75) {
  return sm((t - a) / d);
}
double rest(double x) {
  return 1 - pow(1 - lim(x), 4);
}
double mix(double a, double b, double x) {
  return a + (b - a) * x;
}
void ink(int c, double a = 1) {
  cairo_set_source_rgba(ctx, (c >> 16 & 255) / 255., (c >> 8 & 255) / 255., (c & 255) / 255., lim(a));
}
void rect(double x, double y, double w, double h, int c, double a = 1, double r = 0) {
  if (w <= 0 || h <= 0 || a <= 0)
    return;
  ink(c, a);
  if (r > 0) {
    r = min({w * .5, h * .5, r});
    cairo_new_sub_path(ctx);
    cairo_arc(ctx, x + w - r, y + r, r, -pi / 2, 0);
    cairo_arc(ctx, x + w - r, y + h - r, r, 0, pi / 2);
    cairo_arc(ctx, x + r, y + h - r, r, pi / 2, pi);
    cairo_arc(ctx, x + r, y + r, r, pi, 1.5 * pi);
    cairo_close_path(ctx);
  } else
    cairo_rectangle(ctx, x, y, w, h);
  cairo_fill(ctx);
}
void circle(double x, double y, double r, int c, double a = 1, double line = 0, double begin = 0,
            double end = tau) {
  if (r <= 0 || a <= 0)
    return;
  ink(c, a);
  cairo_arc(ctx, x, y, r, begin, end);
  if (line) {
    cairo_set_line_width(ctx, line);
    cairo_stroke(ctx);
  } else
    cairo_fill(ctx);
}
void stop(cairo_pattern_t *g, double at, int c, double a = 1) {
  cairo_pattern_add_color_stop_rgba(g, at, (c >> 16 & 255) / 255., (c >> 8 & 255) / 255., (c & 255) / 255.,
                                    lim(a));
}
void gradient(cairo_pattern_t *g, double x, double y, double w, double h) {
  cairo_set_source(ctx, g);
  cairo_rectangle(ctx, x, y, w, h);
  cairo_fill(ctx);
  cairo_pattern_destroy(g);
}
void shade(bool side = true, double opacity = .87) {
  auto p = cairo_pattern_create_linear(0, side ? 0 : 1080, side ? 1580 : 0, side ? 0 : 170);
  stop(p, 0, 0x030914, opacity);
  stop(p, .36, 0x060c13, .8 * opacity);
  stop(p, 1, K, 0);
  gradient(p, 0, 0, 1920, 1080);
}
void glow(double x, double y, double r, int c, double a) {
  if (r < 1 || a <= 0)
    return;
  auto g = cairo_pattern_create_radial(x, y, 0, x, y, r);
  stop(g, 0, c, a);
  stop(g, .25, c, a * .45);
  stop(g, .62, c, a * .1);
  stop(g, 1, c, 0);
  gradient(g, x - r, y - r, r * 2, r * 2);
}
void line(double x, double y, double a, double b, int c, double w = 2, double op = 1) {
  ink(c, op);
  cairo_set_line_width(ctx, w);
  cairo_move_to(ctx, x, y);
  cairo_line_to(ctx, a, b);
  cairo_stroke(ctx);
}
void poly(vector<Point> pts, int c, double a = 1, double w = 0) {
  ink(c, a);
  cairo_move_to(ctx, pts.front().x, pts.front().y);
  for (int i = 1; i < pts.size(); i++)
    cairo_line_to(ctx, pts[i].x, pts[i].y);
  if (w > 0) {
    cairo_set_line_width(ctx, w);
    cairo_stroke(ctx);
  } else
    cairo_fill(ctx);
}
void label(string s, double x, double y, double z, int c = W, double a = 1, int bold = 0, int align = 0,
           double maxw = 1740) {
  if (a <= 0)
    return;
  cairo_select_font_face(ctx, bold == 2 ? "DejaVu Sans Mono" : "Inter", CAIRO_FONT_SLANT_NORMAL,
                         bold == 1 ? CAIRO_FONT_WEIGHT_BOLD : CAIRO_FONT_WEIGHT_NORMAL);
  cairo_set_font_size(ctx, z);
  cairo_text_extents_t ex;
  cairo_text_extents(ctx, s.c_str(), &ex);
  if (ex.x_advance > maxw) {
    z *= maxw / ex.x_advance;
    cairo_set_font_size(ctx, z);
    cairo_text_extents(ctx, s.c_str(), &ex);
  }
  x -= ex.x_advance * align / 2;
  ink(c, a);
  cairo_move_to(ctx, x, y);
  cairo_show_text(ctx, s.c_str());
}
string fmt(double n, int k = 1) {
  ostringstream s;
  s << fixed << setprecision(k) << n;
  string x = s.str();
  replace(x.begin(), x.end(), '.', ',');
  return x;
}
string num(int i) {
  return (i < 10 ? "0" : "") + to_string(i);
}
map<string, Surf> images;
Surf png(string path) {
  if (!images.count(path)) {
    Surf im = cairo_image_surface_create_from_png(path.c_str());
    if (cairo_surface_status(im) != CAIRO_STATUS_SUCCESS)
      throw runtime_error("Cannot read " + path);
    images[path] = im;
  }
  return images.at(path);
}
void sprite(Surf im, double x, double y, double z = 1, double a = 1, double angle = 0) {
  if (a <= 0)
    return;
  cairo_save(ctx);
  cairo_translate(ctx, x, y);
  cairo_rotate(ctx, angle);
  cairo_scale(ctx, z, z);
  int w = cairo_image_surface_get_width(im), h = cairo_image_surface_get_height(im);
  cairo_set_source_surface(ctx, im, -w * .5, -h * .5);
  cairo_pattern_set_filter(cairo_get_source(ctx), CAIRO_FILTER_BILINEAR);
  cairo_rectangle(ctx, -w * .5, -h * .5, w, h);
  cairo_clip(ctx);
  if (a >= 1)
    cairo_paint(ctx);
  else
    cairo_paint_with_alpha(ctx, a);
  cairo_restore(ctx);
}
void plate(string n, double z = 1, double x = 0, double y = 0, double a = 1, double angle = 0) {
  Surf im = png("blender/plates/" + n + ".png");
  sprite(im, 960 + x, 540 + y, z * 1920. / cairo_image_surface_get_width(im), a, angle);
}
void beauty(string n, double p, double strength = 1) {
  plate(n, 1.055 + .13 * p, 80 * (.5 - p), 10 - 30 * p);
  shade(false, .77 * strength);
}
void field(int col = B) {
  static map<int, Surf> cache;
  if (!cache.count(col)) {
    auto tmp = ctx;
    Surf bg = cairo_image_surface_create(CAIRO_FORMAT_RGB24, width, height);
    ctx = cairo_create(bg);
    cairo_scale(ctx, scale, scale);
    rect(0, 0, 1920, 1080, 0x080e17);
    glow(1430, 360, 1060, col == B ? 0x194b73 : 0x694120, .53);
    for (int i = 0; i < 44; i++)
      for (int j = 0; j < 24; j++)
        circle(6 + 44 * i, 12 + 44 * j, 1.11, M, .14);
    cairo_destroy(ctx);
    ctx = tmp;
    cache[col] = bg;
  }
  cairo_save(ctx);
  cairo_identity_matrix(ctx);
  cairo_set_source_surface(ctx, cache[col], 0, 0);
  cairo_paint(ctx);
  cairo_restore(ctx);
}
void chapter(int i, string s, int c = A, double a = 1) {
  double x = 99, y = 99;
  rect(x, y - 18, 39, 3, c, a);
  label(num(i), x + 59, y + 1, 25, c, a, 2);
  label(s, x + 123, y, 24, W, a, 1);
}
void header(int i, string s, string main, int c = A) {
  chapter(i, s, c);
  label(main, 94, 227 + 24 * (1 - reveal), 71, W, alpha, 1, 0, 1680);
}
void strap(int i, string a, string b, string small, int col = A) {
  chapter(i, a, col, alpha);
  double y = 789 + (1 - reveal) * 46;
  rect(100, y - 109, 95 * reveal, 5, col, alpha);
  label(b, 94, y, 81, W, alpha, 1, 0, 1720);
  label(small, 100, y + 60, 36, W, alpha);
}
void puck(double x, double y, int c, double k = 1) {
  glow(x, y, 51 * k, c, .48);
  circle(x, y, 9 * k, c);
  circle(x, y, 4 * k, W);
}
void trace(Point a, Point b, int c, double q, double speed = 1, double w = 3) {
  line(a.x, a.y, b.x, b.y, c, w, .62);
  q = fmod(100 + q * speed, 1.);
  puck(mix(a.x, b.x, q), mix(a.y, b.y, q), c, .88);
}
void panel(double x, double y, double w, double h, double a = 1) {
  rect(x, y, w, h, M, a * .21, 26);
  rect(x + 1.8, y + 1.8, w - 3.6, h - 3.6, 0x0c1520, .958 * a, 25);
}
void flow(vector<Point> p, double v, int c, int count = 4) {
  poly(p, c, .72, 4);
  vector<double> ds = {0};
  for (int i = 1; i < p.size(); i++)
    ds.push_back(ds.back() + hypot(p[i].x - p[i - 1].x, p[i].y - p[i - 1].y));
  for (int j = 0; j < count; j++) {
    double d = fmod(100 + v + j * 1. / count, 1.) * ds.back();
    int i = upper_bound(ds.begin(), ds.end(), d) - ds.begin();
    double a = (d - ds[i - 1]) / (ds[i] - ds[i - 1]);
    puck(mix(p[i - 1].x, p[i].x, a), mix(p[i - 1].y, p[i].y, a), c);
  }
}
void iconPV(double x, double y, double w, double h, int col = A) {
  rect(x - 3, y - 3, w + 6, h + 6, M, 1, 4);
  rect(x, y, w, h, 0x123156);
  for (int i = 1; i < 6; i++)
    line(x + w * i / 6, y, x + w * i / 6, y + h, 0x9fbedd, 1, .7);
  for (int i = 1; i < 10; i++)
    line(x, y + h * i / 10, x + w, y + h * i / 10, 0x9fbedd, 1, .72);
  rect(x, y + h - 4, w, 4, col);
}
void dashboard() {
  plate("aerial", 1.23 - .11 * u, 85 - 116 * u, 77 - 23 * u);
  shade(true, .45);
  double dx = 100 - (1 - reveal) * 740;
  cairo_save(ctx);
  cairo_translate(ctx, dx, 94);
  panel(0, 0, 686, 758);
  circle(52, 52, 8, A);
  label("LADANG SOLAR    /    SIMULASI", 81, 61, 23, M, 1, 1);
  label("14:00", 632, 61, 24, W, 1, 2, 2);
  label("Kapasiti terpasang", 46, 132, 30, M);
  label("49,60 MWp", 40, 229, 88, W, 1, 1);
  label("80 000 modul   ×   620 Wp", 47, 281, 33, A);
  line(46, 320, 636, 320, W, 1, .24);
  label("Kuasa AC", 46, 375, 27, M);
  label("Tenaga hari ini", 345, 375, 27, M);
  label(fmt(32.6 * rest(t / 1.6)) + " MW", 46, 435, 47, W, 1, 1);
  label("151,3 MWh", 345, 435, 47, W, 1, 1);
  for (int j = 0; j < 4; j++)
    line(47, 484 + 42 * j, 634, 484 + 42 * j, M, 1, .18);
  vector<Point> curve;
  double q = rest(t / 2.4);
  for (int j = 0; j <= int(300 * q); j++) {
    double s = j / 300.;
    curve.push_back({47 + 587 * s, 612 - 116 * pow(sin(s * pi * .6), 1.65)});
  }
  auto last = curve.back();
  auto sh = curve;
  sh.push_back({last.x, 612});
  sh.push_back({47, 612});
  poly(sh, A, .115);
  poly(curve, A, 1, 4);
  puck(last.x, last.y, A);
  label("07:00", 46, 651, 23, M, 1, 2);
  label("14:00", 634, 651, 23, M, 1, 2, 2);
  label("820 W/m²", 46, 719, 31, W, 1, 1);
  label("Suhu modul   48 °C", 635, 719, 29, W, 1, 0, 2);
  cairo_restore(ctx);
}
