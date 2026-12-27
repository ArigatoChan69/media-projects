import React from "react";
import { useCurrentFrame } from "remotion";
import { FPS } from "../animations/motion";
import { SAFE_MARGIN, PALETTE } from "../themes/designSystem";

interface AudioReactiveAccentProps {
  envelope: number[]; // sampled at 10Hz
  accentColor: string;
  active?: boolean;
}

export const AudioReactiveAccent: React.FC<AudioReactiveAccentProps> = ({
  envelope,
  accentColor,
  active = true,
}) => {
  const frame = useCurrentFrame();
  if (!active || !envelope.length) return null;

  const t = frame / FPS;
  const idx = Math.min(envelope.length - 1, Math.max(0, Math.floor(t * 10)));
  const energy = envelope[idx] ?? 0;

  const bars = [0.45, 0.85, 1.0, 0.72, 0.5];

  return (
    <div
      style={{
        position: "absolute",
        top: SAFE_MARGIN.y + 46,
        right: SAFE_MARGIN.x,
        display: "flex",
        alignItems: "center",
        gap: 3.5,
        height: 24,
        padding: "0 10px",
        borderRadius: 999,
        background: "rgba(9, 9, 11, 0.62)",
        border: `1px solid ${PALETTE.borderSubtle}`,
        zIndex: 24,
        pointerEvents: "none",
      }}
    >
      {bars.map((mult, i) => {
        const phase = Math.sin(frame * 0.22 + i * 1.1) * 0.25 + 0.75;
        const h = Math.max(4, Math.min(18, 4 + energy * 16 * mult * phase));
        return (
          <div
            key={i}
            style={{
              width: 3,
              height: h,
              borderRadius: 2,
              background: accentColor,
              opacity: 0.75 + energy * 0.25,
            }}
          />
        );
      })}
    </div>
  );
};
