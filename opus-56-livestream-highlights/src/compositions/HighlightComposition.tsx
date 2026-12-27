import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile } from "remotion";
import "@fontsource-variable/inter";
import { HighlightClipConfig } from "../types";
import { HIGHLIGHT_THEMES } from "../themes/designSystem";
import { FPS } from "../animations/motion";
import { SceneTransition } from "../components/SceneTransition";
import { SmoothCamera } from "../components/SmoothCamera";
import { EditorialHeadline } from "../components/EditorialHeadline";
import { SpeakerFocus } from "../components/SpeakerFocus";
import { InformationCard } from "../components/InformationCard";
import { AnimatedQuote } from "../components/AnimatedQuote";
import { AnimatedCounter } from "../components/AnimatedCounter";
import { AudioReactiveAccent } from "../components/AudioReactiveAccent";
import { EditorialDiagram } from "../components/EditorialDiagram";
import { AnimatedCaption } from "../captions/AnimatedCaption";

export interface HighlightCompositionProps extends Record<string, unknown> {
  config: HighlightClipConfig;
}

export const HighlightComposition: React.FC<HighlightCompositionProps> = ({ config }) => {
  const theme = HIGHLIGHT_THEMES[config.id] ?? HIGHLIGHT_THEMES["01"];

  return (
    <AbsoluteFill>
      <SceneTransition>
        {/* 1. Primary 1080p60 Source Footage with Smooth Speaker-Focused Camera */}
        <SmoothCamera keyframes={config.cameraKeyframes}>
          <OffthreadVideo
            src={staticFile(`clips/${config.videoFile}`)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
            }}
          />
        </SmoothCamera>

        {/* 2. Subtle bottom contrast scrim ONLY for subtitle legibility (no fake black bars) */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 0,
            height: 230,
            background:
              "linear-gradient(to top, rgba(9, 9, 11, 0.72) 0%, rgba(9, 9, 11, 0.25) 55%, rgba(9, 9, 11, 0) 100%)",
            pointerEvents: "none",
            zIndex: 10,
          }}
        />

        {/* 3. Subtle top vignette for header legibility */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 0,
            height: 150,
            background:
              "linear-gradient(to bottom, rgba(9, 9, 11, 0.45) 0%, rgba(9, 9, 11, 0) 100%)",
            pointerEvents: "none",
            zIndex: 10,
          }}
        />

        {/* 4. Opening Editorial Headline (first 0.1s - 4.2s) */}
        <EditorialHeadline
          treatmentLabel={theme.treatmentLabel}
          headline={config.headline}
          subheadline={config.subheadline}
          accentColor={theme.accent}
          startSec={0.08}
          endSec={4.2}
        />

        {/* 5. Speaker Attribution & Top Timeline Progress */}
        <SpeakerFocus
          speakerName={config.speakerName}
          speakerRole={config.speakerRole}
          accentColor={theme.accent}
          clipNumber={config.id}
          durationSec={config.durationSec}
        />

        {/* 6. Context-Aware Motion Graphics: Info Cards, Quotes, Counters, Diagrams */}
        {config.infoCards.map((cue) => (
          <InformationCard key={cue.id} cue={cue} accentColor={theme.accent} />
        ))}
        {config.quotes.map((cue) => (
          <AnimatedQuote key={cue.id} cue={cue} accentColor={theme.accent} />
        ))}
        {config.counters.map((cue) => (
          <AnimatedCounter key={cue.id} cue={cue} accentColor={theme.accent} />
        ))}
        <EditorialDiagram
          clipId={config.id}
          accentColor={theme.accent}
          secondaryColor={theme.secondary}
        />

        {/* 7. Subtle Audio-Reactive Voice Activity Indicator */}
        <AudioReactiveAccent
          envelope={config.audioEnvelope}
          accentColor={theme.accent}
        />

        {/* 8. Kinetic Word-Level Animated Subtitles */}
        <AnimatedCaption
          phrases={config.phrases}
          accentColor={theme.accent}
          secondaryColor={theme.secondary}
          position={config.captionPosition}
        />

        {/* 9. Subtle Studio UI Sound Effects Synchronized to Motion Cues */}
        {config.sfxCues.map((sfx, idx) => (
          <Sequence
            key={`${sfx.file}-${idx}`}
            from={Math.max(0, Math.round(sfx.time * FPS))}
            durationInFrames={36}
          >
            <Audio
              src={staticFile(`audio/${sfx.file}`)}
              volume={sfx.volume ?? 0.35}
            />
          </Sequence>
        ))}
      </SceneTransition>
    </AbsoluteFill>
  );
};
