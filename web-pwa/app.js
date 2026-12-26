const videoInput = document.getElementById("videoInput");
const diffInput = document.getElementById("diffInput");
const clearBtn = document.getElementById("clearBtn");
const statusEl = document.getElementById("status");
const canvas = document.getElementById("preview");
const ctx = canvas.getContext("2d", { willReadFrequently: true });
const stripEl = document.getElementById("strip");

const SAMPLE_FPS = 2;
const MAX_WIDTH = 1280;
const DIFF_W = 64;
const DIFF_H = 36;

const thumbCanvas = document.createElement("canvas");
thumbCanvas.width = DIFF_W;
thumbCanvas.height = DIFF_H;
const thumbCtx = thumbCanvas.getContext("2d", { willReadFrequently: true });

let extracted = [];

function waitForEvent(target, eventName) {
  return new Promise((resolve, reject) => {
    const onSuccess = () => { cleanup(); resolve(); };
    const onError = () => { cleanup(); reject(new Error(`Failed during ${eventName}`)); };
    const cleanup = () => {
      target.removeEventListener(eventName, onSuccess);
      target.removeEventListener("error", onError);
    };
    target.addEventListener(eventName, onSuccess, { once: true });
    target.addEventListener("error", onError, { once: true });
  });
}

function getGrayThumb() {
  thumbCtx.drawImage(canvas, 0, 0, DIFF_W, DIFF_H);
  const { data } = thumbCtx.getImageData(0, 0, DIFF_W, DIFF_H);
  const gray = new Uint8Array(DIFF_W * DIFF_H);
  for (let i = 0, j = 0; i < data.length; i += 4, j += 1) {
    gray[j] = (data[i] * 0.299 + data[i + 1] * 0.587 + data[i + 2] * 0.114) | 0;
  }
  return gray;
}

function meanDiffRatio(a, b) {
  let sum = 0;
  for (let i = 0; i < a.length; i += 1) sum += Math.abs(a[i] - b[i]);
  return sum / (a.length * 255);
}

function addCard(item, idx) {
  const card = document.createElement("div");
  card.className = "card";
  const img = document.createElement("img");
  img.src = item.url;
  const label = document.createElement("label");
  const cb = document.createElement("input");
  cb.type = "checkbox";
  cb.checked = true;
  cb.addEventListener("change", () => { item.keep = cb.checked; });
  label.append(cb, `Page ${idx + 1} (${item.time.toFixed(1)}s)`);
  card.append(img, label);
  stripEl.appendChild(card);
}

function resetUI() {
  for (const item of extracted) URL.revokeObjectURL(item.url);
  extracted = [];
  stripEl.innerHTML = "";
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  statusEl.textContent = "Pick or record a short page-flip video.";
}

async function extractFrames(file) {
  resetUI();
  const minDiff = parseFloat(diffInput.value) || 0.06;

  const video = document.createElement("video");
  video.muted = true;
  video.playsInline = true;
  video.preload = "auto";
  const objectUrl = URL.createObjectURL(file);
  video.src = objectUrl;

  let lastGray = null;
  let scanned = 0;

  try {
    await waitForEvent(video, "loadedmetadata");
    const scale = video.videoWidth > MAX_WIDTH ? MAX_WIDTH / video.videoWidth : 1;
    canvas.width = Math.max(1, Math.round(video.videoWidth * scale));
    canvas.height = Math.max(1, Math.round(video.videoHeight * scale));

    const duration = video.duration;
    if (!Number.isFinite(duration) || duration <= 0) {
      throw new Error("Could not read video duration.");
    }

    for (let t = 0; t < duration; t += 1 / SAMPLE_FPS) {
      video.currentTime = Math.min(t, Math.max(0, duration - 0.01));
      await waitForEvent(video, "seeked");

      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      scanned += 1;

      const gray = getGrayThumb();
      if (lastGray && meanDiffRatio(lastGray, gray) < minDiff) {
        statusEl.textContent = `Scanned ${scanned} frames, kept ${extracted.length} pages...`;
        continue;
      }

      lastGray = gray;
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.85));
      if (!blob) continue;

      const item = { time: t, blob, url: URL.createObjectURL(blob), keep: true };
      extracted.push(item);
      addCard(item, extracted.length - 1);
      statusEl.textContent = `Scanned ${scanned} frames, kept ${extracted.length} pages...`;
    }

    statusEl.textContent = `Done: kept ${extracted.length} distinct pages from ${scanned} sampled frames.`;
  } finally {
    URL.revokeObjectURL(objectUrl);
    video.removeAttribute("src");
    video.load();
  }
}

clearBtn.addEventListener("click", resetUI);
videoInput.addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  statusEl.textContent = `Loading ${file.name}...`;
  try {
    await extractFrames(file);
  } catch (err) {
    statusEl.textContent = `Error: ${err.message}`;
  }
});