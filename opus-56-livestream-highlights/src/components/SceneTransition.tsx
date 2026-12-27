import React from "react";
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";
import { PALETTE } from "../themes/designSystem";

interface SceneTransitionProps {
  children: React.ReactNode;
}

export const SceneTransition: React.FC<SceneTransitionProps> = ({ children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const fadeIn = interpolate(frame, [0, 14], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const fadeOut = interpolate(frame, [durationInFrames - 18, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        backgroundColor: PALETTE.nearBlack,
        position: "relative",
        overflow: "hidden",
      }}
    >
      <div style={{ width: "100%", height: "100%", opacity: Math.min(fadeIn, fadeOut) }}>
        {children}
      </div>
    </div>
  );
};
