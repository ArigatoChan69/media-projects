import React from "react";
import { View, abs, World } from "../components/move";
import { Solar } from "./Solar";
import { Mark } from "./Brand";
import { copy, C } from "../config/film";
export function Poster() {
  const shot: View = { v: false, f: 674, w: 1920, h: 1080 };
  return (
    <div
      style={{
        position: "absolute",
        width: 1920,
        height: 1080,
        transform: "scale(2)",
        transformOrigin: "0 0",
        fontFamily: "Inter",
        color: C.ink,
      }}
    >
      <World {...shot} />
      <Solar {...shot} />
      <Mark x={218} y={222} d={227} f={136} />
      <div
        style={{
          ...abs(109, 651),
          fontSize: 35,
          fontWeight: 610,
          letterSpacing: "-.035em",
          color: C.gray,
        }}
      >
        {copy.site}
      </div>
    </div>
  );
}
