---
title: "Segmentasi Pelanggan Berbasis RFM dan Market Basket Analysis per Segmen untuk Strategi Retensi dan Bundling pada Ritel Daring"
author: "[Nama Mahasiswa] — [NIM] — [Program Studi, Fakultas, Universitas] — [email]"
lang: id
---

# Abstrak

Toko ritel daring sering memperlakukan semua pelanggan dengan cara yang sama, padahal nilai dan kebiasaan belanja mereka sangat berbeda. Penelitian ini bertujuan menyusun strategi retensi dan bundling yang berbeda untuk tiap kelompok pelanggan dengan memadukan dua teknik data mining. Peneliti memakai dataset Online Retail II (1.067.371 baris transaksi, Desember 2009–Desember 2011) dan mengikuti kerangka CRISP-DM. Setelah pembersihan, tersisa 776.579 baris dari 5.852 pelanggan. K-Means diterapkan pada nilai Recency, Frequency, dan Monetary (RFM) yang sudah ditransformasi logaritma. Jumlah klaster ditentukan dengan metode siku, silhouette, dan Davies–Bouldin. FP-Growth kemudian dijalankan terpisah di tiap segmen untuk menambang aturan asosiasi produk. Hasilnya, empat segmen terbentuk dengan silhouette 0,365 dan stabilitas tinggi (rata-rata ARI bootstrap 0,936): Champions, Aktif Potensial, Berisiko Churn, dan Hibernasi. Champions hanya 19,0% pelanggan tetapi menyumbang 71,6% pendapatan, sedangkan Berisiko Churn menyimpan 18,5% pendapatan historis. Fitur rasio telat juga menemukan 60 pelanggan Champions yang sudah melewatkan lebih dari dua siklus belanja, dengan nilai historis £926 ribu. Sebanyak 226 aturan asosiasi ditemukan. Kemiripan aturan antarsegmen rendah (Jaccard ≤ 0,21), dan semua aturan tetap memiliki lift > 1 saat diuji pada periode berikutnya. Temuan ini menunjukkan bahwa segmentasi RFM dan aturan asosiasi per segmen saling melengkapi: segmentasi menentukan siapa yang diprioritaskan, aturan asosiasi menentukan paket apa yang ditawarkan. Penelitian ini juga merancang dashboard untuk mengintegrasikan hasil analisis ke sistem informasi pemasaran.

**Kata kunci:** segmentasi pelanggan, RFM, K-Means, FP-Growth, market basket analysis

# Abstract

Online retailers often treat all customers alike, even though their value and buying habits differ widely. This study builds segment-specific retention and bundling strategies by combining two data mining techniques. Using the Online Retail II dataset (1,067,371 transaction lines, December 2009–December 2011) and the CRISP-DM framework, the authors cleaned the data to 776,579 lines from 5,852 customers. K-Means was applied to log-transformed Recency, Frequency, and Monetary (RFM) values; the number of clusters was chosen using the elbow method, silhouette, and Davies–Bouldin indices. FP-Growth was then run separately within each segment to mine product association rules. Four stable segments emerged (silhouette 0.365; mean bootstrap ARI 0.936): Champions, Active Potential, At-Risk, and Hibernating. Champions make up 19.0% of customers but 71.6% of revenue, while the At-Risk segment holds 18.5% of historical revenue. A personal lateness ratio also flagged 60 Champions who had missed more than two of their own purchase cycles, worth £926 thousand historically. The study found 226 association rules with low overlap between segments (Jaccard ≤ 0.21), and every rule kept a lift above 1 when tested on a later period. RFM segmentation and segment-level association rules therefore complement each other: segmentation decides whom to prioritise, association rules decide which bundle to offer. A dashboard design is also proposed to integrate the results into a marketing information system.

**Keywords:** customer segmentation, RFM, K-Means, FP-Growth, market basket analysis

# 1. Pendahuluan

Belanja daring terus tumbuh dan persaingan di dalamnya makin ketat [SITASI: data pertumbuhan penjualan e-commerce global atau Indonesia, laporan resmi tahun terbaru — ini perlu data tambahan]. Di pasar seperti ini, mendapatkan pelanggan baru mahal. Mempertahankan pelanggan lama biasanya jauh lebih menguntungkan. Reichheld dan Sasser (1990) mencatat bahwa menurunkan tingkat kehilangan pelanggan sebesar 5% dapat menaikkan laba 25–85%, tergantung industrinya. Angka itu berasal dari sektor jasa, tetapi logikanya berlaku juga untuk ritel: pelanggan yang bertahan belanja lebih sering dan lebih besar. Masalahnya, perusahaan baru bisa mempertahankan pelanggan kalau tahu pelanggan mana yang bernilai dan mana yang mulai menjauh.

Pengetahuan semacam itu sebenarnya sudah tersimpan di data transaksi. Setiap faktur mencatat siapa yang membeli, kapan, apa, dan berapa nilainya. Dari catatan itu, model RFM (Recency, Frequency, Monetary) bisa merangkum perilaku pelanggan dalam tiga angka sederhana (Hughes, 1994). Data yang sama juga memuat pola produk yang dibeli bersamaan, yang bisa digali dengan analisis keranjang belanja (*market basket analysis*, MBA) (Agrawal et al., 1993). Meski begitu, kedua analisis ini sering dikerjakan terpisah. Segmentasi berhenti pada label "pelanggan loyal" atau "pelanggan pasif" tanpa saran produk yang konkret. Aturan asosiasi biasanya ditambang dari seluruh transaksi sekaligus, sehingga hasilnya didominasi pelanggan yang paling sering belanja.

