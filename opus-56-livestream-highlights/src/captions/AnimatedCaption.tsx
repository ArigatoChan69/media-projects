import React from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { CaptionPhrase } from "../types";
import { FPS, subtitleSpring } from "../animations/motion";
import { FONT_FAMILY, PALETTE, SAFE_MARGIN } from "../themes/designSystem";
import { KeywordHighlight } from "./KeywordHighlight";

interface AnimatedCaptionProps {
  phrases: CaptionPhrase[];
  accentColor: string;
  secondaryColor: string;
  position?: "bottom-center" | "bottom-left";
}

export const AnimatedCaption: React.FC<AnimatedCaptionProps> = ({
  phrases,
  accentColor,
  secondaryColor,
  position = "bottom-center",
}) => {
  const frame = useCurrentFrame();
  const timeSec = frame / FPS;

  const activePhrase = phrases.find((p) => timeSec >= p.start - 0.04 && timeSec <= p.end + 0.14);
  if (!activePhrase) return null;

  const startFrame = Math.round(activePhrase.start * FPS);
  const endFrame = Math.round(activePhrase.end * FPS);
  const enter = subtitleSpring(frame, Math.max(0, startFrame - 2));
  const exitOpacity = interpolate(frame, [endFrame, endFrame + 8], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const translateY = interpolate(enter, [0, 1], [16, 0]);
  const opacity = Math.min(enter, exitOpacity);
  const isEditorial = activePhrase.layout === "editorial";

  const alignItems = position === "bottom-left" ? "flex-start" : "center";
  const textAlign = position === "bottom-left" ? "left" : "center";

  return (
    <div
      style={{
        position: "absolute",
        left: SAFE_MARGIN.x,
        right: SAFE_MARGIN.x,
        bottom: SAFE_MARGIN.y - 4,
        display: "flex",
        flexDirection: "column",
        alignItems,
        pointerEvents: "none",
        zIndex: 30,
      }}
    >
      <div
        style={{
          opacity,
          transform: `translateY(${translateY}px)`,
          maxWidth: position === "bottom-left" ? 1240 : 1280,
          background: isEditorial ? "rgba(9, 9, 11, 0.92)" : "rgba(9, 9, 11, 0.86)",
          border: `1px solid ${isEditorial ? `${accentColor}55` : PALETTE.borderSubtle}`,
          borderRadius: 16,
          padding: isEditorial ? "16px 28px" : "14px 26px",
          boxShadow: "0 16px 40px rgba(0, 0, 0, 0.52)",
          fontFamily: FONT_FAMILY,
          fontSize: isEditorial ? 40 : 35,
          lineHeight: 1.32,
          textAlign,
          display: "flex",
          flexWrap: "wrap",
          justifyContent: position === "bottom-left" ? "flex-start" : "center",
          columnGap: 11,
          rowGap: 6,
        }}
      >
        {activePhrase.words.map((w, idx) => {
          const isActive = timeSec >= w.start - 0.03 && timeSec <= w.end + 0.05;
          const isSpoken = timeSec >= w.start - 0.03;
          const wordAccent =
            w.accentOverride ??
            (w.emphasis === "number" ? secondaryColor : accentColor);

          return (
            <KeywordHighlight
              key={`${activePhrase.id}-${idx}`}
              word={w.word}
              isActive={isActive}
              isSpoken={isSpoken}
              emphasis={w.emphasis ?? "normal"}
              accentColor={wordAccent}
              wordStartFrame={Math.round(w.start * FPS)}
            />
          );
        })}
      </div>
    </div>
  );
};
