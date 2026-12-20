import { Carry } from "../components/Carry";
import React from "react";
import { C, copy } from "../config/film";
import {
  View,
  Sun,
  Words,
  p,
  s,
  abs,
  center,
  mix,
  Cursor,
} from "../components/move";
import { Bill, billPose, barPose } from "./Bills";
import { Model, rig } from "../three/House";
export function Solar(a: View) {
  const { f, v, w, h } = a,
    { cx, cy, pt, tech, scale, cut } = rig(a),
    paper = billPose(v),
    fade = s(f, 480, 513),
    exit = s(f, 684, 716),
    enter = p(f, 960, 1001);
  const xx = v ? 731 : 1466,
    yy = v ? 717 : 286,
    disc = v ? 402 : 438,
    last = barPose(v, 5);
  const b = barPose(v, 0),
    match = s(f, 480, 568);
  const grid = (i: number) => {
    let m = i / 3,
      l = pt(-4.93, 3.31 + 2.15 * m, 3.8 * (1 - m)),
      r = pt(4.93, 3.31 + 2.15 * m, 3.8 * (1 - m));
    return (
      "M" +
      mix(b.x - 54 * paper.k, l[0], match) +
      " " +
      mix(b.y - i * 65 * paper.k, l[1], match) +
      "L" +
      mix(last.x + 54 * paper.k, r[0], match) +
      " " +
      mix(b.y - i * 65 * paper.k, r[1], match)
    );
  };
  return (
    <>
      {!tech && fade < 1 && (
        <div
          style={{
            ...center(
              paper.x,
              paper.y + fade * 208,
              764,
              922,
              paper.k * (1 - 0.16 * fade),
            ),
            opacity: 1 - fade,
          }}
        >
          <Bill f={f} />
        </div>
      )}
      {!tech && f < 589 && (
        <svg
          width={w}
          height={h}
          style={abs(0, 0)}
          opacity={1 - s(f, 548, 589)}
        >
          {[0, 1, 2, 3].map((i) => (
            <path
              key={i}
              d={grid(i)}
              fill="none"
              stroke={i ? "#b0b6bc" : "#975942"}
              opacity={i ? 0.68 : 1}
              strokeWidth={i ? 2 : 2 + match * 9}
            />
          ))}
        </svg>
      )}
      <Sun
        x={xx}
        y={yy + (tech ? 0 : 242 * (1 - p(f, 571, 640)))}
        d={disc}
        alpha={tech ? 1 - cut : p(f, 560, 591)}
      />
      <div style={{ opacity: 1 - s(f, 1348, 1378) }}>
        <Model {...a} />
      </div>
      {!tech && (
        <>
          <div style={abs(v ? 43 : 104, v ? 263 : 390, v ? 940 : 717)}>
            {copy.sun.map((line, i) => (
              <Words
                key={i}
                f={f}
                at={585 + i * 12}
                t={line}
                size={v ? 99 : 86}
                align={v ? "center" : "left"}
                color={i ? C.alert : C.ink}
              />
            ))}
          </div>
          <Cursor
            f={f}
            click={472}
            show={1 - s(f, 475, 496)}
            x={last.x - 7 + p(f, 480, 504) * 166}
            y={last.y - last.h * 0.56 + p(f, 480, 504) * 140}
          />
          {exit > 0 && (
            <>
              <Sun
                x={xx}
                y={yy}
                d={mix(disc, 4330, exit)}
                alpha={p(f, 684, 700)}
              />
              <div
                style={{
                  ...abs(0, 0, w, h),
                  background:
                    "radial-gradient(ellipse at 50% 105%,#fff 5%,#fffdf9 50%,#ffeadc 110%)",
                  clipPath:
                    "circle(" +
                    2110 * s(f, 695, 725) +
                    "px at " +
                    xx +
                    "px " +
                    yy +
                    "px)",
                }}
              />
            </>
          )}
        </>
      )}
      {tech && (
        <>
          <div style={{ opacity: 1 - s(f, 1348, 1378) }}>
            <Flow {...a} />
          </div>
          {f >= 1341 && <Carry {...a} />}
          {enter < 1 && (
            <Sun
              x={mix(w / 2 + 0.35 * (v ? 634 : 566), xx, enter)}
              y={mix(h / 2 + 42 - 0.1 * (v ? 634 : 566), yy, enter)}
              d={mix(3080, disc, enter)}
              alpha={1 - s(f, 982, 1001)}
            />
          )}
        </>
      )}
    </>
  );
}
type Pt = [number, number];
function Wire({
  a,
  b,
  bend = 0,
  col,
  t,
  f,
  w = 9,
  speed = 1,
}: {
  a: Pt;
  b: Pt;
  bend?: number;
  col: string;
  t: number;
  f: number;
  w?: number;
  speed?: number;
}) {
  const points = bend
      ? "M" + a + " H" + bend + " V" + b[1] + " H" + b[0]
      : "M" + a + " L" + b,
    len = bend
      ? Math.abs(bend - a[0]) + Math.abs(b[1] - a[1]) + Math.abs(b[0] - bend)
      : Math.hypot(a[0] - b[0], a[1] - b[1]);
  const k = p(f, t, t + 32);
  return (
    <g fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path
        d={points}
        stroke="white"
        opacity=".9"
        strokeWidth={w + 6}
        strokeDasharray={len}
        strokeDashoffset={len * (1 - k)}
      />
      <path
        d={points}
        stroke={col}
        strokeWidth={w}
        strokeDasharray={len}
        strokeDashoffset={len * (1 - k)}
      />
      <path
        d={points}
        opacity={s(k, 0.8, 1)}
        stroke="#fff"
        strokeWidth={w * 0.68}
        strokeDasharray="14 59"
        strokeDashoffset={-(f - t) * speed * 2.95}
      />
    </g>
  );
}
function Flow(a: View) {
  const { f, v, w, h } = a,
    { pt, cx, cy, cut, scale } = rig(a);
  const out = s(f, 1330, 1380),
    on = s(f, 1115, 1230),
    r = p(f, 992, 1040);
  const panels = pt(-2.91, 4.59, 2.06),
    inv: Pt = [v ? 188 : 386, v ? 1274 : 849],
    db: Pt = [v ? 528 : 973, inv[1]],
    grid: Pt = [v ? 861 : 1569, inv[1]];
  const bend = v ? 76 : 584;
  const feed = pt(-0.235, 0.67, 3.42),
    home = pt(-0.235, 1.96, 3.41);
  const text = [1000, 1124, 1232],
    white = "#ffffff",
    dc = "#ef6818",
    ac = "#007f76",
    imported = C.navy;
  const name = (
    x: number,
    y: number,
    t: string,
    at: number,
    color: string,
    sz = 30,
  ) => (
    <div
      style={{
        ...abs(x - 194, y, 388),
        textAlign: "center",
        fontSize: sz,
        fontWeight: 685,
        letterSpacing: "-.035em",
        color,
        opacity: p(f, at, at + 19),
        transform: "translateY(" + (1 - p(f, at, at + 30)) * 20 + "px)",
      }}
    >
      {t}
    </div>
  );
  const point = (xy: Pt, color: string, k: number) =>
    f < k ? null : (
      <g opacity={p(f, k, k + 10)}>
        <circle
          cx={xy[0]}
          cy={xy[1]}
          r="14"
          fill={white}
          stroke={color}
          strokeWidth={6}
        />
        <circle
          cx={xy[0]}
          cy={xy[1]}
          r={mix(15, 45, ((f - k) % 60) / 60)}
          stroke={color}
          strokeWidth={3}
          fill="none"
          opacity={1 - ((f - k) % 60) / 60}
        />
      </g>
    );
  return (
    <div style={{ ...abs(0, 0, w, h) }}>
      {text.map((t, i) => (
        <div
          key={i}
          style={{
            ...abs(
              v ? 40 : 72,
              (v ? 264 : 350) - s(f, t + 89, t + 114) * 62,
              v ? 943 : 580,
            ),
            opacity: (1 - s(f, t + 87, t + 109)) * (1 - out),
          }}
        >
          <Words
            t={copy.how[i]}
            f={f}
            at={t}
            align={v ? "center" : "left"}
            size={v ? 108 : 77}
            color={i === 2 ? C.green : C.ink}
          />
        </div>
      ))}
      <svg style={abs(0, 0)} width={w} height={h} fill="none">
        {[0, 1, 2].map((i) => {
          let u = pt(-1 + i, 4.66, 2.1);
          return (
            <path
              key={i}
              opacity={1 - s(f, 1033, 1069)}
              d={"M" + (u[0] + 171) + " " + (u[1] - 228) + " l-171 228"}
              stroke="#ffaa25"
              strokeWidth="7"
              strokeLinecap="round"
              pathLength="1"
              strokeDasharray="1"
              strokeDashoffset={1 - 2 * s(f, 984 + i * 5, 1053 + i * 5)}
            />
          );
        })}
        <Wire
          a={panels}
          b={[inv[0], inv[1] - 115]}
          bend={bend}
          col={dc}
          t={1021}
          f={f}
        />
        <Wire a={[inv[0], inv[1] - 115]} b={inv} col={dc} t={1043} f={f} />
        {point(panels, dc, 1017)}
        <Wire
          a={grid}
          b={db}
          col={imported}
          t={1054}
          f={f}
          w={13 - 8 * on}
          speed={0.68}
        />
        <Wire a={inv} b={db} col={ac} t={1079} f={f} />
        <Wire a={db} b={[db[0], feed[1]]} col={ac} t={1110} f={f} />
        <Wire
          a={[db[0], feed[1]]}
          bend={feed[0]}
          b={home}
          col={ac}
          t={1124}
          f={f}
        />
        {point(home, ac, 1148)}
        {Array.from({ length: 3 }, (_, i) => {
          let a = pt(-2.4 + i * 0.32, 2.2, 2.97);
          return (
            <path
              key={i}
              d={"M" + a + " q8 10 -4 23t-2 19"}
              stroke="#d8ffff"
              strokeLinecap="round"
              strokeDasharray="16 16"
              strokeDashoffset={-f * 0.92}
              strokeWidth="3.8"
              opacity={p(f, 1170, 1202)}
            />
          );
        })}
      </svg>
      {name((inv[0] + db[0]) / 2, inv[1] - 57, "AC", 1078, ac, 33)}
      {name(v ? 131 : 513, v ? 1160 : 675, "DC", 1043, "#b9460f", 33)}
      {[inv, db, grid].map(([x, y], i) => {
        let k = p(f, [1026, 1041, 1047][i], [1056, 1070, 1080][i]);
        return (
          <React.Fragment key={i}>
            <div
              style={{
                ...center(x, y, 143, 126, 0.75 + 0.25 * k),
                opacity: k,
                borderRadius: 26,
                background: i === 2 ? C.navy : "#fff",
                boxShadow: "0 14px 32px #29201824",
                border: "2px solid #28344417",
                display: "grid",
                placeItems: "center",
              }}
            >
              <svg
                width={99}
                height={99}
                viewBox="0 0 100 100"
                fill="none"
                stroke={i === 2 ? "#fff" : C.ink}
                strokeWidth="4"
                strokeLinejoin="round"
                strokeLinecap="round"
              >
                {i === 0 ? (
                  <>
                    <rect
                      x="15"
                      y="11"
                      width="70"
                      height="78"
                      rx="12"
                      fill="#f1f4fa"
                    />
                    <path d="M15 65H85M30 38H70" />
                    <path d="M42 76H58" stroke={ac} strokeWidth="7" />
                    <path d="M32 48h9m7 0h6m6 0h8" stroke={dc} />
                  </>
                ) : i === 1 ? (
                  <>
                    <rect x="8" y="12" width="84" height="76" rx="9" />
                    {[23, 41, 59, 77].map((q) => (
                      <g key={q}>
                        <rect
                          x={q - 6}
                          y="31"
                          width="12"
                          height="37"
                          rx="2"
                          fill="#e7ecf2"
                          strokeWidth={2.5}
                        />
                        <path
                          d={
                            "M" +
                            (q - 4) +
                            " " +
                            (55 - 15 * s(f, 1103, 1113)) +
                            "h8"
                          }
                          stroke={ac}
                          strokeWidth={8}
                        />
                      </g>
                    ))}
                  </>
                ) : (
                  <path d="M25 89 46 11H54L75 89M18 89H83M23 54H77L50 32 23 54M30 32H70L50 11 30 32M31 86 66 55M69 86 34 55M22 54v8M78 54v8M30 32v8M70 32v8" />
                )}
              </svg>
            </div>
            {name(
              x,
              y + 81,
              ["Inverter", "Papan agihan", "Grid elektrik"][i],
              1044 + i * 8,
              C.ink,
              v ? 37 : 35,
            )}
          </React.Fragment>
        );
      })}

      <div
        style={{
          ...abs(grid[0] - 145, grid[1] + 136, 290),
          textAlign: "center",
          opacity: p(f, 1194, 1223),
          color: C.navy,
          fontSize: v ? 29 : 31,
          fontWeight: 655,
          letterSpacing: "-.04em",
        }}
      >
        {"Membekalkan baki"}
      </div>
    </div>
  );
}
