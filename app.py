import os

import streamlit as st

from rag import load_knowledge, respond

st.set_page_config(page_title="دستیار پشتیبانی مشترکان", page_icon="📶")
st.html("""
<style>
[data-testid="stMainBlockContainer"] {max-width: 780px; padding-top: 3rem;}
[data-testid="stMain"], [data-testid="stSidebar"] {direction: rtl; text-align: right;}
[data-testid="stChatInput"] textarea {direction: rtl;}
</style>
""")


@st.cache_data
def documents():
    return load_knowledge()


def render_message(message):
    with st.chat_message(message["role"]):
        st.text(message["text"])
        if message.get("mode") == "fallback":
            st.caption("سرویس مدل در دسترس نبود. پاسخ از متن پایگاه دانش نمایش داده شد.")
        if message.get("sources"):
            with st.expander("منابع پاسخ"):
                for source in message["sources"]:
                    st.text(f"{source['title']} · {source['id']}\n{source['text']}")


st.title("دستیار پشتیبانی مشترکان")
st.caption("بسته‌های اینترنت، خدمات و تعرفه‌ها · همه اطلاعات و قیمت‌ها آزمایشی‌اند.")

if "history" not in st.session_state:
    st.session_state.history = []

key = os.getenv("TELECOM_LLM_API_KEY", "")
model = os.getenv("TELECOM_LLM_MODEL", "")
base_url = os.getenv("TELECOM_LLM_BASE_URL", "")
with st.sidebar:
    st.header("شیوه پاسخ‌گویی")
    use_llm = st.toggle("استفاده از مدل زبانی", value=False,
                        disabled=not all((key, model, base_url)))
    if not all((key, model, base_url)):
        st.caption("حالت محلی فعال است. تنظیمات اتصال مدل در README آمده است.")
    elif use_llm:
        st.caption("سؤال و متن منابع مرتبط برای ارائه‌دهنده مدل ارسال می‌شود.")
    if st.button("پاک کردن گفتگو"):
        st.session_state.history = []

examples = ("بسته ماهانه ۱۰ گیگ چند تومنه؟", "چقدر اینترنت مونده؟", "تعرفه تماس داخلی چقدره؟")
question = None
if not st.session_state.history:
    for example in examples:
        if st.button(example):
            question = example

for message in st.session_state.history:
    render_message(message)

typed = st.chat_input("سؤال خود را بنویسید", max_chars=500)
question = (typed or question or "").strip()
if question:
    message = {"role": "user", "text": question}
    st.session_state.history.append(message)
    render_message(message)
    with st.spinner("در حال جست‌وجو در پایگاه دانش…"):
        answer, sources, mode = respond(
            question, documents(), key=key if use_llm else "", model=model, base_url=base_url
        )
    message = {"role": "assistant", "text": answer, "sources": sources, "mode": mode}
    st.session_state.history.append(message)
    st.rerun()
