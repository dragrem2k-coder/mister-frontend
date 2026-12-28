// SPDX-License-Identifier: GPL-3.0-or-later
// Die Ladebildschirme von Dragend (Build 472), gezeichnet mit 320 Punkten
// Breite. Alles selbst entworfen, kein Logo und kein Geraet eines Herstellers.
// tools/ladeszenen_bauen.py macht daraus frontend/ladeszenen/*.bin.
//
// OY: so viele Zeilen kommen oben und unten dazu (0 bei 320x180, 30 bei
// 320x240 fuer die Roehre). Gezeichnet wird immer in 0..180, Hintergruende
// reichen von -OY bis 180+OY.
// Texte und das Cover stehen NICHT in den Bildern: T() und K() merken sich nur,
// wohin sie gehoeren. fe/ladeszene.py setzt sie am Geraet ein.
"use strict";
const W = 320, H = 180, M = Math, PI2 = M.PI * 2;
let OY = 0, g = null, TEXTE = [], COVER = [], MARKE = true;
const neu = (w, h) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const q = c.getContext("2d", {willReadFrequently: true});
  q.imageSmoothingEnabled = false; return q;
};
const mix = (a, b, t) => {
  const h = x => [1, 3, 5].map(i => parseInt(x.substr(i, 2), 16));
  const p = h(a), q = h(b);
  return "#" + p.map((v, i) => M.round(v + (q[i] - v) * t).toString(16)
    .padStart(2, "0")).join("");
};
const BAY = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]
  .map(x => x / 16 - .47);
const R = (x, y, w, h, c) => {
  g.fillStyle = c;
  g.fillRect(M.round(x), M.round(y), M.round(w), M.round(h));
};
const VOLL = c => R(0, -OY, W, H + 2 * OY, c);
const kl = (t, a, b) => M.max(0, M.min(1, (t - a) / (b - a)));
const auf = x => 1 - (1 - x) ** 3, ab = x => x * x;
const prell = x => x < .72 ? (x / .72) ** 2
  : 1 - .1 * M.sin((x - .72) / .28 * M.PI);
function fase(x, y, w, h, c, he, du, k = 2) {
  R(x, y, w, h, c); R(x, y, w, k, he); R(x, y, k, h, he);
  R(x, y + h - k, w, k, du); R(x + w - k, y, k, h, du);
}
function rund(x, y, w, h, c, k = 3) {
  for (let i = 0; i < k; i++) {
    const e = k - i;
    R(x + e, y + i, w - 2 * e, 1, c); R(x + e, y + h - 1 - i, w - 2 * e, 1, c);
  }
  R(x, y + k, w, h - 2 * k, c);
}
// Text: s mit "@" fuer den Spieltitel. o: a (l, m, r), n (hoechstens so viele
// Zeichen fuer den Titel), z (Anteil, der schon getippt ist), cur (Schreibmarke),
// w (Welle), h (Huepfen), b (Feld: Breite, Hoehe; groesste Schrift, die passt)
function T(s, x, y, c, k = 1, sch = null, o = {}) {
  TEXTE.push(Object.assign({s, x: M.round(x), y: M.round(y) + OY, c, k, sch}, o));
}
const TM = (s, x, y, c, k = 1, sch = null, o = {}) =>
  T(s, x, y, c, k, sch, Object.assign({a: "m"}, o));
// Das Cover in w x h. pal: gb, c64, zx, zxsw, nes oder die Zahl der Stufen je
// Farbe; hell: Aufhellung (Glanz), dunkel: Anteil fuer einen Hintergrund
function K(w, h, pal, o = {}) {
  const art = Object.assign({w, h, pal}, o), s = JSON.stringify(art);
  let e = COVER.find(v => v.s === s);
  if (!e) {
    const ab0 = COVER.reduce((a, v) => a + v.art.w * v.art.h, 0);
    const q = neu(w, h), d = q.createImageData(w, h), a = d.data;
    for (let i = 0; i < w * h; i++) {
      const n = ab0 + i;
      a[i * 4] = n >> 16; a[i * 4 + 1] = n >> 8 & 255; a[i * 4 + 2] = n & 255;
      a[i * 4 + 3] = 255;
    }
    q.putImageData(d, 0, 0);
    const l = neu(w, h); l.fillStyle = "#ff00fe"; l.fillRect(0, 0, w, h);
    e = {s, art, marke: q.canvas, leer: l.canvas}; COVER.push(e);
  }
  return MARKE ? e.marke : e.leer;
}
const SZ = {};

