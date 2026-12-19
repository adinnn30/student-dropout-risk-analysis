# Proyek Akhir: Menyelesaikan Permasalahan Institusi Pendidikan (Jaya Jaya Institut)

- Nama: Adinda Intan Erlita
- Email: adindaintanerlita@gmail.com
- Id Dicoding: iamaie

## Business Understanding

Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan dikenal menghasilkan lulusan dengan reputasi baik. Di balik reputasi itu, institusi menghadapi tantangan retensi: cukup banyak mahasiswa yang berhenti sebelum menyelesaikan studi (*dropout*).

Dropout yang tinggi berdampak pada beberapa hal: pendapatan dari biaya kuliah yang hilang sebelum program selesai, efisiensi sumber daya pengajar dan fasilitas yang menurun, penilaian terhadap kualitas program studi (termasuk akreditasi), serta citra institusi di mata calon mahasiswa. Karena itu institusi ingin mengenali mahasiswa yang berisiko lebih awal agar bimbingan dapat diberikan sebelum mereka benar-benar berhenti, dan ingin memiliki dashboard untuk memantau performa mahasiswa secara berkala.

### Permasalahan Bisnis

1. Seberapa besar tingkat dropout mahasiswa di Jaya Jaya Institut?
2. Faktor apa saja yang paling berkaitan dengan mahasiswa yang dropout?
3. Bagaimana institusi dapat memonitor performa mahasiswa secara berkala?
4. Bagaimana institusi dapat mengidentifikasi mahasiswa berisiko dropout sedini mungkin agar dapat diberi bimbingan khusus?

### Cakupan Proyek

**Tahapan:** business understanding, data understanding dan EDA (termasuk uji statistik), data preparation, business dashboard, modeling, evaluation, dan deployment prototype.

**Tools:** Python (pandas, scikit-learn, scipy, matplotlib, seaborn), Jupyter Notebook, PostgreSQL di Supabase, Metabase (Docker), Streamlit, dan Streamlit Community Cloud.

**Deliverable:** `notebook.ipynb`, dashboard Metabase (`metabase.db.mv.db` + screenshot), model machine learning di `model/`, prototype Streamlit (`app.py`), dan rekomendasi action items.

**Batasan:**
- Mahasiswa berstatus *Enrolled* belum memiliki status akhir, sehingga **tidak dipakai untuk melatih maupun menguji model**. Mereka hanya diskor sebagai data prediksi.
- Target model adalah klasifikasi biner **Dropout vs Graduate**.
- Model dipakai pada **akhir semester 1** (data pendaftaran + hasil semester 1). Data semester 2 tidak dipakai karena belum tersedia pada saat itu.
- Hubungan antara faktor dan dropout bersifat asosiasi, bukan sebab-akibat.

### Persiapan

