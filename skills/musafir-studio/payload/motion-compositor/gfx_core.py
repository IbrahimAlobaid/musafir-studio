# -*- coding: utf-8 -*-
"""gfx_core.py - low level drawing / compositing helpers."""

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, features

W, H, FPS = 720, 1280, 30


# ---------- colour (RGB in, BGR out) ----------
def C(rgb):
    return (float(rgb[2]), float(rgb[1]), float(rgb[0]))


WARM = (247, 243, 234)
WARM2 = (214, 208, 194)
GOLD = (198, 160, 58)
GOLD2 = (233, 206, 138)
NAVY0 = (7, 12, 22)
NAVY1 = (15, 27, 47)
INK = (24, 24, 26)


# ---------- easing ----------
def clamp01(x):
    return np.clip(x, 0.0, 1.0)


def smoothstep(a, b, x):
    if b <= a:
        return 1.0 if x >= b else 0.0
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp01(t)
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_u8(a, b, t):
    t = clamp01(t)
    if t <= 0:
        return a.copy()
    if t >= 1:
        return b.copy()
    return np.clip(
        a.astype(np.float32) * (1 - t) + b.astype(np.float32) * t, 0, 255
    ).astype(np.uint8)


# ---------- masks ----------
_MASK_CACHE = {}


def rr_mask(w, h, r, ss=3):
    key = (w, h, r)
    m = _MASK_CACHE.get(key)
    if m is not None:
        return m
    img = Image.new("L", (int(w * ss), int(h * ss)), 0)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [0, 0, int(w * ss) - 1, int(h * ss) - 1], radius=int(r * ss), fill=255
    )
    img = img.resize((int(w), int(h)), Image.LANCZOS)
    m = np.asarray(img, dtype=np.float32) / 255.0
    _MASK_CACHE[key] = m
    return m


def ring_mask(w, h, r, thick=1.5):
    outer = rr_mask(w, h, r)
    inner = rr_mask(max(1, w - 2), max(1, h - 2), max(1, r - 1))
    pad = np.zeros_like(outer)
    pad[1 : h - 1, 1 : w - 1] = inner
    return np.clip(outer - pad, 0, 1)


def radial_sprite(d, color, power=2.0):
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    c = (d - 1) / 2.0
    r = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / (d / 2.0)
    m = np.clip(1.0 - r, 0, 1) ** power
    return m[..., None] * np.array(color, np.float32)


# ---------- compositing ----------
def blend(dst, rgb, a, x, y):
    """alpha-blend rgb(uint8) with a(float 0..1) onto dst at integer x,y."""
    h, w = a.shape
    x, y = int(x), int(y)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = dst[y0:y1, x0:x1].astype(np.float32)
    aa = np.clip(a[y0 - y : y1 - y, x0 - x : x1 - x], 0, 1)[..., None]
    rr = rgb[y0 - y : y1 - y, x0 - x : x1 - x].astype(np.float32)
    dst[y0:y1, x0:x1] = np.clip(sub * (1 - aa) + rr * aa, 0, 255).astype(np.uint8)


def add_float(dst, layer, gain=1.0):
    """additive add of float layer onto uint8 dst (in place)."""
    out = dst.astype(np.float32) + layer * gain
    dst[:] = np.clip(out, 0, 255).astype(np.uint8)


def add_float_at(dst, layer, x, y, gain=1.0):
    """additive add of a smaller float layer at offset x,y."""
    h, w = layer.shape[:2]
    x, y = int(x), int(y)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = dst[y0:y1, x0:x1].astype(np.float32)
    sub += layer[y0 - y : y1 - y, x0 - x : x1 - x] * gain
    dst[y0:y1, x0:x1] = np.clip(sub, 0, 255).astype(np.uint8)


def shade(dst, mask, amount):
    """darken dst by amount*mask (mask float 0..1)."""
    m = (1.0 - np.clip(mask, 0, 1) * amount)[..., None]
    dst[:] = np.clip(dst.astype(np.float32) * m, 0, 255).astype(np.uint8)


def shade_at(dst, mask, x, y, amount):
    """darken a region of dst using a local mask."""
    h, w = mask.shape
    x, y = int(x), int(y)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    m = np.clip(mask[y0 - y : y1 - y, x0 - x : x1 - x], 0, 1) * amount
    sub = dst[y0:y1, x0:x1].astype(np.float32)
    sub *= (1.0 - m)[..., None]
    dst[y0:y1, x0:x1] = np.clip(sub, 0, 255).astype(np.uint8)


def drop_shadow(dst, mask, dx, dy, blur, alpha, color=(0, 0, 0)):
    sh = cv2.GaussianBlur(mask, (0, 0), max(0.5, blur)) * alpha
    shl = np.zeros((sh.shape[0], sh.shape[1], 3), np.uint8)
    shl[:] = color
    blend(dst, shl, sh, dx, dy)


def vgrad(h, w, c0, c1):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a0 = np.array(C(c0), np.float32)
    a1 = np.array(C(c1), np.float32)
    arr = a0 * (1 - t) + a1 * t
    return np.repeat(arr, w, axis=1).astype(np.uint8)


