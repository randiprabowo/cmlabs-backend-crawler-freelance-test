# cmlabs Backend Crawler

> **Pre-assessment Test** — BE-PT-02-3  
> Freelance · Additional Intermediate Back-end Developer

Web Crawler API yang mampu meng-crawl website tipe **SPA**, **SSR**, maupun **PWA** dan menyimpan hasilnya sebagai file HTML.

---

## 🛠 Tech Stack

| Layer | Library |
|---|---|
| Language | **Python 3.11+** |
| Browser Automation | **Playwright** (Chromium headless) |
| API Framework | **FastAPI** |
| HTML Parsing | **BeautifulSoup4 + lxml** |

---

## 📂 Project Structure

```
cmlabs-backend-crawler-freelance-test/
│
├── main.py               # FastAPI application (API endpoints)
├── crawler.py            # Core crawler logic (SPA/SSR/PWA support)
├── run_crawl.py          # CLI script — jalankan semua crawl sekaligus
├── requirements.txt      # Python dependencies
│
└── crawled_results/      # Output HTML files
    ├── cmlabs_co.html        ← https://cmlabs.co
    ├── sequence_day.html     ← https://sequence.day
    ├── github_com.html       ← https://github.com (website bebas)
    └── crawl_summary.json    ← Ringkasan hasil crawl
```

---

## 🚀 Installation & Running

### 1. Clone & Install

```bash
git clone https://github.com/<your-account>/cmlabs-backend-crawler-freelance-test
cd cmlabs-backend-crawler-freelance-test

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
playwright install chromium
```

### 2. Jalankan CLI Crawl (Semua URL Sekaligus)

```bash
python run_crawl.py
```

Output tersimpan di folder `crawled_results/`.

### 3. Jalankan API Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Buka **http://localhost:8000/docs** untuk Swagger UI interaktif.

---

## 📡 API Endpoints

| Method | Endpoint | Deskripsi |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/crawl` | Crawl 1 website |
| `POST` | `/crawl/batch` | Crawl banyak website sekaligus |
| `GET` | `/results` | List semua file HTML hasil crawl |
| `GET` | `/results/{filename}` | Lihat / download file HTML |

### Contoh Request — Crawl Tunggal

```bash
curl -X POST http://localhost:8000/crawl \
  -H "Content-Type: application/json" \
  -d '{"url": "https://cmlabs.co"}'
```

```json
{
  "success": true,
  "url": "https://cmlabs.co",
  "title": "cmlabs - Digital Marketing Agency",
  "website_type": "SSR",
  "output_file": "cmlabs_co.html",
  "html_size_bytes": 284512,
  "duration_seconds": 4.21,
  "crawled_at": "2024-11-01T10:00:00Z"
}
```

### Contoh Request — Crawl Batch

```bash
curl -X POST http://localhost:8000/crawl/batch \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "https://cmlabs.co",
      "https://sequence.day",
      "https://github.com"
    ]
  }'
```

---

## 🔍 Cara Deteksi Tipe Website

| Tipe | Cara Deteksi |
|---|---|
| **PWA** | Ada tag `<link rel="manifest">` atau kata kunci `serviceWorker` di HTML |
| **SPA** | Framework JS terdeteksi (React, Vue, Angular, Next.js) + konten body tipis sebelum render |
| **SSR** | Konten HTML sudah kaya saat pertama kali diambil |

Semua tipe di-handle dengan **Playwright** (headless Chromium) sehingga JavaScript tetap dieksekusi penuh sebelum HTML disimpan.

---

## 📋 Hasil Crawl (Pre-assessment)

| # | URL | File | Tipe |
|---|---|---|---|
| a | https://cmlabs.co | `cmlabs_co.html` | SSR |
| b | https://sequence.day | `sequence_day.html` | SPA/PWA |
| c | https://github.com | `github_com.html` | SSR |

---

## 📝 Catatan Teknis

- **Scroll otomatis** dilakukan setelah halaman dimuat untuk memicu lazy-loading konten
- **Base tag** otomatis diinjeksi ke HTML agar asset relatif (CSS, gambar) tetap bisa dimuat
- **Banner metadata** ditampilkan di atas halaman yang di-crawl (URL, tipe, waktu crawl)
- Timeout default: **30 detik** per halaman (fallback ke `domcontentloaded` + 3 detik jika `networkidle` gagal)
