import streamlit as st
import yfinance as yf
import google.generativeai as genai
import datetime

# --- 1. SYSTEM CONFIGURATION & UI STYLING ---
st.set_page_config(page_title="Macro Intelligence Terminal", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #ffffff; }
    .good-news { background-color: #0d2a1d; color: #4cd964; padding: 6px 12px; border-radius: 4px; font-weight: bold; border: 1px solid #1db954; }
    .bad-news { background-color: #2d1215; color: #ff3b30; padding: 6px 12px; border-radius: 4px; font-weight: bold; border: 1px solid #ff453a; }
    .terminal-box { background-color: #1a1c23; padding: 15px; border-radius: 6px; border-left: 4px solid #007aff; margin-bottom: 12px; }
    </style>
""", unsafe_allow_html=True)

# --- 2. GEMINI AUTHENTICATION ---
try:
    GEMINI_KEY = st.secrets["GOOGLE_API_KEY"]
    genai.configure(api_key=GEMINI_KEY)
except Exception as e:
    st.error("⚠️ Google API Key not found. Please add it to Streamlit Secrets.")

# --- 3. LIVE MARKET DATA ---
st.sidebar.title("📊 Live Market Data")
try:
    nifty = yf.Ticker("^NSEI").history(period="1d")['Close'].iloc[-1]
    crude = yf.Ticker("BZ=F").history(period="1d")['Close'].iloc[-1]
    st.sidebar.metric("Nifty 50", f"{nifty:.2f}")
    st.sidebar.metric("Brent Crude Oil", f"${crude:.2f}")
except:
    st.sidebar.warning("Market data unavailable.")

# --- 4. GEMINI-ONLY PIPELINE ---
st.title("🌐 Macro Intelligence Terminal (Gemini Pro)")
news_input = st.text_area("Input Raw Global News, Macro Event, or Market Rumor:", placeholder="e.g., The US Federal Reserve announced a surprise interest rate hike today...")

if st.button("Run Gemini Analysis"):
    if news_input:
        with st.spinner("Gemini Pro is synthesizing macro impact..."):
            try:
                model = genai.GenerativeModel('gemini-1.5-pro-latest')
                
                # Expert Persona Prompting: We make Gemini act like multiple experts in one response
                system_prompt = f"""
                You are a team of expert macro-economic analysts. Analyze the following news event: "{news_input}"
                Provide the analysis in these four specific sections:
                1. The Catalyst: A factual summary.
                2. Global Economic Impact: Analyze effects on oil, USD, and rates.
                3. Indian Market Impact: Detailed analysis for Nifty, Sectors, and FII flows.
                4. Final Verdict: Explicitly state "GOOD NEWS" or "BAD NEWS" for Indian equities.
                """
                
                response = model.generate_content(system_prompt)
                result_text = response.text
                
                st.markdown('<div class="terminal-box">', unsafe_allow_html=True)
                st.markdown(result_text)
                st.markdown('</div>', unsafe_allow_html=True)
                
                if "GOOD NEWS" in result_text.upper():
                    st.markdown('<div class="good-news">🟢 OVERALL SENTIMENT: BULLISH</div>', unsafe_allow_html=True)
                elif "BAD NEWS" in result_text.upper():
                    st.markdown('<div class="bad-news">🔴 OVERALL SENTIMENT: BEARISH</div>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Gemini processing failed: {e}")
