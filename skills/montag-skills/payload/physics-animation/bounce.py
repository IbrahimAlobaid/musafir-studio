"""Fixed-step sphere. Metres, seconds, upward-positive Y. JSON to stdout."""

import json


def trajectory(frames=90, radius=0.12, restitution=0.72):
    y, speed = 2.0, 0.0
    dt = 1 / 60
    for frame in range(frames):
        yield {"frame": frame, "t": frame / 30, "y": y, "speed": speed}
        for _ in range(2):
            speed -= 9.81 * dt
            y += speed * dt
            if y <= radius and speed < 0:
                y = radius
                speed = -restitution * speed if speed < -0.25 else 0.0


if __name__ == "__main__":
    print(json.dumps(list(trajectory())))
