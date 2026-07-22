"""YouTube Müzik İndirici — FastAPI backend."""

from __future__ import annotations

import tempfile
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.background import BackgroundTask

from . import downloader
from .downloader import DownloaderError

app = FastAPI(title="YouTube Müzik İndirici")

STATIC_DIR = Path(__file__).parent / "static"


class InfoRequest(BaseModel):
    url: str


class DownloadRequest(BaseModel):
    url: str
    quality: str = "192"


@app.post("/api/info")
def api_info(req: InfoRequest):
    try:
        info = downloader.get_info(req.url)
    except DownloaderError as exc:
        return JSONResponse(status_code=400, content={"error": str(exc)})
    return info


@app.post("/api/download")
def api_download(req: DownloadRequest):
    tmp_dir = Path(tempfile.mkdtemp(prefix="ytmp3_"))
    try:
        mp3_path = downloader.download_mp3(req.url, req.quality, tmp_dir)
    except DownloaderError as exc:
        _cleanup(tmp_dir)
        return JSONResponse(status_code=400, content={"error": str(exc)})
    except Exception:  # noqa: BLE001
        _cleanup(tmp_dir)
        return JSONResponse(
            status_code=500, content={"error": "Beklenmeyen bir sunucu hatası oluştu."}
        )

    filename = mp3_path.name
    ascii_fallback = filename.encode("ascii", "ignore").decode() or "audio.mp3"
    headers = {
        "Content-Disposition": (
            f"attachment; filename=\"{ascii_fallback}\"; "
            f"filename*=UTF-8''{quote(filename)}"
        )
    }
    return FileResponse(
        path=mp3_path,
        media_type="audio/mpeg",
        filename=filename,
        headers=headers,
        background=BackgroundTask(_cleanup, tmp_dir),
    )


@app.get("/api/health")
def api_health():
    return {"status": "ok", "ffmpeg": downloader.ffmpeg_available()}


def _cleanup(tmp_dir: Path) -> None:
    """Geçici indirme klasörünü ve içindekileri siler."""
    import shutil

    shutil.rmtree(tmp_dir, ignore_errors=True)


# Statik dosyalar (index.html, style.css, app.js) kök dizinden servis edilir.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
