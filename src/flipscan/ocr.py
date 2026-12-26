from pathlib import Path
import numpy as np


def extract_text_optional(frame_bgr: np.ndarray) -> str:
    try:
        import pytesseract
        import cv2
    except ImportError:
        return ""

    rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    try:
        return pytesseract.image_to_string(rgb).strip()
    except Exception:
        return ""


def write_sidecar_text(texts: list[str], output_txt: str | Path) -> Path:
    out = Path(output_txt)
    out.parent.mkdir(parents=True, exist_ok=True)
    blocks = [f"--- Page {i + 1} ---\n{t}" for i, t in enumerate(texts)]
    out.write_text("\n\n".join(blocks), encoding="utf-8")
    return out