// 8 Bit: das Modul faellt ins Geraet
SZ.acht = t => {
  const o = M.round(OY * .5), an = t > .45;
  VOLL("#3cbcfc");
  [[30, 40], [228, 36], [262, 60], [110, 62]].forEach(([x, y]) => {
    x = (x - t * 18 + 340) % 340 - 20;
    R(x + 4, y, 20, 4, "#fcfcfc"); R(x, y + 4, 30, 6, "#fcfcfc");
    R(x + 3, y + 10, 24, 3, "#a4e4fc");
  });
  [[-10, 70], [210, 90]].forEach(([x, w]) => {
    for (let i = 0; i < w / 2; i += 4)
      R(x + i, 150 - i * .8, w - 2 * i + 20, 4, i % 16 < 4 ? "#58d854" : "#00a844");
  });
  R(0, 150, W, 30 + OY, "#503000");
  for (let x = 0; x < W; x += 8) {
    R(x, 150, 8, 5, "#58d854"); R(x, 155, 4 + (x * 5 % 3) * 2, 3, "#00a844");
    for (let y = 0; y < 30 + OY; y += 22) {
      if (163 + y + (x * 3 % 11) < H + OY - 1)
        R(x + ((x + y) * 7 % 5), 163 + y + ((x + y) * 3 % 11), 4, 2, "#ac7c00");
      if (160 + y + (x * 7 % 17) < H + OY - 1)
        R(x + ((x + y) * 3 % 5), 160 + y + ((x + y) * 7 % 17), 2, 2, "#200c00");
    }
  }
  T("PLAYER 1", 16, 8 - o, "#fcfcfc");
  for (let i = 0; i < 3; i++) {
    const x = 17 + i * 12, y = 18 - o;
    R(x, y + 2, 8, 6, "#a80020"); R(x, y, 3, 3, "#a80020");
    R(x + 5, y, 3, 3, "#a80020"); R(x + 2, y + 8, 4, 2, "#a80020");
  }
  T("SCORE", 304, 8 - o, "#fcfcfc", 1, null, {a: "r"});
  T("000000", 304, 17 - o, "#fcfcfc", 1, null, {a: "r"});
  const f = kl(t, .02, .4), y = -110 - OY + prell(f) * (156 + OY), x = 118;
  fase(x, y, 84, 92, "#7c7c7c", "#bcbcbc", "#3c3c3c");
  for (let i = 0; i < 4; i++) R(x + 11 + i * 17, y + 5, 11, 2, "#3c3c3c");
  R(x + 8, y + 11, 68, 80, "#000000");
  g.drawImage(K(64, 72, "nes"), x + 10, M.round(y) + 13);
  fase(84, 120, 152, 30, "#bcbcbc", "#fcfcfc", "#7c7c7c");
  R(84, 132, 152, 5, "#3c3c3c"); R(108, 118, 104, 5, "#000000");
  R(110, 123, 100, 2, "#7c7c7c");
  R(94, 140, 6, 4, an ? "#f83800" : "#580000");
  if (an && t < .52) R(92, 138, 10, 8, "#fca044");
  R(204, 139, 10, 6, "#a81000"); R(218, 139, 10, 6, "#a81000");
  if (t > .4 && t < .56) {
    const k = (t - .4) * 110;
    [[-1, -1], [1, -1], [-1.4, -.4], [1.4, -.4]].forEach(d =>
      R(158 + d[0] * (42 + k), 118 + d[1] * k, 4, 4, "#fcfcfc"));
  }
  if (an && (t * 7 % 1 < .6 || t > .9))
    TM("READY!", 160, 33 - o * .6, "#fcfcfc", 1, "#000000");
};

