"""Menyusun notebook analisis dari daftar sel di bawah.

Jalankan:  python build_notebook.py   -> menulis FP_DataMining_OnlineRetailII.ipynb
Lalu eksekusi dengan nbconvert (lihat README).
"""
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))

# ---------------------------------------------------------------- FASE 1
md(r"""
# Final Project Data Mining — Customer Intelligence pada Online Retail II

**Tema:** Pemanfaatan Data Mining untuk Customer Intelligence dalam Mendukung Strategi Bisnis
**Teknik:** (1) Klasterisasi K-Means berbasis RFM + (2) Market Basket Analysis (FP-Growth) per segmen
**Kerangka kerja:** CRISP-DM

Notebook ini mengikuti enam fase tugas. Fase 5 (dashboard) ada di folder `dashboard/`, Fase 6 (artikel) di folder `artikel/`.

---
## FASE 1 — Perumusan Masalah Bisnis dan Pemilihan Teknik

**Konteks bisnis.** Online Retail II berisi transaksi sebuah toko daring asal Inggris (UK) yang menjual barang hadiah dan dekorasi rumah. Sebagian besar pembelinya adalah pedagang grosir, bukan konsumen akhir. Periode data: 1 Desember 2009 – 9 Desember 2011.

**Masalah bisnis.** Perusahaan memperlakukan semua pelanggan dengan cara yang sama. Padahal nilai pelanggan sangat timpang, dan pelanggan yang dulu aktif bisa diam-diam berhenti belanja. Tanpa segmentasi, anggaran promosi habis untuk pelanggan yang salah, dan tawaran bundling tidak cocok dengan pola belanja tiap kelompok.

**Pertanyaan penelitian utama (satu):**
> *Bagaimana segmen pelanggan yang terbentuk dari perilaku RFM, beserta pola produk yang dibeli bersamaan di tiap segmen, dapat dijadikan dasar strategi retensi dan bundling yang berbeda untuk setiap segmen?*

**Tujuan bisnis.**
1. Mengelompokkan pelanggan berdasarkan Recency, Frequency, Monetary (RFM).
2. Menemukan aturan asosiasi produk khas tiap segmen.
3. Menerjemahkan keduanya menjadi action plan per segmen (retensi, reaktivasi, bundling).

**Alasan pemilihan teknik dan dataset.**

| Kebutuhan | Teknik | Kenapa cocok dengan Online Retail II |
|---|---|---|
| *Siapa* pelanggan yang perlu diprioritaskan | K-Means atas RFM | Data punya ID pelanggan, tanggal, dan nilai transaksi → RFM bisa dihitung langsung. Tidak ada label, jadi butuh metode *unsupervised*. |
| *Apa* yang ditawarkan ke mereka | FP-Growth | Satu faktur memuat banyak produk → format keranjang (*basket*) alami. FP-Growth lebih hemat memori daripada Apriori untuk ±5.000 produk. |

**Bagaimana keduanya saling melengkapi.** K-Means menjawab *siapa*; FP-Growth menjawab *apa*. Aturan asosiasi yang ditambang dari seluruh transaksi akan didominasi segmen yang paling sering belanja. Dengan menambang aturan **per segmen**, rekomendasi bundling jadi sesuai dengan kebiasaan belanja kelompok itu sendiri.
""")

code(r"""
import warnings, time, os
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import (silhouette_score, davies_bouldin_score,
                             calinski_harabasz_score, adjusted_rand_score)
from mlxtend.frequent_patterns import fpgrowth, association_rules
import inspect

def make_rules(fi, n_trans, min_lift=1.0):
    # mlxtend 0.23.2 mewajibkan num_itemsets; versi lain tidak -> isi hanya bila parameternya ada
    kw = dict(metric="lift", min_threshold=min_lift)
    if "num_itemsets" in inspect.signature(association_rules).parameters:
        kw["num_itemsets"] = n_trans
    return association_rules(fi, **kw)

pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 160)
RANDOM_STATE = 42
FIG = "../outputs/figures"
TAB = "../outputs/tables"
os.makedirs(FIG, exist_ok=True); os.makedirs(TAB, exist_ok=True)

# Palet kategorikal (urutan tetap, sudah divalidasi aman buta warna untuk pasangan bersebelahan)
C_BLUE, C_ORANGE, C_AQUA, C_YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
GRAY, INK, INK2 = "#b8b8b8", "#191919", "#666666"
plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.edgecolor": "#cccccc", "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#ececec", "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False,
})
def save(fig, name):
    fig.savefig(f"{FIG}/{name}.png"); plt.show()
""")

# ---------------------------------------------------------------- FASE 2
md(r"""
---
## FASE 2 — Persiapan dan Eksplorasi Data

### 2.1 Memuat data
Sumber asli: UCI Machine Learning Repository *Online Retail II* (juga tersedia di Kaggle). Di lingkungan ini peneliti memakai salinan CSV yang isinya identik (1.067.371 baris, 8 kolom; dua sheet Excel asli sudah digabung). Dataset ini **tidak relasional** (satu tabel), jadi tidak perlu *join* antar tabel; *join* hanya dipakai nanti untuk menempelkan label segmen ke transaksi.
""")

code(r"""
DATA = "../data/online_retail_II.csv"
if not os.path.exists(DATA):  # unduh otomatis bila belum ada
    import urllib.request
    url = "https://huggingface.co/datasets/attik/Online-Retail-II-UCI/resolve/main/online_retail_II.csv"
    urllib.request.urlretrieve(url, DATA)

raw = pd.read_csv(DATA, dtype={"Invoice": str, "StockCode": str}, parse_dates=["InvoiceDate"])
raw = raw.rename(columns={"Customer ID": "CustomerID"})
print(raw.shape)
raw.head()
""")

code(r"""
info = pd.DataFrame({
    "tipe": raw.dtypes.astype(str),
    "missing": raw.isna().sum(),
    "missing_%": (raw.isna().mean() * 100).round(2),
    "unik": raw.nunique(),
})
print("Rentang waktu:", raw.InvoiceDate.min(), "s.d.", raw.InvoiceDate.max())
print("Baris duplikat persis:", raw.duplicated().sum())
print("Faktur pembatalan (awalan 'C'):", raw.Invoice.str.startswith("C").sum())
print("Quantity <= 0:", (raw.Quantity <= 0).sum(), "| Price <= 0:", (raw.Price <= 0).sum())
info
""")

