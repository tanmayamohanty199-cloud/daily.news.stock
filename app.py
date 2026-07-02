import streamlit as st
import yfinance as yf
import google.generativeai as genai
from openai import OpenAI
import datetime

# --- 1. SYSTEM CONFIGURATION & UI STYLING ---
st.set_page_config(page_title="Macro Intelligence Terminal", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #ffffff; }
    .good-news { background-color: #0d2a1d; color: #4cd964; padding: 4px 8px; border-radius: 4px; font-weight: bold; border: 1px solid #1db954; }
    .bad-news { background-color: #2d1215; color: #ff3b30; padding: 4px 8px; border-radius: 4px; font-weight: bold; border: 1px solid #ff453a; }
    .terminal-box { background-color: #1a1c23; padding: 15px; border-radius: 6px; border-left: 4px solid #007aff; margin-bottom: 12px; }
    </style>
""", unsafe_allow_html=True)

# --- 2. API KEY AUTHENTICATION (PULLED FROM SECRETS) ---
# You must not hardcode these API keys directly into your app.py file. 
# Instead, paste them in the Streamlit Cloud Settings panel as environment variables.
try:
    OPENAI_KEY = st.secrets["OPENAI_API_KEY"]
    GEMINI_KEY = st.secrets["GOOGLE_API_KEY"]
    NVIDIA_KEY = st.secrets["NVIDIA_API_KEY"]
    
    # Initialize Clients
    genai.configure(api_key=GEMINI_KEY)
    openai_client = OpenAI(api_key=OPENAI_KEY)
    # NVIDIA Nemotron usually runs via an OpenAI-compatible endpoint format
    nvidia_client = OpenAI(api_key=NVIDIA_KEY, base_url="https://integrate.api.nvidia.com/v1")
    
except Exception as e:
    st.error("⚠️ API Keys not found. Please add them to Streamlit Secrets.")

# --- 3. LIVE MARKET DATA (yfinance) ---
st.sidebar.title("📊 Live Market Data")
st.sidebar.write("Tracking raw macro indicators...")

try:
    # Brent Crude Oil (BZ=F), USD-INR (INR=X), Nifty 50 (^NSEI)
    nifty = yf.Ticker("^NSEI").history(period="1d")['Close'].iloc[-1]
    crude = yf.Ticker("BZ=F").history(period="1d")['Close'].iloc[-1]
    usd_inr = yf.Ticker("INR=X").history(period="1d")['Close'].iloc[-1]
    
    st.sidebar.metric("Nifty 50", f"{nifty:.2f}")
    st.sidebar.metric("Brent Crude Oil", f"${crude:.2f}")
    st.sidebar.metric("USD / INR", f"₹{usd_inr:.2f}")
except:
    st.sidebar.warning("Market data currently unavailable.")

# --- 4. THE 3-ENGINE AI PIPELINE ---
st.title("🌐 Raw Macro Intelligence Terminal")
st.write(f"**Date:** {datetime.date.today()} | **Status:** 3-Engine MoE Online")

# User inputs raw news or a topic
news_input = st.text_area("Input Raw Global News, Macro Event, or Market Rumor:", placeholder="e.g., The US Federal Reserve announced a surprise interest rate hike today...")

if st.button("Run Multi-Agent Analysis"):
    if news_input:
        with st.spinner("Initiating AI Board of Directors..."):
            
            # AGENT 1: OPENAI (Fact Extractor & Sentiment)
            st.subheader("1. OpenAI (Fact & Sentiment Extraction)")
            try:
                # Reads the raw global news, strips away the media bias, and categorizes core facts.
                oai_response = openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a factual macro-economic synthesizer. Extract the core catalyst and assign a strict sentiment of GOOD NEWS or BAD NEWS for global equities. Do not use conversational language."},
                        {"role": "user", "content": news_input}
                    ]
                )
                facts = oai_response.choices[0].message.content
                st.info(facts)
            except Exception as e:
                st.error("OpenAI processing failed.")
                facts = news_input

            # AGENT 2: GEMINI (Indian Market Copilot)
            st.subheader("2. Google Gemini (Indian Market Impact)")
            try:
                # Calculates the direct cascading effect on the Indian stock market, Nifty, and FII flows.
                gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                g_prompt = f"Based on these facts: {facts}, what is the exact cascading effect on the Indian Stock Market today? Mention specific sectors (e.g., Auto, Banking) and FII/DII flow predictions. Keep it raw and terminal-style."
                gemini_response = gemini_model.generate_content(g_prompt)
                st.success(gemini_response.text)
            except Exception as e:
                st.error("Gemini processing failed.")

            # AGENT 3: NVIDIA NEMOTRON (Quant & Rumor Buster)
            st.subheader("3. NVIDIA Nemotron 3 Ultra (Rumor & Quant Check)")
            try:
                # Dedicated entirely to cross-referencing market rumors against actual logic/filings.
                nv_response = nvidia_client.chat.completions.create(
                    model="nvidia/nemotron-4-340b-instruct", # Use the exact NVIDIA model string
                    messages=[
                        {"role": "system", "content": "You are a quantitative market analyst and rumor buster. Analyze the following event and determine if it is a verifiable fact or a speculative rumor, and provide a 2-sentence historical quantitative context."},
                        {"role": "user", "content": news_input}
                    ]
                )
                st.warning(nv_response.choices[0].message.content)
            except Exception as e:
                st.error("NVIDIA processing failed. Ensure your base_url and model name are correct in the API call.")

    else:
        st.error("Please enter a news event to analyze.")