// 16 Bit: drehen und zoomen ueber einem Boden, der in die Tiefe laeuft
SZ.sechzehn = t => {
  const F = ["#180830", "#281048", "#401860", "#602078", "#883080", "#b04880",
    "#d86870", "#f89060", "#f8b868"];
  VOLL(F[0]); F.forEach((c, i) => R(0, i * 11, W, 11, c));
  R(222, 48, 36, 36, "#f8e8a0"); R(218, 54, 44, 24, "#f8e8a0");
  for (let y = 62; y < 96; y += 5) R(214, y, 52, 1, F[7]);
  for (let x = 0; x < W; x += 2) {
    const u = x + t * 20;
    R(x, 88 - 10 * M.abs(M.sin(u * .021)) - 6 * M.sin(u * .05), 2, 30, "#381858");
  }
  for (let x = 0; x < W; x += 2) {
    const u = x + t * 46;
    R(x, 95 - 9 * M.abs(M.sin(u * .03 + 1)) - 3 * M.sin(u * .11), 2, 20, "#200c40");
  }
  for (let y = 99; y < H + OY; y++) {
    const z = 900 / (y - 93), a = .35 * M.sin(t * 2), b = z * .16 * .09;
    const l = M.round(kl(y, 99, 170) * 24) / 24;
    const hell = mix("#502080", "#e05098", l), dunkel = mix("#301058", "#40208c", l);
    for (let x = 0; x < W;) {
      const s = M.floor(((x - 160) * b + a * z) / 8);
      let e = M.ceil(((s + 1) * 8 - a * z) / b + 160);
      if (e <= x) e = x + 1;
      R(x, y, M.min(W, e) - x, 1,
        (s + M.floor((z * 1.4 + t * 55) / 8)) & 1 ? hell : dunkel);
      x = e;
    }
  }
  const f = auf(kl(t, 0, .5)), s = .06 + f * .94, w = (1 - f) * PI2 * 1.5;
  // Erst gerade in ein eigenes Bild, dann Punkt fuer Punkt gedreht: so bleiben
  // die Kanten hart, und jeder Punkt des Covers behaelt seine Nummer.
  const haupt = g; g = neu(112, 116); g.translate(56, 58);
  rund(-56, -58, 112, 116, "#686078", 5); R(-54, -55, 108, 3, "#a8a0b8");
  R(-55, -50, 3, 104, "#a8a0b8"); R(52, -50, 3, 104, "#383048");
  for (let i = 0; i < 8; i++) {
    R(-52, -40 + i * 11, 6, 5, "#383048"); R(46, -40 + i * 11, 6, 5, "#383048");
  }
  R(-43, -50, 86, 102, "#181020"); g.drawImage(K(80, 96, 8), -40, -47);
  const A = g.getImageData(0, 0, 112, 116).data; g = haupt;
  const Z = g.getImageData(0, 0, W, H + 2 * OY), my = M.round(30 + f * 58) + OY;
  const ca = M.cos(w), sa = M.sin(w);
  for (let y = M.max(0, my - 82); y < M.min(Z.height, my + 82); y++)
    for (let x = 78; x < 242; x++) {
      const X = x + .5 - 160, Y = y + .5 - my;
      const u = M.floor((X * ca + Y * sa) / s + 56);
      const v = M.floor((Y * ca - X * sa) / s + 58);
      if (u < 0 || v < 0 || u > 111 || v > 115 || !A[(v * 112 + u) * 4 + 3]) continue;
      for (let i = 0; i < 4; i++) Z.data[(y * W + x) * 4 + i] = A[(v * 112 + u) * 4 + i];
    }
  g.putImageData(Z, 0, 0);
  if (t > .47 && t < .62) {
    const k = kl(t, .47, .62);
    for (let i = 0; i < 12; i++) {
      const a = i * PI2 / 12, q = 62 + k * 46;
      R(160 + M.cos(a) * q * 1.1, 88 + M.sin(a) * q, 5 - k * 3, 5 - k * 3, "#f8f0c0");
    }
  }
  if (t > .55)
    TM("@", 160, 156 + OY * .4, "#f8f0c0", 2, "#581848",
      {n: 18, h: [.55, .02, .25, 12, t]});
};

