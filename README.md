# 🎵 YouTube Müzik İndirici

YouTube videolarından sesi **MP3** olarak indiren basit bir web uygulaması.
Bağlantıyı yapıştır, kaliteyi seç, indir. Backend `yt-dlp` + `ffmpeg`, frontend
bağımlılıksız (vanilla) HTML/CSS/JS ile yazılmıştır.

## Özellikler

- 🔗 YouTube bağlantısı yapıştırıp tek tıkla MP3 indirme
- 👀 İndirmeden önce başlık, kanal, süre ve küçük resim önizleme
- 🎚️ Kalite seçimi (128 / 192 / 320 kbps)
- 🌗 Açık/koyu tema uyumlu, mobil uyumlu arayüz
- 🧹 Sunucuda geçici dosyalar indirme sonrası otomatik temizlenir

## Gereksinimler

- Python 3.9+
- [ffmpeg](https://ffmpeg.org/) (MP3 dönüşümü için **zorunlu**)

### ffmpeg kurulumu

```bash
# Debian / Ubuntu
sudo apt-get update && sudo apt-get install -y ffmpeg

# macOS (Homebrew)
brew install ffmpeg

# Windows (winget)
winget install Gyan.FFmpeg
```

## Kurulum

```bash
# 1) Sanal ortam (önerilir)
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2) Bağımlılıklar
pip install -r requirements.txt
```

## Çalıştırma

```bash
uvicorn app.main:app --reload
```

Ardından tarayıcıda **http://localhost:8000** adresini aç.

## Kullanım

1. YouTube bağlantısını kutuya yapıştır.
2. (İsteğe bağlı) **Bilgi Getir** ile videonun başlık/küçük resmini önizle.
3. Kaliteyi seç (varsayılan 192 kbps).
4. **MP3 İndir** butonuna bas — dosya tarayıcına iner.

## Proje Yapısı

```
app/
├── main.py          # FastAPI uygulaması ve API uçları
├── downloader.py    # yt-dlp sarmalayıcı (bilgi çekme + MP3 indirme)
└── static/
    ├── index.html   # Arayüz
    ├── style.css    # Stiller
    └── app.js       # İstemci mantığı
requirements.txt
```

## API Uçları

| Yöntem | Uç              | Açıklama                                   |
| ------ | --------------- | ------------------------------------------ |
| GET    | `/`             | Web arayüzü                                |
| POST   | `/api/info`     | `{url}` → başlık, kanal, süre, küçük resim  |
| POST   | `/api/download` | `{url, quality}` → MP3 dosyası döner        |
| GET    | `/api/health`   | Servis ve ffmpeg durumu                    |

## Yasal Uyarı

Bu araç yalnızca **kendi içeriğin** ya da **telifsiz / açıkça izin verilmiş**
müzik için kullanılmalıdır. Telifli içeriği izinsiz indirmek YouTube Hizmet
Şartları'na ve telif hakkı yasalarına aykırı olabilir. Sorumluluk kullanıcıya aittir.
