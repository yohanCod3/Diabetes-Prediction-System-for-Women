# Diabetes Prediction System

Aplikasi web berbasis **Machine Learning** untuk mengklasifikasikan potensi diabetes berdasarkan 8 indikator kesehatan menggunakan **Pima Indians Diabetes Dataset**, dibangun dengan **Python Flask**, **Bootstrap 5**, dan **Three.js**.

> **Disclaimer Medis:** Aplikasi ini dikembangkan untuk keperluan akademik dan pembelajaran Machine Learning, **bukan alat diagnosis medis**. Hasil prediksi tidak menggantikan pemeriksaan maupun konsultasi langsung dengan dokter atau tenaga kesehatan profesional.

---

## Deskripsi Proyek

Proyek ini membandingkan dua algoritma klasifikasi — **Decision Tree** dan **Random Forest** — dengan pendekatan yang menghindari *data leakage*, serta mengintegrasikan model terpilih ke dalam aplikasi web interaktif yang responsif (lengkap dengan animasi 3D dan *dark mode*).

### Fitur Utama
- Prediksi biner (`Tidak Diabetes` / `Diabetes`) beserta probabilitas kelas.
- Validasi input sisi server untuk memastikan 8 indikator kesehatan berada dalam rentang yang masuk akal.
- Pipeline *preprocessing* konsisten antara pelatihan di Google Colab dan *deployment* di Flask.
- Antarmuka responsif berbasis **Bootstrap 5**, efek **glassmorphism**, animasi jaringan 3D (**Three.js**), dan dukungan **Dark Mode**.
- Input kesehatan tidak disimpan secara permanen (menjaga privasi pengguna).

---

## Dataset

- **Nama:** Pima Indians Diabetes Dataset (`pima-indians-diabetes.csv`)
- **Jumlah data:** 768 baris × 9 kolom (tanpa header bawaan; `0` baris duplikat, `0` nilai `NaN` eksplisit).
- **Distribusi target (`Outcome`):**
  - `0` (Tidak Diabetes): **500 data (65.10%)**
  - `1` (Diabetes): **268 data (34.90%)**
- **8 Atribut Prediktor:** `Pregnancies`, `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, `BMI`, `DiabetesPedigreeFunction`, dan `Age`.

### Keterbatasan Dataset & Cakupan Model
Seluruh sampel pada dataset ini berasal dari **perempuan dewasa berusia 21–81 tahun**. Oleh karena itu, secara ilmiah model ini hanya valid untuk kelompok populasi tersebut dan **tidak valid untuk memprediksi laki-laki maupun anak-anak**.

---

## Metodologi & Anti Data Leakage

Seluruh proses *preprocessing*, *training*, dan evaluasi dilakukan di **Google Colab**:

1. **Penanganan Nilai Nol Tidak Valid:** Nilai `0` pada 5 fitur medis (`Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, dan `BMI`) diubah menjadi `NaN` karena tidak mungkin bernilai nol secara fisiologis. Nilai `0` pada `Pregnancies` tetap dipertahankan karena valid.
   - `Insulin` kosong: **374 (48.70%)**
   - `SkinThickness` kosong: **227 (29.56%)**
   - `BloodPressure` kosong: **35 (4.56%)**
   - `BMI` kosong: **11 (1.43%)**
   - `Glucose` kosong: **5 (0.65%)**
2. **Stratified Train-Test Split (80:20):** Data dibagi terlebih dahulu (`614` training / `154` testing) dengan `stratify=y` dan `random_state=42`.
3. **Pipeline Imputasi:** `SimpleImputer(strategy="median")` dibungkus bersama model di dalam `sklearn.pipeline.Pipeline` sehingga nilai median hanya dihitung dari data latih (`X_train`) dan otomatis digunakan kembali saat prediksi di Flask.
4. **Hyperparameter Tuning:** Menggunakan `GridSearchCV` dengan validasi silang `StratifiedKFold(n_splits=5)`.

---

## Hasil Evaluasi & Pemilihan Model

| Model | CV Accuracy (5-fold) | Train Acc | Test Acc | Precision (1) | Recall (1) | F1-Score (1) | ROC-AUC | FP | FN |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Decision Tree (Baseline) | — | 1.0000 | 0.6818 | 0.5532 | 0.4815 | 0.5149 | 0.6357 | 21 | 28 |
| Decision Tree (Tuned, `max_depth=3`) | 0.7443 | 0.7687 | 0.6883 | 0.6364 | 0.2593 | 0.3684 | 0.7641 | 8 | 40 |
| Decision Tree (`max_depth=5`) | 0.7280 | — | 0.7597 | — | 0.7222 | 0.6783 | 0.7622 | 22 | 15 |
| Random Forest (Baseline) | — | 1.0000 | 0.7662 | 0.6957 | 0.5926 | 0.6400 | 0.8210 | 14 | 22 |
| **Random Forest (Final, `n=200, depth=6, leaf=2`)** | **0.7752** | **0.8697** | **0.7532** | **0.6905** | **0.5370** | **0.6042** | **0.8124** | **13** | **25** |

### Mengapa Random Forest Dipilih?
- Mengurangi *overfitting* dibanding satu pohon Decision Tree tunggal.
- Memiliki stabilitas lintas data tertinggi (*CV Accuracy* **77.52%**) dan kemampuan pemisahan kelas yang lebih kuat (*ROC-AUC* **0.8124**).
- Menghasilkan **False Positive** yang jauh lebih rendah (**13**) dibanding Decision Tree (`max_depth=5` dengan **22** FP).

### Catatan Transparan Terkait Target Akurasi 80%
Hasil *Test Accuracy* model final adalah **75.32%** (di bawah ambang 80%). Eksperimen tambahan pada 6 metode imputasi (`Median`, `Mean`, `KNNImputer`, `IterativeImputer`, `MissingIndicator`) dan pengujian **Repeated Stratified K-Fold (5-fold × 10 = 50 split)** menunjukkan rata-rata akurasi berbagai algoritma pada dataset ini berada di kisaran **74%–77%**:

| Algoritma | Mean Accuracy | Std | Max Split | Split ≥ 80% |
| :--- | ---: | ---: | ---: | ---: |
| Random Forest | 76.23% | 2.59% | 83.12% | 4.0% |
| Decision Tree (`max_depth=5`) | 74.29% | 3.70% | 81.17% | 2.0% |
| Logistic Regression | 76.69% | 2.89% | 83.66% | 10.0% |
| SVM (RBF) | 75.80% | 2.57% | 81.82% | 2.0% |
| Extra Trees | 76.89% | 2.67% | 81.17% | 10.0% |
| Gradient Boosting | 75.90% | 2.47% | 81.17% | 6.0% |

Hasil dilaporkan apa adanya tanpa *data leakage* maupun manipulasi `random_state`. Keterbatasan utama berasal dari besarnya data kosong bawaan (`Insulin` 48.70% dan `SkinThickness` 29.56%) serta ukuran dataset yang relatif kecil (768 baris).

---

## Struktur Direktori

```text
Diabetes-Prediction-System/
├── app.py
├── requirements.txt
├── README.md
├── models/
│   └── diabetes_model.joblib
├── notebooks/
│   └── diabetes_classification.ipynb
├── templates/
│   ├── index.html
│   ├── predict.html
│   └── result.html
└── static/
    ├── css/
    │   └── style.css
    ├── js/
    │   └── script.js
    └── images/