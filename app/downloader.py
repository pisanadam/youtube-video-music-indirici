"""yt-dlp sarmalayıcı: YouTube videolarından bilgi çekme ve MP3 indirme."""

from __future__ import annotations

import shutil
from pathlib import Path
from urllib.parse import urlparse

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError


class DownloaderError(Exception):
    """Kullanıcıya gösterilebilir indirme hatası."""


# İzin verilen ana bilgisayarlar (YouTube ve kısaltılmış bağlantılar).
_ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}

# Geçerli MP3 kaliteleri (kbps).
VALID_QUALITIES = {"128", "192", "320"}

# Geçerli MP4 çözünürlükleri ("best" = en yüksek mevcut kalite).
VALID_RESOLUTIONS = {"best", "1080", "720", "480", "360"}


def ffmpeg_available() -> bool:
    """MP3 dönüşümü için gerekli ffmpeg kurulu mu?"""
    return shutil.which("ffmpeg") is not None


def validate_url(url: str) -> str:
    """URL'yi doğrular; geçerliyse temizlenmiş halini döner, değilse hata fırlatır."""
    url = (url or "").strip()
    if not url:
        raise DownloaderError("Lütfen bir YouTube bağlantısı girin.")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise DownloaderError("Bağlantı http:// veya https:// ile başlamalı.")

    host = (parsed.hostname or "").lower()
    if host not in _ALLOWED_HOSTS:
        raise DownloaderError("Yalnızca YouTube bağlantıları desteklenir.")

    return url


def get_info(url: str) -> dict:
    """Videoyu indirmeden başlık, kanal, süre ve küçük resim bilgisini çeker."""
    url = validate_url(url)
    opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
    }
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except DownloadError as exc:
        raise DownloaderError(_friendly_error(str(exc))) from exc
    except Exception as exc:  # noqa: BLE001 - kullanıcıya güvenli mesaj göster
        raise DownloaderError("Video bilgisi alınamadı.") from exc

    if info is None:
        raise DownloaderError("Video bilgisi alınamadı.")

    duration = info.get("duration")
    return {
        "title": info.get("title") or "Bilinmeyen başlık",
        "uploader": info.get("uploader") or info.get("channel") or "",
        "duration": _format_duration(duration) if duration else "",
        "thumbnail": info.get("thumbnail") or "",
    }


def download_mp3(url: str, quality: str, out_dir: Path) -> Path:
    """Videonun sesini MP3 olarak indirip dönüştürür; oluşan dosyanın yolunu döner."""
    url = validate_url(url)
    if quality not in VALID_QUALITIES:
        quality = "192"
    if not ffmpeg_available():
        raise DownloaderError(
            "Sunucuda ffmpeg kurulu değil. MP3 dönüşümü için ffmpeg gereklidir."
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    outtmpl = str(out_dir / "%(title).200B [%(id)s].%(ext)s")

    opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "restrictfilenames": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": quality,
            }
        ],
    }

    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except DownloadError as exc:
        raise DownloaderError(_friendly_error(str(exc))) from exc
    except Exception as exc:  # noqa: BLE001
        raise DownloaderError("İndirme sırasında bir hata oluştu.") from exc

    # Dönüşüm sonrası oluşan .mp3 dosyasını bul.
    if info is None:
        raise DownloaderError("İndirme başarısız oldu.")

    mp3_files = sorted(out_dir.glob("*.mp3"), key=lambda p: p.stat().st_mtime)
    if not mp3_files:
        raise DownloaderError("MP3 dosyası oluşturulamadı.")
    return mp3_files[-1]


def download_video(url: str, resolution: str, out_dir: Path) -> Path:
    """Videoyu MP4 olarak indirir; oluşan dosyanın yolunu döner.

    ffmpeg varsa en iyi görüntü + ses ayrı ayrı indirilip MP4'te birleştirilir.
    ffmpeg yoksa yalnızca tek parça (progressive) MP4 akışına geri düşülür.
    """
    url = validate_url(url)
    if resolution not in VALID_RESOLUTIONS:
        resolution = "best"

    out_dir.mkdir(parents=True, exist_ok=True)
    outtmpl = str(out_dir / "%(title).200B [%(id)s].%(ext)s")
    has_ffmpeg = ffmpeg_available()

    height_filter = "" if resolution == "best" else f"[height<={resolution}]"

    if has_ffmpeg:
        # En iyi görüntü + en iyi ses, MP4 olarak birleştirilir.
        fmt = (
            f"bestvideo{height_filter}[ext=mp4]+bestaudio[ext=m4a]/"
            f"bestvideo{height_filter}+bestaudio/"
            f"best{height_filter}[ext=mp4]/best{height_filter}/best"
        )
    else:
        # Birleştirme yapılamaz; ses+görüntü içeren tek parça MP4 seç.
        fmt = (
            f"best{height_filter}[ext=mp4][acodec!=none][vcodec!=none]/"
            f"best[ext=mp4][acodec!=none][vcodec!=none]/best"
        )

    opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "format": fmt,
        "outtmpl": outtmpl,
        "restrictfilenames": False,
    }
    if has_ffmpeg:
        opts["merge_output_format"] = "mp4"

    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except DownloadError as exc:
        raise DownloaderError(_friendly_error(str(exc))) from exc
    except Exception as exc:  # noqa: BLE001
        raise DownloaderError("İndirme sırasında bir hata oluştu.") from exc

    if info is None:
        raise DownloaderError("İndirme başarısız oldu.")

    # Öncelik .mp4; olmazsa indirilen diğer video dosyasına düş.
    files = sorted(
        (p for p in out_dir.iterdir() if p.is_file()),
        key=lambda p: p.stat().st_mtime,
    )
    mp4_files = [p for p in files if p.suffix.lower() == ".mp4"]
    if mp4_files:
        return mp4_files[-1]
    if files:
        return files[-1]
    raise DownloaderError("Video dosyası oluşturulamadı.")


def _format_duration(seconds: int) -> str:
    """Saniyeyi H:MM:SS / M:SS biçimine çevirir."""
    seconds = int(seconds)
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def _friendly_error(raw: str) -> str:
    """yt-dlp ham hatasını kullanıcı dostu Türkçe mesaja çevirir."""
    lowered = raw.lower()
    if "private" in lowered:
        return "Bu video özel (private) olduğu için indirilemiyor."
    if "unavailable" in lowered or "not available" in lowered:
        return "Video kullanılamıyor veya kaldırılmış."
    if "sign in" in lowered or "age" in lowered:
        return "Bu video yaş sınırlı ya da giriş gerektiriyor, indirilemiyor."
    if "unsupported url" in lowered or "is not a valid url" in lowered:
        return "Geçersiz bağlantı."
    return "Video indirilemedi. Bağlantıyı kontrol edip tekrar deneyin."
