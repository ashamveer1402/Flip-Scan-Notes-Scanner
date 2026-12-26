import cv2
import numpy as np


def laplacian_blur_score(frame_bgr: np.ndarray) -> float:
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def is_blurry(frame_bgr: np.ndarray, threshold: float = 100.0) -> bool:
    return laplacian_blur_score(frame_bgr) < threshold


def frame_diff_ratio(prev_bgr: np.ndarray, curr_bgr: np.ndarray) -> float:
    prev_small = cv2.resize(cv2.cvtColor(prev_bgr, cv2.COLOR_BGR2GRAY), (160, 90))
    curr_small = cv2.resize(cv2.cvtColor(curr_bgr, cv2.COLOR_BGR2GRAY), (160, 90))
    diff = cv2.absdiff(prev_small, curr_small)
    return float(np.mean(diff) / 255.0)
