import streamlit as st

from chat_service import chat, get_ai_provider, is_ai_enabled
from data.faqs import COLLEGE_INFO, SUGGESTED_QUESTIONS

st.set_page_config(
    page_title="College FAQ Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; max-width: 920px; }
    .main-header h1 {
        font-size: 2rem;
        font-weight: 600;
        margin-bottom: 0.25rem;
    }
    .main-header p { color: #94a3b8; margin-top: 0; }
    .source-pill {
        display: inline-block;
        background: rgba(59, 130, 246, 0.15);
        color: #3b82f6;
        padding: 0.15rem 0.5rem;
        border-radius: 6px;
        font-size: 0.75rem;
        margin-right: 0.35rem;
        margin-top: 0.35rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    f"Hi! I'm the **{COLLEGE_INFO['name']}** FAQ assistant. "
                    "Ask me about admissions, tuition, housing, majors, financial aid, "
                    "or campus life."
                ),
                "sources": [],
                "mode": None,
            }
        ]


def render_sources(sources: list[dict], mode: str | None):
    if sources:
        pills = " ".join(
            f'<span class="source-pill">{s["category"]}</span>' for s in sources
        )
        st.markdown(f"**Based on:** {pills}", unsafe_allow_html=True)
    if mode:
        label = "Gen AI" if mode == "ai" else "FAQ match"
        st.caption(label)


def sidebar():
    with st.sidebar:
        st.markdown("## 🎓 College FAQ")
        st.markdown(f"**{COLLEGE_INFO['name']}**")
        st.caption(COLLEGE_INFO["tagline"])

        if is_ai_enabled():
            st.success(f"Gen AI active ({get_ai_provider()})")
        else:
            st.info("FAQ mode — add GROQ_API_KEY or groc_api_key to .env")

        st.divider()
        st.markdown("### Contact")
        contact = COLLEGE_INFO["contact"]
        st.markdown(f"📧 {contact['admissions']}")
        st.markdown(f"📞 {contact['phone']}")
        st.markdown(f"📍 {contact['address']}")

        st.divider()
        st.markdown("### Try asking")
        for question in SUGGESTED_QUESTIONS:
            if st.button(question, key=f"suggest_{question}", use_container_width=True):
                st.session_state.pending_question = question

        st.divider()
        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = [
                {
                    "role": "assistant",
                    "content": (
                        f"Hi! I'm the **{COLLEGE_INFO['name']}** FAQ assistant. "
                        "Ask me about admissions, tuition, housing, majors, financial aid, "
                        "or campus life."
                    ),
                    "sources": [],
                    "mode": None,
                }
            ]
            st.rerun()


def main():
    init_session_state()
    sidebar()

    st.markdown(
        f'<div class="main-header"><h1>{COLLEGE_INFO["name"]}</h1>'
        f'<p>{COLLEGE_INFO["tagline"]}</p></div>',
        unsafe_allow_html=True,
    )

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                render_sources(msg.get("sources", []), msg.get("mode"))

    prompt = st.session_state.pop("pending_question", None)
    if prompt is None:
        prompt = st.chat_input("Ask about admissions, tuition, housing…")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        history = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages[:-1]
        ]

        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                try:
                    result = chat(prompt, history)
                except ValueError as e:
                    st.error(str(e))
                    st.stop()

            st.markdown(result["answer"])
            render_sources(result.get("sources", []), result.get("mode"))

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": result["answer"],
                "sources": result.get("sources", []),
                "mode": result.get("mode"),
            }
        )
        st.rerun()


if __name__ == "__main__":
    main()
