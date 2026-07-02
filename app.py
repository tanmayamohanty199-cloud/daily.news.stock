import streamlit as st
import yfinance as yf
import google.generativeai as genai
import datetime

# --- 1. SYSTEM CONFIGURATION & UI STYLING ---
st.set_page_config(page_title="Macro Intelligence Terminal", layout="wide", initial_sidebar_state="expanded")

# Dark mode aesthetics and terminal-style boxes
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #ffffff; }
    .good-news { background-color: #0d2a1d; color: #4cd964; padding: 6px 12px; border-radius: 4px; font-weight: bold; border: 1px solid #1db954; }
    .bad-news { background-color: #2d1215; color: #ff3b30; padding: 6px 12px; border-radius: 4px; font-weight: bold; border: 1px solid #ff453a; }
    .terminal-box { background-color: #1a1c23; padding: 15px; border-radius: 6px; border-left: 4px solid #007aff; margin-bottom: 12px; }
    </style>
""", unsafe_allow_html=True)

# --- 2. API KEY AUTHENTICATION ---
# Pulling the key securely from Streamlit Secrets
try:
    GEMINI_KEY = st.secrets["GOOGLE_API_KEY"]
    genai.configure(api_key=GEMINI_KEY)
except Exception as e:
    st.error("⚠️ Google API Key not found. Please add it to Streamlit Secrets.")

# --- 3. LIVE MARKET DATA (yfinance) ---
st.sidebar.title("📊 Live Market Data")
st.sidebar.write("Tracking raw macro indicators...")

try:
    # Pulling live data for Nifty, Crude Oil, and USD-INR
    nifty = yf.Ticker("^NSEI").history(period="1d")['Close'].iloc[-1]
    crude = yf.Ticker("BZ=F").history(period="1d")['Close'].iloc[-1]
    usd_inr = yf.Ticker("INR=X").history(period="1d")['Close'].iloc[-1]
    
    st.sidebar.metric("Nifty 50", f"{nifty:.2f}")
    st.sidebar.metric("Brent Crude Oil", f"${crude:.2f}")
    st.sidebar.metric("USD / INR", f"₹{usd_inr:.2f}")
except:
    st.sidebar.warning("Market data currently unavailable.")

# --- 4. THE GEMINI AI PIPELINE ---
st.title("🌐 Raw Macro Intelligence Terminal (Gemini Engine)")
st.write(f"**Date:** {datetime.date.today()} | **Status:** Gemini Core Online")

# User inputs raw news
news_input = st.text_area("Input Raw Global News, Macro Event, or Market Rumor:", placeholder="e.g., The US Federal Reserve announced a surprise interest rate hike today...")

if st.button("Run Gemini Analysis"):
    if news_input:
        with st.spinner("Gemini is analyzing macro impact..."):
            try:
                # Configuring the Gemini Model
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                # The strict Master Prompt for raw, terminal-style output
                system_prompt = f"""
                You are a macro-economic data synthesizer. Do not use conversational language. 
                Analyze this news event: "{news_input}"
                
                Output your analysis STRICTLY in this format:
                **1. The Catalyst:** [1 sentence on what happened]
                **2. The Global Impact:** [How it affects global markets, commodities, or currencies]
                **3. The Indian Market Impact:** [Exact sectors/indices affected and FII/DII flow predictions]
                **4. Sentiment:** [Write exactly GOOD NEWS or BAD NEWS based on the impact on Indian Equities]
                """
                
                response = model.generate_content(system_prompt)
                result_text = response.text
                
                # Display the analysis in a clean terminal box
                st.markdown('<div class="terminal-box">', unsafe_allow_html=True)
                st.markdown(result_text)
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Dynamic visual tag based on sentiment output
                if "GOOD NEWS" in result_text.upper():
                    st.markdown('<div class="good-news">🟢 OVERALL SENTIMENT: BULLISH / GOOD NEWS</div>', unsafe_allow_html=True)
                elif "BAD NEWS" in result_text.upper():
                    st.markdown('<div class="bad-news">🔴 OVERALL SENTIMENT: BEARISH / BAD NEWS</div>', unsafe_allow_html=True)
                    
            except Exception as e:
                st.error(f"Gemini processing failed: {e}")
    else:
        st.error("Please enter a news event to analyze.")
