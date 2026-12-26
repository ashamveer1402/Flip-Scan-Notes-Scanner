import tempfile
from pathlib import Path
import cv2
import img2pdf
import numpy as np


def frames_to_pdf(frames_bgr: list[np.ndarray], output_pdf: str | Path) -> Path:
    if not frames_bgr:
        raise ValueError("No frames to export into PDF.")

    out_path = Path(output_pdf)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_paths: list[str] = []
        for idx, frame in enumerate(frames_bgr):
            img_path = Path(tmpdir) / f"page_{idx:03d}.jpg"
            cv2.imwrite(str(img_path), frame, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
            tmp_paths.append(str(img_path))

        pdf_bytes = img2pdf.convert(tmp_paths)
        out_path.write_bytes(pdf_bytes)

    return out_path