import React from "react";
import { useCurrentFrame, interpolate, Easing } from "remotion";
import { CameraKeyframe } from "../types";
import { FPS } from "../animations/motion";

interface SmoothCameraProps {
  keyframes: CameraKeyframe[];
  children: React.ReactNode;
}

export const SmoothCamera: React.FC<SmoothCameraProps> = ({ keyframes, children }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;

  if (!keyframes.length) {
    return <div style={{ width: "100%", height: "100%", overflow: "hidden" }}>{children}</div>;
  }

  let scale = keyframes[0].scale;
  let originX = keyframes[0].originX;
  let originY = keyframes[0].originY;

  for (let i = 0; i < keyframes.length - 1; i++) {
    const a = keyframes[i];
    const b = keyframes[i + 1];
    if (t >= a.time && t <= b.time) {
      const progress = interpolate(t, [a.time, b.time], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      });
      scale = a.scale + (b.scale - a.scale) * progress;
      originX = a.originX + (b.originX - a.originX) * progress;
      originY = a.originY + (b.originY - a.originY) * progress;
      break;
    } else if (t > b.time) {
      scale = b.scale;
      originX = b.originX;
      originY = b.originY;
    }
  }

  return (
    <div style={{ width: "100%", height: "100%", overflow: "hidden", position: "relative" }}>
      <div
        style={{
          width: "100%",
          height: "100%",
          transform: `scale(${scale.toFixed(4)})`,
          transformOrigin: `${originX.toFixed(2)}% ${originY.toFixed(2)}%`,
          willChange: "transform",
        }}
      >
        {children}
      </div>
    </div>
  );
};
