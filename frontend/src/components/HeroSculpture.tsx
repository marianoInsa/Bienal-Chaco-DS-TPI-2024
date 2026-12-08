"use client";

import { useEffect, useRef } from "react";

const TAU = Math.PI * 2;
const HOLD_MS = 5600;
const MORPH_MS = 1800;

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (t: number) => t * t * (3 - 2 * t);

function profile(levels: number[], v: number) {
  const t = v * (levels.length - 1);
  const i = Math.min(levels.length - 2, Math.floor(t));
  return lerp(levels[i], levels[i + 1], smooth(t - i));
}

type Point = [number, number, number];

// Vasija: revolución con base, panza, cintura y boca.
function vessel(u: number, v: number): Point {
  const r0 = profile([0.34, 0.5, 0.36, 0.62, 0.3, 0.28], v);
  const r = v < 0.035 ? 0.44 : r0;
  const a = u * TAU;
  return [r * Math.cos(a), -1 + v * 2, r * Math.sin(a)];
}

// Columna: fuste acanalado y torsionado.
function column(u: number, v: number): Point {
  const a = u * TAU + v * 2.4;
  const taper = 0.78 + 0.22 * Math.sin(Math.PI * (0.18 + 0.72 * v));
  const r = 0.42 * (1 + 0.11 * Math.cos(8 * (a - v * 2.4))) * taper;
  return [r * Math.cos(a), -1 + v * 2, r * Math.sin(a)];
}

// Nudo: tres anillos ortogonales entrelazados.
function knot(u: number, v: number): Point {
  const ring = Math.floor(v * 3) % 3;
  const t = ((v * 3) % 1) * TAU;
  const s = u * TAU;
  const tube = 0.11;
  const R = 0.62;
  let cx = 0,
    cy = 0,
    cz = 0,
    bx = 0,
    by = 0,
    bz = 0;
  if (ring === 0) {
    cx = Math.cos(t);
    cy = Math.sin(t);
    bz = 1;
  } else if (ring === 1) {
    cy = Math.cos(t);
    cz = Math.sin(t);
    bx = 1;
  } else {
    cx = Math.cos(t);
    cz = Math.sin(t);
    by = 1;
  }
  const rr = R + tube * Math.cos(s);
  return [
    cx * rr + bx * tube * Math.sin(s),
    cy * rr + by * tube * Math.sin(s),
    cz * rr + bz * tube * Math.sin(s),
  ];
}

// Onda: lámina que se pliega sobre sí misma.
function wave(u: number, v: number): Point {
  return [
    (u - 0.5) * 1.85,
    0.5 * Math.sin(3.1 * Math.PI * u) * Math.cos(1.7 * Math.PI * v) +
      0.14 * Math.sin(5.4 * u * Math.PI + 1.3 * v),
    (v - 0.5) * 1.25,
  ];
}

const SHAPES = [vessel, column, knot, wave];

