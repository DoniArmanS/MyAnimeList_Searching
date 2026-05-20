"""
Noise Removal - Tahap preprocessing tambahan
=============================================
Membersihkan data sinopsis dari noise sebelum tokenisasi.

Teknik yang diterapkan:
1. Hapus tag [Written by MAL Rewrite] / [Ditulis oleh MAL Penulisan Ulang]
2. Hapus karakter khusus dan tanda baca berlebih
3. Hapus angka yang berdiri sendiri
4. Lowercase normalization
5. Hapus whitespace berlebih
6. Hapus kutip ganda berlebih (dari CSV encoding)
7. Hapus URL jika ada di dalam teks

Input : Crawling_Data/hasil_crawling.csv
        Tokenisasi_Data/hasil_crawling_indo.csv
Output: Noise_Removal/hasil_noise_removal.csv
"""

import re
import os
import pandas as pd

# === PATH CONFIG ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_RAW = os.path.join(BASE_DIR, "Crawling_Data", "hasil_crawling.csv")
INPUT_INDO = os.path.join(BASE_DIR, "Tokenisasi_Data", "hasil_crawling_indo.csv")
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_CSV = os.path.join(OUTPUT_DIR, "hasil_noise_removal.csv")


def remove_noise(text):
    """
    Menghapus noise dari teks sinopsis.
    """
    if not isinstance(text, str) or not text.strip():
        return ""

    # 1. Hapus tag MAL
    text = re.sub(r'\[Written by MAL Rewrite\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[Ditulis oleh MAL Penulisan Ulang\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[Ditulis oleh MAL\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\(Source:.*?\)', '', text, flags=re.IGNORECASE)

    # 2. Hapus URL
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'www\.\S+', '', text)

    # 3. Hapus kutip ganda berlebih (artefak CSV encoding)
    text = text.replace('""', '"')
    text = re.sub(r'"{2,}', '"', text)

    # 4. Hapus karakter khusus (simpan huruf, angka, spasi, titik, koma)
    text = re.sub(r'[^\w\s.,!?\-\'"]', '', text)

    # 5. Hapus angka yang berdiri sendiri (bukan bagian dari kata)
    text = re.sub(r'\b\d+\b', '', text)

    # 6. Lowercase normalization
    text = text.lower()

    # 7. Hapus whitespace berlebih
    text = re.sub(r'\s+', ' ', text).strip()

    # 8. Hapus tanda baca di awal/akhir
    text = text.strip('.,!?-\'" ')

    return text


def main():
    print("=" * 60)
    print("🧹 NOISE REMOVAL - MyAnimeList Searching")
    print("=" * 60)

    # Cek input file
    if os.path.exists(INPUT_INDO):
        print(f"\n📥 Membaca: {INPUT_INDO}")
        df = pd.read_csv(INPUT_INDO)
        has_indo = True
    elif os.path.exists(INPUT_RAW):
        print(f"\n📥 Membaca: {INPUT_RAW}")
        df = pd.read_csv(INPUT_RAW)
        has_indo = False
    else:
        print("❌ Tidak ditemukan file input!")
        return

    print(f"   Total data: {len(df)} anime")
    print(f"   Kolom: {list(df.columns)}")

    # Apply noise removal ke synopsis (English)
    print("\n⚙️  Menerapkan noise removal pada sinopsis English...")
    df['synopsis_clean'] = df['synopsis'].apply(remove_noise)

    # Apply noise removal ke sinopsis Indo jika ada
    if has_indo and 'sinopsis_indo' in df.columns:
        print("⚙️  Menerapkan noise removal pada sinopsis Indonesia...")
        df['sinopsis_indo_clean'] = df['sinopsis_indo'].apply(remove_noise)

    # Statistik noise removal
    print("\n" + "=" * 60)
    print("📊 STATISTIK NOISE REMOVAL")
    print("=" * 60)

    for i in range(min(3, len(df))):
        title = df.iloc[i]['title']
        original = str(df.iloc[i]['synopsis'])
        cleaned = str(df.iloc[i]['synopsis_clean'])
        removed_chars = len(original) - len(cleaned)

        print(f"\n[{i+1}] {title}")
        print(f"    SEBELUM ({len(original)} char): {original[:120]}...")
        print(f"    SESUDAH ({len(cleaned)} char) : {cleaned[:120]}...")
        print(f"    Karakter dihapus: {removed_chars}")

    if has_indo and 'sinopsis_indo' in df.columns:
        print("\n--- Sinopsis Indonesia ---")
        for i in range(min(3, len(df))):
            title = df.iloc[i]['title']
            original = str(df.iloc[i]['sinopsis_indo'])
            cleaned = str(df.iloc[i]['sinopsis_indo_clean'])
            removed_chars = len(original) - len(cleaned)
            print(f"\n[{i+1}] {title}")
            print(f"    SEBELUM ({len(original)} char): {original[:120]}...")
            print(f"    SESUDAH ({len(cleaned)} char) : {cleaned[:120]}...")
            print(f"    Karakter dihapus: {removed_chars}")

    # Simpan output
    df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8')
    print(f"\n✅ Hasil disimpan: {OUTPUT_CSV}")
    print(f"   Kolom output: {list(df.columns)}")
    print(f"   Total baris: {len(df)}")

    return df


if __name__ == "__main__":
    main()
