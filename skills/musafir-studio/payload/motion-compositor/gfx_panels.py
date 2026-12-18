# -*- coding: utf-8 -*-
"""gfx_panels.py - split-screen motion graphics: neural net + charts + bell curve."""

import math
import numpy as np
import cv2

from gfx_core import (
    C,
    WARM,
    WARM2,
    GOLD,
    GOLD2,
    NAVY0,
    NAVY1,
    clamp01,
    ease_out,
    lerp,
    rr_mask,
    ring_mask,
    blend,
    add_float,
    drop_shadow,
    vgrad,
    text_blit,
)

PW, PH = 720, 640


def _panel_bg():
    bg = vgrad(PH, PW, NAVY0, NAVY1)
    f = bg.astype(np.float32)
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    d = np.sqrt(((xx - 360) / 540.0) ** 2 + ((yy - 300) / 350.0) ** 2)
    g = np.clip(1.0 - d, 0, 1) ** 2.0
    f += g[..., None] * np.array(C((24, 38, 64)), np.float32) * 0.95
    d2 = np.sqrt(((xx - 360) / 400.0) ** 2 + ((yy - 320) / 230.0) ** 2)
    g2 = np.clip(1.0 - d2, 0, 1) ** 2.4
    f += g2[..., None] * np.array(C((40, 54, 82)), np.float32) * 0.30
    yy2 = np.arange(PH, dtype=np.float32)[:, None, None]
    f *= 1.0 - 0.24 * (np.abs(yy2 - PH / 2) / (PH / 2)) ** 2
    return np.clip(f, 0, 255).astype(np.uint8)