md(r"""
**Catatan eksplorasi awal.**
- `CustomerID` kosong di ±22,8% baris. RFM butuh identitas pelanggan, jadi baris ini tidak bisa dipakai.
- Ada baris duplikat persis, faktur pembatalan (awalan `C`), serta kuantitas/harga ≤ 0 (koreksi stok, barang rusak, dsb.).
- `StockCode` tidak selalu produk: `POST` (ongkir), `M` (manual), `BANK CHARGES`, `AMAZONFEE`, `TEST001`, voucher `GIFT_…`, dll. Kode ini bukan barang dagangan dan akan mengacaukan MBA.

### 2.2 Pembersihan data (dengan log jumlah baris di tiap langkah)
""")

code(r"""
log = [("Data mentah", len(raw))]
df = raw.drop_duplicates().copy();                         log.append(("Hapus duplikat persis", len(df)))
df["StockCode"] = df.StockCode.str.upper().str.strip()
df = df[df.StockCode.str.match(r"^(\d{5}|DCGS|SP)")];      log.append(("Hapus kode non-produk (POST, M, fee, test, voucher)", len(df)))
df = df[df.CustomerID.notna()].copy();                     log.append(("Hapus baris tanpa CustomerID", len(df)))
df["CustomerID"] = df.CustomerID.astype(int).astype(str)
df["IsCancel"] = df.Invoice.str.startswith("C")
cancel = df[df.IsCancel].copy()   # disimpan untuk fitur tingkat retur
sales = df[~df.IsCancel].copy();                           log.append(("Pisahkan faktur pembatalan", len(sales)))
sales = sales[(sales.Quantity > 0) & (sales.Price > 0)].copy(); log.append(("Hapus Quantity/Price <= 0", len(sales)))

sales["Revenue"] = sales.Quantity * sales.Price
cancel["Revenue"] = cancel.Quantity.abs() * cancel.Price
# satu StockCode kadang punya beberapa ejaan Description -> pakai deskripsi paling sering
canon = (sales.dropna(subset=["Description"]).assign(Description=lambda d: d.Description.str.strip())
         .groupby("StockCode").Description.agg(lambda s: s.value_counts().index[0]))
sales["Item"] = sales.StockCode.map(canon).fillna(sales.StockCode)

clean_log = pd.DataFrame(log, columns=["Langkah", "Baris tersisa"])
clean_log["Baris terbuang"] = (-clean_log["Baris tersisa"].diff()).fillna(0).astype(int)
clean_log.to_csv(f"{TAB}/t01_log_pembersihan.csv", index=False)
print("Pelanggan:", sales.CustomerID.nunique(), "| Faktur:", sales.Invoice.nunique(), "| Produk:", sales.StockCode.nunique())
clean_log
""")

md(r"""
### 2.3 Eksplorasi: tren bulanan
Pendapatan dan jumlah pelanggan aktif per bulan ditampilkan sebagai dua panel terpisah (bukan dua sumbu-y), karena satuannya berbeda.
""")

code(r"""
m = (sales.assign(Bulan=sales.InvoiceDate.dt.to_period("M"))
     .groupby("Bulan").agg(Revenue=("Revenue", "sum"), Pelanggan=("CustomerID", "nunique")))
m = m.iloc[:-1]  # Desember 2011 hanya 9 hari -> dibuang agar tidak menyesatkan
x = m.index.to_timestamp()
fig, ax = plt.subplots(2, 1, figsize=(9, 5.2), sharex=True)
ax[0].plot(x, m.Revenue / 1e3, color=C_BLUE, lw=2, marker="o", ms=4)
ax[0].set_title("Pendapatan bulanan (ribu £)"); ax[0].yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
ax[1].plot(x, m.Pelanggan, color=C_BLUE, lw=2, marker="o", ms=4)
ax[1].set_title("Pelanggan aktif per bulan")
for a, col in zip(ax, ["Revenue", "Pelanggan"]):
    i = m[col].values.argmax(); v = m[col].iloc[i] / (1e3 if col == "Revenue" else 1)
    a.annotate(f"puncak {m.index[i].strftime('%b %Y')}", (x[i], v), xytext=(-110, -4), textcoords="offset points",
               color=INK2, fontsize=9, arrowprops=dict(arrowstyle="-", color=GRAY))
fig.suptitle("Pola musiman: penjualan memuncak menjelang Natal (Sep–Nov)", x=0.01, ha="left", fontsize=11)
fig.tight_layout(); save(fig, "fig01_tren_bulanan")
m.tail(3)
""")

md(r"""
### 2.4 Feature engineering

**Fitur inti untuk klasterisasi (RFM):**
- **Recency** = selisih hari antara tanggal acuan (*snapshot* = 10 Des 2011, sehari setelah transaksi terakhir) dan transaksi terakhir pelanggan.
- **Frequency** = jumlah faktur unik (bukan jumlah baris).
- **Monetary** = total `Quantity × Price` dari transaksi non-batal.

**Fitur pendukung untuk *profiling* (tidak ikut klasterisasi, supaya segmen tetap murni RFM dan mudah dijelaskan):**
- `Tenure` — hari sejak pembelian pertama.
- `AOV` — rata-rata nilai per faktur (Monetary / Frequency).
- `ItemPerFaktur` — rata-rata jumlah produk berbeda dalam satu faktur (ukuran keranjang).
- `Keragaman` — jumlah produk unik yang pernah dibeli.
- `TingkatRetur` — nilai barang yang dibatalkan / (nilai beli + nilai batal).
- `Interval` — rata-rata jarak antar-pembelian = (tanggal terakhir − tanggal pertama) / (Frequency − 1).
- `RasioTelat` — Recency / Interval. Nilai > 2 artinya pelanggan sudah "telat" lebih dari dua kali siklus belanjanya sendiri — sinyal awal churn yang lebih personal daripada batas Recency tunggal.
- `UK` — apakah pelanggan berbasis di Inggris.
""")

