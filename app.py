"""Prototype Streamlit: Student Dropout Early Warning (Jaya Jaya Institut).

Model dipakai di AKHIR SEMESTER 1 (data pendaftaran + hasil semester 1).
Jalankan:  streamlit run app.py
"""
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from labels import APPLICATION_MODE_MAP, COURSE_MAP

BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "model" / "dropout_pipeline.joblib"
META_PATH = BASE_DIR / "model" / "model_meta.json"

st.set_page_config(page_title="Student Dropout Early Warning", page_icon="🎓", layout="wide")


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_meta():
    return json.loads(META_PATH.read_text(encoding="utf-8"))


model = load_model()
meta = load_meta()
THRESHOLD = meta["threshold"]
PRIORITY = meta["priority_threshold"]
MODEL_FEATURES = meta["model_features"]

# Pengecekan: fitur yang dilatih harus sama persis dengan isian form
if list(model.feature_names_in_) != MODEL_FEATURES:
    st.error("Fitur model tidak sama dengan metadata. Latih ulang model dari notebook.")
    st.stop()

YES_NO = {"Ya": 1, "Tidak": 0}

# ---------------------------------------------------------------- Sidebar
with st.sidebar:
    st.header("Tentang prototype")
    st.write(
        "Alat bantu penyaringan awal untuk menandai mahasiswa yang berisiko dropout "
        "**di akhir semester 1**, agar dapat diprioritaskan untuk bimbingan."
    )
    st.markdown(
        f"- Model: **{meta['model_name']}**\n"
        f"- Ambang risiko: **{THRESHOLD:.2f}**\n"
        f"- Recall dropout (data uji): **{meta['test_metrics']['Recall (Dropout)']:.2f}**\n"
        f"- Precision dropout (data uji): **{meta['test_metrics']['Precision (Dropout)']:.2f}**"
    )
    st.caption("Hasil prediksi adalah skor prioritas, bukan keputusan otomatis.")

st.title("Student Dropout Early Warning")
st.write("Isi data mahasiswa berikut (data pendaftaran dan hasil semester 1), lalu klik **Prediksi risiko dropout**.")

# ------------------------------------------------------------------- Form
with st.form("input_form"):
    st.subheader("1. Data pendaftaran")
    c1, c2 = st.columns(2)
    course_name = c1.selectbox("Program studi", sorted(COURSE_MAP.values()), index=sorted(COURSE_MAP.values()).index("Nursing"))
    mode_name = c2.selectbox("Jalur pendaftaran", list(APPLICATION_MODE_MAP.values()), index=0)

    c1, c2, c3 = st.columns(3)
    age = c1.number_input("Usia saat mendaftar", min_value=17, max_value=70, value=20, step=1)
    gender = c2.selectbox("Jenis kelamin", ["Perempuan", "Laki-laki"])
    attendance = c3.selectbox("Waktu kuliah", ["Siang", "Malam"])

    c1, c2, c3 = st.columns(3)
    admission = c1.number_input("Nilai masuk (0-200)", min_value=0.0, max_value=200.0, value=127.0, step=0.1)
    prev_grade = c2.number_input("Nilai kualifikasi sebelumnya (0-200)", min_value=0.0, max_value=200.0, value=133.0, step=0.1)
    displaced = c3.selectbox("Berasal dari luar daerah (displaced)?", ["Tidak", "Ya"])

    st.subheader("2. Kondisi finansial")
    c1, c2, c3 = st.columns(3)
    tuition = c1.selectbox("Biaya kuliah lancar/lunas?", ["Ya", "Tidak"])
    debtor = c2.selectbox("Berstatus debitur?", ["Tidak", "Ya"])
    scholarship = c3.selectbox("Penerima beasiswa?", ["Tidak", "Ya"])

    st.subheader("3. Hasil semester 1")
    c1, c2, c3 = st.columns(3)
    enrolled = c1.number_input("Unit mata kuliah diambil", min_value=0, max_value=30, value=6, step=1)
    approved = c2.number_input("Unit mata kuliah lulus", min_value=0, max_value=30, value=5, step=1)
    grade = c3.number_input("Nilai rata-rata (0-20)", min_value=0.0, max_value=20.0, value=12.0, step=0.1)

    submitted = st.form_submit_button("Prediksi risiko dropout", type="primary")

# ----------------------------------------------------------------- Hasil
if submitted:
    course_code = {v: k for k, v in COURSE_MAP.items()}[course_name]
    mode_code = {v: k for k, v in APPLICATION_MODE_MAP.items()}[mode_name]

    if approved > enrolled:
        st.warning("Unit lulus tidak boleh melebihi unit yang diambil. Periksa kembali isian.")
        st.stop()

    row = {
        "Course": course_code,
        "Application_mode": mode_code,
        "Tuition_fees_up_to_date": YES_NO[tuition],
        "Debtor": YES_NO[debtor],
        "Scholarship_holder": YES_NO[scholarship],
        "Gender": 1 if gender == "Laki-laki" else 0,
        "Displaced": YES_NO[displaced],
        "Daytime_evening_attendance": 1 if attendance == "Siang" else 0,
        "Age_at_enrollment": age,
        "Admission_grade": admission,
        "Previous_qualification_grade": prev_grade,
        "Curricular_units_1st_sem_enrolled": enrolled,
        "Curricular_units_1st_sem_approved": approved,
        "Curricular_units_1st_sem_grade": grade,
    }
    input_df = pd.DataFrame([row])[list(model.feature_names_in_)]   # nama & urutan = data latih
    proba = float(model.predict_proba(input_df)[0, 1])

    st.divider()
    st.subheader("Hasil prediksi")
    m1, m2 = st.columns([1, 2])
    m1.metric("Probabilitas dropout", f"{proba:.1%}")
    with m2:
        st.progress(min(proba, 1.0))
        if proba >= PRIORITY:
            st.error("🔴 **Risiko TINGGI** - prioritas utama untuk bimbingan akademik dan konseling finansial.")
        elif proba >= THRESHOLD:
            st.warning("🟠 **Risiko WASPADA** - ditandai model; jadwalkan pemantauan dan pendampingan.")
        else:
            st.success("🟢 **Risiko RENDAH** - lanjutkan pemantauan rutin.")
    st.caption(
        f"Tingkat risiko: Tinggi >= {PRIORITY:.2f}, Waspada {THRESHOLD:.2f} sampai < {PRIORITY:.2f}, "
        f"Rendah < {THRESHOLD:.2f}. Skor menunjukkan keterkaitan pola dengan dropout, bukan penyebab."
    )
    with st.expander("Lihat data yang dikirim ke model"):
        st.dataframe(input_df.T.rename(columns={0: "Nilai"}))
