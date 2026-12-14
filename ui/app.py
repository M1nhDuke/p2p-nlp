"""Streamlit front end. Talks to the FastAPI service at API_URL."""
import os

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
TIMEOUT = 90  # Render's free plan sleeps; the first request can take ~60 s

st.set_page_config(page_title="Stack Overflow tag predictor")
st.title("Stack Overflow tag predictor")


def call(method: str, path: str, **kwargs):
    try:
        r = requests.request(method, f"{API_URL}{path}", timeout=TIMEOUT, **kwargs)
    except requests.RequestException as e:
        st.error(f"Cannot reach the API at {API_URL}: {e}")
        return None
    if r.status_code == 422:
        st.warning("Enter a title of 1-300 characters.")
        return None
    if not r.ok:
        st.error(f"API error {r.status_code}: {r.text[:300]}")
        return None
    return r.json()


predict_tab, model_tab = st.tabs(["Predict", "Model"])

with predict_tab:
    with st.form("predict"):
        title = st.text_input("Post title", max_chars=300,
                              placeholder="How do I undo the last git commit?")
        submitted = st.form_submit_button("Predict tag")
    if submitted:
        with st.spinner("Predicting (the first call may take up to a minute while the API wakes up)..."):
            res = call("POST", "/predict", json={"title": title})
        if res:
            top = res["predictions"]
            st.subheader(f"Predicted tag: `{top[0]['tag']}`")
            st.dataframe(pd.DataFrame(top).assign(probability=lambda d: d.probability.map("{:.0%}".format)),
                         hide_index=True, width="stretch")
            st.caption(f"Model version {res['model_version']}")

with model_tab:
    if st.button("Load model info"):
        info = call("GET", "/model")
        if info:
            c1, c2, c3 = st.columns(3)
            c1.metric("Accuracy", f"{info['accuracy']:.1%}")
            c2.metric("Macro-F1", f"{info['macro_f1']:.3f}")
            c3.metric("Tags", len(info["labels"]))
            st.write(f"Version **{info['version']}**, trained {info['trained_at']} "
                     f"on {info['n_posts']} posts from {len(info['data_files'])} file(s).")
            per_class = pd.DataFrame(info["per_class"]).T.rename(columns={"f1-score": "f1"})
            st.dataframe(per_class.sort_values("f1", ascending=False), width="stretch")
