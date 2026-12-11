# Final Project Data Mining — Customer Intelligence (Online Retail II)

**Teknik:** K-Means berbasis RFM + Market Basket Analysis (FP-Growth) per segmen
**Kerangka:** CRISP-DM · **Output akhir:** artikel jurnal ilmiah

## Isi folder

| Path | Isi | Fase |
|---|---|---|
| `notebook/FP_DataMining_OnlineRetailII.ipynb` | Notebook lengkap yang sudah dieksekusi (Fase 1–4), dengan narasi bahasa Indonesia | 1–4 |
| `notebook/build_notebook.py` | Sumber notebook (sel-selnya ditulis di sini) | – |
| `outputs/figures/` | 9 gambar PNG (200 dpi) untuk artikel/presentasi | 2–5 |
| `outputs/tables/` | 11 tabel CSV (log pembersihan, metrik k, profil segmen, aturan asosiasi, validasi, action plan, daftar pelanggan bersegmen) | 2–4 |
| `dashboard/dashboard.html` | Dashboard interaktif satu file; buka langsung di browser, tanpa server | 5 |
| `artikel/artikel_jurnal.docx` | Artikel jurnal (Word), siap dipindah ke template jurnal tujuan | 6 |
| `artikel/artikel_jurnal.md` | Sumber artikel yang sama (Markdown) | 6 |

## Ringkasan hasil

- Data: 1.067.371 baris → 776.579 baris bersih, 5.852 pelanggan, 36.594 faktur, 4.620 produk.
- K-Means k = 4 (silhouette 0,365; ARI bootstrap 0,936):

| Segmen | % pelanggan | % pendapatan | Recency | Frequency | Monetary (median) |
|---|---:|---:|---:|---:|---:|
| Champions | 19,0% | 71,6% | 15 hari | 13 | £5.118 |
| Aktif Potensial | 20,8% | 5,9% | 23 hari | 3 | £708 |
| Berisiko Churn | 25,1% | 18,5% | 157 hari | 5 | £1.580 |
| Hibernasi | 35,1% | 4,1% | 398 hari | 1 | £291 |

- FP-Growth (support 1,5%, confidence 0,5): 226 aturan; kemiripan antarsegmen rendah (Jaccard ≤ 0,21); 100% aturan tetap lift > 1 di periode uji.
- 60 Champions sudah "telat" lebih dari 2× siklus belanjanya (nilai historis £926 ribu): daftar prioritas retensi.

## Cara menjalankan ulang

```bash
pip install pandas numpy scikit-learn matplotlib mlxtend nbformat nbconvert ipykernel
```

```bash
cd notebook && python build_notebook.py
```

```bash
jupyter nbconvert --to notebook --execute --inplace FP_DataMining_OnlineRetailII.ipynb
```

```bash
cd ../dashboard && python build_dashboard.py
```

Dataset (`data/online_retail_II.csv`, ±95 MB) tidak ikut disimpan di git. Notebook akan mengunduhnya otomatis bila belum ada. Bisa juga diunduh manual dari Kaggle/UCI ("Online Retail II") lalu disimpan sebagai `data/online_retail_II.csv` (gabungan dua sheet Excel, kolom `Customer ID` tetap seperti aslinya). Seluruh proses acak memakai `random_state=42`; waktu eksekusi ±30 detik.

## Yang masih harus Anda kerjakan sendiri

1. **Isi identitas penulis** di bagian atas artikel.
2. **Cari dan isi semua placeholder `[SITASI: ...]`**, terutama 3–5 penelitian dari jurnal nasional terakreditasi SINTA (lalu lengkapi Tabel 1) dan data pertumbuhan e-commerce untuk paragraf pertama Pendahuluan.
3. **Cek ulang setiap entri Daftar Pustaka** di Google Scholar (tahun, halaman, DOI) dan sesuaikan gaya sitasinya dengan template jurnal tujuan.
4. **Pindahkan isi artikel ke template jurnal** yang dipilih (font, margin, dua kolom, dsb.).
5. **Baca ulang dan sunting dengan gaya Anda sendiri**, lalu cek di Turnitin.
6. Siapkan jawaban untuk pertanyaan yang kemungkinan muncul saat presentasi: kenapa k = 4 dan bukan 2, kenapa memakai log, apa arti lift, dan kenapa MBA dijalankan per segmen.
