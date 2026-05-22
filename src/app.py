# app.py
# Streamlit Chat Interface for the BI Chatbot
# Run with: streamlit run src/app.py

import streamlit as st
import sys
import os
import pandas as pd
import time

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chatbot import BIChatbot

# ── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title = "BI Chatbot — Olist Analytics",
    page_icon  = "🤖",
    layout     = "wide",
    initial_sidebar_state = "expanded"
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #0f1117;
    }

    /* Chat message styling */
    .user-message {
        background: #1e2130;
        border-left: 3px solid #6C5CE7;
        padding: 12px 16px;
        border-radius: 8px;
        margin: 8px 0;
        color: #ffffff;
    }

    .bot-message {
        background: #1a1f2e;
        border-left: 3px solid #00B894;
        padding: 12px 16px;
        border-radius: 8px;
        margin: 8px 0;
        color: #e0e0e0;
    }

    /* Route badge */
    .route-sql {
        background: #6C5CE7;
        color: white;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 500;
    }

    .route-rag {
        background: #00B894;
        color: white;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 500;
    }

    /* SQL code block */
    .sql-block {
        background: #252b3b;
        border: 1px solid #3d4566;
        padding: 10px 14px;
        border-radius: 6px;
        font-family: monospace;
        font-size: 12px;
        color: #81a1c1;
        margin: 8px 0;
    }

    /* Sidebar styling */
    .stat-card {
        background: #1e2130;
        border-radius: 8px;
        padding: 12px;
        margin: 6px 0;
        text-align: center;
    }

    /* Header */
    .main-header {
        background: linear-gradient(135deg, #1a1f2e, #252b3b);
        padding: 20px;
        border-radius: 10px;
        border-bottom: 2px solid #6C5CE7;
        margin-bottom: 20px;
    }

    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer    {visibility: hidden;}
    header    {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ── Initialize Session State ──────────────────────────────────
# Session state persists across reruns
# Like memory for the Streamlit app

if 'chatbot' not in st.session_state:
    st.session_state.chatbot = BIChatbot()

if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'total_queries' not in st.session_state:
    st.session_state.total_queries = 0

if 'sql_count' not in st.session_state:
    st.session_state.sql_count = 0

if 'rag_count' not in st.session_state:
    st.session_state.rag_count = 0


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🤖 BI Chatbot")
    st.markdown("*Olist E-Commerce Analytics*")
    st.divider()

    # Stats
    st.markdown("### 📊 Session Stats")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total", st.session_state.total_queries)
    with col2:
        st.metric("SQL", st.session_state.sql_count)
    with col3:
        st.metric("RAG", st.session_state.rag_count)

    st.divider()

    # How it works
    st.markdown("### ⚙️ How It Works")
    st.markdown("""
    <div style='font-size:13px; color:#b2bec3'>
    🔵 <b>SQL queries</b> → structured data<br>
    Numbers, revenue, rankings, trends<br><br>
    🟢 <b>RAG queries</b> → customer reviews<br>
    Opinions, complaints, feedback
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Example questions
    st.markdown("### 💡 Try These")

    sql_examples = [
        "What is the total revenue?",
        "Top 5 product categories?",
        "Average delivery time?",
        "Which state has most orders?",
        "Monthly revenue trend?"
    ]

    rag_examples = [
        "What do customers complain about?",
        "What do customers love most?",
        "How is the delivery experience?",
        "What do people say about product quality?"
    ]

    st.markdown("**📊 Data Questions:**")
    for q in sql_examples:
        if st.button(q, key=f"sql_{q}", use_container_width=True):
            st.session_state.pending_question = q

    st.markdown("**💬 Review Questions:**")
    for q in rag_examples:
        if st.button(q, key=f"rag_{q}", use_container_width=True):
            st.session_state.pending_question = q

    st.divider()

    # Clear chat
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chatbot.clear_history()
        st.session_state.total_queries = 0
        st.session_state.sql_count     = 0
        st.session_state.rag_count     = 0
        st.rerun()


# ── Main Content ──────────────────────────────────────────────

# Header
st.markdown("""
<div class='main-header'>
    <h2 style='color:#ffffff; margin:0'>
        🤖 Business Intelligence Chatbot
    </h2>
    <p style='color:#b2bec3; margin:4px 0 0 0; font-size:14px'>
        Ask anything about Olist e-commerce data —
        powered by XGBoost insights, SQL analytics,
        and customer review analysis via Groq Llama 3
    </p>
</div>
""", unsafe_allow_html=True)


# ── Display Chat History ──────────────────────────────────────
chat_container = st.container()

with chat_container:
    if not st.session_state.messages:
        # Welcome message
        st.markdown("""
        <div class='bot-message'>
            <b>👋 Welcome to the Olist BI Chatbot!</b><br><br>
            I can answer two types of questions:<br>
            • <span class='route-sql'>SQL</span>
              Questions about numbers, revenue, rankings,
              delivery times, trends<br>
            • <span class='route-rag'>RAG</span>
              Questions about customer opinions, reviews,
              complaints, and feedback<br><br>
            Try clicking an example question on the left,
            or type your own below!
        </div>
        """, unsafe_allow_html=True)

    else:
        for msg in st.session_state.messages:
            if msg['role'] == 'user':
                st.markdown(f"""
                <div class='user-message'>
                    <b>You:</b> {msg['content']}
                </div>
                """, unsafe_allow_html=True)

            else:
                route = msg.get('route', '')
                badge = (
                    f"<span class='route-sql'>SQL</span>"
                    if route == 'SQL'
                    else f"<span class='route-rag'>RAG</span>"
                )

                st.markdown(f"""
                <div class='bot-message'>
                    <b>🤖 Bot</b> {badge}<br><br>
                    {msg['content']}
                </div>
                """, unsafe_allow_html=True)

                # Show SQL query if available
                if msg.get('sql'):
                    with st.expander("🔍 View SQL Query"):
                        st.code(msg['sql'], language='sql')

                # Show data table if available
                if msg.get('data') and len(msg['data']) > 0:
                    with st.expander(
                        f"📊 View Data ({len(msg['data'])} rows)"
                    ):
                        st.dataframe(
                            pd.DataFrame(msg['data']),
                            use_container_width=True
                        )

                # Show sentiment if RAG
                if msg.get('sentiment'):
                    sent = msg['sentiment']
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("😊 Positive",
                                  sent.get('positive', 0))
                    with col2:
                        st.metric("😐 Neutral",
                                  sent.get('neutral', 0))
                    with col3:
                        st.metric("😞 Negative",
                                  sent.get('negative', 0))


# ── Process Pending Question (from sidebar buttons) ───────────
if 'pending_question' in st.session_state:
    question = st.session_state.pending_question
    del st.session_state.pending_question

    # Add user message
    st.session_state.messages.append({
        'role'   : 'user',
        'content': question
    })

    # Get answer
    with st.spinner("🤔 Thinking..."):
        result = st.session_state.chatbot.chat(question)

    # Update stats
    st.session_state.total_queries += 1
    if result['route'] == 'SQL':
        st.session_state.sql_count += 1
    else:
        st.session_state.rag_count += 1

    # Add bot message
    bot_msg = {
        'role'   : 'assistant',
        'content': result['answer'],
        'route'  : result['route']
    }

    if result['route'] == 'SQL':
        bot_msg['sql']  = result.get('sql', '')
        bot_msg['data'] = result.get('data', [])
    else:
        bot_msg['sentiment'] = result.get(
            'sentiment_breakdown', {}
        )

    st.session_state.messages.append(bot_msg)
    st.rerun()


# ── Chat Input ────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)

with st.form(key='chat_form', clear_on_submit=True):
    col1, col2 = st.columns([6, 1])

    with col1:
        user_input = st.text_input(
            label       = "Ask a question",
            placeholder = "e.g. What are the top 5 product categories by revenue?",
            label_visibility = "collapsed"
        )
    with col2:
        submit = st.form_submit_button(
            "Send 🚀",
            use_container_width=True
        )

if submit and user_input.strip():
    # Add user message
    st.session_state.messages.append({
        'role'   : 'user',
        'content': user_input
    })

    # Get answer with spinner
    with st.spinner("🤔 Analyzing your question..."):
        result = st.session_state.chatbot.chat(user_input)

    # Update stats
    st.session_state.total_queries += 1
    if result['route'] == 'SQL':
        st.session_state.sql_count += 1
    else:
        st.session_state.rag_count += 1

    # Build bot message
    bot_msg = {
        'role'   : 'assistant',
        'content': result['answer'],
        'route'  : result['route']
    }

    if result['route'] == 'SQL':
        bot_msg['sql']  = result.get('sql', '')
        bot_msg['data'] = result.get('data', [])
    else:
        bot_msg['sentiment'] = result.get(
            'sentiment_breakdown', {}
        )

    st.session_state.messages.append(bot_msg)
    st.rerun()

elif submit and not user_input.strip():
    st.warning("Please type a question first!")