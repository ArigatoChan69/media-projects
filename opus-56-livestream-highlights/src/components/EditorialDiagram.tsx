import React from "react";
import { useCurrentFrame, interpolate, Easing } from "remotion";
import { FPS, cardSpring } from "../animations/motion";
import { FONT_FAMILY, MONO_FAMILY, PALETTE, SAFE_MARGIN } from "../themes/designSystem";
import { GlassOverlay } from "./GlassOverlay";

interface EditorialDiagramProps {
  clipId: string;
  accentColor: string;
  secondaryColor: string;
}

/**
 * Context-aware SaaS / Apple-keynote motion graphics tailored to what Farhan
 * is actively explaining in each highlight clip.
 */
export const EditorialDiagram: React.FC<EditorialDiagramProps> = ({
  clipId,
  accentColor,
  secondaryColor,
}) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;

  // Clip 01: Semantic Versioning (MAJOR.MINOR.PATCH) breakdown when he explains it
  if (clipId === "01" && t >= 4.5 && t <= 22.5) {
    const startF = Math.round(4.5 * FPS);
    const endF = Math.round(22.0 * FPS);
    const enter = cardSpring(frame, startF);
    const exit = interpolate(frame, [endF, endF + 20], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const activePart = t < 9.5 ? 0 : t < 15.0 ? 1 : 2;
    const parts = [
      { num: "2", label: "MAJOR", desc: "Breaking changes", color: accentColor },
      { num: "4", label: "MINOR", desc: "New features", color: secondaryColor },
      { num: "1", label: "PATCH", desc: "Bug fixes", color: PALETTE.mutedWhite },
    ];
    return (
      <div
        style={{
          position: "absolute",
          top: 136,
          right: SAFE_MARGIN.x,
          opacity: Math.min(enter, exit),
          transform: `translateY(${interpolate(enter, [0, 1], [16, 0])}px)`,
          zIndex: 20,
          pointerEvents: "none",
        }}
      >
        <GlassOverlay accentBorder={`${accentColor}44`} padding="18px 22px">
          <div
            style={{
              fontSize: 11,
              fontWeight: 700,
              letterSpacing: "0.14em",
              color: accentColor,
              marginBottom: 12,
              textTransform: "uppercase",
            }}
          >
            SEMANTIC VERSIONING
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            {parts.map((p, idx) => {
              const isFocus = idx === activePart || idx === 0;
              return (
                <React.Fragment key={p.label}>
                  <div
                    style={{
                      padding: "10px 14px",
                      borderRadius: 10,
                      background:
                        idx === activePart
                          ? `${p.color}24`
                          : "rgba(245, 245, 247, 0.05)",
                      border: `1px solid ${
                        idx === activePart ? p.color : "rgba(245, 245, 247, 0.1)"
                      }`,
                      textAlign: "center",
                      minWidth: 96,
                    }}
                  >
                    <div
                      style={{
                        fontFamily: MONO_FAMILY,
                        fontSize: 28,
                        fontWeight: 800,
                        color: isFocus ? p.color : PALETTE.softWhite,
                        lineHeight: 1.0,
                      }}
                    >
                      {p.num}
                    </div>
                    <div
                      style={{
                        fontSize: 11,
                        fontWeight: 700,
                        letterSpacing: "0.08em",
                        color: PALETTE.softWhite,
                        marginTop: 6,
                      }}
                    >
                      {p.label}
                    </div>
                    <div style={{ fontSize: 11, color: PALETTE.mutedWhite, marginTop: 2 }}>
                      {p.desc}
                    </div>
                  </div>
                  {idx < 2 && (
                    <span style={{ fontSize: 26, fontWeight: 800, color: PALETTE.dimWhite }}>
                      .
                    </span>
                  )}
                </React.Fragment>
              );
            })}
          </div>
        </GlassOverlay>
      </div>
    );
  }

  // Clip 02: Async / Await non-blocking request lane diagram
  if (clipId === "02" && t >= 22.0 && t <= 51.0) {
    const startF = Math.round(22.0 * FPS);
    const endF = Math.round(50.0 * FPS);
    const enter = cardSpring(frame, startF);
    const exit = interpolate(frame, [endF, endF + 24], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const isAsyncPhase = t >= 36.0;
    const lanes = [0, 1, 2, 3];

    return (
      <div
        style={{
          position: "absolute",
          top: 136,
          right: SAFE_MARGIN.x,
          width: 430,
          opacity: Math.min(enter, exit),
          transform: `translateY(${interpolate(enter, [0, 1], [16, 0])}px)`,
          zIndex: 20,
          pointerEvents: "none",
        }}
      >
        <GlassOverlay accentBorder={`${accentColor}44`} padding="18px 22px">
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: 12,
            }}
          >
            <span
              style={{
                fontSize: 11,
                fontWeight: 700,
                letterSpacing: "0.14em",
                color: accentColor,
                textTransform: "uppercase",
              }}
            >
              {isAsyncPhase ? "ASYNC / AWAIT · NON-BLOCKING" : "SEQUENTIAL · BLOCKING"}
            </span>
            <span
              style={{
                fontFamily: MONO_FAMILY,
                fontSize: 12,
                color: PALETTE.mutedWhite,
              }}
            >
              insertName()
            </span>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 9 }}>
            {lanes.map((lane) => {
              const cycle = isAsyncPhase
                ? ((t - 36.0 + lane * 0.22) % 2.0) / 2.0
                : Math.max(0, Math.min(1, ((t - 22.0) % 4.0) - lane));
              const barPct = interpolate(cycle, [0, 1], [8, 100], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
                easing: Easing.out(Easing.cubic),
              });
              return (
                <div key={lane} style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <span
                    style={{
                      fontFamily: MONO_FAMILY,
                      fontSize: 12,
                      color: PALETTE.mutedWhite,
                      width: 58,
                    }}
                  >
                    Req #{lane + 1}
                  </span>
                  <div
                    style={{
                      flex: 1,
                      height: 10,
                      borderRadius: 6,
                      background: "rgba(245, 245, 247, 0.08)",
                      overflow: "hidden",
                    }}
                  >
                    <div
                      style={{
                        width: `${barPct}%`,
                        height: "100%",
                        borderRadius: 6,
                        background: isAsyncPhase ? accentColor : "rgba(255, 191, 105, 0.78)",
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
          <div style={{ marginTop: 12, fontSize: 12.5, color: PALETTE.mutedWhite }}>
            {isAsyncPhase
              ? "100 requests enter concurrently without blocking the thread."
              : "Each request waits for the previous one to finish."}
          </div>
        </GlassOverlay>
      </div>
    );
  }

  // Clip 04: Screenshot Loop vs Real-Time Screen Stream comparison
  if (clipId === "04" && t >= 14.0 && t <= 52.0) {
    const startF = Math.round(14.0 * FPS);
    const endF = Math.round(51.0 * FPS);
    const enter = cardSpring(frame, startF);
    const exit = interpolate(frame, [endF, endF + 24], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const highlightV2 = t >= 38.0;

    return (
      <div
        style={{
          position: "absolute",
          top: 136,
          right: SAFE_MARGIN.x,
          width: 440,
          opacity: Math.min(enter, exit),
          transform: `translateY(${interpolate(enter, [0, 1], [16, 0])}px)`,
          zIndex: 20,
          pointerEvents: "none",
        }}
      >
        <GlassOverlay accentBorder={`${accentColor}44`} padding="18px 22px">
          <div
            style={{
              fontSize: 11,
              fontWeight: 700,
              letterSpacing: "0.14em",
              color: accentColor,
              marginBottom: 12,
              textTransform: "uppercase",
            }}
          >
            COMPUTER USE ARCHITECTURE
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <div
              style={{
                padding: "11px 14px",
                borderRadius: 10,
                background: !highlightV2 ? "rgba(245,245,247,0.08)" : "rgba(245,245,247,0.04)",
                border: `1px solid ${!highlightV2 ? PALETTE.borderAccent : PALETTE.borderSubtle}`,
              }}
            >
              <div style={{ fontSize: 13, fontWeight: 700, color: PALETTE.softWhite }}>
                V1 · Screenshot Polling
              </div>
              <div style={{ fontSize: 12.5, color: PALETTE.mutedWhite, marginTop: 3 }}>
                Capture frame → send to model → decide → act
              </div>
            </div>
            <div
              style={{
                padding: "11px 14px",
                borderRadius: 10,
                background: highlightV2 ? `${secondaryColor}1F` : "rgba(245,245,247,0.04)",
                border: `1px solid ${highlightV2 ? secondaryColor : PALETTE.borderSubtle}`,
              }}
            >
              <div
                style={{
                  fontSize: 13,
                  fontWeight: 700,
                  color: highlightV2 ? secondaryColor : PALETTE.softWhite,
                }}
              >
                V2 · Real-Time Desktop Stream Adapter
              </div>
              <div style={{ fontSize: 12.5, color: PALETTE.mutedWhite, marginTop: 3 }}>
                Direct live display feed → faster agent perception
              </div>
            </div>
          </div>
        </GlassOverlay>
      </div>
    );
  }

  // Clip 05: Old GTM (1 Channel) vs AI Era GTM (Multi-Channel, Stay Human)
  if (clipId === "05" && t >= 12.0 && t <= 48.0) {
    const startF = Math.round(12.0 * FPS);
    const endF = Math.round(47.0 * FPS);
    const enter = cardSpring(frame, startF);
    const exit = interpolate(frame, [endF, endF + 24], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const isAiEra = t >= 21.0;

    return (
      <div
        style={{
          position: "absolute",
          top: 136,
          right: SAFE_MARGIN.x,
          width: 420,
          opacity: Math.min(enter, exit),
          transform: `translateY(${interpolate(enter, [0, 1], [16, 0])}px)`,
          zIndex: 20,
          pointerEvents: "none",
        }}
      >
        <GlassOverlay accentBorder={`${accentColor}44`} padding="18px 22px">
          <div
            style={{
              fontSize: 11,
              fontWeight: 700,
              letterSpacing: "0.14em",
              color: accentColor,
              marginBottom: 12,
              textTransform: "uppercase",
            }}
          >
            GO-TO-MARKET SHIFT
          </div>
          <div style={{ display: "flex", gap: 10 }}>
            <div
              style={{
                flex: 1,
                padding: "12px",
                borderRadius: 10,
                background: !isAiEra ? "rgba(245,245,247,0.09)" : "rgba(245,245,247,0.03)",
                border: `1px solid ${!isAiEra ? PALETTE.borderAccent : PALETTE.borderSubtle}`,
              }}
            >
              <div style={{ fontSize: 11, fontWeight: 700, color: PALETTE.dimWhite }}>BEFORE AI</div>
              <div style={{ fontSize: 15, fontWeight: 700, color: PALETTE.softWhite, marginTop: 4 }}>
                1 Channel
              </div>
              <div style={{ fontSize: 12, color: PALETTE.mutedWhite, marginTop: 4 }}>
                Manual cold email only
              </div>
            </div>
            <div
              style={{
                flex: 1,
                padding: "12px",
                borderRadius: 10,
                background: isAiEra ? `${accentColor}1E` : "rgba(245,245,247,0.03)",
                border: `1px solid ${isAiEra ? accentColor : PALETTE.borderSubtle}`,
              }}
            >
              <div style={{ fontSize: 11, fontWeight: 700, color: accentColor }}>AI ERA</div>
              <div style={{ fontSize: 15, fontWeight: 700, color: PALETTE.softWhite, marginTop: 4 }}>
                Multi-Channel
              </div>
              <div style={{ fontSize: 12, color: PALETTE.mutedWhite, marginTop: 4 }}>
                Email · Proposals · Collabs · Human
              </div>
            </div>
          </div>
        </GlassOverlay>
      </div>
    );
  }

  return null;
};