function mulberry32(seed: number) {
  return function () {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function buildShape(
  build: (u: number, v: number) => Point,
  cols: number,
  rows: number,
): Float32Array {
  const count = cols * rows;
  const rand = mulberry32(1337);
  const raw = new Float32Array(count * 3);
  let minX = Infinity,
    minY = Infinity,
    minZ = Infinity,
    maxX = -Infinity,
    maxY = -Infinity,
    maxZ = -Infinity;
  for (let i = 0; i < count; i++) {
    const u = ((i % cols) + rand() * 0.85) / cols;
    const v = (((i / cols) | 0) + rand() * 0.85) / rows;
    const p = build(u, v);
    raw[i * 3] = p[0];
    raw[i * 3 + 1] = p[1];
    raw[i * 3 + 2] = p[2];
    if (p[0] < minX) minX = p[0];
    if (p[0] > maxX) maxX = p[0];
    if (p[1] < minY) minY = p[1];
    if (p[1] > maxY) maxY = p[1];
    if (p[2] < minZ) minZ = p[2];
    if (p[2] > maxZ) maxZ = p[2];
  }
  // Centrar y normalizar cada vista al mismo volumen: durante el morph las
  // cuatro formas comparten escala y no hay saltos de tamaño.
  const ox = (minX + maxX) / 2;
  const oy = (minY + maxY) / 2;
  const oz = (minZ + maxZ) / 2;
  const extent = Math.max(
    (maxX - minX) / 2,
    (maxY - minY) / 2,
    (maxZ - minZ) / 2,
  );
  const k = 1 / (extent || 1);
  const out = new Float32Array(count * 3);
  for (let i = 0; i < count * 3; i += 3) {
    out[i] = (raw[i] - ox) * k;
    out[i + 1] = (raw[i + 1] - oy) * k;
    out[i + 2] = (raw[i + 2] - oz) * k;
  }
  return out;
}

export default function HeroSculpture() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d");
    if (!canvas || !ctx) return;

    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    const coarse = window.matchMedia("(pointer: coarse)");

    let cols = 92;
    let rows = 58;
    let count = cols * rows;
    let shapes: Float32Array[] = [];
    let cur = new Float32Array(0);
    let from = cur;
    let to = cur;

    let index = 0;
    let phase: "hold" | "morph" = "hold";
    let phaseStart = performance.now();
    let morphK = 0;

    let yaw = 0;
    let targetTiltX = 0;
    let targetTiltY = 0;
    let tiltX = 0;
    let tiltY = 0;
    let w = 0;
    let h = 0;
    let rafId = 0;
    let lastNow = 0;
    let visible = !document.hidden;
    let resizeTimer = 0;

    function rebuild() {
      const mobile = window.innerWidth < 1024;
      cols = mobile ? 64 : 92;
      rows = mobile ? 38 : 58;
      count = cols * rows;
      shapes = SHAPES.map((build) => buildShape(build, cols, rows));
      cur = Float32Array.from(shapes[index]);
      from = cur;
      to = cur;
    }

    function resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas!.getBoundingClientRect();
      w = rect.width;
      h = rect.height;
      canvas!.width = Math.round(w * dpr);
      canvas!.height = Math.round(h * dpr);
      ctx!.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    const ALPHA_STEPS = 14;
    const alphaBuckets = Array.from({ length: ALPHA_STEPS }, (_, i) => {
      const a = 0.1 + (i / (ALPHA_STEPS - 1)) * 0.9;
      return {
        fill: `rgba(255,255,255,${a.toFixed(3)})`,
        size: 0.8 + (i / (ALPHA_STEPS - 1)) * 1.1,
      };
    });
    const buckets = Array.from({ length: ALPHA_STEPS }, () => [] as number[]);

    function frame(now: number) {
      if (!visible) return;

      if (reduced.matches) {
        phase = "hold";
      } else if (phase === "hold" && now - phaseStart > HOLD_MS) {
        index = (index + 1) % SHAPES.length;
        from = Float32Array.from(cur);
        to = shapes[index];
        phase = "morph";
        phaseStart = now;
        morphK = 0;
      } else if (phase === "morph") {
        const k = Math.min(1, (now - phaseStart) / MORPH_MS);
        morphK = k * k * (3 - 2 * k);
        if (k >= 1) {
          phase = "hold";
          phaseStart = now;
          from = to;
          cur = Float32Array.from(to);
        }
      }

      if (phase === "morph") {
        for (let i = 0; i < count * 3; i++) {
          cur[i] = from[i] + (to[i] - from[i]) * morphK;
        }
      }

      const dt = Math.min(64, now - lastNow) / 1000;
      lastNow = now;
      if (!reduced.matches) yaw += 0.22 * dt;
      tiltX += (targetTiltX - tiltX) * 0.06;
      tiltY += (targetTiltY - tiltY) * 0.06;
      const ry = yaw + tiltY;
      const rx = -0.12 + tiltX;
      const cosY = Math.cos(ry);
      const sinY = Math.sin(ry);
      const cosX = Math.cos(rx);
      const sinX = Math.sin(rx);

      const mobile = w < 1024;
      const cx = mobile ? w * 0.5 : w * 0.67;
      const cy = mobile ? h * 0.6 : h * 0.48;
      const baseScale = Math.min(w, h) * (mobile ? 0.5 : 0.42);
      const focal = 4.2;

      ctx!.clearRect(0, 0, w, h);
      ctx!.globalCompositeOperation = "lighter";
      for (let b = 0; b < ALPHA_STEPS; b++) buckets[b].length = 0;

      for (let i = 0; i < count; i++) {
        const x0 = cur[i * 3];
        const y0 = cur[i * 3 + 1];
        const z0 = cur[i * 3 + 2];

        const x1 = x0 * cosY - z0 * sinY;
        const z1 = x0 * sinY + z0 * cosY;
        const y1 = y0 * cosX - z1 * sinX;
        const z2 = y0 * sinX + z1 * cosX;

        const persp = focal / (focal - z2 * 0.6);
        const sx = cx + x1 * baseScale * persp;
        const sy = cy + y1 * baseScale * persp;

        const depth = Math.max(0, Math.min(1, (z2 + 1.15) / 2.3));
        const b = Math.min(ALPHA_STEPS - 1, (depth * (ALPHA_STEPS - 1)) | 0);
        buckets[b].push(sx, sy);
      }

      for (let b = 0; b < ALPHA_STEPS; b++) {
        const pts = buckets[b];
        if (!pts.length) continue;
        ctx!.fillStyle = alphaBuckets[b].fill;
        const s = alphaBuckets[b].size;
        for (let p = 0; p < pts.length; p += 2) {
          ctx!.fillRect(pts[p], pts[p + 1], s, s);
        }
      }
      ctx!.globalCompositeOperation = "source-over";

      // Con reduced-motion el arte queda fijo: un solo render, sin loop.
      if (!reduced.matches) rafId = requestAnimationFrame(frame);
    }

    function onPointerMove(e: PointerEvent) {
      if (coarse.matches || reduced.matches) return;
      const rect = canvas!.getBoundingClientRect();
      targetTiltY = ((e.clientX - rect.left) / rect.width - 0.5) * 0.5;
      targetTiltX = ((e.clientY - rect.top) / rect.height - 0.5) * 0.3;
    }

    function onPointerLeave() {
      targetTiltX = 0;
      targetTiltY = 0;
    }

    function onResize() {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(() => {
        resize();
        rebuild();
      }, 160);
    }

    function onVisibility() {
      visible = !document.hidden;
      if (visible) {
        lastNow = performance.now();
        phaseStart = lastNow;
        rafId = requestAnimationFrame(frame);
      } else {
        cancelAnimationFrame(rafId);
      }
    }

    function onReducedChange() {
      phase = "hold";
      // Si se vuelve a permitir movimiento, reanudar el loop detenido.
      if (!reduced.matches && visible) {
        cancelAnimationFrame(rafId);
        lastNow = performance.now();
        phaseStart = lastNow;
        rafId = requestAnimationFrame(frame);
      }
    }

    resize();
    rebuild();
    phaseStart = performance.now();
    rafId = requestAnimationFrame(frame);

    canvas.addEventListener("pointermove", onPointerMove);
    canvas.addEventListener("pointerleave", onPointerLeave);
    window.addEventListener("resize", onResize);
    document.addEventListener("visibilitychange", onVisibility);
    reduced.addEventListener("change", onReducedChange);

    return () => {
      cancelAnimationFrame(rafId);
      window.clearTimeout(resizeTimer);
      canvas.removeEventListener("pointermove", onPointerMove);
      canvas.removeEventListener("pointerleave", onPointerLeave);
      window.removeEventListener("resize", onResize);
      document.removeEventListener("visibilitychange", onVisibility);
      reduced.removeEventListener("change", onReducedChange);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className="absolute inset-0 h-full w-full"
    />
  );
}
