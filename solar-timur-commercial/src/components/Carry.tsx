import React from "react";
import { C } from "../config/film";
import { abs, center, View, p, s, mix } from "./move";
export function Carry({ f, v, w, h }: View) {
  const a = s(f, 1341, 1380),
    r = s(f, 1380, 1416),
    k = 1 - r;
  const x = mix(v ? 367 : 703, v ? 515 : w / 2, a),
    y = mix(v ? 1274 : 849, v ? 879 : 590, a),
    width = mix(96, v ? 935 : 1566, a),
    height = mix(22, v ? 1120 : 698, a);
  return (
    <div style={{ ...abs(0, 0, w, h), opacity: k }}>
      <div
        style={{
          ...center(x, y, width, height),
          background: "white",
          boxShadow: "0 22px 67px #20253c26",
          borderRadius: 49,
          opacity: p(f, 1342, 1358),
        }}
      />
      <svg width={w} height={h} style={abs(0, 0)}>
        <path
          d={"M" + (x - width * 0.37) + " " + y + " h" + width * 0.74}
          stroke={C.green}
          fill="none"
          strokeLinecap="round"
          strokeWidth={10}
        />
        <circle
          cx={x - width * 0.28 + width * 0.62 * a}
          cy={y}
          r={12 + 7 * Math.sin(a * Math.PI)}
          fill={C.green}
          stroke="#fff"
          strokeWidth={5}
        />
      </svg>
    </div>
  );
}
