import os
import joblib
import numpy as np
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)

# Konfigurasi path model dan urutan fitur sesuai saat training
MODEL_PATH = os.path.join(os.path.dirname(
    __file__), "models", "diabetes_model.joblib")

FEATURE_NAMES = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]

# Kolom yang nilai 0-nya tidak valid secara medis (diubah ke NaN seperti saat training)
INVALID_ZERO_COLS = [
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
]

# Batas validasi input (min, max, apakah harus bilangan bulat)
VALIDATION_RULES = {
    "Pregnancies": (0, 20, True),
    "Glucose": (0, 300, False),
    "BloodPressure": (0, 200, False),
    "SkinThickness": (0, 120, False),
    "Insulin": (0, 1000, False),
    "BMI": (0, 80, False),
    "DiabetesPedigreeFunction": (0.0, 3.0, False),
    "Age": (1, 120, True),
}


def load_model():
    """Memuat model pipeline (.joblib) sekali saat aplikasi dijalankan."""
    if not os.path.exists(MODEL_PATH):
        print(f"[ERROR] File model tidak ditemukan di: {MODEL_PATH}")
        return None
    try:
        loaded = joblib.load(MODEL_PATH)
        print("[INFO] Model berhasil dimuat dari", MODEL_PATH)
        return loaded
    except Exception as e:
        print(f"[ERROR] Gagal memuat model: {e}")
        return None


model = load_model()


def validate_and_parse_input(form_data):
    """
    Memvalidasi 8 input dari form HTML.
    Mengembalikan tuple: (parsed_dict, error_message)
    """
    parsed = {}
    errors = []

    for feature in FEATURE_NAMES:
        raw_value = form_data.get(feature, "").strip()

        if raw_value == "":
            errors.append(f"{feature} wajib diisi.")
            continue

        min_val, max_val, is_int = VALIDATION_RULES[feature]
        try:
            num_val = float(raw_value)
            if is_int and not num_val.is_integer():
                errors.append(f"{feature} harus berupa bilangan bulat.")
                continue
            if is_int:
                num_val = int(num_val)
            if num_val < min_val or num_val > max_val:
                errors.append(
                    f"{feature} harus berada di rentang {min_val} - {max_val}.")
                continue
            parsed[feature] = num_val
        except ValueError:
            errors.append(f"{feature} harus berupa angka yang valid.")

    if errors:
        return None, errors
    return parsed, None


@app.route("/")
def index():
    """Halaman utama (Homepage)."""
    return render_template("index.html", model_ready=(model is not None))


@app.route("/predict", methods=["GET", "POST"])
def predict():
    """Halaman form input (GET) dan pemrosesan prediksi (POST)."""
    if request.method == "GET":
        return render_template("predict.html", form_data={})

    # Pastikan model tersedia sebelum prediksi
    if model is None:
        return render_template(
            "predict.html",
            errors=[
                "Model Machine Learning belum tersedia. Pastikan file models/diabetes_model.joblib sudah ada."],
            form_data=request.form,
        ), 500

    # Validasi input pengguna
    parsed_data, errors = validate_and_parse_input(request.form)
    if errors:
        return render_template(
            "predict.html",
            errors=errors,
            form_data=request.form,
        ), 400

    # Preprocessing yang konsisten dengan training:
    # Nilai 0 pada 5 kolom medis diubah menjadi NaN agar diisi median oleh SimpleImputer di Pipeline
    input_df = pd.DataFrame([parsed_data], columns=FEATURE_NAMES)
    for col in INVALID_ZERO_COLS:
        if input_df.loc[0, col] == 0:
            input_df.loc[0, col] = np.nan

    try:
        pred_class = int(model.predict(input_df)[0])
        proba = model.predict_proba(input_df)[0]
        prob_tidak = round(float(proba[0]) * 100, 2)
        prob_diabetes = round(float(proba[1]) * 100, 2)
    except Exception as e:
        return render_template(
            "predict.html",
            errors=[f"Terjadi kesalahan saat memproses prediksi: {e}"],
            form_data=request.form,
        ), 500

    result = {
        "prediction": pred_class,
        "label": "Diabetes" if pred_class == 1 else "Tidak Diabetes",
        "prob_diabetes": prob_diabetes,
        "prob_tidak": prob_tidak,
        "input_summary": parsed_data,
    }

    return render_template("result.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)
