import React from "react";
import { Composition } from "remotion";
import { HighlightComposition } from "./compositions/HighlightComposition";
import { HIGHLIGHTS_DATA } from "./data/highlightsData";
import { FPS } from "./animations/motion";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {HIGHLIGHTS_DATA.map((clip) => (
        <Composition
          key={clip.compositionId}
          id={clip.compositionId}
          component={HighlightComposition}
          durationInFrames={Math.round(clip.durationSec * FPS)}
          fps={FPS}
          width={1920}
          height={1080}
          defaultProps={{ config: clip }}
        />
      ))}
    </>
  );
};
