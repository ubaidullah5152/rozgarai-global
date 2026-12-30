import streamlit as st

from rozgarai.agent import run_agent
from rozgarai.llm import PROVIDERS, LLMError, default_key, list_models
from rozgarai.storage import load_data

st.set_page_config(page_title="RozgarAI Agent", page_icon="🤖", layout="wide")
st.title("RozgarAI agent")
st.caption("Ask in English, Urdu or Roman Urdu. The agent can read your profile and CV, match jobs, plan learning and save jobs.")

provider = st.sidebar.selectbox("AI provider", list(PROVIDERS))
key = default_key(provider)
if PROVIDERS[provider]["env"]:
    key = st.sidebar.text_input("API key", value=key, type="password", key=f"key_{provider}")
    st.sidebar.warning("Your messages, profile and CV text are sent to this provider.")
if not key:
    st.info("Enter your API key in the sidebar to start.")
    st.stop()
try:
    models = list_models(provider, key)
except LLMError as exc:
    st.error(str(exc))
    st.stop()
if not models:
    st.error("No models found. For Ollama, pull a model that supports tools first.")
    st.stop()
model = st.sidebar.selectbox("Model (must support tool calling)", models)

history = st.session_state.setdefault("agent_history", [])
if st.sidebar.button("Clear chat"):
    history.clear()
for msg in history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("e.g. Mere liye internship dhoondo"):
    st.chat_message("user").markdown(prompt)
    history.append({"role": "user", "content": prompt})
    try:
        with st.spinner("Working..."):
            answer, used = run_agent(history, load_data(), provider, key, model)
    except LLMError as exc:
        history.pop()
        st.error(str(exc))
    else:
        history.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)
            if used:
                st.caption("Tools used: " + ", ".join(used))
