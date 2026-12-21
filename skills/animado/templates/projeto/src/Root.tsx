import React from "react";
import { Composition } from "remotion";
import { MarVideo, MAR_FRAMES } from "./videos/mar/Mar";
import { MarCapa } from "./videos/mar/Capa";
export const Root: React.FC = () => (
  <>
    <Composition id="MarVideo" component={MarVideo} durationInFrames={MAR_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="MarCapa" component={MarCapa} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
