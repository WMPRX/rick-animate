import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CharacterRig, Vec3 } from "../characters/CharacterRig";
import { BLACKSMITH, CAPTAIN, CAPTAIN_2, HERO } from "../characters/specs";
import { CameraRig } from "../camera/CameraRig";

// Beş açılı dönüş kontrolü + siluet testi (silhouetteMode).
export const CharacterStage: React.FC<{ silhouetteMode?: boolean }> = ({ silhouetteMode = false }) => {
  const frame = useCurrentFrame();
  const cam: Vec3 = [0, 2.6, 21];
  const yaws = [0, Math.PI / 2, Math.PI / 4, -Math.PI / 2, Math.PI];
  const rows = [CAPTAIN, BLACKSMITH, CAPTAIN_2, HERO];
  return (
    <AbsoluteFill style={{ background: silhouetteMode ? "#ffffff" : "#3c4a5c" }}>
      <ThreeCanvas width={1080} height={1920}>
        <CameraRig pos={cam} target={[0, 2.6, 0]} fov={42} />
        {rows.map((spec, r) =>
          yaws.map((yaw, i) => (
            <CharacterRig
              key={`${r}-${i}`}
              spec={spec}
              cam={cam}
              frame={frame}
              silhouette={silhouetteMode}
              state={{
                pos: [(i - 2) * 1.75, (3 - r) * 2.75 - 2.6, -r * 0.01],
                yaw: yaw + (frame / 90) * Math.PI * 2 * 0,
                lean: 0,
                squash: 1,
                expr: spec.kind === "captain" ? "angry" : spec.kind === "hero" ? "confident" : "happy",
                arms: spec.kind === "hero" ? "hips" : "hang",
                legs: "stand",
              }}
            />
          )),
        )}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
