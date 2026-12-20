#include "draw.h"
extern "C" {
#include <libswscale/swscale.h>
}
#include "engineering.h"
#include "network.h"
#include "origin.h"
void film() {
  if (shot == "dashboard")
    dashboard();
  else if (clockTime < 105)
    origin();
  else if (clockTime < 165)
    engineering();
  else
    network();
  // optical bridges at the boundaries between scales
  for (double cut : {11., 15., 30., 40., 63., 75., 86., 105., 135., 165., 195., 225., 255., 285., 296.}) {
    double q = (clockTime - cut) / .58;
    if (abs(q) >= 1)
      continue;
    int color = cut >= 135 && cut <= 255 ? B : A;
    double x = 960 + q * 1300;
    if (cut == 15 || cut == 30 || cut == 285)
      continue;
    double f = pow(1 - abs(q), 3);
    glow(x, 510, 1800, color, .9 * f);
    rect(0, 0, 1920, 1080, color, f * .13);
    if (cut == 40 || cut == 11 || cut == 296)
      rect(0, 0, 1920, 1080, 0xfff1cb, pow(1 - abs(q), 3));
  }
  if (clockTime < .65)
    rect(0, 0, 1920, 1080, 0x020507, 1 - sm(clockTime / .65));
  if (clockTime > 298.84)
    rect(0, 0, 1920, 1080, 0x030608, sm((clockTime - 298.84) / 1.18));
}
int main(int argc, char **argv) {
  if (argc < 4)
    return 1;
  int start = atoi(argv[1]), end = atoi(argv[2]);
  width = atoi(argv[3]);
  height = width * 9 / 16;
  scale = width / 1920.;
  target = cairo_image_surface_create(CAIRO_FORMAT_RGB24, width, height);
  ifstream data("data/motion.tsv");
  auto sw = sws_getContext(width, height, AV_PIX_FMT_BGRA, width, height, AV_PIX_FMT_YUV420P,
                           SWS_FAST_BILINEAR, nullptr, nullptr, nullptr);
  auto co = sws_getCoefficients(SWS_CS_ITU709);
  sws_setColorspaceDetails(sw, co, 1, co, 0, 0, 1 << 16, 1 << 16);
  int wh = width * height;
  vector<uint8_t> buffer(wh * 3 / 2);
  uint8_t *dst[] = {buffer.data(), buffer.data() + wh, buffer.data() + wh * 5 / 4, nullptr};
  const uint8_t *src[] = {cairo_image_surface_get_data(target), nullptr, nullptr, nullptr};
  int ins[] = {width * 4, 0, 0, 0}, outs[] = {width, width / 2, width / 2, 0};
  for (frame = 0; frame < end; frame++) {
    int f, l;
    if (!(data >> shot >> f >> l >> pathStep >> alpha >> reveal >> phase[0] >> phase[1] >> phase[2]))
      return 2;
    if (frame < start)
      continue;
    t = f / 60.;
    u = pathStep;
    clockTime = frame / 60.;
    ctx = cairo_create(target);
    cairo_scale(ctx, scale, scale);
    cairo_set_line_cap(ctx, CAIRO_LINE_CAP_ROUND);
    cairo_set_line_join(ctx, CAIRO_LINE_JOIN_ROUND);
    rect(0, 0, 1920, 1080, K);
    film();
    if (cairo_status(ctx))
      throw runtime_error(cairo_status_to_string(cairo_status(ctx)));
    cairo_destroy(ctx);
    cairo_surface_flush(target);
    if (argc > 4) {
      if (cairo_surface_write_to_png(target, argv[4]))
        return 3;
      break;
    }
    sws_scale(sw, src, ins, 0, height, dst, outs);
    if (fwrite(buffer.data(), 1, wh * 3 / 2, stdout) != wh * 3 / 2)
      return 4;
    if (frame % 300 == 0)
      cerr << "frame " << frame << " " << shot << "\n";
  }
}
