#include "core.h"
#include "water.h"
#include "science.h"
#include "scenes.h"
#include "titles.h"
int main(int argc, char **argv) {
  for (int i = 0; i < 512 * 512; i++)
    noise[i] = r(i);
  for (int i = 0; i < 1024 * 1024; i++)
    detail[i] = fb((i % 1024) * .039, (i / 1024) * .039);
  ifstream("work/map.rgb", ios::binary).read((char *)maptex, sizeof maptex);
  auto scaler =
      sws_getContext(W, H, AV_PIX_FMT_BGRA, 1920, 1080, AV_PIX_FMT_BGRA, SWS_BILINEAR, 0, 0, 0);
  auto conv = sws_getContext(1920, 1080, AV_PIX_FMT_BGRA, 1920, 1080, AV_PIX_FMT_YUV420P,
                             SWS_FAST_BILINEAR, 0, 0, 0);
  auto coeff = sws_getCoefficients(SWS_CS_ITU709);
  sws_setColorspaceDetails(conv, coeff, 1, coeff, 0, 0, 1 << 16, 1 << 16);
  static uint8_t yuv[3110400];
  uint8_t *planes[] = {yuv, yuv + 2073600, yuv + 2592000};
  int strides[] = {1920, 960, 960};
  uint8_t *src = (uint8_t *)rgb, *dst = (uint8_t *)full;
  int ls = W * 4, ds = 1920 * 4;
  auto surface = cairo_image_surface_create_for_data(dst, CAIRO_FORMAT_RGB24, 1920, 1080, 1920 * 4);
  cr = cairo_create(surface);
  init();
  int start = atoi(argv[1]), count = atoi(argv[2]), step = argc > 3 ? atoi(argv[3]) : 1;
  for (int frame = 0; frame < count; frame++) {
    F = start + step * frame;
    T = F / 60.f;
    shot = upper_bound(begin(cuts), end(cuts), T) - cuts;
    u = (T - cuts[shot - 1]) / (cuts[shot] - cuts[shot - 1]);
    v = ss(0, 1, u);
    scene();
    float fade = sm(.5, 1.74) * sm(297, 296.25) * (1 - win(289.18, 289.87, .34)) *
                 (1 - win(144.3, 145.65, .64));
    for (int j = 0; j < H; j++)
      for (int i = 0; i < W; i++) {
        int k = j * W + i;
        V c = img[k];
        float a = (1 - .26 * sq(sq(i * 1.f / W - .5) * 2.78 + sq(j * 1.f / H - .5) * 1.65)) * fade;
        float grain = (noise[(k + F * 18671) & 262143] - .5) * 3.1 * fade;
        auto pack = [&](float f) { return clamp(int(f * a + grain), 0, 255); };
        rgb[k] = (pack(c.x) << 16) | (pack(c.y) << 8) | pack(c.z);
      }
    sws_scale(scaler, &src, &ls, 0, H, &dst, &ds);
    cairo_surface_mark_dirty(surface);
    titles();
    cairo_surface_flush(surface);
    if (argc > 3 && step > 0) {
      cairo_surface_write_to_png(surface, ("work/p" + to_string(F) + ".png").c_str());
    } else {
      sws_scale(conv, &dst, &ds, 0, 1080, planes, strides);
      if (fwrite(yuv, 1, sizeof yuv, stdout) != sizeof yuv)
        return 1;
    }
  }
}
