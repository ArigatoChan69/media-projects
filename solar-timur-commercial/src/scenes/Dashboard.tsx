import React from "react";
import { Img, staticFile } from "remotion";
import { C, copy, load, solar } from "../config/film";
import {
  abs,
  center,
  Words,
  Cursor,
  p,
  s,
  mix,
  shadow,
  View,
  clamp,
} from "../components/move";
import { Carry } from "../components/Carry";
import { Bill } from "./Bills";
const names = [
  "Penjanaan Solar",
  "Penggunaan Rumah",
  "Bekalan Grid",
  "Sumbangan Solar",
];
const colors = [C.green, C.ink, C.navy, C.green];
const paths = [
  "M15 2V5M15 25V28M2 15H5M25 15H28M6 6L8 8M22 22L24 24M6 24L8 22M22 8L24 6M22 15A7 7 0 1 1 8 15A7 7 0 1 1 22 15",
  "M2 14L15 3L28 14M6 12V27H12V18H18V27H24V12",
  "M6 27L14 3H16L24 27M6 12H24L15 4L6 12M5 20H25L15 13L5 20M4 27H26",
  "M4 15A11 11 0 1 0 15 4V15H4M19 3V11H27A12 12 0 0 0 19 3",
];
function Icon({ i, z = 36 }: { i: number; z?: number }) {
  return (
    <svg
      width={z}
      height={z}
      viewBox="0 0 30 30"
      fill="none"
      stroke={colors[i]}
      strokeWidth="2.2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d={paths[i]} />
    </svg>
  );
}
const flat: React.CSSProperties = {
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
};
export function billStart(v: boolean) {
  return { x: v ? 512 : 960, y: v ? 805 : 470, k: v ? 1.06 : 0.89 };
}
export function Dashboard(a: View) {
  const { w, h, v, f } = a;
  const sw = clamp((f - 1500) / 90),
    power = sw < 0.5 ? 4 * sw ** 3 : 1 - (-2 * sw + 2) ** 3 / 2;
  const pv = Math.round(solar * power),
    grid = load - pv,
    share = pv / load;
  const nums = [pv, load, grid, share * 100];
  const toggle = s(f, 1497, 1521),
    point = p(f, 1419, 1493),
    leave = p(f, 1510, 1551),
    exit = s(f, 1693, 1740),
    pr = p(f, 1380, 1422);
  const mx = v ? 515 : 960,
    my = v ? 879 : 590,
    cw = v ? 934 : 1566,
    ch = v ? 1120 : 698,
    left = mx - cw / 2,
    top = my - ch / 2;
  const card = (i: number) => ({
    x: v ? 31 + (i % 2) * 441 : 37 + i * 378,
    y: v ? 207 + Math.floor(i / 2) * 197 : 126,
    w: v ? 428 : 358,
    h: v ? 181 : 170,
  });
  const toggleX = v ? 166 : 1028,
    toggleY = v ? 91 : 29,
    toggleW = v ? 602 : 499;
  const gx = left + toggleX + toggleW * 0.77,
    gy = top + toggleY + 49;
  const gridCard = card(2),
    bill = billStart(v);
  const targetX = mix(left + gridCard.x + gridCard.w / 2, bill.x, exit),
    targetY = mix(top + gridCard.y + gridCard.h / 2, bill.y, exit);
  const tw = mix(gridCard.w, 764 * bill.k, exit),
    th = mix(gridCard.h, 922 * bill.k, exit);
  const curve = 1 + Math.max(0, Math.min(239, f - 1410));
  return (
    <>
      <div
        style={{
          ...abs(v ? 48 : 0, v ? 153 : 90, v ? 932 : w),
          opacity: 1 - exit,
        }}
      >
        {(v ? copy.switch : [copy.switch.join(" ")]).map((t, i) => (
          <Words key={i} t={t} at={1384 + i * 5} f={f} size={v ? 62 : 76} />
        ))}
      </div>
      <div
        style={{
          ...center(mx, my, cw, ch, 1 - 0.08 * exit),
          background: "#fff",
          borderRadius: 46,
          boxShadow: shadow,
          opacity: 1 - s(f, 1698, 1724),
        }}
      >
        <div
          style={{
            ...abs(42, v ? 22 : 39, v ? 850 : 720),
            fontSize: v ? 38 : 40,
            fontWeight: 665,
            letterSpacing: "-.05em",
            textAlign: v ? "center" : "left",
          }}
        >
          Simulasi Tenaga{" "}
          <span
            style={{
              fontSize: 26,
              letterSpacing: "-.025em",
              color: C.gray,
              fontWeight: 530,
            }}
          >
            　Kuasa semasa
          </span>
        </div>
        <div
          style={{
            ...abs(toggleX, toggleY, toggleW, 74),
            ...flat,
            borderRadius: 65,
            background: "#edf1f5",
            transform:
              "scale(" + (1 - 0.035 * Math.sin(toggle * Math.PI)) + ")",
          }}
        >
          <div
            style={{
              ...abs(6 + (toggleW / 2 - 3) * toggle, 6, toggleW / 2 - 9, 62),
              borderRadius: 50,
              background: toggle > 0.5 ? C.green : C.navy,
            }}
          />
          {["Tanpa Solar", "Dengan Solar"].map((t, i) => (
            <div
              key={t}
              style={{
                width: "50%",
                textAlign: "center",
                fontSize: v ? 32 : 27,
                letterSpacing: "-.03em",
                color: (toggle > 0.5 ? 1 : 0) === i ? "white" : C.gray,
                zIndex: 1,
                fontWeight: 620,
              }}
            >
              {t}
            </div>
          ))}
        </div>
        {names.map((name, i) => {
          let b = card(i),
            u = p(f, 1388 + i * 4, 1426 + i * 4);
          return (
            <div
              key={i}
              style={{
                ...abs(b.x, b.y + 48 * (1 - u), b.w, b.h),
                padding: "25px 15px",
                borderRadius: 28,
                opacity: u,
                background: i === 0 || i === 3 ? "#edf8f4" : "#f1f4fa",
                color: colors[i],
              }}
            >
              <div
                style={{
                  ...flat,
                  fontSize: v ? 30 : 26,
                  fontWeight: 580,
                  letterSpacing: "-.041em",
                  gap: 10,
                }}
              >
                <Icon i={i} z={32} />
                {name}
              </div>
              <div
                style={{
                  ...flat,
                  gap: 10,
                  fontSize: v ? 68 : 65,
                  fontWeight: 650,
                  letterSpacing: "-.059em",
                  marginTop: 8,
                }}
              >
                {i === 3 ? nums[i].toFixed(1) : (nums[i] / 100).toFixed(2)}
                <span
                  style={{
                    fontSize: 31,
                    letterSpacing: "-.03em",
                    fontWeight: 550,
                    marginTop: 22,
                  }}
                >
                  {i === 3 ? "%" : "kW"}
                </span>
              </div>
              {i === 3 && (
                <div
                  style={{
                    ...abs(34, b.h - 14, b.w - 68, 6),
                    background: "#cfdfd9",
                    borderRadius: 5,
                  }}
                >
                  <div
                    style={{
                      background: C.green,
                      width: share * 100 + "%",
                      borderRadius: 6,
                      height: 6,
                    }}
                  />
                </div>
              )}
            </div>
          );
        })}
        <div
          style={{
            ...abs(43, v ? 612 : 342, 832, 308),
            opacity: p(f, 1404, 1428),
          }}
        >
          <div
            style={{
              display: "flex",
              gap: 32,
              fontSize: v ? 28 : 25,
              fontWeight: 610,
              letterSpacing: "-.032em",
            }}
          >
            {[0, 2].map((i) => (
              <div key={i} style={{ ...flat, gap: 10, color: colors[i] }}>
                <div
                  style={{
                    width: 35,
                    height: 6,
                    borderRadius: 8,
                    background: colors[i],
                  }}
                />
                {names[i]}
              </div>
            ))}
          </div>
          <Img
            src={staticFile(
              "chart/frame_" + String(curve).padStart(6, "0") + ".png",
            )}
            style={abs(0, 50, 832, 248)}
          />
        </div>
        <div
          style={{
            ...abs(v ? 149 : 942, v ? 869 : 349, 562, 272),
            opacity: p(f, 1417, 1454),
            transform: v ? "scale(1.13)" : "none",
            transformOrigin: "0 0",
          }}
        >
          <svg width="560" height="234" style={abs(0, 0)}>
            <path d="M64 106H266" stroke="#d1dae2" strokeWidth="7" />
            <path
              d="M284 106H490"
              stroke={C.navy}
              strokeWidth={9 - 5 * power}
            />
            <path
              d="M64 106H266"
              stroke={C.green}
              strokeWidth={8 * power}
              opacity={power}
            />
            {[1, -1].map((k, j) => (
              <path
                key={k}
                d={
                  j
                    ? "M324 97l-10 9 10 9M353 97l-10 9 10 9"
                    : "M205 97l10 9-10 9M234 97l10 9-10 9"
                }
                transform={"translate(" + k * 12 * Math.sin(f * 0.096) + " 0)"}
                stroke={j ? C.navy : C.green}
                strokeWidth={5}
                fill="none"
                strokeLinecap="round"
                opacity={j ? 1 : power}
              />
            ))}
          </svg>
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              style={{
                ...abs(i * 214, 52, 129),
                textAlign: "center",
                fontSize: 25,
                color: colors[i],
                letterSpacing: "-.03em",
                fontWeight: 650,
              }}
            >
              <div
                style={{
                  ...flat,
                  width: 108,
                  height: 108,
                  borderRadius: "50%",
                  background: i === 0 ? "#e0f5ed" : "#f1f4fa",
                  margin: "0 auto 13px",
                }}
              >
                <Icon i={i} z={56} />
              </div>
              {["Solar", "Rumah", "Grid"][i]}
            </div>
          ))}
        </div>
      </div>
      <Cursor
        x={mix(mx + 60, gx, point) + leave * 167}
        y={mix(my + 338, gy, point) + leave * 309}
        f={f}
        click={1500}
        show={p(f, 1419, 1449) * (1 - leave)}
      />
      {f < 1416 && <Carry {...a} />}
      {exit > 0 && (
        <div
          style={{
            ...center(targetX, targetY, tw, th),
            borderRadius: 28,
            overflow: "hidden",
            background: "#fff",
            opacity: p(f, 1693, 1706),
            boxShadow: shadow,
          }}
        >
          <div
            style={{
              ...center(tw / 2, th / 2, 764, 922, tw / 764),
              opacity: s(f, 1699, 1720),
            }}
          >
            <Bill f={1740} />
          </div>
        </div>
      )}
    </>
  );
}
