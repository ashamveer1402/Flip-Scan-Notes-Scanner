# FlipScan

Turn short lecture page-flip videos into clean, deduplicated PDFs—no per-page scanning required.

## Why FlipScan
- **Problem:** Taking photos of every notebook page is slow, and budget tablets/E-Ink note devices add latency or cost.
- **Approach:** Sample frames, filter motion blur and duplicate flips, dewarp/enhance pages, and review before PDF export.

## Architecture (TL;DR)
`Capture (iPhone 11 / PWA)` → `Sampling & Stability Gate` → `Blur & Dedup Filter` → `4-Pt Dewarp + Threshold` → `PDF Export`

## Quickstart (LOQ / Desktop)
```bash
git clone [https://github.com/ashamveer1402/flipscan.git](https://github.com/ashamveer1402/flipscan.git)
cd flipscan
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m flipscan.cli --input samples/demo.mp4 --output out.pdf
streamlit run app/streamlit_app.py
