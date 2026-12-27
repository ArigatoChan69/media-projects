import React from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { FPS, cardSpring } from "../animations/motion";
import { FONT_FAMILY, PALETTE, SAFE_MARGIN } from "../themes/designSystem";

interface SpeakerFocusProps {
  speakerName: string;
  speakerRole: string;
  accentColor: string;
  clipNumber: string;
  durationSec: number;
}

export const SpeakerFocus: React.FC<SpeakerFocusProps> = ({
  speakerName,
  speakerRole,
  accentColor,
  clipNumber,
  durationSec,
}) => {
  const frame = useCurrentFrame();
  const enter = cardSpring(frame, 18);
  const progress = Math.min(1, frame / (durationSec * FPS));

  return (
    <>
      {/* Subtle top-right speaker badge (minimal, never blocks webcam or content) */}
      <div
        style={{
          position: "absolute",
          top: SAFE_MARGIN.y,
          right: SAFE_MARGIN.x,
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [-10, 0])}px)`,
          display: "flex",
          alignItems: "center",
          gap: 10,
          padding: "8px 14px",
          borderRadius: 999,
          background: "rgba(9, 9, 11, 0.84)",
          border: `1px solid ${PALETTE.borderSubtle}`,
          fontFamily: FONT_FAMILY,
          zIndex: 18,
          pointerEvents: "none",
        }}
      >
        <span
          style={{
            width: 7,
            height: 7,
            borderRadius: "50%",
            background: accentColor,
          }}
        />
        <span style={{ fontSize: 13, fontWeight: 650, color: PALETTE.softWhite }}>
          {speakerName}
        </span>
        <span style={{ fontSize: 12, color: PALETTE.dimWhite }}>·</span>
        <span style={{ fontSize: 12, fontWeight: 500, color: PALETTE.mutedWhite }}>
          {speakerRole}
        </span>
        <span
          style={{
            fontSize: 11,
            fontWeight: 700,
            color: accentColor,
            marginLeft: 4,
            letterSpacing: "0.06em",
          }}
        >
          #{clipNumber}
        </span>
      </div>

      {/* Ultra-thin top progress indicator (2px) */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 3,
          background: "rgba(245, 245, 247, 0.1)",
          zIndex: 40,
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            width: `${(progress * 100).toFixed(2)}%`,
            height: "100%",
            background: accentColor,
          }}
        />
      </div>
    </>
  );
};
