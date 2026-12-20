import React from "react";
import { cubicBezier, spring } from "motion";
import { C } from "../config/film";
export type View = { f: number; v: boolean; w: number; h: number };
export const clamp = (x: number) => Math.max(0, Math.min(1, x)),
  mix = (a: number, b: number, u: number) => a + (b - a) * u;
export const fast = cubicBezier(0.16, 1, 0.3, 1),
  smooth = cubicBezier(0.65, 0, 0.35, 1),
  out = cubicBezier(0.22, 1, 0.36, 1);
export const p = (f: number, a: number, b: number, e = out) =>
  e(clamp((f - a) / (b - a)));
export const s = (f: number, a: number, b: number) => p(f, a, b, smooth);
export function settle(f: number, a: number) {
  return spring({
    keyframes: [0, 1],
    stiffness: 265,
    damping: 26,
    mass: 0.85,
  }).next((Math.max(0, f - a) * 1000) / 60).value as number;
}
export const abs = (
  x: number,
  y: number,
  width?: number,
  height?: number,
): React.CSSProperties => ({
  position: "absolute",
  left: x,
  top: y,
  width,
  height,
});
export const center = (
  x: number,
  y: number,
  width: number,
  height: number,
  scale = 1,
  rot = 0,
): React.CSSProperties => ({
  ...abs(x - width / 2, y - height / 2, width, height),
  transform: "scale(" + scale + ") rotate(" + rot + "deg)",
});
export const shadow =
  "0 38px 80px -32px #36231736,0 8px 22px -10px #21314c1a,0 0 0 1px #26365b0d";
export function Words({
  t,
  f,
  at = 0,
  size = 88,
  color = C.ink,
  align = "center",
  track = -0.061,
}: {
  t: string;
  f: number;
  at?: number;
  size?: number;
  color?: string;
  align?: "center" | "left";
  track?: number;
}) {
  return (
    <div
      style={{
        textAlign: align,
        fontSize: size,
        fontWeight: 650,
        letterSpacing: track + "em",
        lineHeight: 1.14,
        whiteSpace: "nowrap",
        color,
        overflow: "hidden",
        padding: "0 .07em .07em",
        margin: "0 -.07em -.07em",
      }}
    >
      {t.split(" ").map((a, i) => {
        let r = p(f, at + i * 4, at + 34 + i * 4, fast);
        return (
          <React.Fragment key={i}>
            {i ? " " : null}
            <span
              style={{
                display: "inline-block",
                transform:
                  "translateY(" +
                  (1 - r) * 112 +
                  "%) rotate(" +
                  (1 - r) * 5 +
                  "deg)",
                opacity: clamp(r * 4),
              }}
            >
              {a}
            </span>
          </React.Fragment>
        );
      })}
    </div>
  );
}
export function Cursor({
  x,
  y,
  f,
  click,
  show = 1,
}: {
  x: number;
  y: number;
  f: number;
  click: number;
  show?: number;
}) {
  const r = p(f, click, click + 32),
    k = s(f, click - 8, click) - p(f, click, click + 18);
  return (
    <div
      style={{
        ...abs(x, y, 90, 98),
        opacity: show,
        transformOrigin: "0 0",
        transform: "scale(" + (1 - k * 0.22) + ")",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          ...center(0, 0, 150, 150, r),
          border: "5px solid " + C.red,
          borderRadius: "50%",
          opacity: 1 - r,
        }}
      />
      <svg
        width="86"
        height="98"
        viewBox="-9 -9 86 98"
        style={{ filter: "drop-shadow(1px 6px 6px #19254038)" }}
      >
        <path
          d="M0 5Q-1 -2 6 2L61 37Q67 42 60 44L36 48 24 70Q20 78 17 70Z"
          fill={C.ink}
          stroke="white"
          strokeWidth="5"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
}
export function World({ f, w, h }: View) {
  const z = (2 * Math.PI * f) / 900;
  return (
    <div
      style={{
        ...abs(0, 0, w, h),
        background:
          "radial-gradient(ellipse 65% 68% at " +
          (77 + 5 * Math.sin(z)) +
          "% 102%, #ffd9bba6, transparent),radial-gradient(ellipse 50% 74% at 2% 6%, #ffede3, transparent),linear-gradient(160deg," +
          C.sky.join(",") +
          ")",
      }}
    />
  );
}
export function Sun({
  x,
  y,
  d,
  alpha = 1,
}: {
  x: number;
  y: number;
  d: number;
  alpha?: number;
}) {
  return (
    <div
      style={{
        ...center(x, y, d, d),
        borderRadius: "50%",
        background: "linear-gradient(170deg," + C.sun.join(",") + ")",
        opacity: alpha,
        boxShadow: "0 0 " + d * 0.21 + "px #ffad4c55",
      }}
    />
  );
}
