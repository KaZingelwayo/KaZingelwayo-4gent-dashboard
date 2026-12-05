# app.py - 4GENT v2 - KaZingelwayo Edition
import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="4GENT - KaZingelwayo Dashboard", page_icon="💸", layout="wide")

st.markdown("""
<style>
    .main { background-color: #F3F4F6; }
    .money-banner {
        background: linear-gradient(90deg, #14532D 0%, #1F2937 50%, #2563EB 100%);
        padding: 25px; border-radius: 15px; color: white;
        text-align: center; border: 2px solid #A3E635;
    }
    .money-banner h1 { color: #A3E635 !important; font-size: 38px; margin: 0; }
    .money-banner p { color: #E5E7EB; font-size: 15px; }
    .stButton > button {
        background-color: #A3E635 !important; color: #1F2937 !important;
        font-weight: bold !important; font-size: 18px !important;
        border-radius: 12px !important; border: none !important; width: 100%;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="money-banner">
    <h1>💸 4GENT - THE DASHBOARD</h1>
    <p>By KaZingelwayo Ndlovu | Built in Durban | Fetch your own data</p>
    <p style="color:#A3E635;">LIME • BLUE • GREY • MANDELA GREEN - Protect the R100, Grow the R100</p>
</div>
""", unsafe_allow_html=True)

st.write("")
symbol_map = {
    "💶 Euro / Dollar (Forex)": "EURUSD=X",
    "₿ Bitcoin (BTC)": "BTC-USD",
    "🥇 Gold": "GC=F",
    "🇿🇦 Dollar / Rand": "USDZAR=X",
    "🍎 Apple": "AAPL",
    "📈 S&P 500": "^GSPC",
}
choice = st.selectbox("Pick a market to scan:", list(symbol_map.keys()))
symbol = symbol_map[choice]

if st.button("🔍 SCAN NOW - 4GENT"):
    with st.spinner("Scout is fetching..."):
        df = yf.download(symbol, period="30d", interval="1h", progress=False, auto_adjust=True)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        df['RSI'] = 100 - (100 / (1 + (gain/loss)))
        df['MA20'] = df['Close'].rolling(20).mean()
        df['MA50'] = df['Close'].rolling(50).mean()
        df['Vol_Avg'] = df['Volume'].rolling(20).mean()
        last = df.iloc[-1]
        price = float(last['Close']); rsi = float(last['RSI'])
        ma20 = float(last['MA20']); ma50 = float(last['MA50'])
        score = 0; reasons = []
        if price > ma50: score += 30; reasons.append("✅ Price > MA50 Uptrend")
        else: reasons.append("❌ Price < MA50 Downtrend")
        if price > ma20: score += 20; reasons.append("✅ Price > MA20 Strength")
        else: reasons.append("❌ Price < MA20 Weak")
        if 40 < rsi < 70: score += 25; reasons.append(f"✅ RSI {rsi:.1f} Healthy")
        else: reasons.append(f"❌ RSI {rsi:.1f} Extreme")
        if float(last['Volume']) > float(last['Vol_Avg']): score += 25; reasons.append("✅ Volume High")
        else: reasons.append("❌ Volume Low")
        fig, ax = plt.subplots(2, 1, figsize=(10, 6))
        ax[0].plot(df.index, df['Close'], label='Price', color='#14532D', linewidth=2)
        ax[0].plot(df.index, df['MA20'], label='MA20', color='#2563EB', linestyle='--')
        ax[0].plot(df.index, df['MA50'], label='MA50', color='#A3E635', linestyle='--', linewidth=2)
        ax[0].set_title(f"{choice} - 4GENT Chart"); ax[0].legend(); ax[0].grid(True, alpha=0.3)
        ax[1].plot(df.index, df['RSI'], label='RSI', color='#2563EB', linewidth=2)
        ax[1].axhline(70, color='red', linestyle='--'); ax[1].axhline(30, color='#A3E635', linestyle='--', linewidth=2)
        ax[1].set_ylim(0, 100); ax[1].legend(); ax[1].grid(True, alpha=0.3)
        plt.tight_layout(); st.pyplot(fig)
        st.subheader(f"Score: {score}/100")
        for r in reasons: st.write(r)
        st.write(f"Price: {price:.2f} | MA20: {ma20:.2f} | MA50: {ma50:.2f} | RSI: {rsi:.1f}")
        if score >= 70 and price > ma50:
            st.success(f"🟢 BUY NOW - Score {score}")
            st.write(f"Stop Loss: {price*0.99:.4f} | Take Profit: {price*1.02:.4f} | Risk R100 to win R200")
        elif score >= 70 and price < ma50:
            st.error(f"🔴 SELL NOW - Score {score}")
        else:
            st.warning(f"⚪ WAIT - NO TRADE - Score {score}")
            st.write("Risk agent says: Protect capital. Best trade is no trade.")
else:
    st.info("👆 Pick a market, then press SCAN NOW.")

st.write("---")
st.caption("4GENT by KaZingelwayo Ndlovu | Data: Yahoo Finance | Education only, not financial advice")
