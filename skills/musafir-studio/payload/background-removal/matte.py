"""Streaming recurrent alpha extraction for consecutive frames."""

import cv2
import numpy as np


class Matte:
    def __init__(self, path):
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        options.inter_op_num_threads = 1
        self.net = ort.InferenceSession(
            str(path), options, providers=["CPUExecutionProvider"]
        )
        self.rec = [np.zeros((1, 1, 1, 1), np.float32) for _ in range(4)]
        self.previous = None

    def apply(self, frame, back):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        inputs = {f"r{i + 1}i": v for i, v in enumerate(self.rec)}
        outputs = self.net.run(
            None,
            dict(
                inputs,
                src=rgb.transpose(2, 0, 1)[None],
                downsample_ratio=np.array([0.4], np.float32),
            ),
        )
        out = dict(zip([o.name for o in self.net.get_outputs()], outputs))
        self.rec = [out[f"r{i}o"] for i in range(1, 5)]
        alpha = np.clip((out["pha"][0, 0] - 0.02) / 0.96, 0, 1)
        alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
        if self.previous is not None:
            alpha = 0.22 * self.previous + 0.78 * alpha
        self.previous = alpha
        return np.clip(
            back + (frame.astype(np.float32) - back) * alpha[..., None], 0, 255
        ).astype(np.uint8)
