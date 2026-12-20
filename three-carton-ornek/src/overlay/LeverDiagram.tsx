import React from "react";
import { AbsoluteFill } from "remotion";
import { FPS } from "../timing/wordAnchors";
import { K } from "../story/director";
import { LeverState, PLANK, STONE, HERO_KG, torqueCheck } from "../props/lever";
import { projector, shotAt } from "../camera/shots";

// Kaldıraç diyagramı: noktalar 3B kameradan izdüşürülür, böylece kalasın üstüne oturur.
const INK = "#141414";
const fadeIn = (s: number, t0: number, d = 0.25) => Math.min(1, Math.max(0, (s - t0) / d));

export const LeverDiagram: React.FC<{ frame: number; total: number; lever: LeverState }> = ({ frame, total, lever }) => {
  const s = frame / FPS;
  if (s < K.kaldirac - 0.1 || s >= K.bana) return null;
  const cam = shotAt(frame, total);
  const P = projector(cam, 1080, 1920);
  const ful = P([0.21, 0.36, 0.3]);
  const longE = P([lever.longEnd[0], lever.longEnd[1] + 0.2, 0.3]);
  const shortE = P([lever.shortEnd[0], lever.shortEnd[1] + 0.2, 0.3]);
  const longLbl = P([(lever.longEnd[0] + 0.21) / 2, -0.05, 0.3]);
  const shortLbl = P([(lever.shortEnd[0] + 0.21) / 2 + 0.1, -0.05, 0.3]);
  const heroTop = P([lever.grip(0.28)[0], 1.75, 0.3]);
  const heroBot = P([lever.grip(0.28)[0], 1.42, 0.3]);
  const stoneTop = P([STONE.nearX + 0.15, 1.9, 0.3]);
  const stoneBot = P([STONE.nearX + 0.15, 1.45, 0.3]);
  const tq = torqueCheck();
  const a1 = fadeIn(s, K.kaldirac);
  const a2 = fadeIn(s, K.uzun);
  const a3 = fadeIn(s, K.kucuk);
  const a4 = fadeIn(s, K.kucuk + 0.45);
  const arrow = (x1: number, y1: number, x2: number, y2: number, color: string, op: number) => (
    <g opacity={op}>
      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={INK} strokeWidth={22} strokeLinecap="round" />
      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={color} strokeWidth={12} strokeLinecap="round" />
      <polygon
        points={`${x2 - 26},${y2 - Math.sign(y2 - y1) * 4} ${x2 + 26},${y2 - Math.sign(y2 - y1) * 4} ${x2},${y2 + Math.sign(y2 - y1) * 38}`}
        fill={color}
        stroke={INK}
        strokeWidth={7}
        strokeLinejoin="round"
      />
    </g>
  );
  const label = (x: number, y: number, text: string, bg: string, op: number, size = 60) => (
    <g opacity={op} transform={`translate(${x},${y})`}>
      <rect x={-text.length * size * 0.31 - 22} y={-size * 0.78} width={text.length * size * 0.62 + 44} height={size * 1.25} rx={22} fill={bg} stroke={INK} strokeWidth={7} />
      <text x={0} y={size * 0.2} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={900} fontSize={size} fill={INK}>
        {text}
      </text>
    </g>
  );
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920}>
        {/* dayanak üçgeni */}
        <g opacity={a1}>
          <polygon points={`${ful[0]},${ful[1] - 40} ${ful[0] - 34},${ful[1] + 22} ${ful[0] + 34},${ful[1] + 22}`} fill="#ffd23f" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
        </g>
        {/* kol uzunlukları */}
        <g opacity={a2}>
          <line x1={longE[0]} y1={longE[1]} x2={ful[0]} y2={ful[1] - 50} stroke="#2f6fe0" strokeWidth={14} strokeDasharray="4 22" strokeLinecap="round" />
          <line x1={shortE[0]} y1={shortE[1]} x2={ful[0]} y2={ful[1] - 50} stroke="#c8403a" strokeWidth={14} strokeDasharray="4 22" strokeLinecap="round" />
        </g>
        {label(longLbl[0], longLbl[1] + 70, `${String(PLANK.long).replace(".", ",")} m`, "#cfe0ff", a2)}
        {label(shortLbl[0], shortLbl[1] + 70, `${String(PLANK.short).replace(".", ",")} m`, "#ffd9d4", a2 * 0.999)}
        {/* kuvvet okları */}
        {arrow(heroTop[0], heroTop[1] - 140, heroBot[0], heroBot[1] - 60, "#2f6fe0", a3)}
        {label(heroTop[0] + 110, heroTop[1] - 215, `${HERO_KG} kg`, "#cfe0ff", a3)}
        {arrow(stoneBot[0], stoneBot[1] + 40, stoneTop[0], stoneTop[1] - 20, "#c8403a", a3)}
        {label(stoneTop[0] - 20, stoneTop[1] - 115, `${tq.edgeLoadKg} kg`, "#ffd9d4", a3)}
        {/* moment eşitliği */}
        <g opacity={a4} transform="translate(540,250)">
          <rect x={-470} y={-70} width={940} height={150} rx={34} fill="#fffaf0" stroke={INK} strokeWidth={9} />
          <text x={0} y={-8} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={900} fontSize={50} fill={INK}>
            35 kg × 3,2 m = 140 kg × 0,8 m
          </text>
          <text x={0} y={52} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={700} fontSize={36} fill="#5a4a3a">
            {`uzun kol 4 kat → kuvvet 4'te 1 (taş ${STONE.massKg} kg)`}
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};