Studi kasus ini memakai Online Retail II, yaitu data transaksi sebuah toko daring asal Inggris yang menjual barang hadiah dan dekorasi rumah, dengan banyak pembeli grosir (Chen et al., 2012). Pada data ini terlihat dua gejala yang mendorong penelitian. Pertama, nilai pelanggan sangat timpang: median belanja per pelanggan sekitar £856, tetapi pelanggan terbesar mencapai £580 ribu. Kedua, banyak pelanggan yang dulu aktif tidak lagi bertransaksi menjelang akhir periode data. Chen et al. (2012) pernah menyegmentasi data versi sebelumnya dengan RFM, tetapi tidak menghubungkan segmen dengan pola produk. [SITASI: 2–3 penelitian terdahulu di jurnal nasional yang memakai RFM + K-Means atau Apriori/FP-Growth pada data ritel — cari di SINTA/Garuda]. Celah itulah yang diisi penelitian ini.

Pertanyaan penelitiannya adalah: *bagaimana segmen pelanggan yang terbentuk dari perilaku RFM, beserta pola produk yang dibeli bersamaan di tiap segmen, dapat dijadikan dasar strategi retensi dan bundling yang berbeda untuk setiap segmen?* Untuk menjawabnya, peneliti menetapkan tiga tujuan: (1) mengelompokkan pelanggan dengan K-Means berbasis RFM, (2) menambang aturan asosiasi produk di tiap segmen dengan FP-Growth, dan (3) menerjemahkan keduanya menjadi rencana aksi dan rancangan dashboard. Kontribusi praktisnya adalah alur kerja yang bisa diulang oleh tim pemasaran. Kontribusi metodologisnya adalah dua uji tambahan yang jarang dilaporkan, yaitu uji stabilitas segmen dengan *bootstrap* dan validasi temporal aturan asosiasi.

# 2. Tinjauan Pustaka

## 2.1 Customer intelligence dan segmentasi pelanggan

*Customer intelligence* adalah kemampuan perusahaan mengubah data pelanggan menjadi keputusan bisnis. Salah satu bentuk dasarnya adalah segmentasi, yaitu membagi pelanggan ke dalam kelompok yang anggotanya mirip dan berbeda dari kelompok lain, sehingga tiap kelompok bisa diberi perlakuan yang sesuai (Wedel & Kamakura, 2000). Segmentasi berbasis perilaku transaksi punya keunggulan dibanding segmentasi demografis: datanya objektif, selalu diperbarui, dan langsung berkaitan dengan pendapatan.

## 2.2 Model RFM

Model RFM menilai pelanggan dari tiga dimensi (Hughes, 1994). *Recency* adalah jarak waktu sejak pembelian terakhir; makin kecil, makin besar peluang pelanggan membeli lagi. *Frequency* adalah seberapa sering pelanggan membeli. *Monetary* adalah total nilai belanjanya. Pendekatan klasik memberi skor 1–5 pada tiap dimensi berdasarkan kuintil. Cara ini mudah, tetapi batas kuintil bersifat arbitrer dan tidak memperhitungkan bagaimana ketiga dimensi saling berkaitan. Karena itu, banyak penelitian memadukan RFM dengan algoritma klasterisasi (Chen et al., 2012).

## 2.3 K-Means dan evaluasi klaster

K-Means membagi *n* objek ke dalam *k* klaster dengan meminimalkan jumlah kuadrat jarak setiap objek ke pusat klasternya (*within-cluster sum of squares*, WCSS) (MacQueen, 1967):

$$WCSS = \sum_{j=1}^{k} \sum_{x_i \in C_j} \lVert x_i - \mu_j \rVert^2$$

Hasil K-Means bergantung pada titik awal, sehingga peneliti memakai inisialisasi k-means++ (Arthur & Vassilvitskii, 2007) dan mengulang proses beberapa kali. Jumlah *k* tidak diketahui sebelumnya, jadi perlu kriteria pemilihan. **Metode siku** mencari titik ketika penambahan klaster tidak lagi menurunkan WCSS secara berarti; titik ini bisa ditentukan secara objektif dengan prinsip *Kneedle* (Satopää et al., 2011). **Koefisien silhouette** mengukur seberapa dekat objek dengan klasternya sendiri dibanding klaster terdekat lain, dengan rentang −1 sampai 1 (Rousseeuw, 1987):

$$s(i) = \frac{b(i) - a(i)}{\max\{a(i), b(i)\}}$$

**Indeks Davies–Bouldin** membandingkan sebaran di dalam klaster dengan jarak antarklaster; makin kecil makin baik (Davies & Bouldin, 1979). **Indeks Calinski–Harabasz** adalah rasio sebaran antarklaster terhadap sebaran dalam klaster; makin besar makin baik (Caliński & Harabasz, 1974). Untuk menilai kestabilan hasil, penelitian ini juga memakai **Adjusted Rand Index** (ARI), yang mengukur kesamaan dua pembagian klaster setelah dikoreksi faktor kebetulan (Hubert & Arabie, 1985).

## 2.4 Aturan asosiasi dan FP-Growth

Aturan asosiasi berbentuk *A → B*, artinya pembeli itemset *A* cenderung juga membeli *B* (Agrawal et al., 1993). Tiga ukuran dipakai untuk menilainya:

$$support(A \rightarrow B) = P(A \cap B), \quad confidence(A \rightarrow B) = \frac{P(A \cap B)}{P(A)}, \quad lift(A \rightarrow B) = \frac{confidence(A \rightarrow B)}{P(B)}$$

