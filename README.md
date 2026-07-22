# 🎵 YouTube Müzik & Video İndirici

YouTube videolarından sesi **MP3** ya da videoyu **MP4** olarak indiren basit bir
web uygulaması. Bağlantıyı yapıştır, biçim ve kaliteyi seç, indir. Backend
`yt-dlp` + `ffmpeg`, frontend bağımlılıksız (vanilla) HTML/CSS/JS ile yazılmıştır.

## Özellikler

- 🔗 YouTube bağlantısı yapıştırıp tek tıkla indirme
- 🎵 **MP3 (ses)** — 128 / 192 / 320 kbps kalite seçimi
- 🎬 **MP4 (video)** — En iyi / 1080p / 720p / 480p / 360p çözünürlük seçimi
- 👀 İndirmeden önce başlık, kanal, süre ve küçük resim önizleme
- 🌗 Açık/koyu tema uyumlu, mobil uyumlu arayüz
- 🧹 Sunucuda geçici dosyalar indirme sonrası otomatik temizlenir

## ⚡ En Kolay Kullanım (tek tıkla)

> **Önemli:** Bu bir "site" olmasına rağmen `index.html`'e çift tıklayarak
> çalışmaz. YouTube'dan indirme işini tarayıcı tek başına yapamaz; arka planda
> küçük bir Python programı çalışmak zorundadır. Aşağıdaki başlatıcı bunu senin
> yerine hallediyor — hiç komut yazmana gerek yok.

1. Bilgisayarında [Python](https://www.python.org/downloads/) kurulu olsun
   (Windows'ta kurulumda **"Add Python to PATH"** kutusunu işaretle).
2. Başlatıcıya çift tıkla:
   - **Windows:** `basla.bat`
   - **macOS / Linux:** terminalde `./basla.sh` (veya `python3 basla.py`)
3. İlk açılışta gerekli paketler otomatik kurulur, ardından tarayıcıda
   **http://localhost:8000** kendiliğinden açılır. Bağlantıyı yapıştır ve indir.

> MP3 ve yüksek çözünürlüklü MP4 için ayrıca **ffmpeg** gerekir (aşağıya bak).
> Pencereyi kapatınca uygulama durur; tekrar başlatmak için yine çift tıkla.

---

## Gereksinimler

- Python 3.9+
- [ffmpeg](https://ffmpeg.org/) — MP3 dönüşümü için **zorunlu**; MP4'te en yüksek
  kaliteyi (görüntü + ses birleştirme) elde etmek için gereklidir. ffmpeg yoksa
  MP4 için tek parça (genelde en fazla 720p) akışa geri düşülür.

### ffmpeg kurulumu

```bash
# Debian / Ubuntu
sudo apt-get update && sudo apt-get install -y ffmpeg

# macOS (Homebrew)
brew install ffmpeg

# Windows (winget)
winget install Gyan.FFmpeg
```

## Elle Kurulum (isteğe bağlı)

Başlatıcıyı kullanmak istemezsen adımları elle de yapabilirsin:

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
3. Biçimi seç: **MP3 (Ses)** veya **MP4 (Video)**.
4. Kaliteyi seç (ses için kbps, video için çözünürlük).
5. **İndir** butonuna bas — dosya tarayıcına iner.

## Proje Yapısı

```
basla.py             # Tek tıkla başlatıcı (kurar + sunucuyu açar + tarayıcıyı açar)
basla.bat            # Windows için çift tıklanabilir başlatıcı
basla.sh             # macOS / Linux başlatıcı
app/
├── main.py          # FastAPI uygulaması ve API uçları
├── downloader.py    # yt-dlp sarmalayıcı (bilgi çekme + MP3/MP4 indirme)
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
| POST   | `/api/download` | `{url, kind, quality}` → MP3/MP4 dosyası döner |
| GET    | `/api/health`   | Servis ve ffmpeg durumu                    |

## Yasal Uyarı

Bu araç yalnızca **kendi içeriğin** ya da **telifsiz / açıkça izin verilmiş**
müzik için kullanılmalıdır. Telifli içeriği izinsiz indirmek YouTube Hizmet
Şartları'na ve telif hakkı yasalarına aykırı olabilir. Sorumluluk kullanıcıya aittir.
