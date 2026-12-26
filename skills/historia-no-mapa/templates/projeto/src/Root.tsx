import React from "react";
import { Composition } from "remotion";
import { Video } from "./Video";
import T from "./tempo.json";
import { Longo } from "./longo/Longo";
import P from "./longo/plano.json";

export const Root: React.FC = () => (
  <>
  <Composition id="Motion" component={Video} durationInFrames={Math.round(T.total * 30)} fps={30} width={1920} height={1080} />
  <Composition id="Longo" component={Longo} durationInFrames={Math.round(P.total * 30)} fps={30} width={1920} height={1080} />
  </>
);