*Lift* di atas 1 berarti A dan B dibeli bersama lebih sering daripada yang diharapkan jika keduanya independen (Brin et al., 1997). Algoritma Apriori (Agrawal & Srikant, 1994) mencari itemset sering dengan membangkitkan kandidat lalu memindai data berulang kali, sehingga lambat jika jumlah produk besar. FP-Growth (Han et al., 2000) menghindari pembangkitan kandidat dengan memampatkan transaksi ke dalam struktur pohon (FP-tree). Data penelitian ini memuat ±4.600 produk, sehingga FP-Growth lebih sesuai.

## 2.5 Penelitian terdahulu

**Tabel 1.** Sintesis penelitian terdahulu

| Penulis (tahun) | Data | Metode | Temuan utama | Keterbatasan |
|---|---|---|---|---|
| Chen et al. (2012) | Online Retail (versi 2010–2011) | RFM, K-Means, pohon keputusan | Segmentasi pelanggan ritel daring berbasis RFM untuk profil pelanggan | Tidak menghubungkan segmen dengan pola produk |
| [SITASI: penelitian nasional 1, tahun] | [data ritel/UMKM] | RFM + K-Means | [isi setelah membaca] | [isi] |
| [SITASI: penelitian nasional 2, tahun] | [data transaksi] | Apriori / FP-Growth | [isi setelah membaca] | Aturan ditambang dari seluruh transaksi, tanpa segmentasi |
| [SITASI: penelitian nasional 3, tahun] | [data] | Kombinasi klasterisasi + aturan asosiasi | [isi setelah membaca] | [isi] |

Posisi penelitian ini ada pada kombinasi yang belum banyak diuji: aturan asosiasi ditambang **per segmen RFM**, lalu diperiksa apakah aturan antarsegmen benar-benar berbeda (kemiripan Jaccard) dan apakah aturan itu bertahan di periode berikutnya (validasi temporal).

# 3. Metodologi

Penelitian ini mengikuti kerangka CRISP-DM (Chapman et al., 2000; Wirth & Hipp, 2000) yang terdiri atas enam fase: pemahaman bisnis, pemahaman data, persiapan data, pemodelan, evaluasi, dan penerapan. Seluruh analisis dikerjakan dengan Python 3, memakai pandas, scikit-learn (Pedregosa et al., 2011), dan mlxtend (Raschka, 2018). Notebook dan kode lengkap disertakan agar analisis bisa diulang; seluruh proses acak memakai *random state* 42.

## 3.1 Pemahaman bisnis

Perusahaan membutuhkan dua jawaban: pelanggan mana yang perlu diprioritaskan, dan produk apa yang sebaiknya ditawarkan kepada mereka. Pertanyaan pertama dijawab dengan klasterisasi; pertanyaan kedua dengan aturan asosiasi. Klasterisasi dipilih karena data tidak memiliki label kelompok pelanggan. FP-Growth dipilih karena setiap faktur memuat banyak produk sekaligus.

## 3.2 Deskripsi dataset

Online Retail II berasal dari UCI Machine Learning Repository dan juga tersedia di Kaggle (Chen, 2019). Data berisi 1.067.371 baris transaksi dari 1 Desember 2009 sampai 9 Desember 2011, dengan delapan atribut: `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID`, dan `Country`. Faktur berawalan "C" menandakan pembatalan. Dataset ini berbentuk satu tabel, sehingga *join* hanya dipakai untuk menempelkan label segmen ke tabel transaksi sebelum MBA.

## 3.3 Persiapan data

Peneliti membersihkan data dalam lima langkah berurutan dan mencatat jumlah baris yang terbuang di setiap langkah (Tabel 2). Baris tanpa `Customer ID` (22,8% data mentah) dibuang karena RFM membutuhkan identitas pelanggan. Kode non-produk seperti `POST` (ongkos kirim), `M` (input manual), `BANK CHARGES`, `AMAZONFEE`, kode uji, dan voucher hadiah juga dibuang karena bukan barang dagangan. Faktur pembatalan tidak dihitung sebagai penjualan, tetapi disimpan untuk menghitung tingkat retur. Satu `StockCode` kadang ditulis dengan beberapa ejaan `Description`; peneliti memakai ejaan yang paling sering muncul agar satu produk tidak terhitung dua kali dalam keranjang.

**Tabel 2.** Log pembersihan data

| Langkah | Baris tersisa | Baris terbuang |
|---|---:|---:|
| Data mentah | 1.067.371 | – |
| Hapus duplikat persis | 1.033.036 | 34.335 |
| Hapus kode non-produk | 1.027.216 | 5.820 |
| Hapus baris tanpa Customer ID | 794.225 | 232.991 |
| Pisahkan faktur pembatalan | 776.639 | 17.586 |
| Hapus Quantity atau Price ≤ 0 | 776.579 | 60 |

Data bersih memuat 5.852 pelanggan, 36.594 faktur, dan 4.620 produk.

## 3.4 Rekayasa fitur

Tanggal acuan (*snapshot*) ditetapkan 10 Desember 2011, sehari setelah transaksi terakhir. Untuk setiap pelanggan, peneliti menghitung *Recency* (hari sejak transaksi terakhir), *Frequency* (jumlah faktur unik), dan *Monetary* (total `Quantity × Price`). Tiga fitur ini menjadi masukan K-Means.

