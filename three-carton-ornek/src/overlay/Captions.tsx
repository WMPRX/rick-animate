import React from "react";
import { AbsoluteFill } from "remotion";
import { FPS, SCRIPT, STAMPS } from "../timing/wordAnchors";

// Ses olmadığı için anlatım ekranda: kelimeler kendi zamanlarında belirir, o anki kelime vurgulanır.
export const Captions: React.FC<{ frame: number }> = ({ frame }) => {
  const s = frame / FPS;
  const idx = SCRIPT.findIndex((l, i) => {
    const next = SCRIPT[i + 1];
    return s >= l.start - 0.12 && s < (next ? next.start - 0.12 : l.end + 2);
  });
  if (idx < 0) return null;
  const line = SCRIPT[idx];
  const words = STAMPS.filter((w) => w.line === line.line);
  const isQuote = line.line === "L11";
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 330 }}>
      <div
        style={{
          maxWidth: 940,
          textAlign: "center",
          lineHeight: 1.12,
          fontFamily: "Inter, 'DejaVu Sans', sans-serif",
          fontWeight: 900,
          fontSize: isQuote ? 66 : 78,
          letterSpacing: -0.5,
        }}
      >
        {words.map((w, i) => {
          const spoken = s >= w.start - 0.03;
          const current = spoken && s < w.end + 0.04;
          const k = Math.min(1, Math.max(0, (s - w.start + 0.03) / 0.12));
          const scale = spoken ? 0.82 + 0.18 * (1 - Math.pow(1 - k, 3)) + (current ? 0.06 : 0) : 0.82;
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                margin: "0 10px",
                color: current ? "#ffd23f" : "#ffffff",
                opacity: spoken ? 1 : 0,
                transform: `scale(${scale})`,
                WebkitTextStroke: "14px #141414",
                paintOrder: "stroke fill",
                textShadow: "0 8px 0 rgba(20,20,20,0.55)",
              }}
            >
              {w.word.toLocaleUpperCase("tr-TR")}
            </span>
          );
        })}
        {isQuote && s > line.end - 0.4 && (
          <div
            style={{
              marginTop: 18,
              fontSize: 46,
              fontWeight: 800,
              color: "#ffffff",
              WebkitTextStroke: "10px #141414",
              paintOrder: "stroke fill",
              opacity: Math.min(1, (s - (line.end - 0.4)) / 0.3),
            }}
          >
            — ARŞİMET
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
