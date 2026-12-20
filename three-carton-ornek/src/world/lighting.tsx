import React from "react";

export interface LightPreset {
  sunColor: string;
  sunIntensity: number;
  sunPos: [number, number, number];
  hemiSky: string;
  hemiGround: string;
  hemiIntensity: number;
  fogColor: string;
  bgTop: string;
  bgBottom: string;
}

// Önce ışık: alçak sıcak güneş + serin mavi gölge dolgusu.
export const LIGHT_PRESETS: Record<"morning" | "harvest" | "sunset" | "night", LightPreset> = {
  harvest: {
    sunColor: "#ffeacb",
    sunIntensity: 2.6,
    sunPos: [28, 16, 18],
    hemiSky: "#8aa6f6",
    hemiGround: "#6b5544",
    hemiIntensity: 1.05,
    fogColor: "#f3e2cc",
    bgTop: "#9cc3ef",
    bgBottom: "#f6e3c7",
  },
  morning: {
    sunColor: "#fff1d6",
    sunIntensity: 2.5,
    sunPos: [-22, 15, 20],
    hemiSky: "#9ec5ff",
    hemiGround: "#6e665c",
    hemiIntensity: 1.15,
    fogColor: "#e7eef2",
    bgTop: "#7fb2ea",
    bgBottom: "#f4e8d4",
  },
  sunset: {
    sunColor: "#ff9e64",
    sunIntensity: 2.9,
    sunPos: [35, 7, -12],
    hemiSky: "#5f6fb8",
    hemiGround: "#473238",
    hemiIntensity: 0.9,
    fogColor: "#d99275",
    bgTop: "#5f6fb8",
    bgBottom: "#f0a070",
  },
  night: {
    sunColor: "#a8c7ff",
    sunIntensity: 1.1,
    sunPos: [-18, 26, -15],
    hemiSky: "#2a3b6e",
    hemiGround: "#171c2b",
    hemiIntensity: 0.75,
    fogColor: "#1b243b",
    bgTop: "#0b1020",
    bgBottom: "#22305a",
  },
};

export const Lighting: React.FC<{ preset: LightPreset }> = ({ preset }) => (
  <>
    <hemisphereLight args={[preset.hemiSky, preset.hemiGround, preset.hemiIntensity]} />
    <directionalLight
      color={preset.sunColor}
      intensity={preset.sunIntensity}
      position={preset.sunPos}
      castShadow
      shadow-mapSize-width={2048}
      shadow-mapSize-height={2048}
      shadow-camera-left={-14}
      shadow-camera-right={14}
      shadow-camera-top={14}
      shadow-camera-bottom={-14}
      shadow-camera-near={1}
      shadow-camera-far={90}
      shadow-bias={-0.0006}
      shadow-normalBias={0.02}
    />
    <fog attach="fog" args={[preset.fogColor, 22, 70]} />
  </>
);
