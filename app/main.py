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
    # "mp3" (ses) veya "mp4" (video)
    kind: str = "mp3"
    # mp3 için kbps (128/192/320), mp4 için çözünürlük (best/1080/720/480/360)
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
    is_video = req.kind == "mp4"
    tmp_dir = Path(tempfile.mkdtemp(prefix="ytdl_"))
    try:
        if is_video:
            out_path = downloader.download_video(req.url, req.quality, tmp_dir)
        else:
            out_path = downloader.download_mp3(req.url, req.quality, tmp_dir)
    except DownloaderError as exc:
        _cleanup(tmp_dir)
        return JSONResponse(status_code=400, content={"error": str(exc)})
    except Exception:  # noqa: BLE001
        _cleanup(tmp_dir)
        return JSONResponse(
            status_code=500, content={"error": "Beklenmeyen bir sunucu hatası oluştu."}
        )

    filename = out_path.name
    fallback_name = "video.mp4" if is_video else "audio.mp3"
    media_type = "video/mp4" if is_video else "audio/mpeg"
    ascii_fallback = filename.encode("ascii", "ignore").decode() or fallback_name
    headers = {
        "Content-Disposition": (
            f"attachment; filename=\"{ascii_fallback}\"; "
            f"filename*=UTF-8''{quote(filename)}"
        )
    }
    return FileResponse(
        path=out_path,
        media_type=media_type,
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


if __name__ == "__main__":
    # `python -m app.main` ile doğrudan çalıştırma: sunucuyu başlat ve tarayıcıyı aç.
    import threading
    import webbrowser

    import uvicorn

    _url = "http://127.0.0.1:8000"
    threading.Timer(1.5, lambda: webbrowser.open(_url)).start()
    uvicorn.run(app, host="127.0.0.1", port=8000)
