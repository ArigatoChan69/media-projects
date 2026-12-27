import React from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { FPS, cardSpring } from "../animations/motion";
import { FONT_FAMILY, PALETTE, SAFE_MARGIN } from "../themes/designSystem";

interface EditorialHeadlineProps {
  treatmentLabel: string;
  headline: string;
  subheadline: string;
  accentColor: string;
  startSec?: number;
  endSec?: number;
}

export const EditorialHeadline: React.FC<EditorialHeadlineProps> = ({
  treatmentLabel,
  headline,
  subheadline,
  accentColor,
  startSec = 0.08,
  endSec = 4.2,
}) => {
  const frame = useCurrentFrame();
  const startFrame = Math.round(startSec * FPS);
  const endFrame = Math.round(endSec * FPS);

  if (frame < startFrame || frame > endFrame + 24) return null;

  const enter = cardSpring(frame, startFrame);
  const exit = interpolate(frame, [endFrame, endFrame + 22], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const opacity = Math.min(enter, exit);
  const translateX = interpolate(enter, [0, 1], [-24, 0]);
  const lineScale = interpolate(enter, [0, 1], [0, 1]);

  return (
    <div
      style={{
        position: "absolute",
        top: SAFE_MARGIN.y,
        left: SAFE_MARGIN.x,
        maxWidth: 740,
        opacity,
        transform: `translateX(${translateX}px)`,
        zIndex: 25,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          background: "rgba(9, 9, 11, 0.92)",
          border: `1px solid ${PALETTE.borderSubtle}`,
          borderRadius: 14,
          padding: "16px 22px",
          boxShadow: "0 16px 40px rgba(0, 0, 0, 0.45)",
          fontFamily: FONT_FAMILY,
          position: "relative",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            bottom: 0,
            width: 4,
            background: accentColor,
            transform: `scaleY(${lineScale})`,
            transformOrigin: "top center",
          }}
        />
        <div
          style={{
            fontSize: 13,
            fontWeight: 700,
            letterSpacing: "0.14em",
            textTransform: "uppercase",
            color: accentColor,
            marginBottom: 6,
          }}
        >
          {treatmentLabel}
        </div>
        <div
          style={{
            fontSize: 28,
            fontWeight: 750,
            letterSpacing: "-0.025em",
            color: PALETTE.softWhite,
            lineHeight: 1.15,
            marginBottom: 5,
          }}
        >
          {headline}
        </div>
        <div
          style={{
            fontSize: 16,
            fontWeight: 450,
            color: PALETTE.mutedWhite,
            lineHeight: 1.35,
          }}
        >
          {subheadline}
        </div>
      </div>
    </div>
  );
};
