"""Cache hash-checked runtime resources, independently of the skill installer."""

import hashlib
import time
from urllib.request import Request, urlopen

HF = "https://huggingface.co/Systran/faster-whisper-small/resolve/536b0662742c02347bc0e980a01041f333bce120/"
MODELS = {
    "small/config.json": (
        HF + "config.json",
        "b55496ac7940a7ae47d2c01eab40edfd8701feec1229d9cce3b40014383fb828",
    ),
    "small/tokenizer.json": (
        HF + "tokenizer.json",
        "fb7b63191e9bb045082c79fd742a3106a12c99513ab30df4a0d47fa6cb6fd0ab",
    ),
    "small/vocabulary.txt": (
        HF + "vocabulary.txt",
        "34ce3fe1c5041027b3f8d42912270993f986dbc4bb34cf27f951e34a1e453913",
    ),
    "small/model.bin": (
        HF + "model.bin",
        "3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671",
    ),
    "hand.task": (
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
        "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1",
    ),
    "rvm.onnx": (
        "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx",
        "88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828",
    ),
}
PACK = {
    "openai.png": (
        "https://unpkg.com/@lobehub/icons-static-png@2.13.0/light/openai.png",
        "8a33312f6bb17c1edddf8f9d7fbac09ce1d1d697d6601f37227afa879e94c52e",
    ),
    "claude.png": (
        "https://unpkg.com/@lobehub/icons-static-png@2.13.0/light/claude-color.png",
        "97b53fb85b3bf401ffeb8ee7c5ebad734ce9f6edc3038f242021c53bcc18e23d",
    ),
    "moon.jpg": (
        "https://svs.gsfc.nasa.gov/vis/a000000/a005400/a005415/frames/730x730_1x1_30p/moon.0318.jpg",
        "241562e0596b5b2d6bf50cfb0a38a6113970ebbb2ef0c16a73202eaefb5b8a3f",
    ),
    "galaxy.jpg": (
        "https://images-assets.nasa.gov/image/PIA26276/PIA26276~medium.jpg",
        "f40c914531c721e1db52f6902f712436182ffa486bca6e2d9e2c7d579a929728",
    ),
}


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure(root, manifest, download):
    for key, (url, expected) in manifest.items():
        path = root / key
        if path.exists():
            if sha(path) != expected:
                raise ValueError(f"Checksum mismatch for {key}. Choose a clean cache.")
            continue
        if not download:
            raise FileNotFoundError(
                f"{key} unavailable. Use --download or supply a populated cache."
            )
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(path.suffix + ".part")
        if part.is_symlink() or path.is_symlink():
            raise ValueError("Refusing linked download")
        for i in range(5):
            n = part.stat().st_size if part.exists() else 0
            try:
                with urlopen(
                    Request(url, headers={"Range": f"bytes={n}-"} if n else {}),
                    timeout=90,
                ) as r:
                    if r.status == 206 and not r.headers["Content-Range"].startswith(
                        f"bytes {n}-"
                    ):
                        raise OSError("Incorrect resume offset")
                    with part.open("ab" if r.status == 206 else "wb") as out:
                        while data := r.read(262144):
                            out.write(data)
                if sha(part) == expected:
                    if path.exists():
                        raise ValueError("Download collision")
                    part.rename(path)
                    break
            except OSError:
                if i == 4:
                    raise
            time.sleep(2)
        else:
            raise ValueError(
                f"Unverified download for {key}. Check the .part file before retrying."
            )
