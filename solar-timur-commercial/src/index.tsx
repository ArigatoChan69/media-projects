import { Poster } from "./scenes/Poster";
import { Services } from "./scenes/Services";
import { Savings } from "./scenes/Savings";
import { Dashboard } from "./scenes/Dashboard";
import { Solar } from "./scenes/Solar";
import React from "react";
import {
  AbsoluteFill,
  Composition,
  Audio,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  registerRoot,
  delayRender,
  continueRender,
  cancelRender,
} from "remotion";
import { fps, cuts } from "./config/film";
import { World, View } from "./components/move";
import { Opening } from "./scenes/Bills";
import { Brand } from "./scenes/Brand";
const ready = delayRender("Inter Latin");
const face = new FontFace(
  "Inter",
  "url(" + staticFile("fonts/Inter.woff2") + ")",
  { weight: "100 900" },
);
face
  .load()
  .then(() => {
    document.fonts.add(face);
    continueRender(ready);
  })
  .catch(cancelRender);
function Film({
  solo = false,
  alpha = false,
  audio = false,
}: {
  solo?: boolean;
  alpha?: boolean;
  audio?: boolean;
}) {
  const frame = useCurrentFrame(),
    { width, height } = useVideoConfig(),
    v = width < height,
    w = v ? 1080 : 1920,
    h = v ? 1920 : 1080;
  const f = solo ? frame + cuts[3] : frame,
    a = { f, v, w, h };
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div
        style={{
          width: w,
          height: h,
          position: "absolute",
          transformOrigin: "0 0",
          transform: "scale(" + width / w + ")",
          fontFamily: "Inter",
          fontVariantNumeric: "tabular-nums",
          color: "#171d2d",
        }}
      >
        {!alpha && <World {...a} />}
        {solo ? (
          <Brand {...a} solo alpha={alpha} />
        ) : (
          <>
            {f < cuts[2] && <Opening {...a} />}
            {f >= cuts[7] && f < cuts[8] && <Services {...a} />}
            {f >= cuts[6] && f < cuts[7] && <Savings {...a} />}
            {f >= cuts[5] && f < cuts[6] && <Dashboard {...a} />}
            {((f >= cuts[2] && f < cuts[3]) ||
              (f >= cuts[4] && f < cuts[5])) && <Solar {...a} />}
            {f >= cuts[3] && f < cuts[4] && <Brand {...a} />}
            {f >= cuts[8] && <Brand {...a} end />}
          </>
        )}
      </div>
      {audio && (
        <Audio src={staticFile(solo ? "audio/sting.wav" : "audio/mix.wav")} />
      )}
    </AbsoluteFill>
  );
}
function Root() {
  return (
    <>
      <Composition
        id="Thumbnail"
        component={Poster}
        width={3840}
        height={2160}
        fps={fps}
        durationInFrames={1}
      />
      {["Wide", "Vertical", "Logo", "Alpha"].map((id, i) => (
        <Composition
          key={id}
          id={id}
          component={Film}
          durationInFrames={i >= 2 ? 240 : cuts[9]}
          width={[3840, 1080, 1920, 1920][i]}
          height={[2160, 1920, 1080, 1080][i]}
          fps={fps}
          defaultProps={{ solo: i >= 2, alpha: i === 3, audio: true }}
        />
      ))}
    </>
  );
}
registerRoot(Root);
