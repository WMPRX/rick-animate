import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig } from "./camera/CameraRig";
import { shotAt } from "./camera/shots";
import { CharacterRig } from "./characters/CharacterRig";
import { HarborWorld } from "./world/HarborWorld";
import { LIGHT_PRESETS, Lighting } from "./world/lighting";
import { toon } from "./world/toon";
import { Dust, LyingBarrel, Plank, Rope, Stone } from "./props/Props";
import { direct } from "./story/director";
import { Captions } from "./overlay/Captions";
import { LeverDiagram } from "./overlay/LeverDiagram";

const preset = LIGHT_PRESETS.morning;

const Clouds: React.FC<{ frame: number }> = ({ frame }) => (
  <>
    {[
      [-30, 18, -70, 1.4],
      [5, 22, -80, 1.8],
      [34, 16, -72, 1.2],
      [-8, 13, -60, 0.9],
    ].map(([x, y, z, s], i) => (
      <group key={i} position={[x + frame * 0.01 * (i + 1), y, z]} scale={s}>
        {[
          [0, 0, 0, 3],
          [3, -0.6, 0.5, 2.3],
          [-3, -0.8, 0.3, 2.1],
          [1.2, 1.4, -0.4, 2.2],
        ].map(([cx, cy, cz, r], j) => (
          <mesh key={j} position={[cx, cy, cz]} material={toon("#ffffff")}>
            <sphereGeometry args={[r, 18, 12]} />
          </mesh>
        ))}
      </group>
    ))}
  </>
);

export const MainShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const cam = shotAt(frame, durationInFrames);
  const scene = direct(frame);
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${preset.bgTop} 0%, ${preset.bgBottom} 62%)` }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ alpha: true, antialias: true }}>
        <CameraRig pos={cam.pos} target={cam.target} fov={cam.fov} />
        <Lighting preset={preset} />
        <Clouds frame={frame} />
        <HarborWorld frame={frame} />
        <Stone tilt={scene.stoneTilt} jitter={scene.stoneJitter} />
        <LyingBarrel />
        <Plank pose={scene.plank} />
        {scene.ropes.map((pts, i) => (
          <Rope key={i} points={pts} />
        ))}
        {scene.dust.map((d, i) => (
          <Dust key={i} at={d.at} t={d.t} spread={d.spread} seed={d.seed} />
        ))}
        {scene.actors.map(({ spec, state }) => (
          <CharacterRig key={spec.id} spec={spec} state={state} cam={cam.pos} frame={frame} />
        ))}
      </ThreeCanvas>
      <LeverDiagram frame={frame} total={durationInFrames} lever={scene.lever} />
      <Captions frame={frame} />
    </AbsoluteFill>
  );
};
