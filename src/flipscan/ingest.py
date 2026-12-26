from dataclasses import dataclass
from pathlib import Path
import cv2
import numpy as np


@dataclass
class SampledFrame:
    index: int
    timestamp_sec: float
    frame_bgr: np.ndarray


def iter_sampled_frames(video_path: str | Path, sample_fps: float = 3.0):
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / max(sample_fps, 0.1))))

    frame_idx = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_idx % step == 0:
                yield SampledFrame(
                    index=frame_idx,
                    timestamp_sec=frame_idx / src_fps,
                    frame_bgr=frame,
                )
            frame_idx += 1
    finally:
        cap.release()