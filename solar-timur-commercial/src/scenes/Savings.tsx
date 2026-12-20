import React from "react";
import { View, abs, center, p, s, mix, shadow } from "../components/move";
import {
  before,
  after,
  saved,
  annual,
  C,
  copy,
  rm,
  rollingStops,
  type as typography,
} from "../config/film";
import { Bill } from "./Bills";
import { billStart } from "./Dashboard";
const stops = [before, ...rollingStops, after].map((x) => rm(x));
function Reel({ i, f }: { i: number; f: number }) {
  const digits = stops.map((n) => Number(n[i]));
  const offset = [0, 1, 2].reduce((total, j) => {
    let turns = (digits[j] - digits[j + 1] + 10) % 10;
    const at = [1771, 1807, 1845][j] + i;
    return total + s(f, at, at + 27) * turns;
  }, 0);
  const index = Math.floor(offset);
  return (
    <div
      style={{
        height: 118,
        maskImage:
          "linear-gradient(transparent,black 13%,black 87%,transparent)",
        width: 61,
        overflow: "hidden",
        textAlign: "center",
        position: "relative",
      }}
    >
      {[-1, 0, 1].map((j) => (
        <div
          key={j}
          style={{
            ...abs(0, 0, 61, 118),
            transform: "translateY(" + (j + offset - index) * 118 + "px)",
            lineHeight: "118px",
            letterSpacing: "-.015em",
          }}
        >
          {(digits[0] - index + j + 60) % 10}
        </div>
      ))}
    </div>
  );
}
export function Money({ f }: { f: number }) {
  let tone = s(f, 1799, 1872);
  return (
    <div
      style={{
        ...abs(42, 165, 680, 219),
        background: "rgba(224,249,238," + tone + ")",
        borderRadius: 24,
      }}
    >
      <div
        style={{
          ...abs(0, 66, 680, 130),
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 106,
          color:
            "rgb(" +
            mix(211, 0, tone) +
            "," +
            mix(44, 120, tone) +
            "," +
            mix(36, 95, tone) +
            ")",
          fontWeight: 690,
          letterSpacing: "-.05em",
          transform:
            "scale(" + (1 + 0.046 * Math.sin(Math.PI * s(f, 1875, 1903))) + ")",
        }}
      >
        <div
          style={{
            fontSize: 64,
            lineHeight: "118px",
            marginRight: 3,
            transform: "translateY(15px)",
          }}
        >
          RM
        </div>
        {Array.from(stops[0]).map((n, i) =>
          n === "." ? (
            <div style={{ lineHeight: "118px", margin: "0 3px" }} key={i}>
              .
            </div>
          ) : (
            <Reel i={i} f={f} key={i} />
          ),
        )}
      </div>
      <div
        style={{
          ...abs(0, 20, 680),
          textAlign: "center",
          opacity: tone,
          fontSize: 28,
          color: C.green,
          fontWeight: 570,
        }}
      >
        Jumlah Perlu Dibayar
      </div>
    </div>
  );
}
export function savePose(v: boolean) {
  return {
    x: v ? 510 : 1300,
    y: v ? 1098 : 586,
    width: v ? 898 : 926,
    height: v ? 294 : 327,
  };
}
export function Savings({ v, w, h, f }: View) {
  const t = f - 1740,
    bill = billStart(v),
    shift = s(t, 41, 102),
    x = mix(bill.x, v ? 510 : 457, shift),
    y = mix(bill.y, v ? 693 : 449, shift),
    sav = savePose(v);
  const k = mix(bill.k, v ? 1.045 : 0.84, shift),
    enter = p(t, 144, 187),
    flip = s(t, 249, 289),
    exit = s(t, 335, 360);
  const top = v ? 710 : 183,
    cx = v ? 510 : 1300,
    bw = v ? 896 : 924,
    collapse = v ? shift : 0;
  return (
    <>
      <div
        style={{
          ...center(x - 800 * (v ? 0 : exit), y - 150 * exit, 764, 922, k),
          opacity: 1 - exit,
        }}
      >
        <div
          style={{
            ...abs(0, 0, 764, 922),
            height: mix(922, 414, collapse),
            borderRadius: 30,
            overflow: "hidden",
            boxShadow: shadow,
          }}
        >
          <Bill f={f} amount={false} />
          {<Money f={f} />}
        </div>
      </div>
      <div
        style={{
          ...abs(cx - bw / 2, top + 45 * (1 - p(t, 70, 116)), bw, 189),
          display: "flex",
          opacity: (1 - exit) * p(t, 75, 106),
          justifyContent: "space-around",
          alignItems: "center",
        }}
      >
        {[before, after].map((val, i) => (
          <div
            key={i}
            style={{
              textAlign: "center",
              color: i ? C.green : C.alert,
              opacity: i ? p(t, 123, 152) : 1,
            }}
          >
            <div
              style={{
                fontWeight: 680,
                fontSize: v ? 28 : 27,
                letterSpacing: 1.5,
              }}
            >
              {i ? "SELEPAS SOLAR" : "SEBELUM SOLAR"}
            </div>
            <div
              style={{
                fontSize: v ? 74 : 77,
                fontWeight: 680,
                letterSpacing: "-.065em",
                marginTop: 10,
              }}
            >
              <span style={{ fontSize: 46 }}>RM</span>
              {rm(val)}
            </div>
          </div>
        ))}
        <svg
          width="65"
          height="65"
          style={abs(bw / 2 - 32, 75)}
          viewBox="0 0 64 64"
          fill="none"
          stroke={C.gray}
          strokeWidth="4"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <path d="M8 32H56M37 14L56 32 37 50" />
        </svg>
      </div>
      <div
        style={{
          ...center(
            sav.x,
            sav.y + (1 - enter) * 106,
            sav.width,
            sav.height,
            0.92 + 0.08 * enter,
          ),
          background: C.dark,
          borderRadius: 37,
          opacity: enter,
          boxShadow: shadow,
          overflow: "hidden",
        }}
      >
        {[saved, annual].map((value, i) => (
          <div
            key={i}
            style={{
              ...abs(0, 0, sav.width, sav.height),
              transform: "translateY(" + (i - flip) * 100 + "%)",
              opacity: 1 - exit,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              color: "white",
            }}
          >
            <div
              style={{
                fontSize: v ? 40 : 39,
                fontWeight: 515,
                letterSpacing: "-.035em",
                color: "#dce9ef",
              }}
            >
              {i ? "Anggaran penjimatan setahun" : "Contoh penjimatan bulanan"}
            </div>
            <div
              style={{
                fontSize: i ? 132 : 146,
                letterSpacing: "-.065em",
                lineHeight: 1.26,
                fontWeight: 650,
                color: "#8af0cb",
              }}
            >
              <span
                style={{
                  fontSize: 73,
                  letterSpacing: "-.045em",
                  marginRight: 7,
                }}
              >
                RM
              </span>
              {rm(value)}
            </div>
          </div>
        ))}
      </div>
      <div
        style={{
          ...abs(v ? 76 : 136, v ? 1315 : 909, v ? 868 : 1648),
          color: "#353d4e",
          textAlign: "center",
          fontWeight: 510,
          lineHeight: 1.35,
          fontSize: v ? 39 : typography.legal,
          letterSpacing: "-.022em",
          opacity: 1 - s(t, 350, 360),
        }}
      >
        {copy.legal}
      </div>
    </>
  );
}
