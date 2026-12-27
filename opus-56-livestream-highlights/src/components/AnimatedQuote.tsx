import React from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { QuoteCue } from "../types";
import { FPS, cardSpring } from "../animations/motion";
import { PALETTE, SAFE_MARGIN } from "../themes/designSystem";
import { GlassOverlay } from "./GlassOverlay";

interface AnimatedQuoteProps {
  cue: QuoteCue;
  accentColor: string;
}

const POS: Record<QuoteCue["position"], React.CSSProperties> = {
  "top-left": { top: SAFE_MARGIN.y, left: SAFE_MARGIN.x },
  "top-right": { top: SAFE_MARGIN.y, right: SAFE_MARGIN.x },
  "mid-left": { top: 210, left: SAFE_MARGIN.x },
};

export const AnimatedQuote: React.FC<AnimatedQuoteProps> = ({ cue, accentColor }) => {
  const frame = useCurrentFrame();
  const startFrame = Math.round(cue.start * FPS);
  const endFrame = Math.round(cue.end * FPS);

  if (frame < startFrame || frame > endFrame + 24) return null;

  const enter = cardSpring(frame, startFrame);
  const exit = interpolate(frame, [endFrame, endFrame + 20], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const opacity = Math.min(enter, exit);
  const translateY = interpolate(enter, [0, 1], [16, 0]);

  return (
    <div
      style={{
        position: "absolute",
        ...POS[cue.position],
        maxWidth: 500,
        opacity,
        transform: `translateY(${translateY}px)`,
        zIndex: 22,
        pointerEvents: "none",
      }}
    >
      <GlassOverlay accentBorder={`${accentColor}55`} padding="20px 24px">
        <div
          style={{
            fontSize: 34,
            lineHeight: 0.8,
            fontWeight: 800,
            color: accentColor,
            marginBottom: 8,
          }}
        >
          “
        </div>
        <div
          style={{
            fontSize: 22,
            fontWeight: 650,
            lineHeight: 1.35,
            letterSpacing: "-0.02em",
            color: PALETTE.softWhite,
          }}
        >
          {cue.quote}
        </div>
        {cue.attribution && (
          <div
            style={{
              marginTop: 12,
              fontSize: 13,
              fontWeight: 600,
              letterSpacing: "0.06em",
              textTransform: "uppercase",
              color: PALETTE.dimWhite,
            }}
          >
            — {cue.attribution}
          </div>
        )}
      </GlassOverlay>
    </div>
  );
};
