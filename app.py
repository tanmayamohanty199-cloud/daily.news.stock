import streamlit as st
import yfinance as yf
import google.generativeai as genai
import datetime

# --- SYSTEM CONFIGURATION & UI STYLING ---
st.set_page_config(page_title="Macro Intelligence Terminal", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #ffffff; }
    .terminal-box { background-color: #1a1c23; padding: 15px; border-radius: 6px; border-left: 4px solid #007aff; }
    </style>
""", unsafe_allow_html=True)

# --- AUTHENTICATION ---
try:
    # Ensure GOOGLE_API_KEY is in your Streamlit Secrets
    api_key = st.secrets["GOOGLE_API_KEY"]
    genai.configure(api_key=api_key)
    # Using 'gemini-1.5-pro' as the standard, stable model identifier
    model = genai.GenerativeModel('gemini-1.5-pro')
except Exception as e:
    st.error(f"Configuration Error: {e}")

# --- APP LAYOUT ---
st.title("🌐 Macro Intelligence Terminal (Gemini Pro)")

# Sidebar for Live Data
st.sidebar.title("📊 Live Market Data")
try:
    nifty = yf.Ticker("^NSEI").history(period="1d")['Close'].iloc[-1]
    st.sidebar.metric("Nifty 50", f"{nifty:.2f}")
except:
    st.sidebar.warning("Data load failed.")

# Main Interface
news_input = st.text_area("Input Global Macro News or Rumor:", placeholder="e.g., US Federal Reserve policy changes...")

if st.button("Run Gemini Analysis"):
    if not news_input:
        st.warning("Please enter news to analyze.")
    else:
        with st.spinner("Gemini Pro is processing..."):
            try:
                prompt = f"""
                Analyze this news: {news_input}. 
                Provide: 1. Catalyst, 2. Global Impact, 3. Indian Market Impact (Nifty/FII), 4. Sentiment (GOOD or BAD).
                """
                response = model.generate_content(prompt)
                
                st.markdown('<div class="terminal-box">', unsafe_allow_html=True)
                st.markdown(response.text)
                st.markdown('</div>', unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"SYSTEM ERROR: {e}")
                st.write("If you see an error, check if your Google API key is valid in Streamlit Secrets.")