code(r"""
snapshot = sales.InvoiceDate.max().normalize() + pd.Timedelta(days=1)
g = sales.groupby("CustomerID")
cust = pd.DataFrame({
    "Recency":   (snapshot - g.InvoiceDate.max()).dt.days,
    "Frequency": g.Invoice.nunique(),
    "Monetary":  g.Revenue.sum(),
    "Tenure":    (snapshot - g.InvoiceDate.min()).dt.days,
    "Keragaman": g.StockCode.nunique(),
    "UK":        g.Country.agg(lambda s: s.mode()[0] == "United Kingdom").astype(int),
    "Country":   g.Country.agg(lambda s: s.mode()[0]),
})
cust["AOV"] = cust.Monetary / cust.Frequency
cust["ItemPerFaktur"] = sales.groupby(["CustomerID", "Invoice"]).StockCode.nunique().groupby("CustomerID").mean()
span = (g.InvoiceDate.max() - g.InvoiceDate.min()).dt.days
cust["Interval"] = np.where(cust.Frequency > 1, span / (cust.Frequency - 1).clip(lower=1), np.nan)
cust["RasioTelat"] = cust.Recency / cust.Interval.clip(lower=1)
ret = cancel.groupby("CustomerID").Revenue.sum().reindex(cust.index).fillna(0)
cust["TingkatRetur"] = ret / (cust.Monetary + ret)
print(cust.shape)
desc = cust[["Recency", "Frequency", "Monetary"]].describe(percentiles=[.25, .5, .75, .95, .99]).T.round(1)
desc["skewness"] = cust[["Recency", "Frequency", "Monetary"]].skew().round(2)
desc.to_csv(f"{TAB}/t02_statistik_rfm.csv"); desc
""")

md(r"""
### 2.5 Penanganan outlier dan skala
Frequency dan Monetary sangat menceng kanan (skewness jauh di atas 1; pelanggan terbesar belanja ±£580 ribu, sementara median ±£856). K-Means memakai jarak Euclidean, sehingga beberapa pelanggan raksasa bisa "menarik" centroid dan membentuk klaster berisi segelintir orang.

**Keputusan:** pelanggan ekstrem **tidak dibuang**, karena justru merekalah pelanggan paling bernilai. Sebagai gantinya peneliti menerapkan transformasi `log1p` lalu `StandardScaler` (z-score). Bagian 3.4 membuktikan bahwa langkah ini memang mengubah hasil secara berarti.
""")

code(r"""
RFM = ["Recency", "Frequency", "Monetary"]
X_log = np.log1p(cust[RFM])
scaler = StandardScaler().fit(X_log)
X = scaler.transform(X_log)

q1, q3 = cust[RFM].quantile(.25), cust[RFM].quantile(.75)
out_raw = ((cust[RFM] > q3 + 1.5 * (q3 - q1))).sum()
lq1, lq3 = X_log.quantile(.25), X_log.quantile(.75)
out_log = ((X_log > lq3 + 1.5 * (lq3 - lq1)) | (X_log < lq1 - 1.5 * (lq3 - lq1))).sum()
print(pd.DataFrame({"outlier IQR (asli)": out_raw, "outlier IQR (setelah log)": out_log,
                    "skew asli": cust[RFM].skew().round(2), "skew log": X_log.skew().round(2)}))

fig, ax = plt.subplots(2, 3, figsize=(10, 5))
for j, c in enumerate(RFM):
    ax[0, j].hist(cust[c], bins=50, color=GRAY, edgecolor="white", linewidth=0.5); ax[0, j].set_title(f"{c} (asli)")
    ax[1, j].hist(X_log[c], bins=50, color=C_BLUE, edgecolor="white", linewidth=0.5); ax[1, j].set_title(f"log(1 + {c})")
    ax[0, j].set_yticks([]); ax[1, j].set_yticks([])
fig.suptitle("Distribusi RFM sebelum dan sesudah transformasi log", x=0.01, ha="left")
fig.tight_layout(); save(fig, "fig02_distribusi_rfm")
""")

# ---------------------------------------------------------------- FASE 3
md(r"""
---
## FASE 3 — Pemodelan Data Mining

### 3.1 K-Means: memilih jumlah klaster (k)
Peneliti menguji k = 2…10 dengan `n_init=20` (20 inisialisasi acak k-means++, diambil yang inersianya terkecil). Empat kriteria dipakai bersama:
- **Elbow (inertia/WCSS)** — titik siku ditentukan objektif dengan metode jarak tegak lurus terbesar ke garis yang menghubungkan k=2 dan k=10 (prinsip *Kneedle*).
- **Silhouette** — makin tinggi makin baik (−1…1).
- **Davies–Bouldin** — makin rendah makin baik.
- **Calinski–Harabasz** — makin tinggi makin baik.
""")

code(r"""
rows = []
for k in range(2, 11):
    km = KMeans(n_clusters=k, n_init=20, random_state=RANDOM_STATE).fit(X)
    rows.append({"k": k, "Inertia": km.inertia_, "Silhouette": silhouette_score(X, km.labels_),
                 "Davies-Bouldin": davies_bouldin_score(X, km.labels_),
                 "Calinski-Harabasz": calinski_harabasz_score(X, km.labels_),
                 "Ukuran klaster terkecil": np.bincount(km.labels_).min()})
kres = pd.DataFrame(rows).set_index("k")
# deteksi siku: jarak tegak lurus ke garis k=2..10 (inertia dinormalisasi)
kk = kres.index.values.astype(float); yy = kres.Inertia.values
xn = (kk - kk.min()) / (kk.max() - kk.min()); yn = (yy - yy.min()) / (yy.max() - yy.min())
kres["Jarak siku"] = np.abs(xn + yn - 1) / np.sqrt(2)  # garis dari (0,1) ke (1,0)
k_elbow = int(kres["Jarak siku"].idxmax())
# kandidat siku = k yang jaraknya >= 95% jarak maksimum; di antara kandidat pilih silhouette tertinggi
kandidat = kres[kres["Jarak siku"] >= 0.95 * kres["Jarak siku"].max()]
K = int(kandidat.Silhouette.idxmax())
print("Siku maksimum (Kneedle):", k_elbow, "| kandidat siku:", list(kandidat.index), "| k terpilih:", K)
kres.round(3).to_csv(f"{TAB}/t03_pemilihan_k.csv"); kres.round(3)
""")