Peneliti juga membuat fitur pendukung yang tidak ikut klasterisasi, tetapi dipakai untuk memprofilkan segmen: lama menjadi pelanggan (*tenure*), nilai rata-rata per faktur, jumlah produk per faktur, keragaman produk, tingkat retur, rata-rata jarak antarpembelian, dan **rasio telat**. Rasio telat adalah *Recency* dibagi rata-rata jarak antarpembelian pelanggan itu sendiri. Nilai di atas 2 berarti pelanggan sudah melewatkan lebih dari dua siklus belanjanya. Ukuran ini lebih personal daripada ambang *Recency* tunggal, karena pelanggan yang biasa belanja tiap minggu dan pelanggan yang biasa belanja tiap tiga bulan tidak bisa dinilai dengan batas yang sama.

*Frequency* dan *Monetary* sangat menceng ke kanan, dengan *skewness* masing-masing 12,04 dan 25,33. Pelanggan bernilai ekstrem tidak dibuang karena justru merekalah pelanggan terpenting. Sebagai gantinya, peneliti menerapkan transformasi log(1 + x) lalu standardisasi z-score. Setelah transformasi, *skewness* turun menjadi 1,00 dan 0,27 (Gambar 1), dan jumlah *outlier* menurut aturan IQR turun dari 619 menjadi 58 untuk *Monetary*.

![Gambar 1. Distribusi RFM sebelum dan sesudah transformasi log](../outputs/figures/fig02_distribusi_rfm.png)

## 3.5 Pemodelan

**K-Means.** Peneliti menguji *k* = 2 sampai 10, masing-masing dengan 20 inisialisasi k-means++, lalu mencatat WCSS, silhouette, Davies–Bouldin, dan Calinski–Harabasz. Aturan pemilihan *k* ditetapkan sebelum melihat hasil: semua *k* yang jarak sikunya minimal 95% dari jarak maksimum dianggap kandidat, lalu dipilih kandidat dengan silhouette tertinggi. Model final dilatih dengan 50 inisialisasi. Kestabilannya diuji dengan melatih ulang K-Means pada 30 sampel *bootstrap* lalu menghitung ARI terhadap model final. Sebagai pembanding, K-Means juga dijalankan pada RFM tanpa transformasi log.

**FP-Growth.** Setiap faktur diubah menjadi satu keranjang berisi produk unik, lalu disusun menjadi matriks *one-hot* terpisah untuk tiap segmen. Ambang dipilih melalui analisis sensitivitas pada kombinasi *min_support* {1%; 1,5%; 2%; 3%} dan *min_confidence* {0,3; 0,5; 0,7}. Aturan yang dipertahankan harus memiliki *lift* > 1.

## 3.6 Evaluasi

Selain metrik klaster di atas, peneliti menguji aturan asosiasi dengan dua cara. Pertama, **kemiripan Jaccard** antarhimpunan aturan tiap segmen, untuk memeriksa apakah penambangan per segmen memang menghasilkan aturan yang berbeda. Kedua, **validasi temporal**: aturan ditambang dari periode latih (Desember 2009–November 2010), lalu *support*, *confidence*, dan *lift*-nya dihitung ulang pada periode uji (Desember 2010–Desember 2011).

# 4. Hasil dan Pembahasan

## 4.1 Gambaran data

Penjualan sangat musiman (Gambar 2). Pendapatan bulanan berkisar £440–670 ribu pada paruh pertama tahun, lalu naik tajam mulai September dan mencapai puncak pada November: £1,16 juta pada 2010 dan £1,14 juta pada 2011. Jumlah pelanggan aktif mengikuti pola yang sama. Pola ini sesuai dengan karakter toko yang menjual barang hadiah kepada pedagang yang menyiapkan stok Natal. Bagi strategi pemasaran, artinya jelas: kampanye apa pun sebaiknya sudah berjalan sebelum September.

![Gambar 2. Pendapatan dan jumlah pelanggan aktif per bulan (Des 2009–Nov 2011)](../outputs/figures/fig01_tren_bulanan.png)

## 4.2 Pemilihan jumlah klaster

Tabel 3 dan Gambar 3 merangkum hasil pengujian *k*. Kurva WCSS melandai di *k* = 4–5; jarak sikunya hampir sama (0,244 dan 0,251), sehingga metode siku saja tidak bisa memutuskan. Keduanya masuk daftar kandidat, dan *k* = 4 terpilih karena silhouette-nya lebih tinggi (0,365 vs 0,341) dan Davies–Bouldin-nya lebih rendah (0,940 vs 0,958). Silhouette tertinggi sebenarnya ada di *k* = 2 (0,439). Namun dua klaster hanya memisahkan pelanggan "masih aktif" dan "sudah tidak aktif", terlalu kasar untuk membedakan perlakuan pemasaran.

**Tabel 3.** Metrik evaluasi K-Means untuk *k* = 2–8

| k | WCSS | Silhouette | Davies–Bouldin | Calinski–Harabasz | Jarak siku |
|---:|---:|---:|---:|---:|---:|
| 2 | 8.572,6 | **0,439** | **0,874** | **6.130,3** | 0,000 |
| 3 | 6.358,5 | 0,347 | 1,035 | 5.150,2 | 0,169 |
| **4** | 4.948,3 | 0,365 | 0,940 | 4.966,6 | 0,244 |
| 5 | 4.128,1 | 0,341 | 0,958 | 4.754,8 | **0,251** |
| 6 | 3.578,1 | 0,336 | 0,960 | 4.567,5 | 0,226 |
| 7 | 3.204,7 | 0,304 | 0,978 | 4.362,7 | 0,181 |
| 8 | 2.915,0 | 0,305 | 0,974 | 4.193,3 | 0,127 |

![Gambar 3. Pemilihan jumlah klaster: WCSS, silhouette, dan Davies–Bouldin](../outputs/figures/fig03_pemilihan_k.png)

