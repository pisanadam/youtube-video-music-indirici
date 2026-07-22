const form = document.getElementById("form");
const urlInput = document.getElementById("url");
const qualitySelect = document.getElementById("quality");
const infoBtn = document.getElementById("infoBtn");
const downloadBtn = document.getElementById("downloadBtn");
const spinner = downloadBtn.querySelector(".spinner");
const btnLabel = downloadBtn.querySelector(".btn-label");

const fmtButtons = document.querySelectorAll(".fmt");

const preview = document.getElementById("preview");
const thumb = document.getElementById("thumb");
const titleEl = document.getElementById("title");
const uploaderEl = document.getElementById("uploader");
const durationEl = document.getElementById("duration");
const statusEl = document.getElementById("status");

let currentKind = "mp3";

const QUALITY_OPTIONS = {
  mp3: [
    { value: "128", label: "128 kbps" },
    { value: "192", label: "192 kbps" },
    { value: "320", label: "320 kbps" },
  ],
  mp4: [
    { value: "best", label: "En iyi" },
    { value: "1080", label: "1080p" },
    { value: "720", label: "720p" },
    { value: "480", label: "480p" },
    { value: "360", label: "360p" },
  ],
};

const DEFAULT_QUALITY = { mp3: "192", mp4: "best" };

function applyKind(kind) {
  currentKind = kind;
  fmtButtons.forEach((b) => b.classList.toggle("active", b.dataset.kind === kind));
  qualitySelect.innerHTML = "";
  for (const opt of QUALITY_OPTIONS[kind]) {
    const o = document.createElement("option");
    o.value = opt.value;
    o.textContent = opt.label;
    if (opt.value === DEFAULT_QUALITY[kind]) o.selected = true;
    qualitySelect.appendChild(o);
  }
  btnLabel.textContent = kind === "mp4" ? "MP4 İndir" : "MP3 İndir";
}

function showStatus(message, type) {
  statusEl.textContent = message;
  statusEl.className = "status " + type;
  statusEl.hidden = false;
}

function clearStatus() {
  statusEl.hidden = true;
}

function setLoading(loading) {
  downloadBtn.disabled = loading;
  infoBtn.disabled = loading;
  spinner.hidden = !loading;
  fmtButtons.forEach((b) => (b.disabled = loading));
  if (loading) {
    btnLabel.textContent = "İndiriliyor...";
  } else {
    btnLabel.textContent = currentKind === "mp4" ? "MP4 İndir" : "MP3 İndir";
  }
}

async function fetchInfo() {
  const url = urlInput.value.trim();
  if (!url) {
    showStatus("Lütfen bir YouTube bağlantısı girin.", "error");
    return;
  }
  clearStatus();
  infoBtn.disabled = true;
  infoBtn.textContent = "Yükleniyor...";
  try {
    const res = await fetch("/api/info", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    const data = await res.json();
    if (!res.ok) {
      showStatus(data.error || "Bilgi alınamadı.", "error");
      preview.hidden = true;
      return;
    }
    titleEl.textContent = data.title;
    uploaderEl.textContent = data.uploader || "";
    durationEl.textContent = data.duration ? "Süre: " + data.duration : "";
    if (data.thumbnail) {
      thumb.src = data.thumbnail;
      thumb.style.display = "";
    } else {
      thumb.style.display = "none";
    }
    preview.hidden = false;
  } catch (err) {
    showStatus("Sunucuya ulaşılamadı.", "error");
  } finally {
    infoBtn.disabled = false;
    infoBtn.textContent = "Bilgi Getir";
  }
}

function filenameFromDisposition(header) {
  if (!header) return null;
  const utf8 = header.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8) {
    try {
      return decodeURIComponent(utf8[1]);
    } catch (e) {
      /* yoksay */
    }
  }
  const plain = header.match(/filename="?([^"]+)"?/i);
  return plain ? plain[1] : null;
}

async function download() {
  const url = urlInput.value.trim();
  if (!url) {
    showStatus("Lütfen bir YouTube bağlantısı girin.", "error");
    return;
  }
  setLoading(true);
  const waitMsg =
    currentKind === "mp4"
      ? "Video indiriliyor, lütfen bekleyin..."
      : "Ses indiriliyor ve MP3'e dönüştürülüyor, lütfen bekleyin...";
  showStatus(waitMsg, "info");
  try {
    const res = await fetch("/api/download", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        url,
        kind: currentKind,
        quality: qualitySelect.value,
      }),
    });

    if (!res.ok) {
      let message = "İndirme başarısız oldu.";
      try {
        const data = await res.json();
        message = data.error || message;
      } catch (e) {
        /* yoksay */
      }
      showStatus(message, "error");
      return;
    }

    const blob = await res.blob();
    const name =
      filenameFromDisposition(res.headers.get("Content-Disposition")) ||
      "audio.mp3";
    const blobUrl = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = blobUrl;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(blobUrl);
    showStatus("İndirme tamamlandı: " + name, "ok");
  } catch (err) {
    showStatus("Sunucuya ulaşılamadı veya indirme kesildi.", "error");
  } finally {
    setLoading(false);
  }
}

fmtButtons.forEach((b) =>
  b.addEventListener("click", () => applyKind(b.dataset.kind))
);
infoBtn.addEventListener("click", fetchInfo);
form.addEventListener("submit", (e) => {
  e.preventDefault();
  download();
});

// Başlangıç durumu.
applyKind("mp3");
