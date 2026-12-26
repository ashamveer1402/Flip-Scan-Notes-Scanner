import numpy as np
import cv2
from flipscan.quality import frame_diff_ratio, laplacian_blur_score


def test_sharp_vs_blurry_score():
    sharp = np.zeros((300, 300, 3), dtype=np.uint8)
    cv2.putText(sharp, "FLIPSCAN", (30, 160), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 4)
    blurry = cv2.GaussianBlur(sharp, (31, 31), 0)

    assert laplacian_blur_score(sharp) > laplacian_blur_score(blurry)


def test_frame_diff_ratio_bounds():
    a = np.full((200, 200, 3), 255, dtype=np.uint8)
    b = np.zeros((200, 200, 3), dtype=np.uint8)

    assert frame_diff_ratio(a, a) == 0.0
    assert frame_diff_ratio(a, b) > 0.9