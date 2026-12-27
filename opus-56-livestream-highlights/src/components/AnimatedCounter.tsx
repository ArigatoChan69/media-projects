import React from "react";
import { useCurrentFrame, interpolate, Easing } from "remotion";
import { CounterCue } from "../types";
import { FPS, cardSpring } from "../animations/motion";
import { PALETTE, SAFE_MARGIN } from "../themes/designSystem";
import { GlassOverlay } from "./GlassOverlay";

interface AnimatedCounterProps {
  cue: CounterCue;
  accentColor: string;
}

const POS: Record<CounterCue["position"], React.CSSProperties> = {
  "top-right": { top: SAFE_MARGIN.y, right: SAFE_MARGIN.x },
  "top-left": { top: SAFE_MARGIN.y, left: SAFE_MARGIN.x },
  "mid-right": { top: 220, right: SAFE_MARGIN.x },
};

export const AnimatedCounter: React.FC<AnimatedCounterProps> = ({ cue, accentColor }) => {
  const frame = useCurrentFrame();
  const startFrame = Math.round(cue.start * FPS);
  const endFrame = Math.round(cue.end * FPS);

  if (frame < startFrame || frame > endFrame + 24) return null;

  const enter = cardSpring(frame, startFrame);
  const exit = interpolate(frame, [endFrame, endFrame + 20], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const countProgress = interpolate(frame, [startFrame + 6, startFrame + 54], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const currentVal = Math.round(cue.from + (cue.to - cue.from) * countProgress);
  const opacity = Math.min(enter, exit);
  const scale = interpolate(enter, [0, 1], [0.92, 1]);

  return (
    <div
      style={{
        position: "absolute",
        ...POS[cue.position],
        opacity,
        transform: `scale(${scale})`,
        zIndex: 22,
        pointerEvents: "none",
      }}
    >
      <GlassOverlay accentBorder={`${accentColor}55`} padding="18px 26px">
        <div
          style={{
            fontSize: 54,
            fontWeight: 800,
            letterSpacing: "-0.04em",
            lineHeight: 1.0,
            color: accentColor,
            fontVariantNumeric: "tabular-nums",
          }}
        >
          {cue.prefix ?? ""}
          {currentVal}
          {cue.suffix ?? ""}
        </div>
        <div
          style={{
            marginTop: 8,
            fontSize: 15,
            fontWeight: 650,
            color: PALETTE.softWhite,
          }}
        >
          {cue.label}
        </div>
        {cue.sublabel && (
          <div
            style={{
              marginTop: 2,
              fontSize: 13,
              color: PALETTE.mutedWhite,
            }}
          >
            {cue.sublabel}
          </div>
        )}
      </GlassOverlay>
    </div>
  );
};
