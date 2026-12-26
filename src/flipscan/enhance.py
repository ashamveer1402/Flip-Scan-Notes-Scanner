import cv2
import numpy as np


def normalize_page(frame_bgr: np.ndarray, mode: str = "clean") -> np.ndarray:
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)

    # Estimate uneven lighting / spiral-binding shadow background
    bg = cv2.GaussianBlur(gray, (51, 51), 0)
    normalized = cv2.divide(gray, bg, scale=255)

    if mode == "gray":
        return cv2.cvtColor(normalized, cv2.COLOR_GRAY2BGR)

    thresh = cv2.adaptiveThreshold(
        normalized,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        blockSize=25,
        C=12,
    )
    return cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)