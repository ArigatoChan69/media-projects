import React from "react";
import { Img, staticFile } from "remotion";
import { C, copy } from "../config/film";
import {
  abs,
  center,
  Words,
  p,
  s,
  settle,
  Sun,
  View,
} from "../components/move";
export function Mark({
  f,
  x,
  y,
  d,
}: {
  f: number;
  x: number;
  y: number;
  d: number;
}) {
  const a = p(f, 0, 73),
    b = p(f, 14, 62),
    c = p(f, 27, 77),
    sweep = s(f, 61, 108);
  const src = staticFile("brand/Logo1.png");
  const layer = (style: React.CSSProperties) => (
    <Img src={src} style={{ ...abs(0, 0, d, d), ...style }} />
  );
  return (
    <div
      style={{ ...center(x, y, d, d, 0.82 + 0.18 * a), opacity: p(f, 0, 15) }}
    >
      {f >= 78 ? (
        layer({})
      ) : (
        <>
          <svg width="0" height="0">
            <defs>
              <filter id="globe" colorInterpolationFilters="sRGB">
                <feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 6 0 1 -4" />
                <feComposite in2="SourceGraphic" operator="in" />
              </filter>
            </defs>
          </svg>
          {layer({
            filter: "url(#globe)",
            transform: "rotate(" + -68 * (1 - a) + "deg)",
            opacity: 1 - c,
          })}
          {layer({
            clipPath: "circle(" + c * 101 + "% at 85% 40%)",
            opacity: p(f, 22, 42),
          })}
        </>
      )}
      {sweep > 0 && sweep < 1 && (
        <div
          style={{
            ...abs(0, 0, d, d),
            maskImage: 'url("' + staticFile("brand/Logo1.png") + '")',
            maskSize: "contain",
            background:
              "linear-gradient(112deg,transparent " +
              (sweep * 150 - 42) +
              "%,#ffffff96 " +
              (sweep * 150 - 25) +
              "%,transparent " +
              (sweep * 150 - 11) +
              "%)",
          }}
        />
      )}
    </div>
  );
}
export const Whats = () => (
  <svg viewBox="0 0 32 32" width="48" height="48" fill={C.green}>
    <path d="M16 1a14.7 14.7 0 0 0-12.8 22L1 31l8.1-2.1A14.8 14.8 0 1 0 16 1Zm0 2.6a12.2 12.2 0 1 1-6.5 22.5l-4.8 1.3 1.3-4.8A12.2 12.2 0 0 1 16 3.6Zm-4.9 5c-1 0-2.6 2-2.6 4 0 3.6 5.5 10 11.4 10.6 2.7.3 4.1-1.7 4.1-3.4 0-.6-3.9-2.4-4.3-2.3-.5.1-1.6 2.1-2 2-2.3-.9-4.1-2.6-5.2-4.6-.3-.6 1.6-1.7 1.5-2.5L12.5 9c-.2-.5-1-.4-1.4-.4Z" />
  </svg>
);
export function Brand({
  f,
  v,
  w,
  h,
  end = false,
  solo = false,
  alpha = false,
}: View & { end?: boolean; solo?: boolean; alpha?: boolean }) {
  const x = v ? 515 : w / 2,
    t = f - (end ? 2396 : 720),
    exit =
      solo || end
        ? 0
        : Math.pow(Math.min(1, Math.max(0, (t - 200) / 40)), 2.25),
    y = end ? (v ? 574 : 345) : h / 2 + (solo ? 0 : 42),
    d = solo ? 660 : end ? (v ? 412 : 388) : v ? 634 : 566;
  return (
    <>
      {!alpha && (
        <div
          style={{
            ...abs(0, 0, w, h),
            background:
              "radial-gradient(ellipse at 50% " +
              (105 - p(t, 0, 137) * 47) +
              "%,#fff 5%,#fffdf9 50%,#ffeadc 110%)",
          }}
        />
      )}
      {!solo && !end && (
        <div style={{ ...abs(0, v ? 494 : 115, w), opacity: 1 - exit }}>
          <Words
            t={copy.intro}
            size={v ? 56 : 55}
            f={t}
            at={-5}
            color={C.gray}
            track={-0.044}
          />
        </div>
      )}
      <div style={{ opacity: 1 - s(exit, 0.04, 0.69) }}>
        <Mark f={t - (end ? -17 : solo ? 0 : 25)} x={x} y={y} d={d} />
      </div>
      {end && (
        <>
          <div style={abs(x - 500, v ? 843 : 571, 1000)}>
            <Words
              t={copy.motto}
              f={t}
              at={40}
              size={v ? 51 : 55}
              track={0.006}
            />
          </div>
          <div style={abs(x - 500, v ? 977 : 665, 1000)}>
            {(v
              ? ["Mulakan perjalanan solar", "anda hari ini."]
              : [copy.cta]
            ).map((a, i) => (
              <Words
                key={i}
                t={a}
                f={t}
                at={66 + i * 8}
                size={v ? 57 : 46}
                color={C.gray}
                track={-0.042}
              />
            ))}
          </div>
          <div
            style={{
              ...abs(
                x - 500,
                (v ? 1206 : 793) + 55 * (1 - p(t, 84, 126)),
                1000,
              ),
              opacity: p(t, 84, 113),
              display: "flex",
              flexDirection: v ? "column" : "row",
              gap: v ? 43 : 65,
              alignItems: "center",
              justifyContent: "center",
              letterSpacing: "-.04em",
              fontSize: v ? 51 : 42,
              fontWeight: 625,
              whiteSpace: "nowrap",
            }}
          >
            <div
              style={{
                background: C.ink,
                padding: "20px 44px",
                borderRadius: 90,
                color: "white",
              }}
            >
              {copy.site}
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 17 }}>
              <Whats />
              {copy.phone}
            </div>
          </div>
        </>
      )}
      {exit > 0 && (
        <Sun
          x={x + 0.35 * d}
          y={y - 0.1 * d}
          d={exit * 3052 + 28}
          alpha={p(exit, 0, 0.05)}
        />
      )}
    </>
  );
}
