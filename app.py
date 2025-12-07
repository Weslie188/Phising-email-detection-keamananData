import streamlit as st
import pandas as pd
import pickle

# ==========================================================
# LOAD TF-IDF + CLEANER + LIGHTGBM MODEL
# ==========================================================
with open("tfidf.pkl", "rb") as f:
    tfidf = pickle.load(f)

def custom_clean(text_series):
    import re
    cleaned_list = []
    for text in text_series:
        text = str(text).lower()

        text = re.sub(r'http\S+|www\.\S+', 'url_token', text)
        text = re.sub(r'\d+', 'num_token', text)
        text = re.sub(r'\s+', ' ', text).strip()

        cleaned_list.append(text)
    return cleaned_list
with open("cleaner.pkl", "rb") as f:
    cleaner = pickle.load(f)   # bisa FunctionTransformer atau custom preprocess

with open("lgb_model.pkl", "rb") as f:
    lgb_model = pickle.load(f)

QUARANTINE_FILE = "quarantine.csv"

# ==========================================================
# SIMPAN EMAIL KE QUARANTINE
# ==========================================================
def save_to_quarantine(email_text, score):
    new_row = pd.DataFrame([{
        "email_text": email_text,
        "phishing_score": score
    }])
    
    try:
        old = pd.read_csv(QUARANTINE_FILE)
        df = pd.concat([old, new_row], ignore_index=True)
    except:
        df = new_row

    df.to_csv(QUARANTINE_FILE, index=False)


# ==========================================================
# STREAMLIT UI
# ==========================================================
st.title("Email Phishing Detection – LightGBM (Quarantine System)")
st.write("Simulasi Quarantine Email menggunakan model LightGBM + TF-IDF")

email_input = st.text_area("Masukkan teks email untuk dianalisis:", height=250)

if st.button("Deteksi Email"):
    if email_input.strip() == "":
        st.warning("Masukkan teks email terlebih dahulu.")
    else:
        # ==== PREPROCESS ====
        cleaned = cleaner.transform([email_input])
        vector = tfidf.transform(cleaned)

        # ==== PREDICT ====
        score = float(lgb_model.predict(vector)[0])
        label = "PHISHING" if score >= 0.5 else "AMAN"

        st.subheader("Hasil Deteksi")
        st.write(f"Probabilitas Phishing: **{score:.4f}**")
        st.write(f"Prediksi model: **{label}**")

        # ==== QUARANTINE DECISION ====
        if score >= 0.80:
            st.error("🚨 Email berbahaya! Email telah DIKARANTINA.")
            save_to_quarantine(email_input, score)
        elif score >= 0.50:
            st.warning("⚠️ Email mencurigakan (Alert). Perlu kehati-hatian.")
        else:
            st.success("✔️ Email aman.")

st.write("----")
st.subheader("📬 Folder Quarantine")

if st.button("Lihat Email yang Dikarantina"):
    try:
        df = pd.read_csv(QUARANTINE_FILE)
        st.dataframe(df)
    except:
        st.info("Belum ada email yang dikarantina.")