// 16 Bit, schnell: jede Bildzeile gleitet einzeln herein
SZ.zeilen = t => {
  VOLL("#000024");
  for (let y = 0; y < H + 2 * OY; y += 4) {
    const v = 1 + (y * 7 % 5), o = (t * 90 * v + y * 37) % W;
    const c = ["#0000b6", "#0024db", "#2449ff", "#4992ff"][y / 4 * 3 % 4];
    R(W - o, y - OY, 40 + v * 14, 1, c); R(W - o - W / 2, y - OY, 20 + v * 10, 1, c);
  }
  const N = (H + 2 * OY) / 20;
  for (let i = 0; i < N; i++) {
    const k = (i * 20 + t * 120) % (N * 20) - OY;
    R(0, k - 10, 9, 10, i & 1 ? "#db0000" : "#ffffff");
    R(W - 9, H - k, 9, 10, i & 1 ? "#db0000" : "#ffffff");
  }
  const n = 1 - auf(kl(t, 0, .5)), B = K(108, 144, 8);
  for (let y = 0; y < 144; y++) {
    const d = M.sin(y * .09 + t * 34) * 150 * n + (y & 1 ? -1 : 1) * 230 * n * n;
    g.drawImage(B, 0, y, 108, 1, M.round(196 + d), 18 + y, 108, 1);
  }
  if (n < .02) {
    R(194, 16, 112, 2, "#ffffff"); R(194, 162, 112, 2, "#ffffff");
    R(194, 16, 2, 148, "#ffffff"); R(304, 16, 2, 148, "#ffffff");
  }
  const u = auf(kl(t, .12, .5)), x = -190 + u * 206;
  R(x, 44, 168, 3, "#db0000"); R(x, 49, 168, 1, "#ffffff");
  T("@", x + 2, 54, "#ffffff", 3, "#0024db", {b: [164, 58]});
  R(x, 116, 168, 1, "#ffffff"); R(x, 119, 168, 3, "#db0000");
  if (t > .55 && t * 8 % 1 < .65)
    TM("GET READY!", x + 84, 132, "#ffdb00");
  if (t > .5 && t < .72) {
    const s = kl(t, .5, .72) * 184;
    for (let y = 0; y < 144; y++) {
      const a = 196 + s - y * .5;
      if (a > 196 && a < 298) R(a, 18 + y, 6, 1, "#ffffff");
    }
  }
};

// Handheld: das Cover rollt herunter
SZ.hand = t => {
  const P = ["#0f380f", "#306230", "#8bac0f", "#9bbc0f"], o = M.round(OY * .6);
  VOLL("#a8a498"); R(0, -OY, W, 3, "#c8c4b8");
  rund(24, 8 - o, 272, 164 + 2 * o, "#585868", 10);
  R(44, 16, 232, 2, "#8c2858"); R(44, 20, 232, 2, "#283878");
  R(106, 14, 108, 10, "#585868"); TM("STEREO SOUND", 160, 15, "#b8b4a8");
  R(44, 74, 6, 6, t > .02 ? "#f02828" : "#400000");
  if (t > .02) R(45, 75, 2, 2, "#ff9c9c");
  TM("ON", 47, 84, "#b8b4a8");
  const x0 = 80, y0 = 28;
  R(x0 - 2, y0 - 2, 164, 140, "#282830"); R(x0, y0, 160, 136, P[3]);
  g.save(); g.beginPath(); g.rect(x0, y0, 160, 136); g.clip();
  const f = kl(t, .03, .33), y = M.round(-106 + f * 114);
  R(x0 + 38, y0 + y - 2, 84, 100, P[0]);
  g.drawImage(K(80, 96, "hand"), x0 + 40, y0 + y);
  g.restore();
  if (t > .34) {
    TM("@", x0 + 80, y0 + 112, P[0], 1, null, {n: 19});
    if (t * 6 % 1 < .6 || t > .92) TM("- START -", x0 + 80, y0 + 124, P[1]);
  }
};

