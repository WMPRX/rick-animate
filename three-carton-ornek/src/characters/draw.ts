// 2B-3B karakter kartları için tuval çizimleri. Beş açılı referans sayfasındaki
// görünümler: ön (front), üç çeyrek (q), profil (side) ve arka (back). Sol profiller
// sağ profilin aynalanmasıyla elde edilir.
import * as THREE from "three";
import { CharacterSpec, Expr, FACE, INK } from "./specs";

export type View = "front" | "q" | "side" | "back";
export const TURN: Record<View, number> = { front: 0, q: 0.58, side: 0.88, back: 0 };

const S = 512;
const LW = 11; // mürekkep kalınlığı (px)
export const HEAD_R = 150; // tuvalde baş yarıçapı
export const HEAD_CY = 300; // tuvalde baş merkezi (y)

const cache = new Map<string, THREE.CanvasTexture>();

function makeCanvas(w: number, h: number) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d")!;
  ctx.lineJoin = "round";
  ctx.lineCap = "round";
  return { c, ctx };
}

function toTexture(c: HTMLCanvasElement, silhouette: boolean) {
  if (silhouette) {
    const ctx = c.getContext("2d")!;
    ctx.globalCompositeOperation = "source-in";
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.globalCompositeOperation = "source-over";
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.needsUpdate = true;
  return t;
}

const ink = (ctx: CanvasRenderingContext2D, w = LW) => {
  ctx.lineWidth = w;
  ctx.strokeStyle = INK;
  ctx.stroke();
};

// ---------------------------------------------------------------- yüz
function drawFace(
  ctx: CanvasRenderingContext2D,
  spec: CharacterSpec,
  cx: number,
  cy: number,
  R: number,
  turn: number,
  expr: Expr,
) {
  const fx = cx + turn * R * 0.55;
  const spread = R * 0.33 * (1 - turn * 0.5);
  let eyes = [fx - spread, fx + spread];
  if (turn > 0.7) eyes = [fx + spread * 0.55];
  const eyeY = cy - R * 0.04;
  const heavyBrows = spec.kind === "captain";
  const browW = heavyBrows ? 17 : 10;

  // kaşlar
  const brow = (ex: number, side: number) => {
    ctx.beginPath();
    const w = R * 0.17;
    switch (expr) {
      case "angry":
      case "strain": {
        // dış uç yukarı, iç uç aşağı (V); side: -1 sol göz, +1 sağ göz
        ctx.moveTo(ex + side * w, eyeY - R * 0.31);
        ctx.lineTo(ex - side * w, eyeY - R * 0.17);
        break;
      }
      case "shock":
        ctx.arc(ex, eyeY - R * 0.2, w, Math.PI * 1.15, Math.PI * 1.85);
        break;
      case "confident":
        ctx.moveTo(ex + side * w, eyeY - R * 0.3);
        ctx.quadraticCurveTo(ex, eyeY - R * 0.3, ex - side * w, eyeY - R * 0.22);
        break;
      case "happy":
        ctx.arc(ex, eyeY - R * 0.12, w, Math.PI * 1.2, Math.PI * 1.8);
        break;
      case "dazed":
        ctx.moveTo(ex - w, eyeY - R * 0.27);
        ctx.lineTo(ex + w, eyeY - R * 0.24);
        break;
      default:
        if (heavyBrows) {
          ctx.moveTo(ex + side * w, eyeY - R * 0.3);
          ctx.lineTo(ex - side * w, eyeY - R * 0.22);
        } else return;
    }
    ink(ctx, browW);
  };

  eyes.forEach((ex) => {
    const side = ex < fx ? -1 : 1;
    const s = eyes.length === 1 ? 1 : side;
    // gözler
    ctx.fillStyle = INK;
    ctx.beginPath();
    switch (expr) {
      case "strain":
        ctx.moveTo(ex - s * R * 0.1, eyeY - R * 0.07);
        ctx.lineTo(ex + s * R * 0.06, eyeY);
        ctx.lineTo(ex - s * R * 0.1, eyeY + R * 0.07);
        ink(ctx, 10);
        break;
      case "happy":
        ctx.arc(ex, eyeY + R * 0.04, R * 0.09, Math.PI * 1.1, Math.PI * 1.9);
        ink(ctx, 10);
        break;
      case "shock":
        ctx.fillStyle = "#fff";
        ctx.arc(ex, eyeY, R * 0.14, 0, Math.PI * 2);
        ctx.fill();
        ink(ctx, 8);
        ctx.beginPath();
        ctx.fillStyle = INK;
        ctx.arc(ex + turn * R * 0.04, eyeY, R * 0.045, 0, Math.PI * 2);
        ctx.fill();
        break;
      case "dazed":
        ctx.arc(ex, eyeY, R * 0.08, 0, Math.PI * 1.6);
        ink(ctx, 7);
        ctx.beginPath();
        ctx.arc(ex, eyeY, R * 0.035, 0, Math.PI * 2);
        ctx.fill();
        break;
      default: {
        const small = spec.kind === "captain" ? 0.8 : 1;
        ctx.ellipse(ex, eyeY, R * 0.065 * small, R * 0.1 * small, 0, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    brow(ex, s);
  });

  // ağız
  const mx = fx + turn * R * 0.08;
  const my = cy + R * (spec.kind === "captain" ? 0.47 : 0.4);
  ctx.beginPath();
  switch (expr) {
    case "shock":
      ctx.fillStyle = "#3a1414";
      ctx.ellipse(mx, my + R * 0.04, R * 0.1, R * 0.15, 0, 0, Math.PI * 2);
      ctx.fill();
      ink(ctx, 9);
      break;
    case "strain": {
      const w = R * 0.24;
      ctx.fillStyle = "#fff";
      ctx.rect(mx - w / 2, my - R * 0.05, w, R * 0.12);
      ctx.fill();
      ink(ctx, 8);
      ctx.beginPath();
      for (let i = 1; i < 4; i++) {
        ctx.moveTo(mx - w / 2 + (w * i) / 4, my - R * 0.05);
        ctx.lineTo(mx - w / 2 + (w * i) / 4, my + R * 0.07);
      }
      ctx.moveTo(mx - w / 2, my + R * 0.01);
      ctx.lineTo(mx + w / 2, my + R * 0.01);
      ink(ctx, 5);
      break;
    }
    case "happy":
      ctx.fillStyle = "#3a1414";
      ctx.moveTo(mx - R * 0.24, my - R * 0.06);
      ctx.quadraticCurveTo(mx, my + R * 0.32, mx + R * 0.24, my - R * 0.06);
      ctx.closePath();
      ctx.fill();
      ink(ctx, 9);
      break;
    case "confident":
      ctx.moveTo(mx - R * 0.2, my - R * 0.02);
      ctx.quadraticCurveTo(mx, my + R * 0.17, mx + R * 0.24, my - R * 0.1);
      ink(ctx, 9);
      break;
    case "angry":
      ctx.arc(mx, my + R * 0.12, R * 0.12, Math.PI * 1.15, Math.PI * 1.85);
      ink(ctx, 9);
      break;
    case "dazed":
      ctx.moveTo(mx - R * 0.14, my);
      ctx.bezierCurveTo(mx - R * 0.05, my - R * 0.06, mx + R * 0.05, my + R * 0.06, mx + R * 0.14, my);
      ink(ctx, 8);
      break;
    default:
      ctx.moveTo(mx - R * 0.16, my);
      ctx.quadraticCurveTo(mx, my + R * 0.1, mx + R * 0.16, my);
      ink(ctx, 9);
  }

  // kaptan bıyığı (ağzın üstünde)
  if (spec.kind === "captain") {
    const bx = fx + turn * R * 0.1;
    const by = cy + R * 0.3;
    const w = R * (0.5 - turn * 0.16);
    ctx.fillStyle = INK;
    ctx.beginPath();
    for (const side of turn > 0.7 ? [1] : [-1, 1]) {
      ctx.moveTo(bx, by - R * 0.04);
      ctx.bezierCurveTo(bx + side * w * 0.5, by - R * 0.13, bx + side * w, by - R * 0.02, bx + side * w * 1.05, by - R * 0.16);
      ctx.bezierCurveTo(bx + side * w * 1.1, by + R * 0.06, bx + side * w * 0.5, by + R * 0.12, bx, by + R * 0.04);
    }
    ctx.fill();
  }

  // ter damlası
  if (expr === "strain") {
    ctx.beginPath();
    const sx = cx - R * 0.72 + turn * R * 0.2;
    const sy = cy - R * 0.45;
    ctx.fillStyle = "#8fd3ff";
    ctx.moveTo(sx, sy - R * 0.14);
    ctx.quadraticCurveTo(sx + R * 0.1, sy + R * 0.02, sx, sy + R * 0.06);
    ctx.quadraticCurveTo(sx - R * 0.1, sy + R * 0.02, sx, sy - R * 0.14);
    ctx.fill();
    ink(ctx, 5);
  }
}

function ears(ctx: CanvasRenderingContext2D, cx: number, cy: number, R: number, turn: number) {
  const list = turn === 0 ? [-1, 1] : [-1];
  for (const side of list) {
    const ex = turn === 0 ? cx + side * R * 0.97 : cx - R * (0.12 + turn * 0.25);
    const ey = cy + R * 0.05;
    ctx.beginPath();
    ctx.fillStyle = FACE;
    ctx.ellipse(ex, ey, R * 0.15, R * 0.2, 0, 0, Math.PI * 2);
    ctx.fill();
    ink(ctx, 9);
    ctx.beginPath();
    ctx.arc(ex, ey, R * 0.07, Math.PI * 0.6, Math.PI * 1.6);
    ink(ctx, 5);
  }
}

function headShape(ctx: CanvasRenderingContext2D, spec: CharacterSpec, cx: number, cy: number, R: number) {
  ctx.beginPath();
  if (spec.kind === "captain") ctx.ellipse(cx, cy, R * 1.0, R * 1.04, 0, 0, Math.PI * 2);
  else if (spec.kind === "blacksmith") ctx.ellipse(cx, cy + R * 0.03, R * 1.04, R, 0, 0, Math.PI * 2);
  else ctx.ellipse(cx, cy, R * 0.96, R * 1.0, 0, 0, Math.PI * 2);
}

function spikyBlob(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  rx: number,
  ry: number,
  bottom: number,
  spikes: number,
  seed: number,
) {
  ctx.beginPath();
  const n = 46;
  for (let i = 0; i <= n; i++) {
    const a = Math.PI + (i / n) * Math.PI; // üst yarı
    const wob = 1 + (i % 2 === 0 ? 0.05 : -0.02) * Math.sin(i * 1.7 + seed);
    const x = cx + Math.cos(a) * rx * wob;
    const y = cy + Math.sin(a) * ry * wob;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  // sağ yan aşağı, sivri alt kenar, sol yan yukarı
  ctx.lineTo(cx + rx * 0.98, bottom - ry * 0.12);
  for (let i = 0; i <= spikes; i++) {
    const t = i / spikes;
    const x = cx + rx * 0.98 - t * rx * 1.96;
    const y = bottom + (i % 2 === 0 ? 0 : -ry * 0.16);
    ctx.lineTo(x, y);
  }
  ctx.lineTo(cx - rx, cy);
  ctx.closePath();
}

// ---------------------------------------------------------------- baş dokusu
export function headTexture(spec: CharacterSpec, view: View, expr: Expr, silhouette = false) {
  const key = `h:${spec.id}:${view}:${expr}:${silhouette}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const { c, ctx } = makeCanvas(S, S);
  const cx = S / 2;
  const cy = HEAD_CY;
  const R = HEAD_R;
  const turn = TURN[view];
  const back = view === "back";

  if (spec.kind === "hero") {
    const hair = "#1d1d24";
    // arka saç kütlesi
    ctx.fillStyle = hair;
    spikyBlob(ctx, cx - turn * R * 0.22, cy - R * 0.08, R * 1.2, R * 1.12, cy + R * (back ? 0.75 : 0.55), 9, 1);
    ctx.fill();
    ink(ctx);
    if (!back) {
      ears(ctx, cx, cy, R, turn);
      headShape(ctx, spec, cx, cy, R);
      ctx.fillStyle = FACE;
      ctx.fill();
      ink(ctx);
      drawFace(ctx, spec, cx, cy, R, turn, expr);
      // kakül
      ctx.save();
      headShape(ctx, spec, cx, cy, R * 1.12);
      ctx.clip();
      ctx.fillStyle = hair;
      ctx.beginPath();
      ctx.moveTo(cx - R * 1.3, cy - R * 1.4);
      ctx.lineTo(cx + R * 1.3, cy - R * 1.4);
      ctx.lineTo(cx + R * 1.3, cy - R * 0.5);
      const n = 7;
      for (let i = 0; i <= n; i++) {
        const t = i / n;
        const x = cx + R * 1.1 - t * R * 2.2 + turn * R * 0.3;
        const y = cy - R * (i % 2 === 0 ? 0.42 : 0.62) - (turn > 0 ? t * R * 0.05 : 0);
        ctx.lineTo(x, y);
      }
      ctx.lineTo(cx - R * 1.3, cy - R * 0.2);
      ctx.closePath();
      ctx.fill();
      ink(ctx, 7);
      ctx.restore();
      if (turn > 0.3) {
        // arka tarafta yan perçem
        ctx.beginPath();
        ctx.fillStyle = hair;
        ctx.moveTo(cx - R * 0.95, cy - R * 0.3);
        ctx.quadraticCurveTo(cx - R * 0.55, cy + R * 0.1, cx - R * 0.75, cy + R * 0.55);
        ctx.lineTo(cx - R * 1.15, cy + R * 0.4);
        ctx.closePath();
        ctx.fill();
      }
    }
    // gözlük kayışı ve pirinç gözlük
    ctx.beginPath();
    ctx.strokeStyle = "#7a4a26";
    ctx.lineWidth = 20;
    ctx.ellipse(cx - turn * R * 0.1, cy - R * 0.45, R * 1.08, R * 0.42, 0, Math.PI * 1.03, Math.PI * 1.97);
    ctx.stroke();
    if (!back) {
      const gx = cx + turn * R * 0.45;
      const gSpread = R * 0.3 * (1 - turn * 0.55);
      const rings = turn > 0.7 ? [gx + gSpread * 0.4] : [gx - gSpread, gx + gSpread];
      rings.forEach((x) => {
        ctx.beginPath();
        ctx.fillStyle = "#c99a4c";
        ctx.arc(x, cy - R * 0.78, R * 0.22, 0, Math.PI * 2);
        ctx.fill();
        ink(ctx, 8);
        ctx.beginPath();
        ctx.fillStyle = "#e9dcae";
        ctx.arc(x, cy - R * 0.78, R * 0.13, 0, Math.PI * 2);
        ctx.fill();
        ink(ctx, 6);
        ctx.beginPath();
        ctx.strokeStyle = "rgba(255,255,255,0.8)";
        ctx.lineWidth = 5;
        ctx.arc(x - R * 0.03, cy - R * 0.81, R * 0.07, Math.PI * 1.1, Math.PI * 1.6);
        ctx.stroke();
      });
    }
  } else if (spec.kind === "captain") {
    ears(ctx, cx, cy, R, back ? 0 : turn);
    headShape(ctx, spec, cx, cy, R);
    ctx.fillStyle = FACE;
    ctx.fill();
    ink(ctx);
    if (back) {
      // ense gölgesi
      ctx.beginPath();
      ctx.strokeStyle = "rgba(0,0,0,0.12)";
      ctx.lineWidth = 16;
      ctx.arc(cx, cy + R * 0.2, R * 0.75, Math.PI * 0.25, Math.PI * 0.75);
      ctx.stroke();
    } else drawFace(ctx, spec, cx, cy, R, turn, expr);
    // küçük eğik denizci şapkası
    ctx.save();
    ctx.translate(cx + R * 0.12 - turn * R * 0.15, cy - R * 0.98);
    ctx.rotate(0.18);
    ctx.beginPath();
    ctx.fillStyle = "#f7f7f2";
    ctx.moveTo(-R * 0.5, -R * 0.02);
    ctx.quadraticCurveTo(-R * 0.45, -R * 0.42, 0, -R * 0.42);
    ctx.quadraticCurveTo(R * 0.45, -R * 0.42, R * 0.5, -R * 0.02);
    ctx.closePath();
    ctx.fill();
    ink(ctx, 9);
    ctx.beginPath();
    ctx.fillStyle = "#f7f7f2";
    ctx.moveTo(-R * 0.62, -R * 0.1);
    ctx.quadraticCurveTo(0, R * 0.08, R * 0.62, -R * 0.1);
    ctx.lineTo(R * 0.6, R * 0.06);
    ctx.quadraticCurveTo(0, R * 0.22, -R * 0.6, R * 0.06);
    ctx.closePath();
    ctx.fill();
    ink(ctx, 9);
    if (back) {
      ctx.beginPath();
      ctx.strokeStyle = spec.stripeColor ?? "#24345c";
      ctx.lineWidth = 12;
      ctx.moveTo(-R * 0.48, -R * 0.12);
      ctx.lineTo(R * 0.48, -R * 0.12);
      ctx.stroke();
    }
    ctx.restore();
  } else {
    // demirci: topuz saç
    const hair = "#2b2622";
    ctx.fillStyle = hair;
    ctx.beginPath();
    ctx.arc(cx - turn * R * 0.35, cy - R * 1.05, R * 0.36, 0, Math.PI * 2);
    ctx.fill();
    ink(ctx);
    ctx.beginPath();
    ctx.ellipse(cx - turn * R * 0.12, cy - R * 0.12, R * 1.1, R * 1.04, 0, Math.PI * 0.92, Math.PI * 2.08);
    ctx.closePath();
    ctx.fill();
    ink(ctx);
    if (!back) {
      ears(ctx, cx, cy, R, turn);
      headShape(ctx, spec, cx, cy, R);
      ctx.fillStyle = FACE;
      ctx.fill();
      ink(ctx);
      drawFace(ctx, spec, cx, cy, R, turn, expr);
      // ön saç (yandan ayrılmış)
      ctx.save();
      headShape(ctx, spec, cx, cy, R * 1.1);
      ctx.clip();
      ctx.beginPath();
      ctx.fillStyle = hair;
      ctx.moveTo(cx - R * 1.3, cy - R * 0.25);
      ctx.quadraticCurveTo(cx - R * 0.6 + turn * R * 0.4, cy - R * 0.95, cx + R * 0.15 + turn * R * 0.4, cy - R * 0.62);
      ctx.quadraticCurveTo(cx + R * 0.7 + turn * R * 0.3, cy - R * 0.72, cx + R * 1.3, cy - R * 0.15);
      ctx.lineTo(cx + R * 1.3, cy - R * 1.5);
      ctx.lineTo(cx - R * 1.3, cy - R * 1.5);
      ctx.closePath();
      ctx.fill();
      ink(ctx, 7);
      ctx.restore();
    } else {
      ctx.beginPath();
      ctx.fillStyle = hair;
      ctx.ellipse(cx, cy, R * 1.04, R * 1.0, 0, 0, Math.PI * 2);
      ctx.fill();
      ink(ctx);
      ctx.beginPath();
      ctx.arc(cx, cy - R * 1.05, R * 0.36, 0, Math.PI * 2);
      ctx.fill();
      ink(ctx);
      ctx.beginPath();
      ctx.strokeStyle = "rgba(255,255,255,0.18)";
      ctx.lineWidth = 6;
      for (let i = -2; i <= 2; i++) {
        ctx.moveTo(cx + i * R * 0.25, cy - R * 0.9);
        ctx.quadraticCurveTo(cx + i * R * 0.35, cy, cx + i * R * 0.28, cy + R * 0.8);
      }
      ctx.stroke();
    }
  }
  const t = toTexture(c, silhouette);
  cache.set(key, t);
  return t;
}

// ---------------------------------------------------------------- gövde dokusu
export function torsoCanvasSize(spec: CharacterSpec) {
  return { w: S, h: Math.round((S * spec.torsoH) / spec.torsoW) };
}

export function torsoTexture(spec: CharacterSpec, view: View, silhouette = false) {
  const key = `t:${spec.id}:${view}:${silhouette}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const { w: W, h: H } = torsoCanvasSize(spec);
  const { c, ctx } = makeCanvas(W, H);
  const turn = TURN[view];
  const back = view === "back";
  const wf = view === "front" || back ? 1 : view === "q" ? 0.86 : 0.64;
  const cx = W / 2;
  const pad = LW;

  if (spec.kind === "captain") {
    const top = pad + 4;
    const bot = H - pad;
    const wTop = (W - pad * 2) * 0.47 * wf;
    const wMid = (W - pad * 2) * 0.5 * wf;
    const wBot = (W - pad * 2) * 0.42 * wf;
    const body = () => {
      ctx.beginPath();
      ctx.moveTo(cx - wTop * 0.8, top);
      ctx.quadraticCurveTo(cx - wTop, top, cx - wTop, top + H * 0.12);
      ctx.quadraticCurveTo(cx - wMid * 1.02, H * 0.5, cx - wBot, bot);
      ctx.lineTo(cx + wBot, bot);
      ctx.quadraticCurveTo(cx + wMid * 1.02, H * 0.5, cx + wTop, top + H * 0.12);
      ctx.quadraticCurveTo(cx + wTop, top, cx + wTop * 0.8, top);
      ctx.closePath();
    };
    body();
    ctx.save();
    ctx.clip();
    ctx.fillStyle = spec.outfitColor;
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = spec.stripeColor!;
    const bands = 7;
    const sashTop = H * 0.8;
    for (let i = 0; i < bands; i++) {
      if (i % 2 === 0) continue;
      ctx.fillRect(0, (sashTop * i) / bands, W, sashTop / bands);
    }
    ctx.fillStyle = spec.accentColor;
    ctx.fillRect(0, sashTop, W, H);
    ctx.beginPath();
    ctx.moveTo(0, sashTop);
    ctx.lineTo(W, sashTop);
    ink(ctx, 7);
    // yuvarlak gövde gölgesi
    const g = ctx.createLinearGradient(cx - wMid, 0, cx + wMid, 0);
    g.addColorStop(0, "rgba(20,30,60,0.28)");
    g.addColorStop(0.35, "rgba(255,255,255,0.0)");
    g.addColorStop(0.8, "rgba(20,30,60,0.06)");
    g.addColorStop(1, "rgba(20,30,60,0.32)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
    body();
    ink(ctx);
  } else if (spec.kind === "blacksmith") {
    const top = pad + 4;
    const bot = H - pad;
    const wTop = (W - pad * 2) * 0.34 * wf;
    const wBot = (W - pad * 2) * 0.46 * wf;
    const sleeve = (W - pad * 2) * 0.48 * wf;
    ctx.beginPath();
    ctx.moveTo(cx - wTop, top);
    ctx.quadraticCurveTo(cx - sleeve, top + H * 0.02, cx - sleeve, top + H * 0.2);
    ctx.lineTo(cx - wTop * 1.05, top + H * 0.26);
    ctx.quadraticCurveTo(cx - wBot * 0.95, H * 0.6, cx - wBot, bot);
    ctx.lineTo(cx + wBot, bot);
    ctx.quadraticCurveTo(cx + wBot * 0.95, H * 0.6, cx + wTop * 1.05, top + H * 0.26);
    ctx.lineTo(cx + sleeve, top + H * 0.2);
    ctx.quadraticCurveTo(cx + sleeve, top + H * 0.02, cx + wTop, top);
    ctx.closePath();
    ctx.fillStyle = spec.outfitColor;
    ctx.fill();
    ink(ctx);
    if (!back) {
      // önlük
      const ax = cx + turn * W * 0.14;
      const aw = (W - pad * 2) * 0.3 * (view === "side" ? 0.55 : wf);
      ctx.beginPath();
      ctx.moveTo(ax - aw * 0.7, H * 0.12);
      ctx.lineTo(ax + aw * 0.7, H * 0.12);
      ctx.lineTo(ax + aw * 0.75, H * 0.4);
      ctx.lineTo(ax + aw * 1.1, H * 0.42);
      ctx.lineTo(ax + aw * 1.05, H * 0.95);
      ctx.lineTo(ax - aw * 1.05, H * 0.95);
      ctx.lineTo(ax - aw * 1.1, H * 0.42);
      ctx.lineTo(ax - aw * 0.75, H * 0.4);
      ctx.closePath();
      ctx.fillStyle = spec.accentColor;
      ctx.fill();
      ink(ctx, 9);
      ctx.beginPath();
      ctx.moveTo(ax - aw * 1.1, H * 0.44);
      ctx.lineTo(ax + aw * 1.1, H * 0.44);
      ink(ctx, 6);
      // askılar
      ctx.beginPath();
      ctx.moveTo(ax - aw * 0.6, H * 0.12);
      ctx.lineTo(cx - wTop * 0.75, top);
      ctx.moveTo(ax + aw * 0.6, H * 0.12);
      ctx.lineTo(cx + wTop * 0.75, top);
      ctx.strokeStyle = spec.accentColor;
      ctx.lineWidth = 16;
      ctx.stroke();
      // V yaka
      ctx.beginPath();
      ctx.moveTo(cx - W * 0.06 + turn * W * 0.1, top);
      ctx.lineTo(cx + turn * W * 0.1, top + H * 0.08);
      ctx.lineTo(cx + W * 0.06 + turn * W * 0.1, top);
      ink(ctx, 6);
    } else {
      // arkada bel bağı ve fiyonk
      ctx.beginPath();
      ctx.moveTo(cx - wBot, H * 0.44);
      ctx.lineTo(cx + wBot, H * 0.44);
      ctx.strokeStyle = spec.accentColor;
      ctx.lineWidth = 18;
      ctx.stroke();
      ctx.beginPath();
      ctx.fillStyle = spec.accentColor;
      ctx.ellipse(cx - W * 0.07, H * 0.44, W * 0.07, H * 0.045, -0.3, 0, Math.PI * 2);
      ctx.ellipse(cx + W * 0.07, H * 0.44, W * 0.07, H * 0.045, 0.3, 0, Math.PI * 2);
      ctx.fill();
      ink(ctx, 6);
      ctx.beginPath();
      ctx.moveTo(cx - W * 0.02, H * 0.46);
      ctx.lineTo(cx - W * 0.06, H * 0.66);
      ctx.moveTo(cx + W * 0.02, H * 0.46);
      ctx.lineTo(cx + W * 0.07, H * 0.64);
      ctx.strokeStyle = spec.accentColor;
      ctx.lineWidth = 14;
      ctx.stroke();
    }
  } else {
    // kahraman: A kesim mavi tunik, altın kuşak
    const top = pad + 4;
    const bot = H - pad;
    const wTop = (W - pad * 2) * 0.26 * wf;
    const wBot = (W - pad * 2) * 0.5 * wf;
    const body = () => {
      ctx.beginPath();
      ctx.moveTo(cx - wTop, top);
      ctx.lineTo(cx + wTop, top);
      ctx.lineTo(cx + wBot, bot);
      ctx.lineTo(cx - wBot, bot);
      ctx.closePath();
    };
    body();
    ctx.save();
    ctx.clip();
    ctx.fillStyle = spec.outfitColor;
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "rgba(10,30,90,0.25)";
    ctx.beginPath();
    ctx.moveTo(cx + wTop * 0.55, top);
    ctx.lineTo(cx + wBot, bot);
    ctx.lineTo(cx + wBot * 0.62, bot);
    ctx.closePath();
    ctx.fill();
    // kuşak
    const sy = H * 0.42;
    ctx.fillStyle = spec.accentColor;
    ctx.fillRect(0, sy, W, H * 0.16);
    ctx.beginPath();
    ctx.moveTo(0, sy);
    ctx.lineTo(W, sy);
    ctx.moveTo(0, sy + H * 0.16);
    ctx.lineTo(W, sy + H * 0.16);
    ink(ctx, 8);
    ctx.beginPath();
    ctx.moveTo(cx - W * 0.1, sy + H * 0.05);
    ctx.lineTo(cx + W * 0.12, sy + H * 0.1);
    ctx.strokeStyle = "rgba(120,70,0,0.45)";
    ctx.lineWidth = 6;
    ctx.stroke();
    ctx.restore();
    body();
    ink(ctx);
    if (!back) {
      ctx.beginPath();
      ctx.fillStyle = "#ffffff";
      const vx = cx + turn * W * 0.12;
      ctx.moveTo(vx - W * 0.09, top);
      ctx.lineTo(vx, top + H * 0.17);
      ctx.lineTo(vx + W * 0.09, top);
      ctx.closePath();
      ctx.fill();
      ink(ctx, 7);
    }
  }
  const t = toTexture(c, silhouette);
  cache.set(key, t);
  return t;
}
