# 🌌 MAL Search Engine: Premium Information Retrieval System

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/flask-v3.0-purple.svg?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![NLP](https://img.shields.io/badge/NLP-Sastrawi-cyan.svg?style=for-the-badge)](https://github.com/harisrasydi/Sastrawi)
[![GitHub](https://img.shields.io/badge/GitHub-DoniArmanS-black.svg?style=for-the-badge&logo=github)](https://github.com/DoniArmanS)

**MAL Search Engine** adalah sistem *Information Retrieval* (Temu Kembali Informasi) premium berbasis web untuk mencari judul dan sinopsis anime dari MyAnimeList. Aplikasi ini dirancang untuk mendemonstrasikan kekuatan pemrosesan bahasa alami (NLP) modern secara langsung, mulai dari pembersihan noise teks, tokenisasi, stemming berbasis **Sastrawi**, hingga pembobotan **TF-IDF** (*Term Frequency - Inverse Document Frequency*) dan perhitungan relevansi **Cosine Similarity**. 

Aplikasi ini dilengkapi dengan fitur cerdas **Thesaurus (Query Expansion)** yang memungkinkan sistem mengenali sinonim kata kunci pencarian dalam Bahasa Indonesia untuk hasil temu kembali yang jauh lebih kaya dan akurat.

---

## 🚀 Fitur Utama & Keunggulan

*   **Pembersihan Data Tingkat Lanjut (Noise Removal):** Integrasi script pembersih khusus (`noise_removal.py`) untuk menghilangkan artefak teks mentah, spasi ganda, tag `[Written by MAL Rewrite]`, simbol tidak berguna, dan penanganan format CSV sebelum data di-indeks.
*   **Dua Mode Pencarian Cerdas:**
    *   **Normal Mode (TF-IDF):** Melakukan kueri langsung berbasis teks yang telah melalui tokenisasi dan stemming Sastrawi untuk kecocokan lateral.
    *   **Thesaurus Mode (Query Expansion):** Memperluas kueri pencarian secara otomatis menggunakan database sinonim offline (`thesaurus_anime.pkl`) dengan *fallback* live scraping ke *Sinonimkata.com* jika kueri mengandung istilah baru.
*   **Visualisasi Pipeline NLP secara Real-time:** Menampilkan secara transparan langkah-langkah pemrosesan kueri Anda dari bentuk asli, kueri yang ter-preprocess, pemetaan sinonim, hingga kombinasi ekspansi kueri yang dievaluasi.
*   **Detail Analitik Matematis (TF-IDF & BOW Breakdown):** Pengguna dapat mengeklik setiap card anime untuk melihat perbandingan sinopsis asli vs bersih, serta tabel matematis detail yang menampilkan **Frekuensi BOW, nilai TF, IDF, dan skor akhir TF-IDF** untuk setiap token kata kunci.
*   **UI Premium Modern (Aesthetic Glassmorphic Design):** Desain bertema gelap futuristik dengan aksen neon ungu dan sian, efek blur transparan (*glassmorphism*), tipografi Google Fonts yang memukau (Outfit & Inter), serta mikro-animasi hover dan transisi yang sangat mulus.

---

## 📊 Alur Kerja Sistem (Pipeline Architecture)

Berikut adalah visualisasi alur pemrosesan data dan kueri pencarian pada aplikasi **MAL Search Engine**:

```mermaid
graph TD
    %% Dataset Pipeline
    subgraph Data_Pipeline [1. Pipeline Dataset & Preprocessing]
        A[Crawling_Data / Mentah] -->|noise_removal.py| B[Noise_Removal / Bersih]
        B -->|Sastrawi Tokenizer & Stemmer| C[Tokenisasi_Data / hasil_kalimat.csv]
    end

    %% Query Pipeline
    subgraph Query_Pipeline [2. Pipeline Kueri Pengguna]
        Q1[Kueri Asli dari Web UI] -->|Lowercase & Hapus Tanda Baca| Q2[Kueri Ter-filter]
        Q2 -->|Sastrawi Stopword Removal & Stemming| Q3[Kueri Ter-preprocess]
    end

    %% Expansion & Match Pipeline
    subgraph Retrieval_Engine [3. Mesin Temu Kembali]
        Q3 -->|Normal Mode| FE[TF-IDF Vectorizer]
        Q3 -->|Thesaurus Mode| QE[Query Expansion / Kombinasi Sinonim]
        QE -->|Tiap Kombinasi| FE
        C --> FE
        FE -->|Cosine Similarity Matrix| CS[Perhitungan Relevansi %]
    end

    %% Output
    subgraph Web_Interface [4. Tampilan Web Interaktif]
        CS -->|Urutkan Descending| OUT[Render Hasil Kartu + Analisis TF-IDF]
    end

    style Data_Pipeline fill:#0f172a,stroke:#38bdf8,stroke-width:2px;
    style Query_Pipeline fill:#0f172a,stroke:#c084fc,stroke-width:2px;
    style Retrieval_Engine fill:#020617,stroke:#a855f7,stroke-width:2px;
    style Web_Interface fill:#0f172a,stroke:#4ade80,stroke-width:2px;
```

---

## 📂 Struktur Direktori Proyek

```
MyAnimeList_Searching/
├── Crawling_Data/               # Data mentah anime hasil scraping & notebook crawling
├── Noise_Removal/               # Tahap tambahan pembersihan noise sinopsis
│   ├── noise_removal.py         # Script pembersihan standalone
│   └── hasil_noise_removal.csv  # Dataset utama yang bersih (50 dokumen)
├── Tokenisasi_Data/             # Tahap preprocessing tokenisasi & stemming
│   ├── Tokenisasi.ipynb
│   ├── hasil_kalimat.csv        # Teks preprocessed & stemmed untuk TF-IDF
│   └── hasil_crawling_indo.csv  # Data hasil crawling dengan sinopsis terjemahan
├── Thesaurus_Data/              # Tahap Query Expansion (Sinonim)
│   ├── Thesaurus.ipynb
│   ├── thesaurus_anime.csv
│   └── pickle/
│       └── thesaurus_anime.pkl  # Database kamus sinonim Bahasa Indonesia
├── Retreival_Data/              # Tahap Information Retrieval (Algoritma Core)
│   └── anime_retrieval.ipynb
├── web_app/                     # Aplikasi Web Utama (Flask & Vanilla UI)
│   ├── app.py                   # Python Flask Server & API Search Engine
│   ├── templates/
│   │   └── index.html           # Struktur UI Web Semantik & Modern
│   └── static/
│       ├── css/
│       │   └── style.css        # Desain Premium Glassmorphism & Neon Shadows
│       └── js/
│           └── app.js           # Frontend Logic, API Consumer, & Interaksi Analitik
├── .gitignore                   # Konfigurasi Git ignore file
└── README.md                    # Dokumentasi Proyek Premium
```

---

## 🛠️ Panduan Instalasi & Menjalankan secara Lokal

Ikuti langkah-langkah di bawah ini untuk menjalankan aplikasi web di komputer Anda secara lokal:

### 1. Clone Repositori
Inisialisasi repositori Git dan arahkan ke proyek Anda:
```bash
# Masuk ke folder proyek
cd /home/bonkhead/MyAnimeList_Searching
```

### 2. Persiapkan Virtual Environment (Opsional namun Sangat Direkomendasikan)
Buat dan aktifkan virtual environment untuk menjaga ketergantungan library tetap bersih:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalasi Dependensi
Pastikan semua pustaka pihak ketiga yang dibutuhkan telah terinstal:
```bash
pip install flask pandas scikit-learn Sastrawi beautifulsoup4 numpy
```

### 4. Jalankan Server Flask
Eksekusi file server utama `app.py` yang terletak di dalam folder `web_app/`:
```bash
python3 web_app/app.py
```
Output terminal akan menunjukkan bahwa server aktif:
```text
✅ Loaded Thesaurus: 1671 words.
✅ Loaded Preprocessed Corpus: 50 documents.
✅ Loaded Anime Clean Data: 50 documents.
 * Running on http://127.0.0.1:5000
```

### 5. Akses Melalui Browser
Buka browser favorit Anda dan kunjungi tautan berikut:
👉 [**http://127.0.0.1:5000**](http://127.0.0.1:5000)

---

## 🐙 Langkah Sinkronisasi & Unggah ke GitHub Anda

Untuk mengunggah seluruh proyek ini ke profil GitHub Anda di [**https://github.com/DoniArmanS**](https://github.com/DoniArmanS), jalankan instruksi terminal berikut:

### 1. Buat Repositori Baru di GitHub
Buka GitHub Anda dan buat repositori kosong baru dengan nama: **`MyAnimeList_Searching`** (jangan centang opsi pembuatan README atau .gitignore bawaan dari GitHub karena kita sudah memilikinya secara lengkap di sini).

### 2. Hubungkan Repositori Lokal ke GitHub Remote
Di dalam folder proyek `/home/bonkhead/MyAnimeList_Searching`, jalankan perintah berikut untuk mengonfigurasi remote origin dan melakukan commit serta push:

```bash
# Pastikan Anda berada di folder proyek
cd /home/bonkhead/MyAnimeList_Searching

# Tambahkan seluruh file ke staging area Git
git add .

# Buat commit pertama Anda dengan deskripsi yang rapi
git commit -m "feat: implement premium glassmorphic web app and sastrawi integration"

# Ubah nama branch utama menjadi main
git branch -m main

# Hubungkan ke repositori GitHub remote Anda
git remote add origin https://github.com/DoniArmanS/MyAnimeList_Searching.git

# Unggah perubahan pertama ke GitHub main branch
git push -u origin main
```

---

## 📝 Catatan Teknis Evaluasi Bobot
Sistem temu kembali ini menghitung kedekatan dokumen dengan kueri melalui rumus **Cosine Similarity**:

$$\text{Similarity}(q, d) = \frac{q \cdot d}{\|q\| \|d\|} = \frac{\sum_{i} q_i d_i}{\sqrt{\sum_{i} q_i^2} \sqrt{\sum_{i} d_i^2}}$$

Nilai relevansi dinyatakan dalam persentase (%). Dokumen yang memiliki kecocokan kata lebih tinggi (frekuensi BOW tinggi) dan kata kunci yang lebih spesifik (nilai IDF tinggi) akan naik menjadi rekomendasi teratas secara otomatis.

---
⭐ *Jika Anda menyukai proyek Information Retrieval ini, silakan berikan bintang di repositori GitHub [DoniArmanS](https://github.com/DoniArmanS)!*
