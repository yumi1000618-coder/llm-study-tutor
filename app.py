from openai import OpenAI
import streamlit as st

st.set_page_config(page_title="AI Study Tutor", page_icon="📚", layout="centered")
st.title("📚 AI Study Tutor")
st.caption("專注於觀念拆解、重點整理與隨堂練習的 LLM 網頁應用")

st.warning(
    "⚠️ 注意：AI 回覆可能包含錯誤，重要資訊請自行查證。"
    "請勿輸入密碼、住址、身分證字號或其他個人敏感資料。"
)

col1, col2 = st.columns(2)
difficulty = col1.selectbox("難度等級", ["Beginner", "Intermediate", "Advanced"])
fmt = col2.selectbox("回答格式", ["Bullet points", "Short paragraph"])

question = st.text_area("輸入你的問題", placeholder="例如：什麼是遞迴？用簡單例子說明", height=110)

if st.button("Ask", use_container_width=True):
    clean_q = question.strip()
    if not clean_q:
        st.warning("請先輸入問題再送出。")
    elif "GROQ_API_KEY" not in st.secrets:
        st.error("找不到 API 金鑰，請在 Streamlit Secrets 設定 GROQ_API_KEY。")
    else:
        system_instruction = (
            "You are AI Study Tutor. Focus only on study help, explanations, "
            "and practice questions. If a request is unrelated to studying, "
            "politely redirect back to study topics. "
            f"Target level: {difficulty}. Output format: {fmt}. "
            "Reply in Traditional Chinese unless the user asks in English."
        )
        try:
            with st.spinner("正在連線至 LLM 產生回覆..."):
                client = OpenAI(
                    api_key=st.secrets["GROQ_API_KEY"],
                    base_url="https://api.groq.com/openai/v1",
                )
                resp = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": clean_q},
                    ],
                    timeout=20,
                )
            answer = resp.choices[0].message.content
            st.markdown("### 回覆結果")
            st.write(answer)
        except Exception as e:
            st.error(
                f"連線或模型呼叫失敗（{type(e).__name__}）。"
                "請確認 API 金鑰、免費額度或網路狀態後再試一次。"
            )