// CD: die Scheibe gleitet aus der Huelle und dreht sich
SZ.cd = t => {
  for (let y = -OY; y < H + OY; y += 4)
    R(0, y, W, 4, mix("#06060e", "#2a2a48", M.round(kl(y, 0, H) * 22) / 22));
  for (let i = 0; 138 + i * i * 2.4 < H + OY; i++) R(0, 138 + i * i * 2.4, W, 1, "#40406c");
  for (let i = -8; i <= 8; i++)
    for (let y = 139; y < H + OY; y++)
      R(160 + i * (18 + (y - 138) * .81), y, 1, 1, "#34345a");
  const u = auf(kl(t, .14, .5)), cx = 104 + u * 136, cy = 78, r = 56;
  const w = -(kl(t, .3, 1) ** 2) * 30 - (1 - u) * 2;
  const S = neu(120, 120), d = S.createImageData(120, 120), a = d.data;
  const RB = [[255, 96, 128], [255, 200, 96], [128, 255, 144], [96, 208, 255],
    [176, 128, 255]];
  for (let y = 0; y < 120; y++) for (let x = 0; x < 120; x++) {
    const X = x - 59.5, Y = y - 59.5, q = M.hypot(X, Y);
    if (q > r || q < 8) continue;
    const o = (y * 120 + x) * 4, b = BAY[(y & 3) * 4 + (x & 3)];
    let c;
    if (q > r - 2) c = [120, 124, 144]; else if (q < 10) c = [90, 94, 112];
    else if (q < 19) c = [196, 200, 216]; else if (q < 20.5) c = [110, 114, 134];
    else {
      const wi = M.atan2(Y, X), l = 170 + 26 * M.sin(q * 1.3);
      c = [l, l + 4, l + 16];
      for (const z of [.75, -2.4]) {
        let e = wi - z; e = M.atan2(M.sin(e), M.cos(e));
        const k = 1 - M.abs(e) / .62;
        if (k > 0) {
          const j = RB[M.max(0, M.min(4, M.floor((e / .62 + 1) * 2.5)))];
          c = c.map((v, i) => v + (j[i] - v) * M.min(1, k * 1.1));
        }
      }
      if (q > 24 && q < 30 && M.sin((wi - w) * 3) > .3) c = c.map(v => v * .62);
    }
    for (let i = 0; i < 3; i++)
      a[o + i] = M.max(0, M.min(255, M.round((c[i] + b * 36) / 36) * 36));
    a[o + 3] = 255;
  }
  S.putImageData(d, 0, 0); g.drawImage(S.canvas, M.round(cx - 60), cy - 60);
  const x = 22, y = 14;
  R(x + 4, y + 4, 144, 130, "#000000"); R(x, y, 144, 130, "#b8bcd0");
  R(x + 1, y + 1, 142, 128, "#40445c"); R(x + 3, y + 2, 11, 126, "#1c1e2c");
  for (let i = 0; i < 30; i++) R(x + 4, y + 5 + i * 4, 9, 1, "#50546c");
  R(x + 16, y + 3, 125, 124, "#000000");
  g.drawImage(K(124, 124, 12), x + 16, y + 3);
  const G = K(124, 124, 12, {hell: 46});
  for (let i = 0; i < 124; i++) {
    const p = M.max(0, 66 - M.floor(i * .6));
    if (p > 0) g.drawImage(G, p, i, 18, 1, x + 16 + p, y + 3 + i, 18, 1);
  }
  R(x, y, 144, 1, "#ffffff");
  R(186, 146, 112, 22, "#04140c"); R(186, 146, 112, 1, "#3c5048");
  T("TRACK 01", 190, 149, "#38f088");
  T("0:0" + M.floor(t * 2), 294, 149, "#38f088", 1, null, {a: "r"});
  for (let i = 0; i < 20; i++) {
    const h = t > .3 ? 1 + M.round(M.abs(M.sin(i * 1.7 + t * 23) * 7)) : 1;
    R(190 + i * 5, 166 - h, 4, h, i > 15 ? "#f0a030" : "#20a860");
  }
  T("@", 22, 152, "#e8ecff", 1, "#000000", {n: 19});
  T(t < .5 ? "READING ..." : "READY", 22, 163, "#8c94c8");
};

// Heimcomputer: tippen, Streifen im Rand, das Bild baut sich zeilenweise auf
const CF = ["#000000", "#ffffff", "#883932", "#67b6bd", "#8b3f96", "#55a049",
  "#40318d", "#bfce72", "#8b5429", "#574200", "#b86962", "#505050", "#787878",
  "#94e089", "#7869c4", "#9f9f9f"];
SZ.c64 = t => {
  const o = M.round(OY * .5), x0 = 40, y0 = 14 - o, L = t > .26 && t < .86;
  if (L) {
    let y = -OY, s = M.floor(t * 40) * 7919 + 1;
    while (y < H + OY) {
      s = s * 16807 % 2147483647;
      const h = 2 + s % 9; R(0, y, W, h, CF[s % 16]); y += h;
    }
  } else VOLL(CF[14]);
  R(x0, y0, 240, 152 + 2 * o, CF[6]);
  const l = CF[14];
  TM("64K RAM  38911 BYTES FREE", 160, y0 + 6, l); T("READY.", x0 + 4, y0 + 24, l);
  T('LOAD"@",8', x0 + 4, y0 + 32, l, 1, null,
    {n: 9, z: kl(t, .02, .16), cur: t < .17 && t * 12 % 1 < .5 ? 1 : 0});
  if (t > .17) { T("SEARCHING FOR", x0 + 4, y0 + 48, l);
    T("@", x0 + 4, y0 + 56, l, 1, null, {n: 16}); }
  if (t > .22) T("LOADING", x0 + 4, y0 + 72, l);
  if (t > .86) { T("READY.", x0 + 4, y0 + 88, l); T("RUN", x0 + 4, y0 + 96, l); }
  const B = K(84, 112, "c64"), bx = x0 + 148, by = y0 + 32 + o;
  if (t > .27) {
    const z = M.floor(kl(t, .28, .84) * 14 * 21), v = M.floor(z / 21);
    R(bx - 3, by - 3, 90, 118, CF[0]);
    for (let r = 0; r < 14; r++) {
      const b = r < v ? 21 : r === v ? z % 21 : 0;
      if (b > 0) g.drawImage(B, 0, r * 8, b * 4, 8, bx, by + r * 8, b * 4, 8);
    }
  }
};