Model akhir dengan *k* = 4 terbukti stabil. Pada 30 sampel *bootstrap*, rata-rata ARI terhadap model final mencapai 0,936 (minimum 0,863). Artinya, segmen yang sama hampir selalu muncul kembali walaupun datanya sedikit berubah.

Uji pembanding memperlihatkan pentingnya transformasi log. Tanpa log, silhouette justru lebih tinggi (0,590), tetapi ukuran klasternya 3.830, 1.980, 38, dan 4 pelanggan. Dua klaster kecil itu hanya menampung pelanggan ekstrem, sedangkan 65% pelanggan menumpuk di satu klaster. Segmentasi seperti ini tidak bisa dipakai untuk strategi. Temuan ini menjadi pengingat bahwa metrik evaluasi perlu dibaca bersama ukuran dan makna klaster, bukan sendirian.

## 4.3 Profil segmen pelanggan

Nama segmen diberikan dengan aturan tetap berdasarkan posisi pusat klaster. Dua klaster dengan *Recency* terendah dianggap aktif; yang *Monetary*-nya lebih tinggi menjadi Champions dan sisanya Aktif Potensial. Klaster dengan *Recency* tertinggi menjadi Hibernasi, dan sisanya Berisiko Churn. Tabel 4 dan Gambar 4 menyajikan profilnya.

**Tabel 4.** Profil empat segmen pelanggan (nilai median kecuali disebutkan lain)

| Atribut | Champions | Aktif Potensial | Berisiko Churn | Hibernasi |
|---|---:|---:|---:|---:|
| Jumlah pelanggan | 1.110 | 1.220 | 1.468 | 2.054 |
| % pelanggan | 19,0% | 20,8% | 25,1% | 35,1% |
| % pendapatan | **71,6%** | 5,9% | 18,5% | 4,1% |
| Recency (hari) | 15 | 23 | 157 | 398 |
| Frequency (faktur) | 13 | 3 | 5 | 1 |
| Monetary (£) | 5.118 | 708 | 1.580 | 291 |
| Nilai per faktur (£) | 363 | 253 | 321 | 204 |
| Keragaman produk | 168 | 43 | 69 | 18 |
| Tenure (hari) | 681 | 212 | 621 | 444 |
| Jarak antarpembelian (hari) | 44 | 111 | 87 | 101 |
| Tingkat retur (rata-rata) | 2,0% | 1,3% | 2,2% | 1,9% |
| Pelanggan berbasis di UK | 91,0% | 90,6% | 89,9% | 92,5% |

![Gambar 4. Profil centroid (kiri) serta porsi pelanggan dan pendapatan (kanan) tiap segmen](../outputs/figures/fig04_profil_segmen.png)

Peneliti menyajikan hasil per segmen sebagai berikut.

**Champions (19,0% pelanggan).** Kelompok ini baru saja berbelanja (median 15 hari), sering (13 faktur), dan besar (median £5.118). Mereka juga membeli paling banyak jenis produk (168) dan berbelanja kira-kira setiap 44 hari. Dengan hanya seperlima pelanggan, kelompok ini menyumbang 71,6% pendapatan.

**Aktif Potensial (20,8%).** Pelanggan di kelompok ini juga baru berbelanja (median 23 hari), tetapi baru 3 kali dan nilainya kecil. *Tenure*-nya paling pendek (212 hari), jadi sebagian besar adalah pelanggan baru tahun 2011. Nilai keranjangnya mendekati Champions (18 produk per faktur), sehingga perbedaannya terletak pada frekuensi, bukan pada ukuran pesanan.

**Berisiko Churn (25,1%).** Kelompok ini sudah lama menjadi pelanggan (*tenure* 621 hari) dan dulu cukup bernilai (median £1.580, 5 faktur, £321 per faktur). Namun transaksi terakhir mereka rata-rata sudah 157 hari lalu, hampir dua kali jarak belanja normal mereka (87 hari). Mereka masih menyimpan 18,5% pendapatan historis.

**Hibernasi (35,1%).** Kelompok terbesar ini kebanyakan hanya berbelanja sekali, dengan nilai kecil (median £291), dan sudah lebih dari setahun tidak kembali (median 398 hari). Kontribusinya hanya 4,1% pendapatan.

Dua fitur pendukung ternyata tidak membedakan segmen: tingkat retur (1,3–2,2%) dan porsi pelanggan berbasis UK (±90%) hampir sama di keempat segmen. Hasil ini tetap dilaporkan karena menunjukkan bahwa perbedaan segmen memang berasal dari perilaku belanja, bukan dari negara asal atau kebiasaan retur.

Gambar 5 menunjukkan bahwa batas antarsegmen tidak tegas, terutama antara Champions dan Berisiko Churn pada nilai *Recency* 50–150 hari. Ini wajar bagi data perilaku yang bersifat kontinu dan sejalan dengan nilai silhouette 0,365, yang menandakan struktur klaster sedang, bukan kuat.

![Gambar 5. Sebaran Recency dan Monetary per segmen](../outputs/figures/fig05_sebaran_segmen.png)

## 4.4 Aturan asosiasi per segmen

Analisis sensitivitas (Gambar 6) menunjukkan bahwa jumlah aturan turun tajam ketika *min_support* naik. Pada *support* 1% dan *confidence* 0,5, Champions menghasilkan 513 aturan, terlalu banyak untuk dikurasi tim pemasaran. Pada *support* 3%, Berisiko Churn dan Hibernasi hanya menyisakan satu aturan. Peneliti memilih *min_support* 1,5% dan *min_confidence* 0,5 sebagai titik tengah. Dengan ambang ini, sebuah itemset harus muncul di sedikitnya ±44 faktur (Hibernasi) hingga ±330 faktur (Champions), cukup sering untuk dijadikan paket penjualan.

