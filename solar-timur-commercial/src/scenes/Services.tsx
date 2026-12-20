import { Mark } from "./Brand";
import React from "react";
import { C, copy } from "../config/film";
import {
  View,
  abs,
  center,
  p,
  s,
  mix,
  shadow,
  Words,
  settle,
} from "../components/move";
import { savePose } from "./Savings";
function Illustration({ f, i }: { f: number; i: number }) {
  const u = p(f, 0, 60),
    l = s(f, 28, 107),
    r = p(f, 49, 121),
    slide = 24 * (1 - u);
  const path = (d: string, color = C.navy, amt = u, width = 6) => (
    <path
      d={d}
      stroke={color}
      strokeWidth={width}
      pathLength="1"
      strokeDasharray="1"
      strokeDashoffset={1 - amt}
    />
  );
  return (
    <svg
      width="270"
      height="222"
      viewBox="0 0 270 222"
      fill="none"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <defs>
        <linearGradient id="warm" x1=".2" y1="0" x2=".7" y2="1">
          <stop stopColor="#ffce69" />
          <stop offset="1" stopColor={C.red} />
        </linearGradient>
      </defs>
      <circle cx={i === 0 ? 101 : 167} cy="87" r={52 * u} fill="url(#warm)" />
      {i === 0 ? (
        <g transform={"translate(0 " + slide + ")"}>
          <path
            d="M46 102 123 45 203 103V183H46Z"
            fill="white"
            stroke={C.navy}
            strokeWidth="6"
          />
          {path("M28 115 123 44 216 114M35 183H218")}
          {[0, 1, 2, 3].map((j) => (
            <rect
              key={j}
              x={70 + j * 30}
              y={163 - (32 + j * 14) * p(f, 14 + j * 5, 49 + j * 5)}
              width="18"
              height={(32 + j * 14) * p(f, 14 + j * 5, 49 + j * 5)}
              rx="4"
              fill={j === 3 ? C.red : C.navy}
            />
          ))}
          <g
            transform={
              "translate(" + (71 + 86 * l) + " " + (131 - 22 * l) + ")"
            }
            opacity={u}
          >
            <path d="M37 36 87 85" stroke={C.navy} strokeWidth="15" />
            <circle r="58" fill="#ffffff66" stroke={C.navy} strokeWidth="9" />
            <path d="M-35 -4Q-31 -27 -9 -33" stroke="#ff6631" strokeWidth="6" />
          </g>
        </g>
      ) : i === 1 ? (
        <g>
          <g stroke="#bbc3ce" strokeWidth="2" opacity={u}>
            {[35, 85, 135, 185, 235].map((n) => (
              <path
                key={n}
                d={"M" + n + " 46V190 M25 " + (n * 0.6 + 37) + "H245"}
                strokeDasharray="5 6"
              />
            ))}
          </g>
          <g transform="translate(68 62) skewX(-14)">
            <rect width="162" height="108" rx="6" fill="#fff" opacity={u} />
            {path("M0 0H162V108H0Z")}
            {path("M54 0V108M108 0V108M0 54H162", C.navy, l, 4)}
            {path(
              "M0 -18H162M0 -25V-11M162 -25V-11M-18 0V108M-25 0H-11M-25 108H-11",
              C.alert,
              r,
              4,
            )}
          </g>
          {path("M153 184 211 80 227 89 169 193 145 208Z", C.navy, r, 5)}
        </g>
      ) : i === 2 ? (
        <g>
          {path("M40 114H208 M61 158H229", C.navy, u, 9)}
          {path("M29 189 80 97H235M29 189H197L247 97", C.navy, u, 5)}
          {[0, 1, 2].map((n) => (
            <g
              key={n}
              transform={
                "translate(" +
                (79 + 51 * n) +
                " " +
                (92 - 56 * (1 - settle(f, 20 + 11 * n))) +
                ") skewX(-25)"
              }
              opacity={p(f, n * 8, n * 8 + 35)}
            >
              <rect
                x="0"
                y="0"
                width="48"
                height="87"
                rx="2"
                fill={C.navy}
                stroke="#fff"
                strokeWidth="3"
              />
              <path
                d="M16 0V87M32 0V87M0 22H48M0 44H48M0 66H48"
                stroke="#a6c9e2"
                strokeWidth="1.8"
              />
            </g>
          ))}
        </g>
      ) : (
        <g>
          <g transform={"translate(115 112) rotate(" + (-38 + 38 * l) + ")"}>
            <path
              d="M0 -82 67 -54V-4Q65 47 0 82Q-65 47 -67 -4V-54Z"
              fill="white"
              stroke={C.navy}
              strokeWidth="7"
            />
            {path("M-29 -2 -8 22 36 -27", C.green, l, 10)}
          </g>
          <g
            transform={
              "translate(197 154) rotate(" +
              (-28 + 38 * r) +
              ") scale(" +
              u +
              ")"
            }
          >
            <circle r="45" fill="#fff" stroke={C.navy} strokeWidth="6" />
            <path
              d="M-13 -27Q-27 -15 -11 0V25Q0 36 11 25V0Q27 -15 13 -27V-12H-13Z"
              fill={C.navy}
            />
          </g>
        </g>
      )}
    </svg>
  );
}
export function Services({ f, v, w, h }: View) {
  const b = savePose(v),
    cx = v ? 512 : w / 2,
    t = f - 2100,
    finish = s(t, 245, 300);
  return (
    <>
      <div
        style={{
          ...abs(0, 0, w, h),
          opacity: s(t, 254, 300),
          background:
            "radial-gradient(ellipse at 50% 105%,#fff 5%,#fffdf9 50%,#ffeadc 110%)",
        }}
      />
      <div
        style={{
          ...abs(v ? 50 : 0, (v ? 195 : 132) - finish * 90, v ? 916 : w),
          opacity: 1 - s(t, 235, 274),
        }}
      >
        {(v ? ["Mengapa", "Solar Timur?"] : ["Mengapa Solar Timur?"]).map(
          (a, i) => (
            <Words
              key={i}
              t={a}
              f={t}
              at={9 + i * 6}
              size={v ? 87 : 98}
              color={i ? C.alert : C.ink}
            />
          ),
        )}
      </div>
      {copy.services.map((name, i) => {
        const open = s(t, [0, 5, 10, 13][i], 56 + i * 3),
          close = s(t, 243 + 3 * i, 293 + i * 2),
          a =
            p(t, 39 + i * 5, 67 + i * 5) * (1 - s(t, 250 + i * 2, 281 + i * 2));
        const x0 = b.x + ((i - 1.5) * b.width) / 4,
          tx = cx + (v ? (i % 2) - 0.5 : i - 1.5) * (v ? 454 : 434),
          ty = v ? 750 + Math.floor(i / 2) * 484 : 592;
        const x = mix(mix(x0, tx, open), cx, close),
          y = mix(mix(b.y, ty, open), v ? 574 : 345, close);
        let width = mix(b.width / 4 + 0.8, v ? 428 : 400, open),
          height = mix(b.height, v ? 446 : 472, open);
        return (
          <div
            key={i}
            style={{
              ...center(
                x,
                y,
                width,
                height,
                1 - 0.89 * close,
                (1.5 - i) * 5 * Math.sin(open * Math.PI) +
                  close * (i - 1.5) * 27,
              ),
              boxShadow: open > 0.01 ? shadow : "none",
              overflow: "hidden",
              borderRadius: mix(3, 35, open),
              background:
                "rgb(" +
                [21, 31, 49].map((c) => mix(c, 255, open)).join(",") +
                ")",
              opacity: 1 - s(close, 0.73, 1),
            }}
          >
            <div style={{ opacity: a }}>
              <div
                style={{
                  ...abs(34, 29),
                  color: C.gray,
                  fontSize: 24,
                  fontWeight: 580,
                  letterSpacing: 1,
                }}
              >
                0{i + 1}
              </div>
              <div style={abs(width / 2 - 135, v ? 56 : 64)}>
                <Illustration i={i} f={t - 43 - i * 11} />
              </div>
              <div
                style={{
                  ...abs(0, v ? 300 : 315, width),
                  textAlign: "center",
                  fontWeight: 650,
                  fontSize: i === 3 ? 38 : 44,
                  letterSpacing: "-.048em",
                  lineHeight: 1.1,
                }}
              >
                {i === 3 ? (
                  <div style={{ marginTop: 21 }}>{name}</div>
                ) : (
                  <>
                    {name.split(" ").slice(0, -1).join(" ")}
                    <br />
                    {name.split(" ").at(-1)}
                  </>
                )}
              </div>
            </div>
          </div>
        );
      })}
      {t >= 279 && (
        <Mark
          f={t - 279}
          x={v ? 515 : w / 2}
          y={v ? 574 : 345}
          d={v ? 412 : 388}
        />
      )}
    </>
  );
}