// Kassette: Streifen, erst schwarzweiss in Dritteln, dann die Farbe
SZ.zx = t => {
  const L = t < .9;
  if (L) {
    const p = t < .1 ? ["#d70000", "#00d7d7", 8] : ["#0000d7", "#d7d700", 3];
    let y = -OY - M.floor(t * 400) % 14, i = 0;
    while (y < H + OY) {
      const h = p[2] + (i * 7 + M.floor(t * 50)) % 3;
      R(0, y, W, h, p[i++ & 1]); y += h;
    }
  } else VOLL("#000000");
  const o = M.round(OY * .5), x0 = 40, y0 = 12 - o;
  R(x0, y0, 240, 156 + 2 * o, "#d7d7d7");
  if (t < .1) {
    T("Program: @", x0 + 4, y0 + 8, "#000000", 1, null, {n: 18}); return;
  }
  const S = K(96, 144, "zxsw"), B = K(96, 144, "zx"), bx = x0 + 72, by = y0 + 6 + o;
  const q = M.floor(kl(t, .1, .68) * 144), f = M.floor(kl(t, .68, .9) * 18 * 12);
  for (let y = 0; y < 144; y++) {
    const nr = (y / 48 | 0) * 48 + (y % 8) * 6 + ((y % 48) / 8 | 0);
    if (nr < q) g.drawImage(S, 0, y, 96, 1, bx, by + y, 96, 1);
  }
  for (let z = 0; z < 18; z++) {
    const n = M.max(0, M.min(12, f - z * 12));
    if (n) g.drawImage(B, 0, z * 8, n * 8, 8, bx, by + z * 8, n * 8, 8);
  }
  if (!L) T("0 OK, 0:1", x0 + 4, y0 + 144 + 2 * o, "#000000");
};

// Diskette: bunte Balken, Laufschrift, die Diskette wird eingezogen
SZ.amiga = t => {
  for (let y = -OY; y < H + OY; y += 4)
    R(0, y, W, 4, mix("#000022", "#223366", M.round(kl(y, -OY, H + OY) * 20) / 20));
  [["#ff4422", 0], ["#ffaa00", .7], ["#22cc44", 1.4], ["#2288ff", 2.1],
    ["#cc44ff", 2.8]].map(([c, p]) => [c, M.sin(t * 6 + p), M.cos(t * 6 + p)])
    .sort((a, b) => a[2] - b[2]).forEach(([c, s]) => {
      const y = M.round(62 + s * 50);
      for (let i = -7; i <= 7; i++)
        R(0, y + i, W, 1, mix(c, i < 0 ? "#ffffff" : "#000000",
          i < 0 ? M.max(0, .75 - M.abs(i + 2) * .2) : i / 8));
    });
  T("@  +++  DISK 1  +++  HAVE FUN  +++", W + 10 - t * 380, 8 - OY * .5,
    "#ffffff", 2, "#3355aa", {w: [5, .03, t * 8], n: 30});
  const f = auf(kl(t, 0, .2)), e = ab(kl(t, .22, .32));
  const x = 108, y = M.round(190 + OY - f * (158 + OY) + e * 44);
  g.save(); g.beginPath(); g.rect(0, -OY, W, 143 + OY); g.clip();
  fase(x, y, 104, 100, "#2266cc", "#66aaff", "#113377");
  R(x + 96, y + 3, 5, 5, "#001133");
  R(x + 10, y + 4, 84, 68, "#eeeeee"); R(x + 10, y + 4, 84, 2, "#ffffff");
  g.drawImage(K(60, 64, 12), x + 12, y + 6);
  R(x + 80, y + 11, 3, 12, "#2266cc"); R(x + 78, y + 13, 2, 2, "#2266cc");
  R(x + 78, y + 23, 7, 2, "#2266cc");
  for (let i = 0; i < 5; i++) R(x + 75, y + 32 + i * 8, 16, 1, "#99aacc");
  fase(x + 22, y + 78, 56, 22, "#aaaabb", "#ffffff", "#666677", 1);
  R(x + 58, y + 81, 10, 17, "#222233"); g.restore();
  fase(50, 140, 220, 40 + OY, "#ccc4b4", "#fff8e8", "#887f70");
  R(98, 142, 124, 5, "#111111"); R(102, 147, 116, 2, "#998f80");
  R(236, 154, 22, 8, "#555555");
  R(62, 155, 16, 5, t > .4 && M.sin(t * 140) > -.3 ? "#44ff66" : "#114422");
  T("DF0:", 84, 154, "#665f52");
  if (t > .36)
    T("TRACK " + String(M.min(79, M.floor((t - .36) * 125))).padStart(2, "0"),
      126, 154, "#665f52");
};

