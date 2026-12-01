import React from "react";
import { Composition } from "remotion";
import { TOTAL_FRAMES, Wrapped } from "./Wrapped";

export const Root: React.FC = () => (
  <Composition
    id="Wrapped"
    component={Wrapped}
    durationInFrames={TOTAL_FRAMES}
    fps={30}
    width={1080}
    height={1920}
  />
);