![Gambar 6. Sensitivitas jumlah aturan terhadap min_support (min_confidence = 0,5)](../outputs/figures/fig06_sensitivitas_mba.png)

Dengan ambang tersebut, terbentuk 226 aturan: 140 di Champions, 39 di Aktif Potensial, 39 di Berisiko Churn, dan 8 di Hibernasi (Tabel 5). Median *lift* Champions paling rendah (9,1). Hal ini konsisten dengan profilnya: keranjang Champions paling beragam, sehingga lebih banyak kombinasi produk yang muncul bersama dengan kekuatan sedang. Gambar 7 memperlihatkan lima itemset dengan *lift* tertinggi di tiap segmen.

**Tabel 5.** Ringkasan aturan asosiasi per segmen (*min_support* 1,5%, *min_confidence* 0,5, *lift* > 1)

| Segmen | Faktur | Jumlah aturan | Aturan khas segmen | Median confidence | Median lift | Lift maks |
|---|---:|---:|---:|---:|---:|---:|
| Champions | 22.049 | 140 | 107 | 0,57 | 9,1 | 35,0 |
| Aktif Potensial | 3.631 | 39 | 20 | 0,62 | 15,8 | 43,9 |
| Berisiko Churn | 7.993 | 39 | 8 | 0,59 | 14,3 | 39,0 |
| Hibernasi | 2.921 | 8 | 0 | 0,69 | 14,2 | 36,6 |

![Gambar 7. Lima itemset dengan lift tertinggi di tiap segmen](../outputs/figures/fig08_top_aturan.png)

Kemiripan Jaccard antarhimpunan aturan rendah, paling tinggi 0,21 (antara Berisiko Churn dan Hibernasi) dan paling rendah 0,02 (antara Champions dan Hibernasi). Peneliti membagi aturan menjadi dua jenis. **Aturan inti** muncul di sedikitnya tiga segmen. Ada 14 aturan inti dari 10 pasang produk, seperti cangkir *Regency* hijau-merah muda, lilin pesta *Set/10* dua warna, dan tempat lilin *Hanging Heart* merah-putih. **Aturan khas** hanya muncul di satu segmen. Champions memiliki 107 aturan khas, misalnya paket tiga warna cangkir *Regency* dan set peralatan pesta *Red Spotty*. Aktif Potensial memiliki 20, didominasi dekorasi Natal seperti *Christmas Craft* dan ornamen kayu *Scandinavian*. Berisiko Churn memiliki 8, antara lain *Happy Birthday Bunting* dan teko susu *Retrospot*. Hibernasi tidak memiliki aturan khas.

## 4.5 Validasi temporal aturan

Hasil validasi temporal (Tabel 6, Gambar 8) menunjukkan bahwa seluruh aturan dari periode latih tetap memiliki *lift* > 1 di periode uji. Proporsi aturan yang tetap memenuhi *confidence* ≥ 0,5 berkisar antara 65,1% (Berisiko Churn) dan 81,8% (Hibernasi). Median *confidence* hanya turun sedikit, misalnya dari 0,58 menjadi 0,56 pada Champions. Pada Aktif Potensial penurunannya lebih besar (0,65 menjadi 0,55), karena periode latihnya hanya memuat 849 faktur; sebagian besar anggotanya baru bergabung tahun 2011.

**Tabel 6.** Validasi temporal aturan asosiasi

| Segmen | Faktur latih | Faktur uji | Aturan latih | % tetap lift > 1 | % tetap conf ≥ 0,5 | Median conf latih → uji |
|---|---:|---:|---:|---:|---:|---:|
| Champions | 10.422 | 11.627 | 149 | 100% | 76,5% | 0,58 → 0,56 |
| Aktif Potensial | 849 | 2.782 | 71 | 100% | 67,6% | 0,65 → 0,55 |
| Berisiko Churn | 4.984 | 3.009 | 43 | 100% | 65,1% | 0,58 → 0,56 |
| Hibernasi | 1.937 | 984 | 11 | 100% | 81,8% | 0,63 → 0,60 |

![Gambar 8. Validasi temporal: lift aturan pada periode latih vs periode uji](../outputs/figures/fig07_validasi_temporal.png)

## 4.6 Pembahasan: menjawab pertanyaan penelitian

**Jawaban singkat.** Segmentasi RFM menghasilkan empat kelompok yang stabil dan bermakna bisnis. Aturan asosiasi yang ditambang per segmen juga terbukti berbeda dan bertahan di periode berikutnya. Karena itu, keduanya dapat dirangkai menjadi strategi yang membedakan *siapa* yang diprioritaskan (dari segmen) dan *paket apa* yang ditawarkan (dari aturan khas atau aturan inti segmen itu).

**Dukungan data.** Konsentrasi pendapatan sangat tinggi: 19% pelanggan menghasilkan 71,6% pendapatan. Pola ini mirip prinsip Pareto dan menegaskan bahwa kehilangan sebagian kecil Champions jauh lebih mahal daripada kehilangan banyak pelanggan Hibernasi. Di sisi produk, rendahnya kemiripan Jaccard (≤ 0,21) dan banyaknya aturan khas di tiga dari empat segmen menunjukkan bahwa satu daftar bundling untuk semua pelanggan akan melewatkan sebagian besar peluang.

