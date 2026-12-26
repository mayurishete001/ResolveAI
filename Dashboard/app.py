
import streamlit as st
import requests

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="ResolveAI | Customer Support",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

from history_db import (
    initialize_database,
    save_conversation,
    get_all_conversations,
    get_conversation_messages,
    get_analytics,
    get_daily_conversations,
    get_frequent_queries
)

# -----------------------------------
# DATABASE INITIALIZATION
# -----------------------------------

initialize_database()

API_URL = "http://127.0.0.1:8000"


# -----------------------------------
# LIVE STATUS FUNCTIONS
# -----------------------------------

def check_api_status():
    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=3
        )
        return response.status_code == 200

    except requests.RequestException:
        return False


def check_ollama_status():
    try:
        response = requests.get(
            "http://localhost:11434/api/tags",
            timeout=3
        )

        if response.status_code == 200:

            models = response.json().get("models", [])

            return any(
                model.get("name", "").startswith(
                    "qwen2.5:1.5b"
                )
                for model in models
            )

        return False

    except requests.RequestException:
        return False


# -----------------------------------
# SESSION STATE
# -----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# -----------------------------------
# CUSTOM CSS
# -----------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: #f8fafc;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263244;
}

[data-testid="stSidebar"] * {
    color: #f8fafc !important;
}

[data-testid="stSidebar"] .stCaption {
    color: #94a3b8 !important;
}

.main-title {
    font-size: 34px;
    font-weight: 700;
    color: #f8fafc;
}

.subtitle {
    color: #94a3b8;
    font-size: 15px;
}

.metric-card {
    background: #172337;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #263750;
}

.metric-label {
    color: #94a3b8;
    font-size: 14px;
}

.metric-value {
    color: #ffffff;
    font-size: 28px;
    font-weight: bold;
}

[data-testid="stChatMessage"] {
    background-color: #172337 !important;
    border: 1px solid #263750;
    border-radius: 14px;
    padding: 15px;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] div {
    color: #f8fafc !important;
}

[data-testid="stChatInput"] {
    background-color: #172337 !important;
    border: 1px solid #64748b !important;
    border-radius: 12px !important;
}

[data-testid="stChatInput"] textarea {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    background-color: #172337 !important;
    caret-color: #ffffff !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #cbd5e1 !important;
    -webkit-text-fill-color: #cbd5e1 !important;
    opacity: 1 !important;
}

.stButton button {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    background-color: #334155 !important;
    border: 1px solid #64748b !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
}

.stButton button p {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

.stButton button:hover {
    background-color: #475569 !important;
    border-color: #94a3b8 !important;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------

with st.sidebar:

    st.markdown("## 🤖 ResolveAI")

    st.caption("Intelligent Customer Support")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "AI Assistant",
            "Conversation History",
            "Analytics"
        ]
    )

    st.divider()

    st.markdown("### System Status")

    st.markdown("🟢 Dashboard Active")

    if check_api_status():
        st.markdown("🟢 API Connected")
    else:
        st.markdown("🔴 API Disconnected")

    if check_ollama_status():
        st.markdown("🟢 Ollama Model Ready")
    else:
        st.markdown("🔴 Ollama Model Unavailable")

    st.divider()

    st.caption("ResolveAI v1.0.0")


# ===================================
# PAGE 1: OVERVIEW
# ===================================