# ---------- text ----------
class Text:
    def __init__(self, font_path):
        self.path = font_path
        self._fonts = {}
        self._cache = {}
        self.rtl_ok = bool(features.check("raqm"))
        self._reshape = None
        if not self.rtl_ok:
            import arabic_reshaper
            from bidi.algorithm import get_display

            self._reshape = (arabic_reshaper, get_display)

    def font(self, size):
        f = self._fonts.get(size)
        if f is None:
            f = ImageFont.truetype(self.path, int(size))
            self._fonts[size] = f
        return f

    def get(self, text, size, color=WARM):
        key = (text, int(size), tuple(int(c) for c in color))
        hit = self._cache.get(key)
        if hit is not None:
            return hit
        f = self.font(size)
        pad = max(8, int(size) // 5)
        probe = ImageDraw.Draw(Image.new("L", (4, 4)))
        kw = {}
        s = text
        if self.rtl_ok:
            kw["direction"] = "rtl"
            kw["language"] = "ar"
        elif self._reshape is not None:
            ar, bidi = self._reshape
            s = bidi(ar.reshape(text))
        bb = probe.textbbox((0, 0), s, font=f, **kw)
        w = max(1, bb[2] - bb[0])
        h = max(1, bb[3] - bb[1])
        img = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)
        fill = tuple(int(c) for c in color) + (255,)
        dr.text((pad - bb[0], pad - bb[1]), s, font=f, fill=fill, **kw)
        arr = np.asarray(img)
        rgb = np.ascontiguousarray(arr[:, :, :3][:, :, ::-1])
        al = arr[:, :, 3].astype(np.float32) / 255.0
        out = (rgb, al)
        self._cache[key] = out
        return out


def text_blit(
    dst,
    T,
    s,
    size,
    x,
    y,
    color=WARM,
    opacity=1.0,
    ax="c",
    shadow=True,
    shadow_dy=5,
    shadow_a=0.55,
):
    if opacity <= 0.004:
        return
    rgb, a = T.get(s, size, color)
    h, w = a.shape
    if ax == "c":
        px = int(x - w / 2)
    elif ax == "r":
        px = int(x - w)
    else:
        px = int(x)
    py = int(y - h / 2)
    if shadow:
        sh = cv2.GaussianBlur(a, (0, 0), max(2.0, size * 0.07)) * (shadow_a * opacity)
        shl = np.zeros_like(rgb)
        blend(dst, shl, sh, px, py + shadow_dy)
    blend(dst, rgb, a * opacity, px, py)


# ---------- starfield ----------
class Starfield:
    def __init__(self, w=720, h=1280, seed=5):
        self.w, self.h = w, h
        rng = np.random.default_rng(seed)
        specs = [
            (160, 0.55, 1.05, 3.0, 0.55),
            (95, 1.00, 1.70, 6.5, 0.80),
            (42, 1.60, 2.60, 11.0, 1.00),
        ]
        self.layers = []
        for n, r0, r1, spd, br in specs:
            self.layers.append(
                {
                    "x": rng.uniform(0, w, n),
                    "y": rng.uniform(0, h, n),
                    "ph": rng.uniform(0, 6.283, n),
                    "fr": rng.uniform(0.35, 1.5, n),
                    "r": rng.uniform(r0, r1, n),
                    "spd": spd,
                    "br": br,
                    "tint": rng.uniform(-0.10, 0.10, (n, 1)),
                }
            )
        self.neb = self._nebula()

    def _nebula(self):
        acc = np.zeros((self.h, self.w, 3), np.float32)
        blobs = [
            (0.30, 0.30, 620, (26, 40, 74), 1.0),
            (0.72, 0.62, 700, (44, 30, 66), 0.8),
            (0.50, 0.86, 520, (18, 46, 62), 0.7),
        ]
        for cx, cy, r, col, k in blobs:
            spr = radial_sprite(int(r), C(col), 2.4) * 0.35 * k
            x0 = int(cx * self.w - r / 2)
            y0 = int(cy * self.h - r / 2)
            x1, y1 = x0 + int(r), y0 + int(r)
            sx0, sy0 = max(0, -x0), max(0, -y0)
            dx0, dy0 = max(0, x0), max(0, y0)
            dx1, dy1 = min(self.w, x1), min(self.h, y1)
            if dx1 <= dx0 or dy1 <= dy0:
                continue
            acc[dy0:dy1, dx0:dx1] += spr[
                sy0 : sy0 + (dy1 - dy0), sx0 : sx0 + (dx1 - dx0)
            ]
        return acc

    def render(self, t, drift=1.0, gain=1.0):
        out = self.neb.copy()
        for L in self.layers:
            layer = np.zeros((self.h, self.w, 3), np.uint8)
            xs = (L["x"] + t * L["spd"] * drift) % self.w
            ys = L["y"]
            tw = 0.62 + 0.38 * np.sin(L["ph"] + t * L["fr"] * 2.0)
            vals = np.clip(L["br"] * tw, 0, 1)
            for i in range(len(xs)):
                v = vals[i]
                if v <= 0.02:
                    continue
                tint = L["tint"][i]
                b = int(235 * v)
                g = int(238 * v * (1 + tint[0] * 0.4))
                r = int(255 * v * (1 - tint[0]))
                cv2.circle(
                    layer,
                    (int(xs[i]), int(ys[i])),
                    max(0, int(round(L["r"][i]))),
                    (min(255, b), min(255, g), min(255, r)),
                    -1,
                )
            layer = cv2.GaussianBlur(layer, (0, 0), 0.65)
            out += layer.astype(np.float32) * (0.85 * gain)
        return np.clip(out, 0, 255).astype(np.uint8)