**Perbandingan dengan penelitian terdahulu.** Temuan bahwa segmen bernilai tinggi menyumbang porsi pendapatan yang tidak proporsional sejalan dengan Chen et al. (2012) pada versi data sebelumnya. Penelitian ini berbeda karena memakai data dua tahun, memilih *k* dengan aturan tertulis yang dapat diulang, dan menambahkan uji stabilitas. [SITASI: bandingkan dengan 1–2 penelitian nasional yang Anda temukan: apakah jumlah segmen dan proporsi pendapatannya serupa? Kalau berbeda, apa sebabnya, misalnya karakter data grosir vs eceran?]. Hasil MBA per segmen juga melengkapi penelitian MBA yang menambang aturan dari seluruh transaksi: penambangan global akan didominasi Champions, yang memiliki 60% dari seluruh faktur, sehingga aturan khas segmen kecil seperti Aktif Potensial tidak akan muncul.

**Implikasi praktis dan rencana aksi.** Tabel 7 merangkum rencana aksi per segmen. Ada dua temuan yang paling dapat langsung ditindaklanjuti:

1. *Champions yang mulai telat.* Sebanyak 60 Champions (5,4% dari segmen) sudah melewatkan lebih dari dua siklus belanja mereka, tetapi K-Means masih memasukkan mereka ke Champions karena *Frequency* dan *Monetary*-nya tinggi. Nilai historis mereka £926 ribu, setara 5,4% dari total pendapatan. Daftar ini kecil, sehingga bisa ditangani satu per satu oleh *account manager*.
2. *Potensi reaktivasi Berisiko Churn.* Jika kampanye *win-back* berhasil mengembalikan 10% pelanggan Berisiko Churn ke laju belanja lama mereka, potensi pendapatannya sekitar £227 ribu per tahun; pada tingkat keberhasilan 20%, sekitar £454 ribu. Angka ini adalah skenario, bukan prediksi. Laju belanja dihitung dari nilai historis dibagi *tenure*, dan tingkat keberhasilan 10–20% adalah asumsi yang perlu diuji lewat eksperimen A/B.

**Tabel 7.** Rencana aksi per segmen

| Segmen | Tujuan | Tindakan | Contoh bundling (dari aturan) | KPI |
|---|---|---|---|---|
| Champions | Pertahankan dan naikkan nilai keranjang | Program loyalitas bertingkat (harga grosir khusus, akses awal koleksi Natal); *account manager* untuk pelanggan dengan rasio telat > 2 | Set/6 Red Spotty Paper Cups + Plates; paket 3 warna Regency Teacup; Mini Dots Cutlery Set biru + merah | Retensi 12 bulan; nilai per faktur; % Champions dengan rasio telat > 2 |
| Aktif Potensial | Dorong pembelian kedua dan ketiga | Email pasca-beli H+14 berisi paket pelengkap produk yang baru dibeli; gratis ongkir untuk pesanan kedua | Christmas Craft Little Friends + White Fairy; ornamen kayu Scandinavian (hati, bintang, pohon); Gardeners Kneeling Pad dua motif | Tingkat pembelian ulang 90 hari; perpindahan ke Champions |
| Berisiko Churn | Reaktivasi sebelum hilang | *Win-back* bertahap (pengingat → voucher berbatas waktu → telepon untuk nilai tertinggi), dijadwalkan Agustus–September | Happy Birthday Bunting biru + merah muda; Retrospot Milk Jug kecil + besar; Zinc T-Light Holder | % pelanggan kembali bertransaksi dalam 60 hari; pendapatan yang dipulihkan |
| Hibernasi | Reaktivasi murah atau lepaskan | Satu email musiman berbiaya rendah berisi paket inti terlaris; keluarkan dari kampanye berbayar bila tidak merespons | Paket inti: Party Candles Set/10 dua warna; Vintage Snap Cards + Heads and Tails; Ceramic Trinket Box | Biaya per reaktivasi; tingkat respons |

**Implikasi bagi sistem informasi.** Hasil analisis hanya berguna jika sampai ke tangan tim pemasaran. Peneliti merancang dashboard (Gambar 9) yang menampilkan empat komponen: kartu ringkasan segmen, tren pendapatan per segmen, daftar pelanggan prioritas retensi beserta rasio telatnya, dan pencarian rekomendasi bundling berdasarkan nama produk. Dalam sistem nyata, proses ini dapat dijadwalkan ulang setiap bulan: RFM dihitung dari data transaksi terbaru, pelanggan dipetakan ke centroid yang sudah ada (atau model dilatih ulang tiap kuartal), lalu daftar prioritas dikirim ke sistem CRM.

![Gambar 9. Rancangan dashboard customer intelligence](../outputs/figures/fig09_dashboard.png)

**Keterbatasan.** Pertama, 22,8% baris transaksi tidak memiliki `Customer ID` dan tidak ikut dianalisis; jika baris ini berasal dari jenis pelanggan tertentu, misalnya pembeli tamu, profil segmen bisa bias. Kedua, label segmen dihitung dari data dua tahun penuh, sehingga validasi temporal hanya menguji kestabilan aturan, bukan kestabilan keanggotaan segmen. Ketiga, nilai silhouette 0,365 menunjukkan struktur klaster sedang; pelanggan di perbatasan segmen sebaiknya diperlakukan dengan hati-hati. Keempat, efek rencana aksi belum diuji. Angka potensi pendapatan masih berupa skenario.

# 5. Kesimpulan dan Saran

## 5.1 Kesimpulan

