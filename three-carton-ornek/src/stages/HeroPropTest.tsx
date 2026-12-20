import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig } from "../camera/CameraRig";
import { CharacterRig } from "../characters/CharacterRig";
import { HERO } from "../characters/specs";
import { LIGHT_PRESETS, Lighting } from "../world/lighting";
import { LyingBarrel, Plank, Stone } from "../props/Props";
import { solveLever } from "../props/lever";
import { toon } from "../world/toon";

// Kahraman nesneyi tek başına test eder: ilerleme 0 -> 1 -> 0, el kilidi işaretleri kırmızı küre.
export const HeroPropTest: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = frame / (durationInFrames - 1);
  const p = t < 0.5 ? t * 2 : 2 - t * 2;
  const lever = solveLever(p);
  const cam: [number, number, number] = [-0.25, 1.4, 15];
  const g1 = lever.grip(0.14);
  const g2 = lever.grip(0.3);
  return (
    <AbsoluteFill style={{ background: "#dfe7ee" }}>
      <ThreeCanvas width={1080} height={1920} shadows>
        <CameraRig pos={cam} target={[-0.2, 0.9, 0]} fov={42} />
        <Lighting preset={LIGHT_PRESETS.morning} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={toon("#d8c3a0")}>
          <planeGeometry args={[30, 30]} />
        </mesh>
        <Stone tilt={lever.stoneTilt} />
        <LyingBarrel />
        <Plank pose={{ center: lever.center, rotZ: lever.rotZ, visible: true }} />
        {[g1, g2, lever.shortEnd].map((g, i) => (
          <mesh key={i} position={g}>
            <sphereGeometry args={[0.04, 10, 8]} />
            <meshBasicMaterial color="red" />
          </mesh>
        ))}
        <CharacterRig
          spec={HERO}
          cam={cam}
          frame={frame}
          state={{
            pos: [g1[0], Math.max(0, g1[1] - (HERO.legLen * 0.98 + HERO.torsoH * 0.84 + HERO.armLen * 0.9)), 0.34],
            yaw: 0,
            lean: 0,
            squash: 1,
            expr: "strain",
            arms: "target",
            hands: [g1, g2],
            legs: "dangle",
          }}
        />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