// Automat: Muenze rein, Lampen an
SZ.arcade = t => {
  VOLL("#000000");
  for (let i = 0; i < 70 + OY; i++) {
    const v = 1 + i % 3, y = (i * 53 + t * 70 * v) % (H + 2 * OY) - OY;
    R(i * 97 % W, y, 1, v, ["#5555ff", "#aaaaff", "#ffffff"][v - 1]);
  }
  const k = t > .36, p = M.floor(t * 16), o = M.round(OY * .5);
  T("1UP", 24, 6 - o, "#ff0000"); T("00", 40, 15 - o, "#ffffff");
  TM("HIGH SCORE", 160, 6 - o, "#ff0000"); TM("50000", 160, 14 - o, "#ffffff");
  T("CREDIT", 228, 166 + o, "#ffffff");
  T(k ? "01" : "00", 284, 166 + o, k ? "#ffff00" : "#ffffff");
  const x = 112, y = 38, w = 96, h = 128;
  const c = j => k ? ["#ffff00", "#ff8800", "#ff0000"][(j + p) % 3] : "#442200";
  for (let i = 0; i < 13; i++) {
    R(x - 10 + i * 9.2, y - 10, 5, 5, c(i));
    R(x - 10 + i * 9.2, y + h + 5, 5, 5, c(38 - i));
  }
  for (let i = 1; i < 15; i++) {
    R(x + w + 5, y - 10 + i * 9.4, 5, 5, c(12 + i));
    R(x - 10, y - 10 + i * 9.4, 5, 5, c(52 - i));
  }
  if (k) {
    const f = kl(t, .38, .62), B = K(96, 128, 8), G = 16;
    for (let r = 0; r < 8; r++) for (let q = 0; q < 6; q++) {
      const d = ((q * 5 + r * 11) % 13) / 13;
      if (f > d * .8) {
        g.drawImage(B, q * G, r * G, G, G, x + q * G, y + r * G, G, G);
        if (f < d * .8 + .12) R(x + q * G, y + r * G, G, G, "#aaaaff");
      }
    }
  } else if (t * 6 % 1 < .6) {
    TM("INSERT", 160, 92, "#00ffff"); TM("COIN", 160, 104, "#00ffff");
  }
  const m = kl(t, .02, .19);
  if (m < 1) {
    const my = 20 + ab(m) * 104, b = M.round(M.abs(M.cos(t * 26)) * 9 + 1);
    R(56 - b, my - 8, b * 2, 16, "#cc8800");
    R(56 - b * .8, my - 10, b * 1.6, 20, "#ffcc00");
    R(56 - b * .4, my - 6, b * .8, 12, "#ffee88");
  }
  fase(36, 126, 40, 30, "#444444", "#888888", "#222222");
  R(54, 132, 4, 16, "#000000"); R(42, 134, 6, 6, k ? "#220000" : "#ff0000");
  if (t > .66 && (t * 7 % 1 < .6 || t > .94)) {
    TM("PLAYER 1", 262, 92, "#00ff00"); TM("START", 262, 104, "#00ff00");
  }
};