code(r"""
fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
for a, col, better in zip(ax, ["Inertia", "Silhouette", "Davies-Bouldin"], ["siku", "↑ lebih baik", "↓ lebih baik"]):
    a.plot(kres.index, kres[col], color=C_BLUE, lw=2, marker="o", ms=5)
    a.plot(K, kres.loc[K, col], marker="o", ms=11, mfc="none", mec=C_ORANGE, mew=2)
    a.annotate(f"k = {K}", (K, kres.loc[K, col]), xytext=(10, -16 if col == "Davies-Bouldin" else 8), textcoords="offset points", color=INK, fontsize=9)
    a.set_title(f"{col} ({better})"); a.set_xlabel("k"); a.set_xticks(range(2, 11))
fig.suptitle("Pemilihan k: siku landai di k = 4–5; k = 4 unggul di silhouette dan Davies–Bouldin", x=0.01, ha="left")
fig.tight_layout(); save(fig, "fig03_pemilihan_k")
""")

md(r"""
**Kenapa k = 4?** Kurva inersia melandai di k = 4–5: jarak siku keduanya hampir sama (0,244 vs 0,251), sehingga metode siku saja tidak cukup untuk memutuskan. Peneliti lalu memakai aturan yang bisa diulang: semua k dengan jarak siku ≥ 95% dari maksimum dianggap kandidat (k = 4 dan 5), lalu dipilih yang silhouette-nya tertinggi. Hasilnya k = 4 (silhouette 0,365 vs 0,341; Davies–Bouldin 0,940 vs 0,958).

Silhouette tertinggi sebenarnya ada di k = 2 (0,439). Namun dua klaster hanya memisahkan "masih aktif" dan "sudah tidak aktif", terlalu kasar untuk membedakan perlakuan pemasaran. Jadi k = 4 dipilih sebagai titik temu antara kualitas statistik dan kegunaan bisnis.

### 3.2 Model final dan uji stabilitas
Sebuah segmentasi baru layak dipakai jika tidak berubah-ubah saat datanya sedikit berbeda. Peneliti melatih ulang K-Means pada 30 sampel *bootstrap*, lalu membandingkan label hasilnya dengan model final memakai **Adjusted Rand Index (ARI)**: 1 = identik, 0 = setara acak.
""")

code(r"""
km = KMeans(n_clusters=K, n_init=50, random_state=RANDOM_STATE).fit(X)
cust["Cluster"] = km.labels_

rng = np.random.default_rng(RANDOM_STATE); aris = []
for i in range(30):
    idx = rng.choice(len(X), len(X), replace=True)
    kb = KMeans(n_clusters=K, n_init=10, random_state=i).fit(X[idx])
    aris.append(adjusted_rand_score(km.labels_, kb.predict(X)))
aris = np.array(aris)
print(f"Silhouette model final: {silhouette_score(X, km.labels_):.3f}")
print(f"ARI bootstrap (30x): rata-rata {aris.mean():.3f}, min {aris.min():.3f}, maks {aris.max():.3f}")
""")

md(r"""
### 3.3 Penamaan segmen
Nama segmen diberikan berdasarkan posisi centroid, dengan aturan yang bisa diulang (bukan ditebak manual):
- dua klaster dengan Recency rata-rata **terendah** = pelanggan aktif → yang Monetary-nya lebih tinggi = **Champions**, sisanya = **Aktif Potensial**;
- klaster dengan Recency **tertinggi** = **Hibernasi**; sisanya = **Berisiko Churn**.
""")

code(r"""
prof = cust.groupby("Cluster")[RFM].mean()
by_rec = prof.Recency.sort_values().index.tolist()
active = prof.loc[by_rec[:2]].Monetary.sort_values(ascending=False).index.tolist()
name_map = {active[0]: "Champions", active[1]: "Aktif Potensial", by_rec[3]: "Hibernasi", by_rec[2]: "Berisiko Churn"}
ORDER = ["Champions", "Aktif Potensial", "Berisiko Churn", "Hibernasi"]
COLORS = {"Champions": C_BLUE, "Aktif Potensial": C_AQUA, "Berisiko Churn": C_ORANGE, "Hibernasi": C_YELLOW}
cust["Segmen"] = pd.Categorical(cust.Cluster.map(name_map), ORDER, ordered=True)

seg = cust.groupby("Segmen", observed=True).agg(
    Pelanggan=("Recency", "size"),
    Recency_median=("Recency", "median"), Frequency_median=("Frequency", "median"),
    Monetary_median=("Monetary", "median"), Monetary_total=("Monetary", "sum"),
    AOV_median=("AOV", "median"), ItemPerFaktur_median=("ItemPerFaktur", "median"),
    Keragaman_median=("Keragaman", "median"), Tenure_median=("Tenure", "median"),
    Interval_median=("Interval", "median"), TingkatRetur_rata2=("TingkatRetur", "mean"),
    Porsi_UK=("UK", "mean"))
seg.insert(1, "% Pelanggan", seg.Pelanggan / seg.Pelanggan.sum() * 100)
seg.insert(6, "% Pendapatan", seg.Monetary_total / seg.Monetary_total.sum() * 100)
seg.round(3).to_csv(f"{TAB}/t04_profil_segmen.csv")
tampil = seg.copy(); tampil["TingkatRetur_rata2"] *= 100; tampil["Porsi_UK"] *= 100
tampil.rename(columns={"TingkatRetur_rata2": "TingkatRetur_rata2 (%)", "Porsi_UK": "Porsi_UK (%)"}).round(1).T
""")

