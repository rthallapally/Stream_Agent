# app.py
import streamlit as st
import requests
import time

st.set_page_config(page_title="LangGraph Streaming Chatbot")
st.markdown("## 💬 LangGraph Streaming Chatbot")

user_input = st.text_input("Ask something:", key="input")
send_btn = st.button("Send")

if send_btn and user_input:
    st.markdown("### 🧠 AI says:")
    output_area = st.empty()

    res = requests.post(
        "http://127.0.0.1:8000/chat",
        json={"message": user_input},
        stream=True,
    )

    buf = ""
    for chunk in res.iter_content(chunk_size=None):
        if not chunk:
            continue
        delta = chunk.decode("utf-8", errors="ignore")
        buf += delta
        output_area.markdown(buf + "▌")
        # purely for the typing vibe; optional
        time.sleep(0.005)

    # final paint without cursor
    output_area.markdown(buf)
