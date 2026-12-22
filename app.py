try:
    # setup code before client initialization (e.g., resolving `endpoint`)
    client = OpenAI(
        api_key=st.secrets["GEMINI_API_KEY"],
        base_url=endpoint,
    )
except Exception as e:
    st.error(f"Failed to initialize client: {e}")
    st.stop()