// PC: Eingabezeile, dann das Bild erst grob, dann fein
SZ.dos = t => {
  VOLL("#000000");
  const c = "#aaaaaa", o = M.round(OY * .5);
  if (t < .52) {
    T("Dragend-DOS  640K OK", 6, 6 - o, c); T("C:\\>cd GAMES", 6, 22 - o, c);
    T("C:\\GAMES>@.EXE", 6, 34 - o, c, 1, null,
      {n: 8, z: kl(t, .03, .18), ab: 9, dos: 1,
        cur: t < .2 && t * 12 % 1 < .5 ? 2 : 0});
    if (t < .2) return;
    T("Sound: 220h IRQ 5 DMA 1", 6, 46 - o, c);
    T("Video: VGA 320x200, 256 colors", 6, 58 - o, c);
    const l = kl(t, .24, .5); T("Loading", 6, 74 - o, c);
    for (let i = 0; i < 20; i++)
      R(68 + i * 8, 74 - o, 7, 8, i < l * 20 ? "#55ffff" : "#003c3c");
    T(M.round(l * 100) + "%", 234, 74 - o, c);
    return;
  }
  const st = [20, 16, 10, 5, 4, 2, 1][M.min(6, M.floor(kl(t, .52, .8) * 7))];
  // der Hintergrund kommt erst mit dem fertigen Bild
  if (st === 1) g.drawImage(K(W, 240, 12, {dunkel: .4}), 0, -30);
  R(100, 12, 120, 156, "#000000");
  const S = K(116, 150, 12);
  for (let y = 0; y < 150; y += st) for (let x = 0; x < 116; x += st)
    g.drawImage(S, M.min(115, x + (st >> 1)), M.min(149, y + (st >> 1)), 1, 1,
      102 + x, 15 + y, M.min(st, 116 - x), M.min(st, 150 - y));
  if (t > .84) {
    TM("PRESS", 50, 80, "#ffff55", 1, "#000000");
    TM("ANY KEY", 50, 92, "#ffff55", 1, "#000000");
  }
};

// Alle Bilder einer Szene -> Text fuer ladeszenen_bauen.py
function b64(a) {
  let s = ""; const b = new Uint8Array(a.buffer, a.byteOffset, a.byteLength);
  for (let i = 0; i < b.length; i += 32768)
    s += String.fromCharCode.apply(null, b.subarray(i, i + 32768));
  return btoa(s);
}
function ausgeben(name, oy, n) {
  OY = oy; COVER = [];
  const hh = H + 2 * OY, bilder = [], zahl = new Map();
  const bild = (t, marke) => {
    MARKE = marke; TEXTE = []; g = neu(W, hh); g.translate(0, OY);
    SZ[name](t); g.setTransform(1, 0, 0, 1, 0, 0);
    return new Uint32Array(g.getImageData(0, 0, W, hh).data.buffer);
  };
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1), a = bild(t, true), b = bild(t, false), ort = [], von = [];
    for (let p = 0; p < a.length; p++) {
      if (a[p] !== b[p]) {
        ort.push(p); von.push((a[p] & 255) << 16 | (a[p] >> 8 & 255) << 8 | a[p] >> 16 & 255); b[p] = 0;
      } else zahl.set(b[p], (zahl.get(b[p]) || 0) + 1);
    }
    bilder.push({b, ort, von, t: TEXTE});
  }
  const wort = h => (255 << 24 | parseInt(h.substr(5, 2), 16) << 16
    | parseInt(h.substr(3, 2), 16) << 8 | parseInt(h.substr(1, 2), 16)) >>> 0;
  const fest = new Set([wort("#000000")]);
  for (const q of bilder) for (const x of q.t) {
    fest.add(wort(x.c)); if (x.sch) fest.add(wort(x.sch));
  }
  const viele = [...zahl.keys()].filter(c => !fest.has(c))
    .sort((a, b) => zahl.get(b) - zahl.get(a));
  const pal = [...fest, ...viele].slice(0, 256), nr = new Map(pal.map((c, i) => [c, i]));
  const teil = c => [c & 255, c >> 8 & 255, c >> 16 & 255];
  for (const c of viele) if (!nr.has(c)) {
    const p = teil(c); let m = 1e9, z = 0;
    pal.forEach((q, i) => {
      const r = teil(q), d = (r[0] - p[0]) ** 2 * .3 + (r[1] - p[1]) ** 2 * .59
        + (r[2] - p[2]) ** 2 * .11;
      if (d < m) m = d, z = i;
    });
    nr.set(c, z);
  }
  return JSON.stringify({name, w: W, h: hh, farben: zahl.size,
    pal: pal.map(teil), cover: COVER.map(e => e.art),
    bilder: bilder.map(q => ({
      i: b64(Uint8Array.from(q.b, c => c === 0 ? 0 : nr.get(c))),
      ort: b64(Uint32Array.from(q.ort)), von: b64(Uint32Array.from(q.von)),
      t: q.t.map(x => Object.assign({}, x, {c: nr.get(wort(x.c)),
        sch: x.sch ? nr.get(wort(x.sch)) : -1})),
    }))});
}