code(r"""
# Snake plot: rata-rata z-score RFM tiap segmen (Recency dibalik supaya "atas = baik" untuk ketiganya)
z = pd.DataFrame(X, columns=RFM, index=cust.index); z["Recency"] *= -1
zc = z.groupby(cust.Segmen, observed=True).mean().loc[ORDER]
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [1.1, 1]})
labels = ["Kebaruan\n(−Recency)", "Frequency", "Monetary"]
for s in ORDER:
    ax[0].plot(labels, zc.loc[s], color=COLORS[s], lw=2, marker="o", ms=7)
    ax[0].annotate(s, (2, zc.loc[s, "Monetary"]), xytext=(8, 0), textcoords="offset points", va="center", color=INK, fontsize=9)
ax[0].axhline(0, color=GRAY, lw=1); ax[0].set_xlim(-0.2, 2.9)
ax[0].set_title("Profil centroid (z-score; atas = lebih baik)")
# porsi pelanggan vs porsi pendapatan
yy = np.arange(len(ORDER)); h = 0.38
ax[1].barh(yy - h/2, seg.loc[ORDER, "% Pelanggan"], h, color=GRAY, edgecolor="white", linewidth=2, label="% pelanggan")
ax[1].barh(yy + h/2, seg.loc[ORDER, "% Pendapatan"], h, color=[COLORS[s] for s in ORDER], edgecolor="white", linewidth=2, label="% pendapatan")
for i, s in enumerate(ORDER):
    ax[1].text(seg.loc[s, "% Pelanggan"] + 1, i - h/2, f"{seg.loc[s, '% Pelanggan']:.0f}%", va="center", fontsize=9, color=INK2)
    ax[1].text(seg.loc[s, "% Pendapatan"] + 1, i + h/2, f"{seg.loc[s, '% Pendapatan']:.0f}%", va="center", fontsize=9, color=INK, fontweight="bold")
ax[1].set_yticks(yy, ORDER); ax[1].invert_yaxis(); ax[1].set_xlim(0, 85); ax[1].xaxis.set_major_formatter(mtick.PercentFormatter())
ax[1].legend(loc="lower right"); ax[1].set_title("Porsi pelanggan (abu) vs porsi pendapatan (warna)")
fig.suptitle("Empat segmen pelanggan hasil K-Means", x=0.01, ha="left")
fig.tight_layout(); save(fig, "fig04_profil_segmen")
""")

code(r"""
# Sebaran pelanggan per segmen (small multiples: segmen disorot, sisanya abu-abu)
fig, ax = plt.subplots(1, 4, figsize=(12, 3.3), sharex=True, sharey=True)
for a, s in zip(ax, ORDER):
    o = cust[cust.Segmen != s]; t = cust[cust.Segmen == s]
    a.scatter(o.Recency, o.Monetary, s=4, color="#dddddd", lw=0)
    a.scatter(t.Recency, t.Monetary, s=5, color=COLORS[s], lw=0, alpha=.7)
    a.set_yscale("log"); a.set_title(f"{s} (n={len(t):,})".replace(",", "."))
    a.set_xlabel("Recency (hari)")
ax[0].set_ylabel("Monetary (£, skala log)")
fig.suptitle("Recency vs Monetary per segmen", x=0.01, ha="left")
fig.tight_layout(); save(fig, "fig05_sebaran_segmen")
""")

md(r"""
### 3.4 Uji pembanding: apa jadinya tanpa transformasi log?
Untuk membuktikan bahwa keputusan di 2.5 bukan sekadar kebiasaan, peneliti melatih K-Means k = 4 langsung pada RFM yang hanya di-*standardize* (tanpa log), lalu membandingkannya.
""")

code(r"""
X_raw = StandardScaler().fit_transform(cust[RFM])
km_raw = KMeans(n_clusters=K, n_init=20, random_state=RANDOM_STATE).fit(X_raw)
size_raw = np.sort(np.bincount(km_raw.labels_))[::-1]
cmp = pd.DataFrame({
    "Silhouette (ruang masing-masing)": [silhouette_score(X_raw, km_raw.labels_), silhouette_score(X, km.labels_)],
    "Ukuran klaster": [" / ".join(map(str, size_raw.tolist())), " / ".join(map(str, np.sort(np.bincount(km.labels_))[::-1].tolist()))],
    "Klaster terbesar (% pelanggan)": [size_raw[0] / len(X) * 100, np.bincount(km.labels_).max() / len(X) * 100],
}, index=["Tanpa log (z-score saja)", "Dengan log1p + z-score"])
cmp.to_csv(f"{TAB}/t05_pembanding_log.csv"); cmp.round(3)
""")

md(r"""
Silhouette tanpa log terlihat lebih tinggi, tetapi itu angka yang menipu: hampir semua pelanggan menumpuk di satu klaster raksasa, sementara klaster lain hanya berisi beberapa pelanggan ekstrem. Segmentasi seperti itu tidak bisa dipakai untuk strategi. Ini contoh bahwa metrik evaluasi harus dibaca bersama ukuran dan makna klaster.

### 3.5 Market Basket Analysis (FP-Growth) per segmen
**Format basket:** satu faktur = satu keranjang; isinya produk (`Item`, deskripsi kanonik per StockCode). Matriks *one-hot* boolean dibangun terpisah untuk tiap segmen (transaksi digabung dengan label segmen lewat `CustomerID`).

**Ukuran yang dipakai:**
- *Support* = proporsi faktur yang memuat itemset;
- *Confidence* = P(konsekuen | anteseden);
- *Lift* = confidence / support(konsekuen). Lift > 1 berarti produk dibeli bersama lebih sering daripada kebetulan.

**Tuning parameter.** Karena jumlah faktur tiap segmen berbeda jauh, peneliti tidak langsung memasang ambang. Pertama dilihat dulu sensitivitas jumlah aturan terhadap `min_support` dan `min_confidence`.
""")

code(r"""
sales = sales.merge(cust[["Segmen"]], left_on="CustomerID", right_index=True, how="left")  # join label segmen
def basket(d):
    return d.groupby(["Invoice", "Item"]).size().unstack(fill_value=0).gt(0)

baskets = {s: basket(sales[sales.Segmen == s]) for s in ORDER}
for s, b in baskets.items():
    print(f"{s:16s} faktur={b.shape[0]:6,d}  produk={b.shape[1]:5,d}  rata2 produk/faktur={b.sum(axis=1).mean():.1f}")

grid = []
for s, b in baskets.items():
    for ms in [0.01, 0.015, 0.02, 0.03]:
        fi = fpgrowth(b, min_support=ms, use_colnames=True)
        r = make_rules(fi, len(b)) if len(fi) else pd.DataFrame()
        for mc in [0.3, 0.5, 0.7]:
            grid.append({"Segmen": s, "min_support": ms, "min_conf": mc,
                         "Aturan": int((r.confidence >= mc).sum()) if len(r) else 0})
grid = pd.DataFrame(grid)
piv = grid.pivot_table(index=["Segmen", "min_support"], columns="min_conf", values="Aturan").loc[ORDER]
piv.to_csv(f"{TAB}/t06_sensitivitas_mba.csv"); piv
""")

