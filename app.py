import os
from openai import OpenAI
import streamlit as st

MODEL_NAME = "llama-3.3-70b-versatile"
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

st.set_page_config(page_title="AI Study Tutor", page_icon="📚", layout="centered")
st.title("📚 AI Study Tutor")
st.caption("Study explanations, key takeaways, and practice questions powered by Groq.")

st.warning(
    "⚠️ AI responses can be inaccurate—verify important facts. "
    "Do not enter passwords, addresses, IDs, or other sensitive personal data."
)

col1, col2, col3 = st.columns(3)
difficulty = col1.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"])
fmt = col2.selectbox("Format", ["Bullet points", "Short paragraph", "Quiz + Answer"])
mode = col3.selectbox("Focus", ["Concept Explainer", "Summary", "Practice Drill"])

if "history" not in st.session_state:
    st.session_state.history = []

with st.form("tutor_form", clear_on_submit=False):
    question = st.text_area(
        "Your study question",
        placeholder="e.g., Explain recursion with a simple example",
        height=120,
    )
    submitted = st.form_submit_button("Ask", use_container_width=True)
    clear_clicked = st.form_submit_button("Clear History", use_container_width=True)

if clear_clicked:
    st.session_state.history = []
    st.rerun()

def get_api_key() -> str | None:
    try:
        if "GROQ_API_KEY" in st.secrets and st.secrets["GROQ_API_KEY"]:
            return str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        pass
    env_key = os.getenv("GROQ_API_KEY", "").strip()
    return env_key or None

if submitted:
    clean_q = question.strip()
    if not clean_q:
        st.warning("Please enter a question before submitting.")
    elif len(clean_q) > 2000:
        st.warning("Please keep your question under 2,000 characters.")
    else:
        api_key = get_api_key()
        if not api_key:
            st.error("Missing GROQ_API_KEY. Add it in Streamlit Cloud → Settings → Secrets.")
        else:
            system_instruction = (
                "You are AI Study Tutor. Only help with studying, concept explanations, "
                "summaries, and practice questions. If a prompt is off-topic, politely "
                "redirect back to studying. "
                f"Mode: {mode}. Level: {difficulty}. Output format: {fmt}. "
                "Match the user's language (Traditional Chinese if asked in Chinese)."
            )
            try:
                with st.spinner("Generating response..."):
                    client = OpenAI(api_key=api_key, base_url=GROQ_BASE_URL)
                    messages = [{"role": "system", "content": system_instruction}]
                    for turn in st.session_state.history[-4:]:
                        messages.append({"role": "user", "content": turn["question"]})
                        messages.append({"role": "assistant", "content": turn["answer"]})
                    messages.append({"role": "user", "content": clean_q})

                    response = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=messages,
                        temperature=0.4,
                        timeout=25,
                    )

                answer = (response.choices[0].message.content or "").strip()
                if not answer:
                    st.error("Received an empty response from the model. Try again.")
                else:
                    st.session_state.history.append(
                        {
                            "question": clean_q,
                            "answer": answer,
                            "meta": f"{mode} · {difficulty} · {fmt}",
                        }
                    )
            except Exception as exc:
                st.error(
                    f"Request failed ({type(exc).__name__}). Check your GROQ_API_KEY, "
                    "rate limits, or network connection and try again."
                )

if st.session_state.history:
    st.divider()
    st.subheader("Responses")
    for item in reversed(st.session_state.history):
        st.caption(item["meta"])
        st.markdown(f"**Q:** {item['question']}")
        st.markdown(item["answer"])
        st.divider()
