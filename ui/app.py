"""Streamlit front end. Talks to the FastAPI service at API_URL."""
import os

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
TIMEOUT = 90  # Render's free plan sleeps; the first request can take ~60 s
MODEL_NAMES = {"logistic_regression": "Logistic Regression", "linear_svm": "Linear SVM", "naive_bayes": "Naive Bayes"}

st.set_page_config(page_title="Stack Overflow tag predictor")
st.title("Stack Overflow tag predictor")


def call(method: str, path: str, **kwargs):
    try:
        r = requests.request(method, f"{API_URL}{path}", timeout=TIMEOUT, **kwargs)
    except requests.RequestException as e:
        st.error(f"Cannot reach the API at {API_URL}: {e}")
        return None
    if not r.ok:
        try:
            detail = r.json()["detail"]
        except (ValueError, KeyError, TypeError):
            detail = r.text[:300]
        st.error(f"API error {r.status_code}: {detail}")
        return None
    return r.json()


model = st.selectbox("Model", MODEL_NAMES, format_func=MODEL_NAMES.get)
predict_tab, model_tab, upload_tab = st.tabs(["Predict", "Model", "Upload data"])

with predict_tab:
    title = st.text_input("Post title", max_chars=300, placeholder="How do I undo the last git commit?")
    count = st.slider("Number of tags", 1, 15, 3)
    threshold = st.slider("Minimum confidence", 0, 100, 10, step=5, format="%d%%")
    if title.strip():
        with st.spinner("Predicting (the first call may take up to a minute while the API wakes up)..."):
            res = call("POST", "/predict", json={"title": title, "model": model, "top_k": count,
                                                 "min_confidence": threshold / 100})
        if res and res["predictions"]:
            top = res["predictions"]
            st.subheader(f"Predicted tag: `{top[0]['tag']}`")
            st.dataframe(pd.DataFrame(top).assign(probability=lambda d: d.probability.map("{:.1%}".format)),
                         hide_index=True, width="stretch")
        elif res:
            st.info(f"No tag reaches {threshold}% confidence. Try lowering the threshold.")
        if res:
            st.caption(f"{MODEL_NAMES[model]}, version {res['model_version']}")

with model_tab:
    info = call("GET", "/models")
    if info:
        st.dataframe(pd.DataFrame([{"Model": MODEL_NAMES[n], "Accuracy": f"{m['accuracy']:.1%}",
                                    "Macro-F1": f"{m['macro_f1']:.3f}", "Version": m["version"],
                                    "Trained": m["trained_at"]} for n, m in info["models"].items()]),
                     hide_index=True, width="stretch")
        selected = info["models"][model]
        st.subheader(f"Per-tag scores: {MODEL_NAMES[model]}")
        st.write(f"Trained on {selected['n_train']} posts, tested on {selected['n_test']}.")
        per_class = pd.DataFrame(selected["per_class"]).T.rename(columns={"f1-score": "f1"})
        st.dataframe(per_class.sort_values("f1", ascending=False), width="stretch")

with upload_tab:
    st.write("Add a CSV of raw training data. All models are retrained on GitHub, and the new models go live "
             "once the repository owner merges the pull request the retrain opens.")
    st.warning("The file is committed to a public GitHub repository, so anyone can read it.")
    st.caption("Required columns: post_id, tag_name, tag_id, tag_position, title. CSV only, up to 10 MB.")
    password = st.text_input("Upload password", type="password")
    upload = st.file_uploader("CSV file", type="csv")
    if st.button("Upload and retrain", disabled=upload is None):
        with st.spinner("Checking and uploading..."):
            res = call("POST", "/datasets", data=upload.getvalue(),
                       headers={"Content-Type": "text/csv", "X-Upload-Password": password})
        if res:
            st.success(f"Uploaded {res['rows']} rows ({res['new_posts']} new posts) as `{res['file']}`. "
                       f"Retraining has started: [follow it on GitHub]({res['actions_url']}).")
