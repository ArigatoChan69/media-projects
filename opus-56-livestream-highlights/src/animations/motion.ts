import { spring, interpolate, Easing } from "remotion";

export const FPS = 60;

export const SPRING_MICRO = {
  damping: 22,
  stiffness: 320,
  mass: 0.6,
};

export const SPRING_SUBTITLE = {
  damping: 20,
  stiffness: 240,
  mass: 0.75,
};

export const SPRING_CARD = {
  damping: 22,
  stiffness: 170,
  mass: 0.9,
};

export const SPRING_SCENE = {
  damping: 24,
  stiffness: 130,
  mass: 1.0,
};

export function microSpring(frame: number, delayFrames = 0): number {
  return spring({
    frame: Math.max(0, frame - delayFrames),
    fps: FPS,
    config: SPRING_MICRO,
  });
}

export function cardSpring(frame: number, delayFrames = 0): number {
  return spring({
    frame: Math.max(0, frame - delayFrames),
    fps: FPS,
    config: SPRING_CARD,
  });
}

export function subtitleSpring(frame: number, delayFrames = 0): number {
  return spring({
    frame: Math.max(0, frame - delayFrames),
    fps: FPS,
    config: SPRING_SUBTITLE,
  });
}

export function smoothRange(
  frame: number,
  inStart: number,
  inEnd: number,
  outStart: number,
  outEnd: number
): number {
  const enter = interpolate(frame, [inStart, inEnd], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const exit = interpolate(frame, [outStart, outEnd], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });
  return Math.min(enter, exit);
}
