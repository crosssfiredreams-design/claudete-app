import React from "react";
import { Composition } from "remotion";
import { Video } from "./Video";
import T from "./tempo.json";

export const Root: React.FC = () => (
  <Composition id="Motion" component={Video} durationInFrames={Math.round(T.total * 30)} fps={30} width={1080} height={1920} />
);
