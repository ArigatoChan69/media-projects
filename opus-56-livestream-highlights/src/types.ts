export interface CaptionWord {
  word: string;
  start: number; // seconds relative to trimmed clip start
  end: number;
  emphasis?: "normal" | "keyword" | "number" | "impact";
  accentOverride?: string;
}

export interface CaptionPhrase {
  id: number;
  start: number;
  end: number;
  words: CaptionWord[];
  layout?: "standard" | "editorial";
}

export interface CameraKeyframe {
  time: number; // seconds
  scale: number; // 1.00 - 1.15
  originX: number; // 0 - 100 (%)
  originY: number; // 0 - 100 (%)
}

export interface InfoCardCue {
  id: string;
  start: number;
  end: number;
  eyebrow: string;
  title: string;
  body?: string;
  items?: { label: string; value: string; highlight?: boolean }[];
  position: "top-left" | "top-right" | "mid-left" | "mid-right";
}

export interface QuoteCue {
  id: string;
  start: number;
  end: number;
  quote: string;
  attribution?: string;
  position: "top-left" | "top-right" | "mid-left";
}

export interface CounterCue {
  id: string;
  start: number;
  end: number;
  from: number;
  to: number;
  prefix?: string;
  suffix?: string;
  label: string;
  sublabel?: string;
  position: "top-right" | "top-left" | "mid-right";
}

export interface SfxCue {
  time: number;
  file: "sfx_tick.wav" | "sfx_whoosh.wav" | "sfx_chime.wav" | "sfx_impact.wav";
  volume?: number;
}

export interface HighlightClipConfig {
  id: string;
  compositionId: string;
  videoFile: string;
  durationSec: number;
  headline: string;
  subheadline: string;
  speakerName: string;
  speakerRole: string;
  webcamRegion?: {
    xPct: number;
    yPct: number;
    wPct: number;
    hPct: number;
  };
  captionPosition: "bottom-center" | "bottom-left";
  cameraKeyframes: CameraKeyframe[];
  phrases: CaptionPhrase[];
  infoCards: InfoCardCue[];
  quotes: QuoteCue[];
  counters: CounterCue[];
  sfxCues: SfxCue[];
  audioEnvelope: number[]; // sampled at 10Hz (0.0 - 1.0)
}
