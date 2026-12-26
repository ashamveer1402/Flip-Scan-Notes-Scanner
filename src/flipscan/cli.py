import argparse
from pathlib import Path

from flipscan.enhance import normalize_page
from flipscan.geometry import dewarp_page
from flipscan.ingest import iter_sampled_frames
from flipscan.ocr import extract_text_optional, write_sidecar_text
from flipscan.pdf_export import frames_to_pdf
from flipscan.quality import frame_diff_ratio, is_blurry


def extract_pages(
    video_path: Path,
    sample_fps: float = 3.0,
    blur_threshold: float = 100.0,
    min_diff: float = 0.06,
    dewarp: bool = False,
    enhance_mode: str = "none",
):
    selected = []
    last_kept = None

    for item in iter_sampled_frames(video_path, sample_fps=sample_fps):
        frame = item.frame_bgr

        if is_blurry(frame, threshold=blur_threshold):
            continue

        if last_kept is None or frame_diff_ratio(last_kept, frame) >= min_diff:
            last_kept = frame
            processed = dewarp_page(frame) if dewarp else frame
            if enhance_mode != "none":
                processed = normalize_page(processed, mode=enhance_mode)
            selected.append(processed)

    return selected


def main() -> None:
    parser = argparse.ArgumentParser(description="FlipScan CLI: video to PDF")
    parser.add_argument("--input", required=True, type=Path, help="Path to input video")
    parser.add_argument("--output", required=True, type=Path, help="Path to output PDF")
    parser.add_argument("--fps", type=float, default=3.0, help="Sampling FPS")
    parser.add_argument("--blur-threshold", type=float, default=100.0, help="Laplacian variance cutoff")
    parser.add_argument("--min-diff", type=float, default=0.06, help="Min frame diff to treat as new page")
    parser.add_argument("--dewarp", action="store_true", help="Apply 4-point contour perspective warp")
    parser.add_argument("--enhance", choices=["none", "gray", "clean"], default="none", help="Page cleanup mode")
    parser.add_argument("--ocr-out", type=Path, default=None, help="Optional sidecar .txt path for Tesseract OCR")
    args = parser.parse_args()

    pages = extract_pages(
        args.input,
        sample_fps=args.fps,
        blur_threshold=args.blur_threshold,
        min_diff=args.min_diff,
        dewarp=args.dewarp,
        enhance_mode=args.enhance,
    )

    if not pages:
        raise SystemExit("No sharp, distinct pages found. Try lowering --blur-threshold or --min-diff.")

    out = frames_to_pdf(pages, args.output)
    print(f"Exported {len(pages)} pages to {out}")

    if args.ocr_out:
        texts = [extract_text_optional(p) for p in pages]
        txt_path = write_sidecar_text(texts, args.ocr_out)
        print(f"Wrote OCR sidecar text to {txt_path}")


if __name__ == "__main__":
    main()