code(r"""
fig, ax = plt.subplots(figsize=(7, 3.6))
g5 = grid[grid.min_conf == 0.5]
for s in ORDER:
    d = g5[g5.Segmen == s]
    ax.plot(d.min_support * 100, d.Aturan.clip(lower=0.8), color=COLORS[s], lw=2, marker="o", ms=6)
    ax.annotate(s, (d.min_support.iloc[0] * 100, max(d.Aturan.iloc[0], 0.8)), xytext=(-8, 0), textcoords="offset points",
                ha="right", va="center", fontsize=9, color=INK)
ax.axvline(1.5, color=GRAY, ls="--", lw=1); ax.text(1.53, ax.get_ylim()[1] * 0.6, "ambang\ndipilih", fontsize=8, color=INK2)
ax.set_yscale("log"); ax.set_xlim(0.4, 3.2); ax.set_xlabel("min_support (%)"); ax.set_ylabel("Jumlah aturan (log)")
ax.set_title("Sensitivitas jumlah aturan (min_conf = 0,5)", loc="left")
save(fig, "fig06_sensitivitas_mba")
""")

md(r"""
**Pilihan parameter: `min_support = 1,5%`, `min_confidence = 0,5`, `lift > 1`.** Pada support 1%, segmen Champions menghasilkan ratusan aturan, terlalu banyak untuk dikurasi tim pemasaran. Pada 3%, segmen kecil (Hibernasi, Aktif Potensial) hampir tidak punya aturan. Support 1,5% berarti itemset muncul di minimal ±40–330 faktur, tergantung segmen, sehingga aturan cukup sering terjadi untuk dijadikan paket. Confidence 0,5 memastikan lebih dari separuh pembeli anteseden juga membeli konsekuen.
""")

code(r"""
MIN_SUP, MIN_CONF = 0.015, 0.5
fs = lambda x: ", ".join(sorted(x))
all_rules = []
for s, b in baskets.items():
    fi = fpgrowth(b, min_support=MIN_SUP, use_colnames=True)
    r = make_rules(fi, len(b))
    r = r[r.confidence >= MIN_CONF].copy()
    r["Segmen"] = s
    all_rules.append(r)
rules = pd.concat(all_rules, ignore_index=True)
rules["Anteseden"] = rules.antecedents.apply(fs); rules["Konsekuen"] = rules.consequents.apply(fs)
rules = rules.sort_values(["Segmen", "lift"], ascending=[True, False])
keep = ["Segmen", "Anteseden", "Konsekuen", "support", "confidence", "lift"]
rules[keep].round(4).to_csv(f"{TAB}/t07_aturan_asosiasi_per_segmen.csv", index=False)
summary = rules.groupby("Segmen", observed=True).agg(Aturan=("lift", "size"), Lift_median=("lift", "median"),
                                                     Lift_maks=("lift", "max"), Conf_median=("confidence", "median")).loc[ORDER]
print(summary.round(2))
for s in ORDER:
    print(f"\n=== {s}: 5 aturan teratas (lift) ===")
    print(rules[rules.Segmen == s][keep[1:]].head(5).round(3).to_string(index=False))
""")

md(r"""
### 3.6 Apakah aturan tiap segmen memang berbeda?
Jika aturan semua segmen sama, MBA per segmen tidak ada gunanya. Peneliti menghitung **kemiripan Jaccard** antar himpunan aturan (pasangan anteseden→konsekuen) dan jumlah aturan yang **khas** (hanya muncul di satu segmen).
""")

code(r"""
key = rules.assign(K=rules.Anteseden + " → " + rules.Konsekuen)
sets = {s: set(key[key.Segmen == s].K) for s in ORDER}
jac = pd.DataFrame({a: {b: len(sets[a] & sets[b]) / max(1, len(sets[a] | sets[b])) for b in ORDER} for a in ORDER})
uniq = {s: len(sets[s] - set().union(*[sets[t] for t in ORDER if t != s])) for s in ORDER}
print("Aturan khas (hanya di segmen itu):", uniq)
# aturan "inti" = muncul di >= 3 segmen; aturan "khas" = hanya di satu segmen
cnt = key.groupby("K").Segmen.nunique()
rules["Cakupan"] = (rules.Anteseden + " → " + rules.Konsekuen).map(cnt)
print("Aturan inti (muncul di >= 3 segmen):", rules[rules.Cakupan >= 3].drop_duplicates(["Anteseden", "Konsekuen"]).shape[0])
print(rules[rules.Cakupan >= 3].drop_duplicates(["Anteseden","Konsekuen"])[["Anteseden","Konsekuen"]].head(12).to_string(index=False))
jac.round(2).to_csv(f"{TAB}/t08_jaccard_aturan.csv"); jac.round(2)
""")

md(r"""
**Bacaan.** Kemiripan Jaccard antar segmen rendah (maksimum ±0,2). Artinya sebagian besar aturan berbeda antar segmen. Ada sekelompok kecil **aturan inti** (mis. set cangkir *Regency* dan lilin pesta *Set/10*) yang muncul di hampir semua segmen. Aturan inti cocok untuk paket katalog umum. Sebaliknya, **aturan khas** (paling banyak di Champions) cocok untuk penawaran yang dipersonalisasi. Segmen Hibernasi tidak punya aturan khas, sehingga cukup ditawari paket inti.
""")

md(r"""
### 3.7 Validasi temporal aturan asosiasi
Aturan yang hanya berlaku di masa lalu tidak berguna untuk kampanye ke depan. Peneliti menambang aturan di **periode latih** (Des 2009 – Nov 2010) lalu menghitung ulang support, confidence, dan lift aturan yang sama di **periode uji** (Des 2010 – Des 2011). Metrik: persentase aturan yang **tetap lift > 1** dan yang **tetap confidence ≥ 0,5** di periode uji.

*Catatan keterbatasan:* label segmen dihitung dari data dua tahun penuh; yang divalidasi di sini adalah kestabilan *aturan*, bukan kestabilan segmen.
""")

