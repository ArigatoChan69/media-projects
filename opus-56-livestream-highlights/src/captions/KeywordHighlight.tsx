import React from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { FPS, microSpring } from "../animations/motion";
import { PALETTE } from "../themes/designSystem";

interface KeywordHighlightProps {
  word: string;
  isActive: boolean;
  isSpoken: boolean;
  emphasis: "normal" | "keyword" | "number" | "impact";
  accentColor: string;
  wordStartFrame: number;
}

export const KeywordHighlight: React.FC<KeywordHighlightProps> = ({
  word,
  isActive,
  isSpoken,
  emphasis,
  accentColor,
  wordStartFrame,
}) => {
  const frame = useCurrentFrame();
  const pop = isActive || isSpoken ? microSpring(frame, wordStartFrame) : 0;

  const isSpecial = emphasis !== "normal";
  const scale = isActive
    ? emphasis === "number" || emphasis === "impact"
      ? interpolate(pop, [0, 1], [0.94, 1.09])
      : emphasis === "keyword"
      ? interpolate(pop, [0, 1], [0.97, 1.05])
      : interpolate(pop, [0, 1], [0.99, 1.02])
    : 1;

  const underlineScale =
    isSpecial && (isActive || isSpoken) ? interpolate(pop, [0, 1], [0, 1]) : 0;

  let color: string = isSpoken ? PALETTE.softWhite : "rgba(245, 245, 247, 0.48)";
  let fontWeight = 500;

  if (isActive) {
    color = isSpecial ? accentColor : PALETTE.softWhite;
    fontWeight = emphasis === "impact" || emphasis === "number" ? 800 : emphasis === "keyword" ? 700 : 650;
  } else if (isSpoken && isSpecial) {
    color = accentColor;
    fontWeight = emphasis === "impact" || emphasis === "number" ? 750 : 650;
  }

  return (
    <span
      style={{
        display: "inline-block",
        position: "relative",
        color,
        fontWeight,
        transform: `scale(${scale})`,
        transformOrigin: "center bottom",
        transition: "color 80ms linear",
        padding: emphasis === "impact" ? "0 3px" : "0 1px",
        letterSpacing: emphasis === "number" ? "-0.02em" : "-0.01em",
        fontVariantNumeric: emphasis === "number" ? "tabular-nums" : "normal",
      }}
    >
      {word}
      {isSpecial && (
        <span
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: -4,
            height: emphasis === "impact" ? 3 : 2.5,
            borderRadius: 2,
            background: accentColor,
            transform: `scaleX(${underlineScale})`,
            transformOrigin: "left center",
            opacity: isActive ? 0.95 : 0.65,
          }}
        />
      )}
    </span>
  );
};