class NeuralPanel:
    """Top half of the split: dark navy net that learns, with loss/accuracy charts."""

    def __init__(self, T):
        self.T = T
        self.h, self.w = PH, PW
        rng = np.random.default_rng(11)
        counts = [4, 6, 6, 3]
        xs = [96, 266, 436, 604]
        self.nodes = []
        for ci, c in enumerate(counts):
            ys = np.linspace(178, 386, c) + rng.uniform(-7, 7, c)
            self.nodes.append(np.stack([np.full(c, xs[ci], float), ys], 1))
        self.edges = []
        for ci in range(len(counts) - 1):
            for a in range(counts[ci]):
                for b in range(counts[ci + 1]):
                    if rng.random() < 0.82:
                        self.edges.append((ci, a, b, float(rng.uniform(0.05, 0.15))))
        self.bg = _panel_bg()
        self.pulses = []
        for j in range(26):
            self.pulses.append(
                {
                    "e": int(rng.integers(0, len(self.edges))),
                    "p": float(rng.random()),
                    "s": float(rng.uniform(0.55, 1.15)),
                    "gold": bool(rng.random() < 0.55),
                    "trail": [],
                }
            )
        self.loss = self._curve(rng, 2.32, 0.17, 3.3, 72)
        self.acc = self._curve(rng, 0.41, 0.95, 2.7, 72)

    @staticmethod
    def _curve(rng, start, end, rate, n):
        p = np.linspace(0, 1, n)
        v = end + (start - end) * np.exp(-rate * p)
        v = v + rng.normal(0, 0.012, n) * np.exp(-1.4 * p)
        return np.clip(v, 0, 1.15)

    # ---------- charts ----------
    def _chart(self, panel, x0, y0, w, h, label, vals, prog, accent, is_pct):
        mask = rr_mask(w, h, 16)
        drop_shadow(panel, mask, x0, y0 + 8, 12, 0.45)
        fill = np.zeros((h, w, 3), np.uint8)
        fill[:] = (26, 17, 11)
        blend(panel, fill, mask * 0.92, x0, y0)
        ring = ring_mask(w, h, 16)
        rl = np.zeros((h, w, 3), np.uint8)
        rl[:] = C((120, 150, 190))
        blend(panel, rl, ring * 0.16, x0, y0)

        text_blit(
            panel,
            self.T,
            label,
            17,
            x0 + w - 16,
            y0 + 24,
            color=WARM2,
            ax="r",
            shadow=False,
        )
        idx = int(np.clip(prog, 0, 1) * (len(vals) - 1))
        cur = float(vals[idx])
        vtxt = ("%d%%" % int(round(cur * 100))) if is_pct else ("%.2f" % cur)
        text_blit(
            panel,
            self.T,
            vtxt,
            22,
            x0 + 16,
            y0 + 24,
            color=accent,
            ax="l",
            shadow=False,
        )

        px0, px1 = x0 + 18, x0 + w - 18
        py0, py1 = y0 + 52, y0 + h - 20
        n = len(vals)
        vmax = 1.12 if not is_pct else 1.0
        pts = []
        for k in range(n):
            xx = px0 + (px1 - px0) * k / (n - 1)
            vv = float(vals[k]) / vmax
            yy = py1 - (py1 - py0) * np.clip(vv, 0, 1)
            pts.append((xx, yy))
        show = max(2, int(np.clip(prog, 0, 1) * (n - 1)) + 1)
        drawn = pts[:show]

        poly = (
            [(px0, py1)]
            + [(int(a), int(b)) for a, b in drawn]
            + [(int(drawn[-1][0]), py1)]
        )
        amask = np.zeros((h, w), np.uint8)
        cv2.fillPoly(
            amask,
            [np.array([(int(a - x0), int(b - y0)) for a, b in poly], np.int32)],
            255,
        )
        amask = cv2.GaussianBlur(amask, (0, 0), 1.0).astype(np.float32) / 255.0
        al = np.zeros((h, w, 3), np.uint8)
        al[:] = accent
        blend(panel, al, amask * 0.13, x0, y0)

        for k in range(len(drawn) - 1):
            cv2.line(
                panel,
                (int(drawn[k][0]), int(drawn[k][1])),
                (int(drawn[k + 1][0]), int(drawn[k + 1][1])),
                accent,
                2,
                cv2.LINE_AA,
            )
        cv2.line(panel, (px0, py1), (px1, py1), (52, 58, 68), 1, cv2.LINE_AA)

        hx, hy = int(drawn[-1][0]), int(drawn[-1][1])
        glow = np.zeros((PH, PW, 3), np.uint8)
        cv2.circle(glow, (hx, hy), 5, accent, -1)
        add_float(panel, cv2.GaussianBlur(glow, (0, 0), 4.0).astype(np.float32), 0.9)
        cv2.circle(panel, (hx, hy), 3, (255, 255, 255), -1, cv2.LINE_AA)

    # ---------- frame ----------
    def render(self, t, u):
        panel = self.bg.copy()

        prog = clamp01(u / 8.6)

        for ci, a, b, al in self.edges:
            p1, p2 = self.nodes[ci][a], self.nodes[ci + 1][b]
            cv2.line(
                panel,
                (int(p1[0]), int(p1[1])),
                (int(p2[0]), int(p2[1])),
                (46, 52, 62),
                1,
                cv2.LINE_AA,
            )

        dt = 1.0 / 30.0
        glow = np.zeros((PH, PW, 3), np.uint8)
        for pu in self.pulses:
            pu["p"] += dt * pu["s"] * (0.8 + 0.7 * prog)
            if pu["p"] >= 1.0:
                pu["p"] -= 1.0
                pu["e"] = (pu["e"] * 7 + 13) % len(self.edges)
                pu["trail"] = []
            ci, a, b, _ = self.edges[pu["e"]]
            p1, p2 = self.nodes[ci][a], self.nodes[ci + 1][b]
            x = p1[0] + (p2[0] - p1[0]) * pu["p"]
            y = p1[1] + (p2[1] - p1[1]) * pu["p"]
            pu["trail"].append((x, y))
            if len(pu["trail"]) > 7:
                pu["trail"].pop(0)
            col = C(GOLD2) if pu["gold"] else (250, 244, 232)
            for k, (tx, ty) in enumerate(pu["trail"]):
                f = (k + 1) / len(pu["trail"])
                cv2.circle(
                    glow,
                    (int(tx), int(ty)),
                    max(1, int(2.2 * f)),
                    tuple(int(c * f * 0.85) for c in col),
                    -1,
                )
            cv2.circle(glow, (int(x), int(y)), 3, tuple(int(c) for c in col), -1)

        for ci, layer in enumerate(self.nodes):
            for ni, (nx, ny) in enumerate(layer):
                pulse = 0.5 + 0.5 * math.sin(t * 1.5 + ci * 1.1 + ni * 0.7)
                cv2.circle(glow, (int(nx), int(ny)), 6, (70, 78, 90), -1)
                cv2.circle(panel, (int(nx), int(ny)), 4, (36, 44, 56), -1, cv2.LINE_AA)
                cv2.circle(
                    panel,
                    (int(nx), int(ny)),
                    3,
                    tuple(int(c * (0.45 + 0.55 * pulse)) for c in C(GOLD2)),
                    -1,
                    cv2.LINE_AA,
                )

        add_float(panel, cv2.GaussianBlur(glow, (0, 0), 3.2).astype(np.float32), 1.15)

        text_blit(
            panel,
            self.T,
            "تدريب الشبكة العصبية",
            34,
            672,
            54,
            color=WARM,
            ax="r",
            shadow=True,
            shadow_dy=4,
        )
        text_blit(
            panel, self.T, "مثال توضيحي", 15, 672, 92, color=GOLD2, ax="r", shadow=False
        )
        cv2.line(panel, (520, 110), (672, 110), C(GOLD), 1, cv2.LINE_AA)

        self._chart(
            panel, 396, 412, 300, 196, "الخسارة", self.loss, prog, C(GOLD2), False
        )
        self._chart(
            panel, 24, 412, 300, 196, "الدقة", self.acc, prog, C((150, 214, 190)), True
        )
        return panel