code(r"""
cut = pd.Timestamp("2010-12-01")
def eval_rules(r, b):
    out = []
    for a, c in zip(r.antecedents, r.consequents):
        A = b[list(a)].all(axis=1) if set(a) <= set(b.columns) else pd.Series(False, index=b.index)
        C = b[list(c)].all(axis=1) if set(c) <= set(b.columns) else pd.Series(False, index=b.index)
        sa, sc, sac = A.mean(), C.mean(), (A & C).mean()
        conf = sac / sa if sa > 0 else np.nan
        out.append((sac, conf, conf / sc if sc > 0 and sa > 0 else np.nan))
    return pd.DataFrame(out, columns=["support_uji", "confidence_uji", "lift_uji"], index=r.index)

val_rows, val_detail = [], []
for s in ORDER:
    d = sales[sales.Segmen == s]
    btr, bte = basket(d[d.InvoiceDate < cut]), basket(d[d.InvoiceDate >= cut])
    fi = fpgrowth(btr, min_support=MIN_SUP, use_colnames=True)
    if len(fi) == 0:
        continue
    r = make_rules(fi, len(btr)); r = r[r.confidence >= MIN_CONF]
    if len(r) == 0:
        val_rows.append({"Segmen": s, "Aturan latih": 0}); continue
    e = pd.concat([r[["support", "confidence", "lift"]], eval_rules(r, bte)], axis=1); e["Segmen"] = s
    val_detail.append(e)
    val_rows.append({"Segmen": s, "Faktur latih": len(btr), "Faktur uji": len(bte), "Aturan latih": len(r),
                     "% tetap lift>1": (e.lift_uji > 1).mean() * 100,
                     "% tetap conf>=0,5": (e.confidence_uji >= 0.5).mean() * 100,
                     "Median conf latih": e.confidence.median(), "Median conf uji": e.confidence_uji.median()})
val = pd.DataFrame(val_rows).set_index("Segmen")
val.round(2).to_csv(f"{TAB}/t09_validasi_temporal.csv"); val.round(2)
""")

md(r"""
**Bacaan.** Semua aturan yang ditambang di periode latih tetap punya lift > 1 di periode uji. Proporsi yang tetap memenuhi confidence ≥ 0,5 berkisar 65–82%, dan median confidence hanya turun sedikit. Jadi pola ini bukan kebetulan sesaat dan cukup layak dipakai untuk kampanye periode berikutnya. Segmen Aktif Potensial punya sedikit faktur di periode latih karena sebagian besar anggotanya pelanggan baru tahun 2011.
""")

code(r"""
vd = pd.concat(val_detail)
fig, ax = plt.subplots(figsize=(5.6, 4.6))
for s in ORDER:
    d = vd[vd.Segmen == s]
    if len(d):
        ax.scatter(d.lift, d.lift_uji, s=26, color=COLORS[s], edgecolor="white", linewidth=0.8, label=f"{s} ({len(d)})")
lim = [0.8, max(vd.lift.max(), vd.lift_uji.max()) * 1.3]
ax.set_xscale("log"); ax.set_yscale("log")
ax.plot(lim, lim, color=GRAY, lw=1, ls="--"); ax.text(lim[1] * .8, lim[1] * .55, "y = x", color=INK2, fontsize=8, ha="right")
ax.axhline(1, color=INK2, lw=1); ax.text(lim[1] * .8, 1.1, "lift = 1 (batas kebetulan)", color=INK2, fontsize=8, ha="right")
ax.set_xlim(lim); ax.set_ylim(lim); ax.set_xlabel("Lift periode latih Des 2009–Nov 2010 (log)"); ax.set_ylabel("Lift periode uji Des 2010–Des 2011 (log)")
ax.legend(title="Segmen (jumlah aturan)", fontsize=8, title_fontsize=8, loc="upper left")
ax.set_title("Validasi temporal: lift aturan latih vs uji", loc="left")
save(fig, "fig07_validasi_temporal")
""")

code(r"""
# Top-5 aturan per segmen (untuk artikel & dashboard)
fig, ax = plt.subplots(2, 2, figsize=(13.5, 7.4))
for a, s in zip(ax.ravel(), ORDER):
    d = rules[rules.Segmen == s].copy()
    d["set"] = d.apply(lambda r: frozenset(r.antecedents | r.consequents), axis=1)
    d = d.drop_duplicates("set").head(5).iloc[::-1]  # satu baris per itemset (buang A→B / B→A)
    short = lambda x: " + ".join((i.title()[:34] + ("…" if len(i) > 34 else "")) for i in sorted(x))
    lab = d.antecedents.apply(short) + "\n→ " + d.consequents.apply(short)
    a.barh(range(len(d)), d.lift, color=COLORS[s], height=0.6, edgecolor="white", linewidth=2)
    for i, (l, c) in enumerate(zip(d.lift, d.confidence)):
        a.text(l + 0.3, i, f"lift {l:.1f} · conf {c:.0%}", va="center", fontsize=8, color=INK)
    a.set_yticks(range(len(d)), lab, fontsize=7.2, linespacing=1.1); a.set_title(s, loc="left", color=INK)
    a.set_xlim(0, rules.lift.max() * 1.45); a.grid(axis="y", visible=False)
fig.suptitle("Lima itemset dengan lift tertinggi di tiap segmen", x=0.01, ha="left")
fig.tight_layout(); save(fig, "fig08_top_aturan")
""")

# ---------------------------------------------------------------- FASE 4
md(r"""
---
## FASE 4 — Interpretasi dan Rekomendasi Bisnis

### 4.1 Daftar prioritas: Champions yang mulai "telat"
Fitur `RasioTelat` dipakai untuk menemukan pelanggan bernilai tinggi yang belum masuk segmen berisiko, tetapi sudah melewatkan lebih dari dua siklus belanjanya sendiri. Mereka adalah target retensi paling mendesak: masih bisa diselamatkan, dan nilainya besar.
""")

code(r"""
champ = cust[cust.Segmen == "Champions"]
late = champ[(champ.RasioTelat > 2) & (champ.Frequency >= 3)].sort_values("Monetary", ascending=False)
print(f"Champions telat > 2x siklus: {len(late)} dari {len(champ)} ({len(late)/len(champ):.1%}), "
      f"nilai historis £{late.Monetary.sum():,.0f} ({late.Monetary.sum()/cust.Monetary.sum():.1%} total pendapatan)")
late[["Recency", "Frequency", "Monetary", "Interval", "RasioTelat", "Country"]].head(10).round(1)
""")

