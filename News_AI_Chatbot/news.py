
# -*- coding: utf-8 -*-

import os
import time
import requests
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from newsapi import NewsApiClient

# ---------------------------------
# LOAD ENV
# ---------------------------------
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# ---------------------------------
# OPENAI CLIENT
# ---------------------------------
client = OpenAI(
    api_key=OPENAI_API_KEY
)

# ---------------------------------
# NEWS API
# ---------------------------------
newsapi = NewsApiClient(
    api_key=NEWS_API_KEY
)

# ---------------------------------
# PAGE CONFIG
# ---------------------------------
st.set_page_config(
    page_title="AI News Chatbot 📰",
    page_icon="📰",
    layout="wide"
)

# ---------------------------------
# CUSTOM CSS
# ---------------------------------
st.markdown("""
<style>

.stApp {
    background-color: #0f172a;
    color: white;
}

.title {
    text-align: center;
    font-size: 42px;
    font-weight: bold;
    color: white;
    margin-bottom: 10px;
}

.subtitle {
    text-align: center;
    color: #94a3b8;
    margin-bottom: 30px;
}

.user-msg {
    background-color: #2563eb;
    padding: 14px;
    border-radius: 14px;
    margin: 10px 0;
    color: white;
}

.bot-msg {
    background-color: #1e293b;
    padding: 14px;
    border-radius: 14px;
    margin: 10px 0;
    color: white;
}

.stButton button {
    width: 100%;
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    border: none;
    height: 45px;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------
# TITLE
# ---------------------------------
st.markdown(
    '<div class="title">📰 AI News Chatbot</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Ask anything about latest news</div>',
    unsafe_allow_html=True
)

# ---------------------------------
# SESSION STATE
# ---------------------------------
if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "👋 Hello! Ask me about the latest news around the world."
        }
    ]

# ---------------------------------
# SIDEBAR
# ---------------------------------
with st.sidebar:

    st.title("📰 News Assistant")

    if st.button("🆕 New Chat"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")

    country = st.selectbox(
        "Choose Country",
        [
            "in",
            "us",
            "gb",
            "au",
            "ca"
        ]
    )

    category = st.selectbox(
        "News Category",
        [
            "general",
            "business",
            "technology",
            "sports",
            "health",
            "science",
            "entertainment"
        ]
    )

# ---------------------------------
# GET LATEST NEWS
# ---------------------------------
def get_latest_news(query):

    try:

        articles = newsapi.get_everything(
            q=query,
            language='en',
            sort_by='publishedAt',
            page_size=10
        )

        news_text = ""

        for article in articles['articles']:

            title = article.get('title', '')
            description = article.get('description', '')
            source = article['source'].get('name', '')

            news_text += f"""

Title: {title}
Description: {description}
Source: {source}

"""

        return news_text

    except Exception as e:

        return f"Error fetching news: {str(e)}"

# ---------------------------------
# DISPLAY CHAT HISTORY
# ---------------------------------
for message in st.session_state.messages:

    if message["role"] == "user":

        st.markdown(
            f'<div class="user-msg">🧑 {message["content"]}</div>',
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f'<div class="bot-msg">🤖 {message["content"]}</div>',
            unsafe_allow_html=True
        )

# ---------------------------------
# CHAT INPUT
# ---------------------------------
user_input = st.chat_input(
    "💬 Ask about latest news..."
)

# ---------------------------------
# HANDLE USER QUESTION
# ---------------------------------
if user_input:

    # SAVE USER MESSAGE
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    st.markdown(
        f'<div class="user-msg">🧑 {user_input}</div>',
        unsafe_allow_html=True
    )

    with st.spinner("📰 Reading latest news..."):

        # FETCH NEWS
        news_context = get_latest_news(user_input)

        # SYSTEM PROMPT
        system_prompt = f"""
You are an intelligent AI News Assistant.

Use the latest news articles below to answer.

If news is unavailable,
say:
'I could not find enough recent news about that topic.'

Latest News:
{news_context}
"""

        # CREATE CHAT HISTORY
        api_messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        for msg in st.session_state.messages:

            api_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

        # AI RESPONSE
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=api_messages,
            temperature=0.5,
            max_tokens=1000
        )

        assistant_reply = response.choices[0].message.content

    # TYPING EFFECT
    placeholder = st.empty()

    full_response = ""

    for word in assistant_reply.split():

        full_response += word + " "

        placeholder.markdown(
            f'<div class="bot-msg">🤖 {full_response}</div>',
            unsafe_allow_html=True
        )

        time.sleep(0.03)

    # SAVE ASSISTANT RESPONSE
    st.session_state.messages.append({
        "role": "assistant",
        "content": assistant_reply
    })