class BellPanel:
    """Floating statistics panel: histogram + bell curve + mean marker."""

    def __init__(self, T):
        self.T = T
        self.w, self.h = 278, 205
        self.bins = 11
        xs = np.linspace(0.06, 0.94, self.bins)
        self.hgt = np.exp(-0.5 * ((xs - 0.5) / 0.175) ** 2)
        self.hgt /= self.hgt.max()

    def render(self, u, opacity):
        w, h = self.w, self.h
        rgb = np.zeros((h, w, 3), np.uint8)
        rgb[:] = C((9, 14, 26))
        grad = vgrad(h, w, (12, 18, 32), (7, 10, 18))
        rgb[:] = grad

        mask = rr_mask(w, h, 20)
        # border
        ring = ring_mask(w, h, 20)
        rl = np.zeros((h, w, 3), np.uint8)
        rl[:] = C((150, 170, 200))
        blend(rgb, rl, ring * 0.22, 0, 0)

        text_blit(
            rgb,
            self.T,
            "التوزيع الطبيعي",
            15,
            w - 16,
            20,
            color=WARM2,
            ax="r",
            shadow=False,
        )

        bx0, bx1 = 24, w - 22
        by = h - 34
        span = bx1 - bx0
        bw = span / self.bins

        barp = clamp01(u / 0.75)
        for i in range(self.bins):
            k = clamp01(barp * 1.5 - i * 0.045)
            if k <= 0:
                continue
            bh = 92 * self.hgt[i] * ease_out(k)
            x0 = int(bx0 + i * bw + 1.2)
            x1 = int(bx0 + (i + 1) * bw - 1.2)
            y0 = int(by - bh)
            col = C((176, 140, 62)) if i % 2 == 0 else C((150, 118, 52))
            cv2.rectangle(rgb, (x0, y0), (x1, by), col, -1)
            cv2.rectangle(rgb, (x0, y0), (x1, y0 + 2), C(GOLD2), -1)

        cv2.line(rgb, (bx0, by), (bx1, by), (70, 78, 92), 1, cv2.LINE_AA)

        # bell curve
        cp = clamp01((u - 0.35) / 0.9)
        if cp > 0:
            n = 120
            pts = []
            for k in range(n):
                fx = k / (n - 1)
                xx = bx0 + span * fx
                yy = by - 104 * np.exp(-0.5 * ((fx - 0.5) / 0.175) ** 2)
                pts.append((int(xx), int(yy)))
            show = max(2, int(cp * n))
            glow = np.zeros_like(rgb)
            for k in range(show - 1):
                cv2.line(glow, pts[k], pts[k + 1], C(GOLD2), 3, cv2.LINE_AA)
            add_float(rgb, cv2.GaussianBlur(glow, (0, 0), 5.0).astype(np.float32), 0.55)
            for k in range(show - 1):
                cv2.line(rgb, pts[k], pts[k + 1], C((248, 244, 232)), 2, cv2.LINE_AA)

        # mean indicator
        mp = clamp01((u - 1.0) / 0.45)
        if mp > 0:
            mx = bx0 + span * 0.5
            top = by - 112
            y_end = int(lerp(by - 6, top, ease_out(mp)))
            yy = by - 6
            while yy > y_end:
                cv2.line(
                    rgb,
                    (int(mx), int(yy)),
                    (int(mx), int(max(y_end, yy - 6))),
                    C(GOLD),
                    1,
                    cv2.LINE_AA,
                )
                yy -= 11
            if mp > 0.85:
                a = clamp01((mp - 0.85) / 0.15)
                tri = np.array(
                    [[int(mx), top - 1], [int(mx) - 4, top - 8], [int(mx) + 4, top - 8]]
                )
                cv2.fillPoly(rgb, [tri], C(GOLD2))
                text_blit(
                    rgb,
                    self.T,
                    "المتوسط",
                    11,
                    int(mx),
                    top - 18,
                    color=GOLD2,
                    opacity=a,
                    shadow=False,
                )

        return rgb, mask * opacity
