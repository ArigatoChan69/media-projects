import React from "react";
import { C, copy, rm, bills, type as typography } from "../config/film";
import {
  abs,
  center,
  Words,
  Cursor,
  p,
  s,
  mix,
  shadow,
  settle,
  View,
} from "../components/move";
export const months = ["JANUARI", "FEBRUARI", "MAC"];
const dates = ["01 Jan – 31 Jan", "01 Feb – 28 Feb", "01 Mac – 31 Mac"];
export const bars = [79, 96, 91, 121, 148, 184];
export const billPose = (v: boolean) => ({
  x: v ? 515 : 1370,
  y: v ? 1040 : 540,
  k: v ? 1.08 : 1,
});
export const barPose = (v: boolean, i: number) => {
  const { x, y, k } = billPose(v);
  return {
    x: x + (i - 2.5) * 108 * k,
    y: y + 225 * k,
    w: 66 * k,
    h: bars[i] * k,
  };
};
const row: React.CSSProperties = {
  display: "flex",
  justifyContent: "space-between",
  alignItems: "center",
};
export function Bolt({ size = 48 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 50 50">
      <rect width="50" height="50" rx="15" fill={C.navy} />
      <path d="M28 6 11 28H23L21 44 39 21H26Z" fill="#ffca66" />
    </svg>
  );
}
export function BillHead({ id = 2 }: { id?: number }) {
  return (
    <div style={{ ...row, height: 60 }}>
      <div
        style={{
          ...row,
          gap: 15,
          fontSize: 41,
          letterSpacing: "-.055em",
          fontWeight: 700,
          color: C.navy,
        }}
      >
        <Bolt />
        Bil Elektrik
      </div>
      <b style={{ letterSpacing: 2, fontSize: 26, color: C.navy }}>
        {months[id]}
      </b>
    </div>
  );
}
export function Bill({
  id = 2,
  f,
  amount = true,
}: {
  id?: number;
  f: number;
  amount?: boolean;
}) {
  const past = f >= 1740,
    em = past ? 1 : s(f, 320, 343) - p(f, 351, 391);
  return (
    <div
      style={{
        ...abs(0, 0, 764, 922),
        background: "#fff",
        borderRadius: 30,
        padding: "36px 48px",
        boxShadow: shadow,
        color: C.ink,
        fontSize: 23,
        letterSpacing: "-.023em",
        overflow: "hidden",
      }}
    >
      <BillHead id={id} />
      <div style={{ ...row, color: C.gray, fontWeight: 540, marginTop: 16 }}>
        <span>Tempoh Bil</span>
        <span>{dates[id]}</span>
      </div>
      <div
        style={{
          ...abs(42, 165, 680, 219),
          background: id === 2 ? "#fff1e9" : "#f1f5fa",
          borderRadius: 24,
          textAlign: "center",
          paddingTop: 21,
          fontSize: typography.label,
          fontWeight: 530,
          color: C.gray,
        }}
      >
        Jumlah Perlu Dibayar
        {amount && (
          <div
            style={{
              fontSize: typography.hero,
              fontWeight: 690,
              letterSpacing: "-.065em",
              color: id === 2 ? C.alert : C.navy,
              transform: "scale(" + (1 + em * 0.055) + ")",
              marginTop: 3,
            }}
          >
            <span style={{ fontSize: 64, letterSpacing: "-.05em" }}>RM</span>
            {rm(bills[id])}
          </div>
        )}
      </div>
      <div
        style={{ ...row, ...abs(48, 412, 668), fontWeight: 700, fontSize: 25 }}
      >
        Trend Penggunaan
        <span style={{ color: C.gray, fontSize: 22, fontWeight: 550 }}>
          Penggunaan Elektrik (kWj)
        </span>
      </div>
      <svg style={abs(58, 466)} width={648} height={262}>
        {[25, 90, 155, 220].map((y) => (
          <path
            key={y}
            d={"M0 " + y + "h648"}
            stroke={y === 220 ? "#bac4d0" : C.line}
            strokeDasharray={y === 220 ? "" : "5 7"}
            strokeWidth="2"
          />
        ))}
        {["Ogo", "Sep", "Okt", "Nov", "Dis", "Jan", "Feb", "Mac"]
          .slice(id, id + 6)
          .map((m, i) => {
            let a = past
              ? 1
              : 1 - s(f, 208, 255) + p(f, 260 + i * 7, 306 + i * 7);
            if (f >= 480 && f < 720) return null;
            let h = [69, 85, ...bars][i + id] * a;
            return (
              <g key={i}>
                <rect
                  x={21 + 108 * i}
                  y={220 - h}
                  width={66}
                  height={h}
                  rx={9}
                  fill={i === 5 ? C.red : C.navy}
                />
                <text
                  x={54 + 108 * i}
                  y={254}
                  fontWeight={610}
                  fontSize={23}
                  fill={C.gray}
                  textAnchor="middle"
                >
                  {m}
                </text>
              </g>
            );
          })}
      </svg>
      <div
        style={{
          ...abs(48, 752, 668),
          borderTop: "2px solid " + C.line,
          paddingTop: 19,
          color: C.gray,
          fontSize: 20,
          letterSpacing: "-.025em",
        }}
      >
        <div style={row}>
          {[
            "Caj Tenaga",
            "Caj Kapasiti",
            "Caj Rangkaian",
            "Caj Peruncitan",
          ].map((a) => (
            <span key={a}>{a}</span>
          ))}
        </div>
        <div
          style={{
            ...row,
            fontWeight: 670,
            fontSize: 18,
            color: C.navy,
            marginTop: 23,
          }}
        >
          <div>
            PELANGGAN CONTOH
            <br />
            KOTA BHARU, KELANTAN
          </div>
          <div style={{ textAlign: "right" }}>
            No. Akaun •••• •••• ••••
            <br />
            CONTOH BIL – SIMULASI
          </div>
        </div>
      </div>
    </div>
  );
}
export function Opening({ f, w, h, v }: View) {
  const x = w / 2,
    zoom = s(f, 188, 260),
    swap = s(f, 60, 90),
    next = s(f, 189, 220),
    pose = billPose(v),
    q = p(f, 388, 463),
    last = barPose(v, 5);
  return (
    <>
      <div
        style={{ ...abs(0, (v ? 290 : 91) - swap * 105, w), opacity: 1 - swap }}
      >
        <Words t={copy.hook} f={f + 11} size={v ? 96 : 109} />
      </div>
      <div
        style={{
          ...abs(0, (v ? 270 : 97) - next * 130, w),
          opacity: 1 - next,
          transform: "scale(" + (1 + 0.024 * zoom) + ")",
        }}
      >
        {v ? (
          <>
            <Words t={copy.problem[0]} f={f} at={66} size={91} />
            <Words
              t={copy.problem[1]}
              f={f}
              at={73}
              size={99}
              color={C.alert}
            />
          </>
        ) : (
          <div style={{ display: "flex", justifyContent: "center", gap: 25 }}>
            {copy.problem.map((a, i) => (
              <Words
                key={i}
                t={a}
                f={f}
                at={66 + i * 9}
                size={105}
                color={i ? C.alert : C.ink}
              />
            ))}
          </div>
        )}
      </div>
      <div
        style={{
          ...abs(v ? 62 : 131, v ? 217 : 330, v ? 900 : 845),
          opacity: 1 - s(f, 452, 480),
        }}
      >
        {copy.smarter.map((a, i) => (
          <Words
            key={a}
            t={a}
            f={f}
            at={246 + i * 9}
            size={v ? 80 : 96}
            align={v ? "center" : "left"}
            color={i === 2 ? C.alert : C.ink}
          />
        ))}
      </div>
      {[0, 1, 2].map((i) => {
        const a = [13, 42, 72][i],
          r = p(f, a, a + 48),
          u = settle(f, a),
          shift = i === 0 ? -1 : 1,
          k0 = v ? 0.78 : 0.72,
          k = i === 2 ? mix(k0, pose.k, zoom) : k0;
        let bx = v ? [453, 578, 512][i] : [491, 1429, 960][i],
          by = v ? [877, 1196, 1511][i] : [644, 644, 612][i];
        if (!v && i !== 2) {
          bx += shift * 62 * (1 - s(f, 78, 128));
          by += 24 * s(f, 77, 130);
        }
        const rot =
          [v ? -3 : -9, v ? 3 : 9, -1.4][i] * (1 - zoom) + shift * 20 * (1 - r);
        const xx =
          mix(bx, i === 2 ? pose.x : x + shift * 1450, zoom) +
          shift * 225 * (1 - r);
        const yy = mix(by, i === 2 ? pose.y : by + 370, zoom) + (1 - u) * 840;
        return f < a || (i !== 2 && zoom === 1) ? null : (
          <div
            key={i}
            style={{
              ...center(xx, yy, 764, 922, k, rot),
              opacity: r,
              transform:
                center(xx, yy, 764, 922, k, rot).transform +
                " perspective(1600px) rotateX(" +
                (1 - r) * 39 +
                "deg)",
            }}
          >
            <Bill f={f} id={i} />
          </div>
        );
      })}
      <Cursor
        f={f}
        click={472}
        show={p(f, 384, 404) * (1 - s(f, 475, 494))}
        x={mix(w + 62, last.x - 7, q) - 70 * Math.sin(q * Math.PI)}
        y={mix(h + 12, last.y - last.h * 0.56, q) - 117 * Math.sin(q * Math.PI)}
      />
    </>
  );
}
