#include <bits/stdc++.h>
#include <cairo/cairo.h>
extern "C" {
#include <libswscale/swscale.h>
}
using namespace std;
#ifndef WIDTH
#define WIDTH 960
#endif
constexpr int W = WIDTH, H = W * 9 / 16;
constexpr float S = W / 960.f, PI = M_PI;
float T, u, v;
int shot, F;
int cuts[] = {0,   8,   17,  25,  35,  46,  55,  65,  76,  85,  94,  103, 115, 125, 136, 145, 154,
              166, 175, 185, 196, 205, 215, 226, 235, 244, 253, 260, 268, 277, 285, 291, 297, 300};
inline float sat(float a) { return min(1.f, max(0.f, a)); }
inline float sq(float a) { return a * a; }
inline float ss(float a, float b, float x) {
  x = sat((x - a) / (b - a));
  return x * x * (3 - 2 * x);
}
inline float sm(float a, float b) { return ss(a, b, T); }
inline float win(float a, float b, float f = .45) { return sm(a, a + f) * sm(b, b - f); }
inline float frac(float x) { return x - floorf(x); }
inline float r(int i) {
  unsigned x = (unsigned)i * 0x9e3779b9;
  x = (x ^ (x >> 16)) * 0x85ebca6b;
  x = (x ^ (x >> 13)) * 0xc2b2ae35;
  return (x ^ (x >> 16)) * 2.3283064e-10f;
}
struct V {
  float x = 0, y = 0, z = 0;
  V operator+(V p) const { return {x + p.x, y + p.y, z + p.z}; }
  V operator-(V p) const { return {x - p.x, y - p.y, z - p.z}; }
  V operator*(V p) const { return {x * p.x, y * p.y, z * p.z}; }
  V operator*(float b) const { return {x * b, y * b, z * b}; }
  V &operator+=(V p) { return *this = *this + p; }
  float dot(V b) { return x * b.x + y * b.y + z * b.z; }
  V norm() { return *this * (1.f / sqrtf(dot(*this) + 1e-12f)); }
};
V white{255, 255, 255}, cold{133, 222, 255}, black{}, gold{255, 177, 84};
template <class A> inline A mix(A a, A b, float x) { return a + (b - a) * x; }
inline void rot(float &x, float &y, float a) {
  float c = cosf(a), s = sinf(a), w = x * c - y * s;
  y = x * s + y * c;
  x = w;
}
float noise[512 * 512], detail[1024 * 1024];
inline float ns(int x, int y) { return noise[(y & 511) * 512 + (x & 511)]; }
float nt(float x, float y) {
  int a = floorf(x), b = floorf(y);
  x -= a;
  y -= b;
  x = x * x * (3 - 2 * x);
  y = y * y * (3 - 2 * y);
  return mix(mix(ns(a, b), ns(a + 1, b), x), mix(ns(a, b + 1), ns(a + 1, b + 1), x), y);
}
float fb(float x, float y, int n = 6) {
  float o = 0, f = .5;
  while (n--) {
    o += nt(x, y) * f;
    float b = x * 1.73 - y * 1.12;
    y = x * 1.12 + y * 1.73;
    x = b;
    f *= .51;
  }
  return o;
}
inline float tex(float x, float y) {
  return detail[((int(y) + 8192) & 1023) * 1024 + ((int(x) + 8192) & 1023)];
}
V img[H * W];
float depth[H * W];
uint32_t rgb[H * W], full[1920 * 1080];
struct P {
  float x, y, z;
  V c;
};
void tri(P a, P b, P c, float alpha = 1, int mat = 0) {
  float bx = b.x - a.x, by = b.y - a.y, cx = c.x - a.x, cy = c.y - a.y, den = bx * cy - cx * by;
  if (abs(den) < .015)
    return;
  int L = max(0, (int)ceilf(min({a.x, b.x, c.x}))), R = min(W - 1, (int)max({a.x, b.x, c.x})),
      Y = max(0, (int)ceilf(min({a.y, b.y, c.y}))), B = min(H - 1, (int)max({a.y, b.y, c.y}));
  if (R < L || B < Y)
    return;
  den = 1 / den;
  bx *= den;
  by *= den;
  cx *= den;
  cy *= den;
  for (int j = Y; j <= B; j++) {
    float q = (L - a.x) * cy - (j - a.y) * cx, h = bx * (j - a.y) - by * (L - a.x);
    for (int i = L; i <= R; i++, q += cy, h -= by) {
      if (q < -.00001 || h < -.00001 || h + q > 1.00001)
        continue;
      float z = a.z + (b.z - a.z) * q + (c.z - a.z) * h;
      int k = j * W + i;
      if (z < depth[k])
        continue;
      V col = a.c + (b.c - a.c) * q + (c.c - a.c) * h;
      if (mat == 40 || mat == 41 || mat == 60 || mat == 61 || mat == 70 || mat == 1 || mat == 71 ||
          mat == 85) {
        float f = tex(i * .87 + T * 3, j * .98) - .5, g = ns(i, j) - .5;
        if (mat == 40 || mat == 41) {
          col =
              col * (.82 + f * .94 + g * .2) +
              V{255, 180, 126} * (.19 * ss(.71, .96, ns(i / 2, j / 2) + f * .81) * sat(col.x / 92));
        } else
          col = col * (1 + (mat == 85 ? .58 : .17) * f + g * (mat == 85 ? .2 : .07));
      }
      if (alpha >= .999) {
        img[k] = col;
        depth[k] = z;
      } else
        img[k] = mix(img[k], col, alpha);
    }
  }
}
void glow(float X, float Y, float R, V col, float strength = 1, int ring = 0) {
  X *= S;
  Y *= S;
  R = max(.86f, R * S);
  int a = max(0, int(Y - R)), b = min(H - 1, int(Y + R)), l = max(0, int(X - R)),
      h = min(W - 1, int(X + R));
  float f = 1 / (R * R);
  for (int y = a; y <= b; y++)
    for (int x = l; x <= h; x++) {
      float t = (sq(x - X) + sq(y - Y)) * f;
      if (t < 1)
        img[y * W + x] +=
            col * (strength * (ring ? ss(.2, .78, t) * ss(1, .76, t) : sq(1 - t) / (1 + 5 * t)));
    }
}
struct Vert {
  V p, n;
  float m;
};
struct Mesh {
  vector<Vert> pts;
  vector<int> idx;
};
map<string, Mesh> library;
Mesh &mesh(string s) {
  auto &m = library[s];
  if (m.pts.empty()) {
    ifstream in("work/" + s + ".mesh", ios::binary);
    int n = 0, k = 0;
    in.read((char *)&n, 4);
    in.read((char *)&k, 4);
    m.pts.resize(n);
    m.idx.resize(k);
    in.read((char *)m.pts.data(), 28 * n);
    in.read((char *)m.idx.data(), 4 * k);
    if (!in)
      throw runtime_error(s);
  }
  return m;
}
struct Pose {
  float x, y, size, yaw = 0, pitch = 0, roll = 0, dist = 0, focal = 820;
  V turn(V p) const {
    rot(p.z, p.x, yaw);
    rot(p.y, p.z, pitch);
    rot(p.x, p.y, roll);
    return p;
  }
  V project(V p) const {
    p = turn(p) * size;
    float k = focal / max(100.f, focal - p.z);
    return {x + p.x * k, y - p.y * k, dist + p.z};
  }
};
float lamp = 1, lampr = 1, match = 0, crush = 0;
V shade(V p, V n, int m, float g) {
  if (n.z < 0)
    n = n * (-1);
  bool surface = T < 21.7, lit = surface || T < 55;
  float l = sat(n.y * .82 - n.x * .46 + n.z * .32), rim = sq(1 - n.z), b = sat(.54 + .47 * n.y),
        shine = sat(-n.x * .32 + n.y * .65 + n.z * .69);
  shine *= shine;
  shine *= shine;
  shine *= shine;
  float spec = shine * shine * shine;
  V light = surface ? V{255, 188, 110} : V{165, 222, 255},
    a = V{.15f, .21f, .26f} + V{.39f, .5f, .58f} * b + light * (.0018 * l);
  if (m <= 14) {
    if (m == 1) {
      V albedo = p.y > .467 ? V{247, 85, 14} : V{204, 215, 218};
      if (abs(p.y - .461) < .013 || abs(p.z - .75) < .014 || abs(p.z + .545) < .013)
        albedo = albedo * .57;
      if (!surface)
        albedo = albedo * V{.48f + .38f * sm(55, 40), .855f, 1};
      return (albedo * a * (.77 + .23 * ss(-.85, .43, p.y)) + light * (spec * .48 + rim * .41)) * g;
    }
    if (m == 7 || m == 8)
      return mix(V{34, 57, 67}, V{255, 245, 208}, m == 7 ? lamp : lampr);
    if (m == 12)
      return {255, 32, 22};
    if (m == 13)
      return {17, 242, 238};
    if (m == 14)
      return gold;
    if (m == 5) {
      float h = sat(.5 + n.y * 9);
      return (mix(V{5, 11, 21}, surface ? V{23, 42, 61} : V{18, 49, 62}, h) +
              light * (rim * .67 + spec * .8 +
                       (surface ? .32 : .14) * ss(.085, 0, abs(n.y - .012)) *
                           (.37 + .63 * ss(.4, -.1, n.x)))) *
             g;
    }
    if (m == 4 || m == 10 || m == 11)
      return (V{10, 19, 26} * (.4 + l) + light * (.23 * spec + .11 * rim)) * g;
    return (V{49, 62, 71} * (.32 + .85 * b) +
            light * (.57 * spec + .38 * rim + .37 * ss(.17, 0, abs(.28 - n.y))) +
            V{34, 58, 76} * sq(n.y)) *
           (m == 6 ? 1.5 : 1) * g;
  }
  if (m < 30)
    return m == 23
               ? gold
               : mix(m == 21 ? V{25, 34, 43} : V{105, 106, 104}, V{182, 150, 124}, .21 + .15 * l);
  if (m <= 33) {
    if (m == 33)
      return mix(V{35, 52, 75}, cold, match);
    float q = sat(1 - abs(n.y - .165) * 1.6);
    return (V{10, 42, 63} + V{92, 159, 173} * (l * .78 + .51 * rim) +
            V{208, 218, 219} * (.62 * q * q + 1.1 * spec)) *
           (m == 31 ? .59 : (m == 32 ? .57 : 1.)) * g;
  }
  if (m == 43)
    return V{4, 12, 19} + V{53, 119, 154} * (rim + .28 * b * b) + cold * (1.22 * spec);
  if (m == 42)
    return V{38, 23, 20} + V{122, 71, 48} * l + cold * spec;
  if (m == 44)
    return V{202, 134, 107} * (.34 + .76 * l) + cold * spec;
  if (m <= 41)
    return (V{78, 23, 16} * (.36 + .6 * b) + V{114, 47, 38} * l +
            light * (.76 * spec + .19 * shine + .29 * rim)) *
           (.72 + .28 * nt(p.x * 23, p.y * 43));
  if (m <= 53)
    return (m == 53   ? V{153, 95, 248}
            : m == 51 ? V{137, 228, 255}
                      : V{31, 182, 255}) *
           (.58 + .6 * rim + .32 * l + .24 * sinf(T * 2 + p.y * 6) + spec);
  if (m <= 63)
    return V{234, 168, 115} * ((m == 60 ? .48 : .38) + .49 * l) +
           V{131, 196, 217} * (rim + .18 + spec);
  if (m == 70)
    return V{232, 228, 211} * (.58 + .32 * l) + cold * (.13 * rim + .06);
  if (m == 71)
    return V{56, 77, 93} + V{102, 163, 187} * (rim + sq(n.x) + .71 * l) +
           light * (spec + .46 * sq(sinf(9 * n.x)));
  if (m == 72)
    return V{68, 77, 83} * (.78 + .22 * l);
  return (m == 81   ? V{73, 151, 58}
          : m == 82 ? V{185, 235, 123}
                    : V{153, 186, 47}) *
             (.56 + .53 * l) +
         cold * (spec + rim);
}
vector<P> points;
void draw(string name, Pose o, float opacity = 1, float bright = 1, float phase = 0) {
  auto &m = mesh(name);
  points.resize(m.pts.size());
  int i = 0;
  for (auto e : m.pts) {
    auto [p, n, id] = e;
    int a = id;
    if (a == 10 || a == 11) {
      float d = (a == 10 ? .99 : -.99);
      p.x -= d;
      p.y += .14;
      rot(p.x, p.y, T * 14);
      rot(n.x, n.y, T * 14);
      p.x += d;
      p.y -= .14;
    }
    if (a == 30 || a == 31 || a == 32 || a == 33) {
      float f = sq(max(0.f, p.x + .38f));
      p.z += .137 * f * sinf(T * 6 + phase - 3 * p.x);
      p.y += .021 * f * sinf(phase + T * 6);
    }
    if (a == 40 || a == 44) {
      float h = max(0.f, -p.x - .43f);
      p.y += h * (.141 * sinf(T * 1.7 - h * 2.13 + p.z * 3) + .07 * sinf(3 * p.z + T));
      p.z += .16 * h * sinf(T * 1.52 - h * 2.44 + p.y);
      p.x += .022 * h * sinf(4 * p.y + T);
    }
    if (a >= 50 && a <= 53) {
      float f = sinf(T * 2.6 + phase), h = max(0.f, -p.y);
      p.x *= 1 + f * .136;
      p.z *= 1 + f * .136;
      p.y *= 1 - f * .142;
      p.x += h * .169 * sinf(T * 2.42 + phase - h * 3 + p.z);
      p.z += h * .13 * cosf(T * 2 - h * 2.5 + p.x);
    }
    if (a == 62 || a == 63) {
      if (a == 62) {
        p.x += .16 * max(.0f, -p.y) * sinf(p.x * 7 + T * 7);
        p.y += .057 * sinf(p.x * 6 + T * 7);
      } else
        p.y += .175 * (p.x + 1.23) * sinf(T * 3 + p.x * 2 + p.z * 5);
    }
    if (a == 71 || ((a == 3) && crush > 0)) {
      float h = crush * ss(.69, .06, abs(p.y));
      float f = sinf(p.y * 22 + atan2f(p.x, p.z) * 3);
      p.x *= 1 - h * (.62 + .31 * f);
      p.z *= 1 - h * (.48 + .29 * f);
      p.y *= 1 - .41 * crush;
      p.x += h * .18;
      n.x += h * f * 1.4;
      n.y += h * cosf(p.y * 22);
      n = n.norm();
    }
    V q = o.project(p), nn = o.turn(n);
    points[i++] = {q.x * S, q.y * S, q.z,
                   shade(p, nn, a, bright) *
                       ((a > 14 && a != 30 && a != 31 && a != 32) ? bright : 1)};
  }
  for (int j = 0; j < (int)m.idx.size(); j += 3) {
    int k = m.idx[j];
    int a = m.pts[k].m;
    float f = a == 50   ? .23
              : a == 51 ? .57
              : a == 52 ? .48
              : a == 53 ? .48
              : a == 81 ? .45
              : a == 83 ? .69
                        : 1;
    tri(points[k], points[m.idx[j + 1]], points[m.idx[j + 2]], f * opacity, a);
  }
}