if page == "Overview":

    st.markdown(
        '<div class="main-title">Welcome to ResolveAI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Intelligent Customer Support Automation Platform'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.subheader("Platform Overview")

    analytics = get_analytics()

    total_queries = analytics["total_queries"]
    total_responses = analytics["total_responses"]
    total_conversations = analytics["total_conversations"]

    col1, col2, col3, col4 = st.columns(4)

    overview_metrics = [
        (col1, "Total Queries", total_queries),
        (col2, "AI Responses", total_responses),
        (col3, "Conversations", total_conversations),
        (col4, "System Status", "Active")
    ]

    for column, label, value in overview_metrics:

        with column:

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    st.markdown("### About ResolveAI")

    st.write(
        "ResolveAI is an intelligent customer support "
        "automation platform powered by NLP, semantic search, "
        "Retrieval-Augmented Generation and a local LLM."
    )


# ===================================
# PAGE 2: AI ASSISTANT
# ===================================

elif page == "AI Assistant":

    st.subheader("AI Customer Support Assistant")

    st.caption(
        "Ask anything related to customer support."
    )

    col1, col2 = st.columns([5, 1])

    with col1:
        st.caption(
            "Start a fresh customer support conversation."
        )

    with col2:

        if st.button("➕ New Chat"):

            if st.session_state.messages:

                save_conversation(
                    st.session_state.messages
                )

            st.session_state.messages = []

            st.rerun()

    # Display Previous Messages

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # Customer Input

    user_query = st.chat_input(
        "Type your question here..."
    )

    if user_query:

        st.session_state.messages.append({
            "role": "user",
            "content": user_query
        })

        with st.chat_message("user"):
            st.markdown(user_query)

        # FastAPI Request

        with st.chat_message("assistant"):

            with st.spinner("ResolveAI is thinking..."):

                try:

                    response = requests.post(
                        f"{API_URL}/query",
                        json={"query": user_query},
                        timeout=180
                    )

                    response.raise_for_status()

                    answer = response.json()[
                        "resolveai_response"
                    ]

                except requests.RequestException:

                    answer = (
                        "Sorry, ResolveAI is temporarily "
                        "unavailable. Please try again."
                    )

                st.markdown(answer)

        # Save Assistant Response

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })


# ===================================
# PAGE 3: CONVERSATION HISTORY
# ===================================

elif page == "Conversation History":

    st.subheader("Conversation History")

    st.caption(
        "Your permanently saved customer support conversations."
    )

    conversations = get_all_conversations()

    if conversations:

        for chat_id, title, created_at in conversations:

            with st.expander(f"💬 {title}"):

                st.caption(
                    f"Created: {created_at}"
                )

                messages = get_conversation_messages(
                    chat_id
                )

                for role, content in messages:

                    if role == "user":
                        st.markdown("**You:**")
                    else:
                        st.markdown("**ResolveAI:**")

                    st.write(content)

    else:

        st.info(
            "No previous conversations found. "
            "Start a new chat first!"
        )


# ===================================
# PAGE 4: ANALYTICS
# ===================================

elif page == "Analytics":

    st.subheader("Support Analytics")

    st.caption(
        "Statistics from your conversation database."
    )

    analytics = get_analytics()

    # Analytics Metric Cards

    col1, col2, col3 = st.columns(3)

    metrics = [
        (
            col1,
            "Total Conversations",
            analytics["total_conversations"]
        ),
        (
            col2,
            "Total Customer Queries",
            analytics["total_queries"]
        ),
        (
            col3,
            "AI Responses",
            analytics["total_responses"]
        )
    ]

    for column, label, value in metrics:

        with column:

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    # Daily Conversation Chart

    st.markdown("### Daily Conversation Activity")

    daily_data = get_daily_conversations()

    if not daily_data.empty:

        st.bar_chart(
            daily_data,
            x="Date",
            y="Conversations",
            use_container_width=True
        )

    else:

        st.info(
            "No conversation activity available yet."
        )

    st.divider()

    # Frequently Asked Queries

    st.markdown("### Frequently Asked Customer Queries")

    frequent_data = get_frequent_queries()

    if not frequent_data.empty:

        st.bar_chart(
            frequent_data,
            x="Customer Query",
            y="Frequency",
            horizontal=True
        )

    else:

        st.info(
            "No customer queries available yet."
        )

    st.divider()

    # Analytics Summary

    st.markdown("### Analytics Summary")

    st.write(
        f"Total conversations saved: "
        f"{analytics['total_conversations']}"
    )

    st.write(
        f"Customer queries received: "
        f"{analytics['total_queries']}"
    )

    st.write(
        f"AI responses generated: "
        f"{analytics['total_responses']}"
    )