code(r"""
risk = cust[cust.Segmen == "Berisiko Churn"]
print(f"Berisiko Churn: {len(risk)} pelanggan, nilai historis £{risk.Monetary.sum():,.0f}")
print("Skenario: jika kampanye reaktivasi berhasil mengembalikan 10% / 20% pelanggan Berisiko Churn,")
annual = risk.Monetary / (risk.Tenure.clip(lower=30) / 365)   # nilai tahunan historis per pelanggan
for p in [0.10, 0.20]:
    print(f"  {p:.0%} -> potensi pendapatan tahunan ±£{annual.sum() * p:,.0f} (asumsi mereka kembali ke laju belanja lamanya)")
""")

md(r"""
### 4.2 Action plan per segmen
Tabel berikut menggabungkan hasil K-Means (profil) dan FP-Growth (aturan) menjadi tindakan. Kolom "Bundling" diambil langsung dari aturan dengan lift tertinggi tiap segmen (lihat `t07`).
""")

code(r"""
def top_pairs(s, n=3, khas=True):
    # pilih n aturan lift tertinggi secara greedy tanpa produk yang tumpang tindih,
    # supaya rekomendasi tidak berisi varian warna dari paket yang sama berulang-ulang
    d = rules[rules.Segmen == s]
    if khas and (d.Cakupan == 1).sum() >= n:
        d = d[d.Cakupan == 1]   # utamakan aturan khas segmen
    chosen, used = [], set()
    for _, r in d.sort_values("lift", ascending=False).iterrows():
        items = set(r.antecedents | r.consequents)
        if items & used:
            continue
        chosen.append(" + ".join(sorted(i.title() for i in items))); used |= items
        if len(chosen) == n:
            break
    return "; ".join(chosen)

plan = pd.DataFrame([
    {"Segmen": "Champions", "Tujuan": "Pertahankan & naikkan nilai keranjang",
     "Tindakan": "Program loyalitas bertingkat (harga grosir khusus, akses awal koleksi Natal); account manager untuk pelanggan dengan RasioTelat > 2",
     "Bundling (dari aturan)": top_pairs("Champions"),
     "KPI": "Retensi 12 bulan; AOV; % Champions dengan RasioTelat > 2"},
    {"Segmen": "Aktif Potensial", "Tujuan": "Dorong pembelian ke-2 dan ke-3",
     "Tindakan": "Email pasca-beli H+14 berisi paket pelengkap dari produk yang baru dibeli; diskon ongkir untuk order kedua",
     "Bundling (dari aturan)": top_pairs("Aktif Potensial"),
     "KPI": "Tingkat pembelian ulang 90 hari; migrasi ke Champions"},
    {"Segmen": "Berisiko Churn", "Tujuan": "Reaktivasi sebelum hilang",
     "Tindakan": "Kampanye win-back bertahap (pengingat → voucher terbatas waktu → telepon untuk nilai tertinggi), dijadwalkan Agustus–September sebelum musim Natal",
     "Bundling (dari aturan)": top_pairs("Berisiko Churn"),
     "KPI": "% pelanggan kembali bertransaksi dalam 60 hari; pendapatan dipulihkan"},
    {"Segmen": "Hibernasi", "Tujuan": "Reaktivasi murah atau lepaskan",
     "Tindakan": "Satu email musiman berbiaya rendah dengan produk terlaris; keluarkan dari kampanye berbayar bila tidak merespons",
     "Bundling (dari aturan)": top_pairs("Hibernasi", khas=False),
     "KPI": "Biaya per reaktivasi; tingkat respons"},
])
plan.to_csv(f"{TAB}/t10_action_plan.csv", index=False)
plan
""")

code(r"""
# Ekspor data untuk dashboard (Fase 5)
import json
cust_out = cust.reset_index()[["CustomerID", "Segmen", "Recency", "Frequency", "Monetary", "AOV", "ItemPerFaktur",
                               "Keragaman", "Tenure", "Interval", "RasioTelat", "TingkatRetur", "Country"]].copy()
cust_out["Segmen"] = cust_out.Segmen.astype(str)
cust_out.round(2).to_csv(f"{TAB}/t11_pelanggan_bersegmen.csv", index=False)
m_seg = (sales.assign(Bulan=sales.InvoiceDate.dt.to_period("M").astype(str))
         .groupby(["Bulan", "Segmen"], observed=True).Revenue.sum().unstack().fillna(0).iloc[:-1])
dash = {
    "segments": ORDER, "colors": COLORS,
    "profile": seg.reset_index().assign(Segmen=lambda d: d.Segmen.astype(str)).round(2).to_dict("records"),
    "monthly": {"months": m_seg.index.tolist(), **{s: m_seg[s].round(0).tolist() for s in ORDER}},
    "rules": rules[keep].assign(Segmen=lambda d: d.Segmen.astype(str)).round(3).to_dict("records"),
    "customers": cust_out.round(1).to_dict("records"),
    "plan": plan.to_dict("records"),
    "meta": {"k": K, "silhouette": round(float(silhouette_score(X, km.labels_)), 3),
             "ari": round(float(aris.mean()), 3), "n_customers": int(len(cust)),
             "revenue": round(float(cust.Monetary.sum()), 0), "snapshot": str(snapshot.date()),
             "min_support": MIN_SUP, "min_conf": MIN_CONF},
}
with open("../dashboard/data.json", "w") as f:
    json.dump(dash, f)
print("dashboard/data.json ditulis:", os.path.getsize("../dashboard/data.json") // 1024, "KB")
""")

md(r"""
### 4.3 Ringkasan jawaban pertanyaan penelitian
Ringkasan naratif ada di artikel (`artikel/`). Intinya: empat segmen RFM yang stabil terbentuk; pendapatan sangat terkonsentrasi di Champions; segmen Berisiko Churn menyimpan nilai historis besar yang bisa direbut kembali; dan aturan asosiasi tiap segmen berbeda sehingga bundling sebaiknya disesuaikan per segmen.
""")

nb = nbf.v4.new_notebook(); nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                  "language_info": {"name": "python"}}
nbf.write(nb, "FP_DataMining_OnlineRetailII.ipynb")
print("Notebook ditulis:", len(cells), "sel")
