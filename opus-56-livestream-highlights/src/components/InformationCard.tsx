import React from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { InfoCardCue } from "../types";
import { FPS, cardSpring } from "../animations/motion";
import { PALETTE, SAFE_MARGIN, MONO_FAMILY } from "../themes/designSystem";
import { GlassOverlay } from "./GlassOverlay";

interface InformationCardProps {
  cue: InfoCardCue;
  accentColor: string;
}

const POSITION_STYLES: Record<InfoCardCue["position"], React.CSSProperties> = {
  "top-left": { top: SAFE_MARGIN.y, left: SAFE_MARGIN.x },
  "top-right": { top: SAFE_MARGIN.y, right: SAFE_MARGIN.x },
  "mid-left": { top: 220, left: SAFE_MARGIN.x },
  "mid-right": { top: 220, right: SAFE_MARGIN.x },
};

export const InformationCard: React.FC<InformationCardProps> = ({ cue, accentColor }) => {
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
  const translateY = interpolate(enter, [0, 1], [18, 0]);
  const scale = interpolate(enter, [0, 1], [0.97, 1]);

  return (
    <div
      style={{
        position: "absolute",
        ...POSITION_STYLES[cue.position],
        width: 440,
        opacity,
        transform: `translateY(${translateY}px) scale(${scale})`,
        zIndex: 20,
        pointerEvents: "none",
      }}
    >
      <GlassOverlay accentBorder={`${accentColor}44`} padding="20px 24px">
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 8,
            marginBottom: 8,
          }}
        >
          <span
            style={{
              width: 8,
              height: 8,
              borderRadius: "50%",
              background: accentColor,
              display: "inline-block",
            }}
          />
          <span
            style={{
              fontSize: 12,
              fontWeight: 700,
              letterSpacing: "0.13em",
              textTransform: "uppercase",
              color: accentColor,
            }}
          >
            {cue.eyebrow}
          </span>
        </div>

        <div
          style={{
            fontSize: 22,
            fontWeight: 700,
            letterSpacing: "-0.02em",
            color: PALETTE.softWhite,
            lineHeight: 1.22,
            marginBottom: cue.body || cue.items ? 10 : 0,
          }}
        >
          {cue.title}
        </div>

        {cue.body && (
          <div
            style={{
              fontSize: 15,
              lineHeight: 1.45,
              color: PALETTE.mutedWhite,
              marginBottom: cue.items ? 14 : 0,
            }}
          >
            {cue.body}
          </div>
        )}

        {cue.items && (
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {cue.items.map((item, idx) => {
              const itemEnter = cardSpring(frame, startFrame + 6 + idx * 5);
              return (
                <div
                  key={idx}
                  style={{
                    opacity: itemEnter,
                    transform: `translateX(${interpolate(itemEnter, [0, 1], [-10, 0])}px)`,
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    padding: "9px 12px",
                    borderRadius: 10,
                    background: item.highlight
                      ? `${accentColor}1E`
                      : "rgba(245, 245, 247, 0.05)",
                    border: `1px solid ${
                      item.highlight ? `${accentColor}55` : "rgba(245, 245, 247, 0.08)"
                    }`,
                  }}
                >
                  <span
                    style={{
                      fontSize: 14,
                      fontWeight: 600,
                      color: item.highlight ? accentColor : PALETTE.mutedWhite,
                      fontFamily: MONO_FAMILY,
                    }}
                  >
                    {item.label}
                  </span>
                  <span
                    style={{
                      fontSize: 14,
                      fontWeight: item.highlight ? 700 : 500,
                      color: PALETTE.softWhite,
                    }}
                  >
                    {item.value}
                  </span>
                </div>
              );
            })}
          </div>
        )}
      </GlassOverlay>
    </div>
  );
};