**Sumber data:** [Jaya Jaya Institut Students' Performance](https://github.com/dicodingacademy/dicoding_dataset/tree/main/students_performance) (salinan lokal: `data/data.csv`, pemisah kolom `;`). Referensi dataset: Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). *Predict students' dropout and academic success* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5MC89

**Struktur folder**

```
submission/
├── data/
│   ├── data.csv                  # dataset asli
│   ├── students_dashboard.csv    # dataset dashboard (sudah berlabel)
│   └── enrolled_risk_scores.csv  # skor risiko siswa Enrolled
├── model/
│   ├── dropout_pipeline.joblib   # Pipeline (preprocessing + model)
│   └── model_meta.json           # threshold, daftar fitur, metrik
├── docs/metabase_queries.sql     # query setiap kartu dashboard
├── scripts/                      # load_to_supabase.py, make_zip.py
├── notebook.ipynb
├── app.py
├── labels.py                     # pemetaan kode -> label
├── requirements.txt
├── metabase.db.mv.db
├── iamaie_dicoding-dashboard.png
└── README.md
```

**Setup environment (Python 3.12)** - jalankan di terminal VS Code dari folder `submission`:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Menjalankan ulang notebook (opsional): buka `notebook.ipynb` di VS Code, pilih kernel `.venv`, lalu **Restart & Run All**. Atau lewat terminal:

```bash
jupyter nbconvert --to notebook --execute notebook.ipynb --output notebook.ipynb
```

**Menyiapkan database dashboard (Supabase PostgreSQL).** Metabase hanya menyimpan konfigurasi dashboard, sedangkan datanya dibaca dari database. Agar dashboard tidak kosong bagi reviewer, data dimuat ke Supabase:

```bash
pip install -r requirements-db.txt
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/postgres"   # Windows PowerShell: $env:DATABASE_URL="..."
python scripts/load_to_supabase.py
```

(Gunakan *Session pooler* connection string dari Supabase: Project Settings -> Database.)

**Menjalankan Metabase:**

```bash
docker pull metabase/metabase:v0.46.4
docker run -d -p 3000:3000 --name metabase metabase/metabase:v0.46.4
```

Akses http://localhost:3000 dengan kredensial berikut:

- Email: `adindaintanerlita@gmail.com`
- Password: `RoronoaZoro30`

Pasang Supabase sebagai database (Admin -> Databases -> Add database -> PostgreSQL), lalu buat kartu memakai query pada `docs/metabase_queries.sql`. Setelah dashboard selesai, ekspor database instance:

```bash
docker cp metabase:/metabase.db/metabase.db.mv.db ./
```

## Business Dashboard

Dashboard **Student Retention Monitoring** membantu institusi memantau performa mahasiswa dan faktor yang berkaitan dengan dropout. Proporsi dropout pada seluruh chart dihitung sebagai *jumlah dropout / seluruh mahasiswa pada kategori tersebut*. Dashboard memiliki filter **Program Studi** dan **Waktu Kuliah**. Garis dasar rata-rata dropout seluruh mahasiswa adalah 32,12%.

**Komponen dan insight utama** (angka berasal dari seluruh 4.424 mahasiswa):

| Komponen | Isi | Insight utama |
|---|---|---|
| KPI status | Total mahasiswa, serta jumlah dan persentase Dropout, Enrolled, Graduate | 4.424 mahasiswa: 1.421 Dropout (32,12%), 794 Enrolled (17,95%), 2.209 Graduate (49,93%) |
| Dropout per program studi | Seluruh 17 program studi sebagai proporsi | Tertinggi: Equinculture 55,32%, Informatics Engineering 54,12%, Management (evening) 50,75%. Terendah: Nursing 15,40%, Social Service 18,31% |
| Faktor finansial | Status pembayaran, status debitur, beasiswa | Biaya tidak lancar 86,55% vs lancar 24,74%. Debitur 62,03% vs bukan 28,28%. Penerima beasiswa 12,19% vs tanpa beasiswa 38,71% |
| Demografi | Kelompok usia, gender, waktu kuliah | Usia 25-29: 57,61% dan >= 30: 54,15% vs <= 19: 20,95%. Laki-laki 45,05% vs perempuan 25,10%. Malam 42,86% vs siang 30,80% |
| Jalur pendaftaran | Proporsi dropout (n >= 30) | *Over 23 years old* 55,4% dan *Holders of other higher courses* 61,2% vs *1st phase general contingent* 20,2% |
| Performa akademik | Rata-rata unit lulus, rasio lulus, dan nilai per status | Rasio lulus semester 1: Dropout 40,6%, Enrolled 71,4%, Graduate 93,5%. Dropout sudah tertinggal sejak semester 1 |
| Risiko siswa Enrolled | Jumlah per tingkat risiko (hasil model) dan 10 teratas | 208 Tinggi, 255 Waspada, 331 Rendah |

![Dashboard](iamaie_dicoding-dashboard.png)

Akses dashboard Metabase (`metabase.db.mv.db`) memakai kredensial pada bagian **Persiapan**. Sumber data dashboard adalah database PostgreSQL di Supabase yang harus tetap aktif.

## Menjalankan Sistem Machine Learning

1. Aktifkan virtual environment dan pasang dependensi (lihat bagian Persiapan).
2. Jalankan prototype dari folder proyek:

```bash
streamlit run app.py
```

3. Isi form data mahasiswa (data pendaftaran, kondisi finansial, dan hasil semester 1), lalu klik **Prediksi risiko dropout** untuk melihat probabilitas dan tingkat risiko.

Prototype juga dapat diakses melalui Streamlit Community Cloud: [Student Dropout Early Warning](https://GANTI-DENGAN-LINK-APLIKASI-ANDA.streamlit.app)

## Model Machine Learning

**Model terpilih:** `Logistic Regression` dalam satu `Pipeline` (OneHotEncoder + StandardScaler + model), disimpan di `model/dropout_pipeline.joblib`. Dipilih karena performanya setara kandidat lain pada validasi silang (selisih lebih kecil dari simpangan antar-fold) sehingga dipakai aturan *one-standard-error*: model paling sederhana dan paling mudah dijelaskan. Model dilatih hanya pada mahasiswa Dropout dan Graduate; mahasiswa Enrolled diprediksi sebagai data masa depan.

**Perbandingan kandidat** (5-fold CV pada data latih, 2.904 mahasiswa):

| Model | PR-AUC (mean ± std) | ROC-AUC |
|---|---|---|
| Logistic Regression (terpilih) | 0,9255 ± 0,0029 | 0,9305 |
| Random Forest | 0,9231 ± 0,0101 | 0,9278 |
| Gradient Boosting | 0,9293 ± 0,0055 | 0,9322 |

**Titik waktu dan fitur:** akhir semester 1, dengan 14 fitur: program studi, jalur pendaftaran, status pembayaran, status debitur, beasiswa, gender, displaced, waktu kuliah, usia, nilai masuk, nilai kualifikasi sebelumnya, serta unit diambil, unit lulus, dan nilai rata-rata semester 1.

**Hasil evaluasi pada data uji (726 mahasiswa, 284 dropout, proporsi asli), ambang 0,45:**

| Metrik (kelas Dropout) | Nilai |
|---|---|
| Recall | 0,912 |
| Precision | 0,804 |
| F1 | 0,855 |
| ROC-AUC | 0,949 |
| PR-AUC | 0,946 |

Ambang 0,45 dipilih dari validasi silang pada data latih (bukan data uji) sebagai ambang tertinggi yang masih menjaga recall >= 85%. Artinya model menemukan sekitar 9 dari 10 mahasiswa yang benar-benar dropout (259 dari 284), dan sekitar 8 dari 10 mahasiswa yang ditandai berisiko memang dropout (259 dari 322; 63 sisanya sebenarnya lulus). Performa data latih dan uji berdekatan (PR-AUC 0,933 vs 0,946), sehingga tidak ada indikasi overfitting. Skor dipakai sebagai **daftar prioritas bimbingan**, bukan keputusan otomatis.

**Kontribusi fitur (permutation importance):** unit lulus semester 1 (penurunan PR-AUC 0,443), unit diambil semester 1 (0,122), status pembayaran (0,037), program studi (0,016), dan nilai semester 1 (0,011).

**Prediksi mahasiswa Enrolled (794 orang, tanpa metrik karena status akhir belum diketahui):** 208 risiko Tinggi (probabilitas >= 0,80), 255 Waspada (0,45 sampai < 0,80), dan 331 Rendah. Daftar lengkap: `data/enrolled_risk_scores.csv`.

**Batasan:** data uji hanya 726 mahasiswa; status Enrolled belum final sehingga prediksinya belum bisa divalidasi; model hanya valid bila dipakai di akhir semester 1 (butuh data pendaftaran dan hasil semester 1); model perlu dievaluasi ulang secara berkala setiap semester.

## Conclusion

1. **Tingkat dropout.** Dari 4.424 mahasiswa, **1.421 (32,12%) dropout**, 794 (17,95%) masih Enrolled, dan 2.209 (49,93%) lulus. Di antara mahasiswa yang statusnya sudah final (3.630), proporsi dropout adalah 39,15%.
2. **Faktor yang berkaitan dengan dropout** (semua signifikan pada uji chi-square atau Mann-Whitney):
   - *Finansial:* biaya kuliah tidak lancar (86,55% vs 24,74%; Cramér's V 0,441, efek terbesar), status debitur (62,03% vs 28,28%), dan tanpa beasiswa (38,71% vs 12,19% penerima beasiswa).
   - *Akademik semester 1:* median unit lulus Dropout hanya 2 dibanding 6 pada Graduate, dengan rasio lulus rata-rata 40,6% vs 93,5%.
   - *Program studi:* berkisar dari 15,40% (Nursing) sampai 55,32% (Equinculture).
   - *Usia dan jalur masuk:* usia 25 tahun ke atas (sekitar 54-58%) dan jalur *Over 23 years old* (55,4%); juga gender laki-laki (45,05% vs 25,10%) dan kelas malam (42,86% vs 30,80%).
   - Faktor makroekonomi (pengangguran, inflasi) tidak membedakan mahasiswa.
   
   **Profil risiko tertinggi:** mahasiswa dengan biaya kuliah tidak lancar atau berstatus debitur, tanpa beasiswa, berusia 25 tahun ke atas, laki-laki, serta lulus sangat sedikit mata kuliah di semester 1. Seluruhnya adalah keterkaitan, bukan bukti sebab-akibat.
3. **Monitoring.** Dashboard Metabase menyajikan KPI status, proporsi dropout per faktor, performa akademik, dan risiko mahasiswa Enrolled dengan filter program studi dan waktu kuliah, sehingga dapat ditinjau secara berkala.
4. **Deteksi dini.** Model Logistic Regression yang dipakai di akhir semester 1 mendeteksi **91,2% mahasiswa dropout pada data uji** (recall 0,912, precision 0,804, PR-AUC 0,946). Pada 794 mahasiswa Enrolled, **208 berisiko Tinggi** dan **255 Waspada**. Prototype Streamlit memungkinkan pihak akademik menghitung skor risiko per mahasiswa.

### Rekomendasi Action Items

- **[Temuan: biaya kuliah tidak lancar berkaitan dengan dropout 86,55% (528 mahasiswa); debitur 62,03% (503 mahasiswa)]** -> Buat *alert* pembayaran otomatis, lalu tawarkan skema cicilan atau penjadwalan ulang kepada mahasiswa tersebut dalam 2 minggu setelah jatuh tempo. Dijalankan oleh Bagian Keuangan bersama Kemahasiswaan. Indikator: proporsi dropout kelompok ini turun per semester (misalnya target dari 86,55% menjadi di bawah 70%) dan jumlah mahasiswa yang berpindah ke status lancar.
- **[Temuan: penerima beasiswa hanya 12,19% dropout vs 38,71% tanpa beasiswa]** -> Prioritaskan penambahan kuota beasiswa atau keringanan bagi mahasiswa dengan masalah pembayaran dan performa akademik cukup. Dijalankan oleh Kemahasiswaan. Indikator: jumlah penerima baru dari kelompok pembayaran bermasalah dan proporsi dropout mereka pada semester berikutnya.
- **[Temuan: model di akhir semester 1 mendeteksi 91,2% dropout; 208 mahasiswa Enrolled berisiko Tinggi dan 255 Waspada]** -> Jalankan model pada setiap akhir semester 1, mulai dari 208 mahasiswa berisiko Tinggi untuk sesi pendampingan dosen wali dalam 2 minggu, lalu 255 Waspada untuk pemantauan. Dijalankan oleh Bagian Akademik dan dosen wali. Indikator: proporsi dropout pada kelompok yang didampingi dibanding sebelumnya, serta recall aktual model per semester.
- **[Temuan: median unit lulus semester 1 pada Dropout hanya 2 dibanding 6 pada Graduate]** -> Terapkan *early warning* akademik di tengah semester 1 (mahasiswa yang lulus kurang dari separuh unit yang diambil) berupa kelas tutor dan remedial. Dijalankan oleh program studi. Indikator: rata-rata rasio lulus semester 1 naik dari 0,41 pada kelompok dropout lama dan jumlah mahasiswa yang dipulihkan.
- **[Temuan: proporsi dropout Equinculture 55,32% (n=141), Informatics Engineering 54,12% (n=170), Management evening 50,75% (n=268) vs Nursing 15,40%]** -> Audit kurikulum, beban studi, dan metode pengajaran pada tiga program studi ini, serta pelajari praktik pada program studi dengan retensi baik. Dijalankan oleh ketua program studi dan penjaminan mutu. Indikator: proporsi dropout per program studi pada dashboard setiap semester.
- **[Temuan: mahasiswa usia 25 tahun ke atas 54-58% dropout; jalur *Over 23 years old* 55,4% (n=785); kelas malam 42,86%]** -> Sediakan jadwal fleksibel atau kelas hibrida, konseling karier dan manajemen waktu, serta orientasi khusus mahasiswa dewasa. Dijalankan oleh Akademik dan Kemahasiswaan. Indikator: penurunan proporsi dropout kelompok usia >= 25 tahun dan kelas malam pada semester berikutnya.
- **[Temuan: model dilatih pada data historis dan evaluasi pada 726 mahasiswa]** -> Evaluasi ulang dan latih ulang model setiap semester memakai data terbaru, dan tinjau dashboard setiap bulan. Dijalankan oleh tim data institusi. Indikator: recall dan precision model tetap di atas 0,85 dan 0,75 pada data baru.