Penelitian ini menunjukkan bahwa segmentasi RFM dengan K-Means dan aturan asosiasi FP-Growth yang ditambang per segmen dapat dirangkai menjadi strategi retensi dan bundling yang berbeda untuk tiap kelompok pelanggan. Empat segmen yang terbentuk stabil (ARI 0,936) dan memiliki makna bisnis yang jelas. Champions adalah sumber utama pendapatan, Aktif Potensial adalah calon Champions yang perlu didorong melakukan pembelian ulang, Berisiko Churn adalah nilai yang masih bisa diselamatkan, dan Hibernasi adalah kelompok berbiaya rendah. Aturan asosiasi antarsegmen berbeda secara nyata dan bertahan di periode berikutnya. Karena itu, bundling yang dipersonalisasi per segmen lebih tepat daripada satu daftar umum. Transformasi log juga terbukti penting: tanpa transformasi itu, K-Means hanya memisahkan segelintir pelanggan ekstrem dan menghasilkan segmentasi yang tidak dapat dipakai.

## 5.2 Implikasi bagi sistem informasi

Model ini sederhana, cepat dihitung, dan mudah dijelaskan, sehingga cocok dipasang sebagai modul rutin di sistem informasi pemasaran. Tiga keluaran utamanya, yaitu label segmen, daftar pelanggan prioritas, dan tabel aturan bundling, dapat diperbarui otomatis setiap bulan lalu disalurkan ke CRM, email marketing, dan halaman rekomendasi produk.

## 5.3 Saran penelitian lanjutan

1. Menambahkan model klasifikasi churn, misalnya Random Forest atau XGBoost, dengan label "tidak bertransaksi dalam 90 hari ke depan", agar risiko churn diprediksi secara eksplisit dan tidak hanya disimpulkan dari segmen.
2. Menguji algoritma klasterisasi lain, seperti Gaussian Mixture Model atau DBSCAN, yang dapat menangani batas segmen yang tidak tegas.
3. Menambahkan dimensi waktu musiman ke MBA, misalnya aturan khusus kuartal IV, karena penjualan sangat terkonsentrasi menjelang Natal.
4. Menjalankan eksperimen A/B atas rencana aksi untuk mengukur dampak nyata pada retensi dan pendapatan.

# Daftar Pustaka

> **Catatan untuk penulis:** referensi di bawah adalah karya klasik yang umum dirujuk untuk metode ini. Tetap periksa setiap entri (judul, tahun, halaman, DOI) di Google Scholar sebelum dikumpulkan, dan sesuaikan gaya sitasi dengan template jurnal tujuan. Tambahkan juga 3–5 rujukan jurnal nasional terakreditasi (SINTA) untuk mengisi placeholder [SITASI].

Agrawal, R., Imieliński, T., & Swami, A. (1993). Mining association rules between sets of items in large databases. *Proceedings of the 1993 ACM SIGMOD International Conference on Management of Data*, 207–216.

Agrawal, R., & Srikant, R. (1994). Fast algorithms for mining association rules. *Proceedings of the 20th International Conference on Very Large Data Bases (VLDB)*, 487–499.

Arthur, D., & Vassilvitskii, S. (2007). k-means++: The advantages of careful seeding. *Proceedings of the 18th Annual ACM-SIAM Symposium on Discrete Algorithms*, 1027–1035.

Brin, S., Motwani, R., Ullman, J. D., & Tsur, S. (1997). Dynamic itemset counting and implication rules for market basket data. *ACM SIGMOD Record, 26*(2), 255–264.

Caliński, T., & Harabasz, J. (1974). A dendrite method for cluster analysis. *Communications in Statistics, 3*(1), 1–27.

Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS Inc.

Chen, D. (2019). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/502/online+retail+ii

Chen, D., Sain, S. L., & Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. *Journal of Database Marketing & Customer Strategy Management, 19*(3), 197–208.

Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE Transactions on Pattern Analysis and Machine Intelligence, PAMI-1*(2), 224–227.

Han, J., Pei, J., & Yin, Y. (2000). Mining frequent patterns without candidate generation. *ACM SIGMOD Record, 29*(2), 1–12.

Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*(1), 193–218.

Hughes, A. M. (1994). *Strategic database marketing*. Probus Publishing.

MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability, 1*, 281–297.

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., … Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

Raschka, S. (2018). MLxtend: Providing machine learning and data science utilities and extensions to Python's scientific computing stack. *Journal of Open Source Software, 3*(24), 638.

Reichheld, F. F., & Sasser, W. E. (1990). Zero defections: Quality comes to services. *Harvard Business Review, 68*(5), 105–111.

Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65.

Satopää, V., Albrecht, J., Irwin, D., & Raghavan, B. (2011). Finding a "kneedle" in a haystack: Detecting knee points in system behavior. *31st International Conference on Distributed Computing Systems Workshops*, 166–171.

Wedel, M., & Kamakura, W. A. (2000). *Market segmentation: Conceptual and methodological foundations* (2nd ed.). Kluwer Academic Publishers.

Wirth, R., & Hipp, J. (2000). CRISP-DM: Towards a standard process model for data mining. *Proceedings of the 4th International Conference on the Practical Applications of Knowledge Discovery and Data Mining*, 29–39.

[SITASI: penelitian nasional 1 — RFM + K-Means, jurnal SINTA]

[SITASI: penelitian nasional 2 — Apriori/FP-Growth pada data ritel, jurnal SINTA]

[SITASI: penelitian nasional 3 — kombinasi klasterisasi dan aturan asosiasi, jurnal SINTA]

[SITASI: data pertumbuhan e-commerce global/Indonesia, laporan resmi tahun terbaru]
