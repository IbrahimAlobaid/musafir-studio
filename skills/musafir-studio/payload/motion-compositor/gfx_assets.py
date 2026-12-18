# -*- coding: utf-8 -*-
"""gfx_assets.py - logo cards, galaxy, moon, intro hook."""

import math
import numpy as np
import cv2

from gfx_core import (
    C,
    WARM,
    GOLD2,
    clamp01,
    smoothstep,
    ease_out,
    rr_mask,
    ring_mask,
    radial_sprite,
    blend,
    add_float_at,
    text_blit,
)


# ---------------------------------------------------------------- logo card
class IconCard:
    """Warm-white rounded icon tile with ambient shadow and a short label."""

    def __init__(self, path, size=150):
        self.size = size
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if img is None:
            raise RuntimeError("cannot read " + path)
        if img.ndim == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGRA)
        if img.shape[2] == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
        bgr = img[:, :, :3]
        al = img[:, :, 3].astype(np.float32) / 255.0

        vis = al > 0.25
        lum = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
        self.stats = {"mean_lum": 0.0, "inverted": False}
        if vis.sum() > 0:
            mean = float(lum[vis].mean())
            # low contrast against the warm-white tile (#FAF7F2 ~ 246) -> invert to ink
            inv = abs(mean - 246.0) < 70.0
            if inv:
                bgr = 255 - bgr
            self.stats = {"mean_lum": mean, "inverted": bool(inv)}
        # crop to content
        ys, xs = np.where(al > 0.02)
        if len(xs):
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            bgr, al = bgr[y0:y1, x0:x1], al[y0:y1, x0:x1]

        inner = int(size * 0.52)
        h, w = al.shape
        s = inner / max(h, w)
        nw, nh = max(1, int(round(w * s))), max(1, int(round(h * s)))
        bgr = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)
        al = cv2.resize(al, (nw, nh), interpolation=cv2.INTER_AREA)

        card = np.zeros((size, size, 3), np.uint8)
        card[:] = C((250, 247, 242))
        # subtle inner gradient
        yy = np.linspace(0, 1, size, dtype=np.float32)[:, None, None]
        card = np.clip(card.astype(np.float32) * (1.03 - 0.07 * yy), 0, 255).astype(
            np.uint8
        )
        blend(card, bgr, al, (size - nw) // 2, (size - nh) // 2)

        self.card = card
        self.alpha = rr_mask(size, size, int(size * 0.225))
        self.ring = ring_mask(size, size, int(size * 0.225))
        # zero-padded soft-margin shadow (no hard tile edge)
        self.pad = int(size * 0.60)
        sh = np.zeros((size + 2 * self.pad, size + 2 * self.pad), np.float32)
        sh[self.pad : self.pad + size, self.pad : self.pad + size] = self.alpha
        self.shadow = cv2.GaussianBlur(sh, (0, 0), size * 0.095)

    def draw(self, dst, T, label, cx, cy, t, t0, t1):
        if t < t0 - 0.06 or t > t1 + 0.06:
            return
        ap = smoothstep(t0, t0 + 0.36, t)
        dp = 1.0 - smoothstep(t1 - 0.30, t1, t)
        k = min(ap, dp)
        if k <= 0.004:
            return
        sc = 0.84 + 0.16 * ease_out(ap) - 0.05 * (1.0 - dp)
        hover = 5.0 * math.sin(2 * math.pi * 0.42 * (t - t0) - 1.5708)

        s = max(2, int(round(self.size * sc)))
        pad_s = int(round(self.pad * sc))
        card = cv2.resize(self.card, (s, s), interpolation=cv2.INTER_AREA)
        am = cv2.resize(self.alpha, (s, s), interpolation=cv2.INTER_AREA)
        rg = cv2.resize(self.ring, (s, s), interpolation=cv2.INTER_AREA)
        sh = cv2.resize(
            self.shadow, (s + 2 * pad_s, s + 2 * pad_s), interpolation=cv2.INTER_AREA
        )

        x = int(cx - s / 2)
        y = int(cy - s / 2 + hover)
        blend(
            dst,
            np.zeros((sh.shape[0], sh.shape[1], 3), np.uint8),
            sh * (0.46 * k),
            x - pad_s,
            y - pad_s + int(s * 0.085),
        )
        blend(dst, card, am * k, x, y)
        blend(dst, np.full((s, s, 3), 255, np.uint8), rg * 0.55 * k, x, y)

        # brand name on a soft navy pill -> high contrast on any wall
        rgb_l, ta = T.get(label, 22, WARM)
        cols = np.where(ta.max(axis=0) > 0.05)[0]
        gw = int(cols[-1] - cols[0] + 1) if len(cols) else ta.shape[1]
        pw, ph = gw + 34, 40
        pm = rr_mask(pw, ph, 20)
        pill = np.zeros((ph, pw, 3), np.uint8)
        pill[:] = C((8, 13, 24))
        py = y + s + 8
        blend(dst, pill, pm * (0.74 * k), int(cx - pw / 2), py)
        text_blit(
            dst, T, label, 22, cx, py + ph / 2, color=WARM, opacity=k, shadow=False
        )


# ---------------------------------------------------------------- galaxy
class Galaxy:
    """Andromeda plate on a diagonal, animated push + slow rotation."""

    CW = 1400

    def __init__(self, path, out_size=1040):
        img = cv2.imread(path, cv2.IMREAD_COLOR)
        if img is None:
            raise RuntimeError("cannot read " + path)
        self.src = img
        self.out = out_size
        yy, xx = np.mgrid[0:out_size, 0:out_size].astype(np.float32)
        c = (out_size - 1) / 2.0
        d = np.sqrt(
            ((xx - c) / (out_size * 0.52)) ** 2 + ((yy - c) / (out_size * 0.52)) ** 2
        )
        self.feather = np.clip(1.0 - smoothstep(0.80, 1.02, d), 0, 1).astype(np.float32)

    def render(self, p):
        """p: 0..1 across the galaxy beat."""
        ang = -17.0 + 2.4 * math.sin(math.pi * p)
        scale = 1.02 + 0.13 * p
        M = cv2.getRotationMatrix2D((self.CW / 2, self.CW / 2), ang, scale)
        rot = cv2.warpAffine(
            self.src,
            M,
            (self.CW, self.CW),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0),
        )
        rot = cv2.resize(rot, (self.out, self.out), interpolation=cv2.INTER_AREA)

        lum = cv2.cvtColor(rot, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        a = np.clip((lum - 0.035) / 0.16, 0, 1) ** 0.9
        a = cv2.GaussianBlur(a, (0, 0), 1.1) * self.feather
        return rot, a


# ---------------------------------------------------------------- moon
class Moon:
    def __init__(self, path, diameter=190):
        img = cv2.imread(path, cv2.IMREAD_COLOR)
        if img is None:
            raise RuntimeError("cannot read " + path)
        lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        a = np.clip((lum - 0.045) / 0.20, 0, 1) ** 0.85
        self.rgb = cv2.resize(img, (diameter, diameter), interpolation=cv2.INTER_AREA)
        self.alpha = cv2.resize(a, (diameter, diameter), interpolation=cv2.INTER_AREA)
        self.alpha = cv2.GaussianBlur(self.alpha, (0, 0), 0.8)
        self.d = diameter
        gd = int(diameter * 1.9)
        self.glow = radial_sprite(gd, C((196, 214, 236)), 2.6) * 0.55

    def draw(self, dst, cx, cy, t, t0, opacity=1.0):
        if opacity <= 0.004:
            return
        gd = self.glow.shape[0]
        add_float_at(dst, self.glow, cx - gd // 2, cy - gd // 2, 0.24 * opacity)
        blend(
            dst,
            self.rgb,
            self.alpha * opacity,
            int(cx - self.d / 2),
            int(cy - self.d / 2),
        )


# ---------------------------------------------------------------- intro hook
def draw_hook(dst, T, t, a, b, text):
    if t < a or t > b:
        return
    fin = smoothstep(a, a + 0.5, t)
    fout = 1.0 - smoothstep(b - 0.45, b, t)
    k = min(fin, fout)
    if k <= 0.004:
        return
    # off-white Kufi type on a translucent dark-navy rounded panel (safe width, high contrast)
    size = 56
    rgb_t, a_t = T.get(text, size, WARM)
    cols = np.where(a_t.max(axis=0) > 0.05)[0]
    gw = int(cols[-1] - cols[0] + 1) if len(cols) else 240
    if gw > 540:
        size = max(14, int(size * 540 / gw))
        rgb_t, a_t = T.get(text, size, WARM)
        cols = np.where(a_t.max(axis=0) > 0.05)[0]
        gw = int(cols[-1] - cols[0] + 1) if len(cols) else 240
    pw = min(664, gw + 92)
    ph = 138
    cy = int(188 + 10.0 * (1.0 - ease_out(fin)))
    x0, y0 = 360 - pw // 2, cy - ph // 2
    pm = rr_mask(pw, ph, 32)

    pad = 76
    shm = np.zeros((ph + 2 * pad, pw + 2 * pad), np.float32)
    shm[pad : pad + ph, pad : pad + pw] = pm
    shm = cv2.GaussianBlur(shm, (0, 0), 26.0)
    blend(
        dst,
        np.zeros((shm.shape[0], shm.shape[1], 3), np.uint8),
        shm * (0.40 * k),
        x0 - pad,
        y0 - pad + 10,
    )

    pl = np.zeros((ph, pw, 3), np.uint8)
    pl[:] = C((9, 15, 28))
    blend(dst, pl, pm * (0.88 * k), x0, y0)
    rl = np.zeros((ph, pw, 3), np.uint8)
    rl[:] = C(GOLD2)
    blend(dst, rl, ring_mask(pw, ph, 32) * (0.55 * k), x0, y0)

    text_blit(dst, T, text, size, 360, cy - 8, color=WARM, opacity=k, shadow=False)
    rw = int(64 * ease_out(clamp01((t - a - 0.20) / 0.5)))
    if rw > 2:
        y = cy + 37
        cv2.line(dst, (360 - rw // 2, y), (360 + rw // 2, y), C(GOLD2), 2, cv2.LINE_AA)
