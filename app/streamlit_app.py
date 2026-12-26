import tempfile
from pathlib import Path
import cv2
import streamlit as st

from flipscan.cli import extract_pages
from flipscan.enhance import normalize_page
from flipscan.geometry import dewarp_page
from flipscan.pdf_export import frames_to_pdf

st.set_page_config(page_title="FlipScan", layout="wide")
st.title("FlipScan — Video-to-PDF Notes Scanner")

uploaded = st.file_uploader("Upload a page-flip video", type=["mp4", "mov", "m4v"])

col1, col2, col3 = st.columns(3)
sample_fps = col1.slider("Sample FPS", 1.0, 8.0, 3.0, 0.5)
blur_threshold = col2.slider("Blur threshold (Laplacian)", 20.0, 400.0, 100.0, 10.0)
min_diff = col3.slider("Min page diff", 0.01, 0.25, 0.06, 0.01)

use_dewarp = st.checkbox("Dewarp page contours", value=True)
enhance_mode = st.selectbox("Enhancement", ["none", "gray", "clean"])

if uploaded is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded.name).suffix) as tmp:
        tmp.write(uploaded.read())
        tmp_path = Path(tmp.name)

    pages = extract_pages(tmp_path, sample_fps=sample_fps, blur_threshold=blur_threshold, min_diff=min_diff)
    processed = []
    for p in pages:
        cur = dewarp_page(p) if use_dewarp else p
        if enhance_mode != "none":
            cur = normalize_page(cur, mode=enhance_mode)
        processed.append(cur)

    st.write(f"Detected **{len(processed)}** candidate pages.")
    keep_flags = []
    grid_cols = st.columns(3)
    for idx, img in enumerate(processed):
        with grid_cols[idx % 3]:
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            st.image(rgb, caption=f"Page {idx + 1}", use_container_width=True)
            keep = st.checkbox(f"Keep #{idx + 1}", value=True, key=f"keep_{idx}")
            keep_flags.append(keep)

    selected_pages = [img for img, keep in zip(processed, keep_flags) if keep]
    if selected_pages and st.button("Build PDF"):
        out_pdf = Path(tempfile.gettempdir()) / "flipscan_export.pdf"
        frames_to_pdf(selected_pages, out_pdf)
        st.download_button(
            "Download PDF",
            data=out_pdf.read_bytes(),
            file_name="notes.pdf",
            mime="application/pdf",
        )