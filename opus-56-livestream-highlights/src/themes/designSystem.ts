export const PALETTE = {
  nearBlack: "#09090B",
  surface: "rgba(9, 9, 11, 0.72)",
  surfaceStrong: "rgba(9, 9, 11, 0.86)",
  borderSubtle: "rgba(245, 245, 247, 0.14)",
  borderAccent: "rgba(245, 245, 247, 0.24)",
  softWhite: "#F5F5F7",
  mutedWhite: "rgba(245, 245, 247, 0.72)",
  dimWhite: "rgba(245, 245, 247, 0.48)",
  electricBlue: "#5B8CFF",
  cyanAccent: "#64E8FF",
  warmAmber: "#FFBF69",
} as const;

export interface HighlightTheme {
  id: string;
  accent: string;
  secondary: string;
  badgeBg: string;
  glowTint: string;
  treatmentLabel: string;
}

export const HIGHLIGHT_THEMES: Record<string, HighlightTheme> = {
  "01": {
    id: "01",
    accent: PALETTE.electricBlue,
    secondary: PALETTE.cyanAccent,
    badgeBg: "rgba(91, 140, 255, 0.16)",
    glowTint: "rgba(91, 140, 255, 0.28)",
    treatmentLabel: "ENGINEERING INSIGHT",
  },
  "02": {
    id: "02",
    accent: PALETTE.cyanAccent,
    secondary: PALETTE.electricBlue,
    badgeBg: "rgba(100, 232, 255, 0.14)",
    glowTint: "rgba(100, 232, 255, 0.25)",
    treatmentLabel: "ARCHITECTURE BREAKDOWN",
  },
  "03": {
    id: "03",
    accent: PALETTE.warmAmber,
    secondary: PALETTE.electricBlue,
    badgeBg: "rgba(255, 191, 105, 0.16)",
    glowTint: "rgba(255, 191, 105, 0.28)",
    treatmentLabel: "UNFILTERED LIVE MOMENT",
  },
  "04": {
    id: "04",
    accent: PALETTE.electricBlue,
    secondary: PALETTE.cyanAccent,
    badgeBg: "rgba(91, 140, 255, 0.16)",
    glowTint: "rgba(91, 140, 255, 0.24)",
    treatmentLabel: "INFRASTRUCTURE DEEP DIVE",
  },
  "05": {
    id: "05",
    accent: PALETTE.warmAmber,
    secondary: PALETTE.cyanAccent,
    badgeBg: "rgba(255, 191, 105, 0.16)",
    glowTint: "rgba(255, 191, 105, 0.26)",
    treatmentLabel: "FOUNDER PLAYBOOK",
  },
};

export const FONT_FAMILY = "'Inter Variable', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif";
export const MONO_FAMILY = "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace";

export const SAFE_MARGIN = {
  x: 76,
  y: 52,
} as const;
