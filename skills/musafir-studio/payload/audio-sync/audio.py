"""Local audio -> seconds, peaks, FFT band energy and timing. No model downloads."""

import argparse
import json
import math
import subprocess as sp
import wave
from pathlib import Path

import librosa
import numpy as np
from PIL import Image


def score(path):
    sr = 48000
    y = np.zeros(8 * sr)
    rng = np.random.default_rng(17)
    for i, n in enumerate(
        [50, 57, 62, 66, 45, 57, 61, 64, 47, 54, 59, 62, 43, 55, 59, 69]
    ):
        t = np.arange(sr // 2) / sr
        f = 440 * 2 ** ((n - 69) / 12)
        chime = (
            (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t))
            * np.exp(-7 * t)
            * np.minimum(t * 260, 1)
        )
        kick = np.sin(2 * np.pi * (52 * t + 2.4 * (1 - np.exp(-36 * t)))) * np.exp(
            -16 * t
        )
        hat = rng.normal(size=len(t)) * np.exp(-110 * t)
        y[i * len(t) : (i + 1) * len(t)] = (
            0.28 * chime + 0.39 * kick + 0.11 * hat
        ) * np.minimum(1, (0.5 - t) * 50)
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, sr, 0, "NONE", "NONE"))
        w.writeframes((y.clip(-1, 1) * 32767).astype("<i2").tobytes())


def analyse(path, prefix, fps):
    sr = 24000
    hop = 240
    n = 2048
    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(sr),
            "-f",
            "f32le",
            "-",
        ]
    )
    y = np.frombuffer(raw, dtype="<f4").copy()
    if not y.size:
        raise ValueError("Missing audio")
    kw = dict(sr=sr, hop_length=hop)
    strength = librosa.onset.onset_strength(y=y, **kw)
    bpm, beat = librosa.beat.beat_track(onset_envelope=strength, **kw)
    onset = librosa.onset.onset_detect(onset_envelope=strength, **kw)
    spectrum = np.abs(librosa.stft(y, n_fft=n, hop_length=hop))
    rms = librosa.feature.rms(y=y, frame_length=n, hop_length=hop)[0]
    freq = librosa.fft_frequencies(sr=sr, n_fft=n)
    bands = [(20, 150), (150, 2000), (2000, 12000)]
    levels = np.array(
        [
            np.sqrt(np.mean(spectrum[(freq >= a) & (freq < b)] ** 2, axis=0))
            for a, b in bands
        ]
    )
    levels /= np.maximum(levels.max(axis=1, keepdims=True), 1e-9)
    db = librosa.amplitude_to_db(spectrum, ref=np.max)
    im = Image.fromarray(((db[::-1] + 80) * 255 / 80).clip(0, 255).astype("uint8"))
    im.thumbnail((1600, 512))
    im.save(prefix.with_suffix(".png"))
    duration = len(y) / sr

    def times(a):
        return [round(x * hop / sr, 4) for x in a.tolist()]

    frames = []
    for i in range(math.ceil(duration * fps)):
        j = min(int(i * sr / fps / hop), len(rms) - 1)
        win = y[int(i * sr / fps) : int((i + 1) * sr / fps)]
        frames.append(
            dict(
                t=round(i / fps, 6),
                rms=round(float(rms[j]), 5),
                waveform=[float(win.min()), float(win.max())],
                bands=levels[:, j].round(5).tolist(),
            )
        )
    d = dict(
        source=path.name,
        librosa=librosa.__version__,
        sampleRate=sr,
        hop=hop,
        fftSize=n,
        duration=duration,
        fps=fps,
        bpm=float(np.asarray(bpm).reshape(-1)[0]),
        beats=times(beat),
        onsets=times(onset),
        bandsHz=bands,
        frames=frames,
    )
    prefix.with_suffix(".json").write_text(json.dumps(d, allow_nan=False))
    print(d["bpm"], d["beats"], len(frames))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("file", type=Path)
    a.add_argument("prefix", type=Path)
    a.add_argument("--fps", type=int, default=30)
    a.add_argument("--generate", action="store_true")
    o = a.parse_args()
    if o.fps < 1 or o.fps > 240:
        a.error("Use an FPS between 1 and 240")
    if any(o.prefix.with_suffix(e).exists() for e in (".json", ".png")):
        a.error("Use a fresh output prefix")
    if o.generate and not o.file.exists():
        score(o.file)
    assert o.file.resolve() not in [
        o.prefix.with_suffix(ext).resolve() for ext in [".png", ".json"]
    ]
    analyse(o.file, o.prefix, o.fps)
