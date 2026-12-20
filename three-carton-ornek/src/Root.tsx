import React from "react";
import { Composition } from "remotion";
import { MainShort } from "./ShortVideo";
import { CharacterStage } from "./stages/CharacterStage";
import { HeroPropTest } from "./stages/HeroPropTest";

export const RemotionRoot = () => (
  <>
    <Composition id="MainShort" component={MainShort} durationInFrames={900} fps={30} width={1080} height={1920} />
    <Composition id="CharacterStage" component={CharacterStage} durationInFrames={90} fps={30} width={1080} height={1920} defaultProps={{ silhouetteMode: false }} />
    <Composition id="HeroPropTest" component={HeroPropTest} durationInFrames={120} fps={30} width={1080} height={1920} />
  </>
);
