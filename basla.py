#!/usr/bin/env python3
"""Tek tıkla başlatıcı.

Gerekli Python paketlerini kurar, ffmpeg'i kontrol eder, web sunucusunu
başlatır ve tarayıcıda uygulamayı otomatik açar. Terminale komut yazmana
gerek yok — bu dosyaya çift tıklaman (veya `python basla.py`) yeterli.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import webbrowser

HOST = "127.0.0.1"
PORT = 8000
URL = f"http://{HOST}:{PORT}"


def ensure_dependencies() -> None:
    """fastapi/uvicorn/yt-dlp kurulu değilse requirements.txt'ten kurar."""
    try:
        import fastapi  # noqa: F401
        import uvicorn  # noqa: F401
        import yt_dlp  # noqa: F401
        return
    except ImportError:
        pass

    print("Gerekli paketler kuruluyor, lütfen bekleyin...\n")
    req = os.path.join(os.path.dirname(os.path.abspath(__file__)), "requirements.txt")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", req]
        )
    except subprocess.CalledProcessError:
        print(
            "\nHATA: Paketler kurulamadı. İnternet bağlantını kontrol et ya da\n"
            "elle şunu çalıştır:  pip install -r requirements.txt"
        )
        input("\nÇıkmak için Enter'a bas...")
        sys.exit(1)
    print()


def check_ffmpeg() -> None:
    """ffmpeg yoksa kullanıcıyı bilgilendirir (uygulama yine de açılır)."""
    if shutil.which("ffmpeg") is None:
        print(
            "UYARI: ffmpeg bulunamadı.\n"
            "  - MP3 (ses) indirme ve yüksek çözünürlüklü MP4 için ffmpeg gerekir.\n"
            "  - Windows:  winget install Gyan.FFmpeg\n"
            "  - macOS:    brew install ffmpeg\n"
            "  - Linux:    sudo apt-get install ffmpeg\n"
            "ffmpeg olmadan yalnızca düşük/orta kaliteli MP4 indirilebilir.\n"
        )


def main() -> None:
    # Çalışma dizinini bu dosyanın bulunduğu klasöre sabitle.
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    ensure_dependencies()
    check_ffmpeg()

    import uvicorn

    print(f"Uygulama başlatılıyor:  {URL}")
    print("Tarayıcı birazdan otomatik açılacak.")
    print("Kapatmak için bu pencerede Ctrl+C tuşlarına bas.\n")

    threading.Timer(1.5, lambda: webbrowser.open(URL)).start()
    try:
        uvicorn.run("app.main:app", host=HOST, port=PORT)
    except KeyboardInterrupt:
        print("\nUygulama kapatıldı.")


if __name__ == "__main__":
    main()
