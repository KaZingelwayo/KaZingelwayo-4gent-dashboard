import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="4GENT", page_icon="🛡️", layout="wide")

st.markdown("""
<div style='
    background: linear-gradient(90deg, #0a4d2e 0%, #0a2a4a 50%, #1a4aff 100%);
    border: 2px solid #8aff00;
    border-radius: 18px;
    padding: 22px 12px;
    text-align: center;
    margin-bottom: 15px;
'>
    <h1 style='color:#8aff00; font-size:44px; line-height:1.05; margin:0; font-weight:800;'>
        💸 4GENT - THE DASHBOARD
    </h1>
    <p style='color:white; font-size:16px; margin-top:14px; margin-bottom:0;'>
        By KaZingelwayo | Built eRichmond | Fetch YOUR data
    </p>
    <p style='color:#8aff00; font-size:16px; margin-top:8px; margin-bottom:0; font-weight:600;'>
        Protect the R100, Grow the R100
    </p>
</div>
""", unsafe_allow_html=True)

# --- FIX HUGE FONT ---
st.markdown("""
<style>
    div[data-testid="stMetricValue"] {font-size: 20px !important;}
    div[data-testid="stMetricLabel"] {font-size: 13px !important;}
    h2 {font-size: 20px !important;}
    h3 {font-size: 18px !important;}
</style>
""", unsafe_allow_html=True)

# --- TIMEFRAME SELECTOR ---
mode = st.selectbox("🎯 Choose Your Battle:",
    ["⚡ SCALP (15m) - Quick In & Out",
     "📅 DAY TRADE (1h) - Trades Today",
     "🌊 SWING (Daily) - Hold a Few Days"])

if "SCALP" in mode:
    interval, period = "15m", "5d"
    rsi_buy, rsi_sell = 35, 65
    label = "SCALP MODE - Fast, Strict"
elif "DAY" in mode:
    interval, period = "1h", "1mo"
    rsi_buy, rsi_sell = 30, 70
    label = "DAY TRADE MODE"
else:
    interval, period = "1d", "6mo"
    rsi_buy, rsi_sell = 30, 70
    label = "SWING MODE - Patient"

asset = st.selectbox("Select Asset:", ["EUR/USD (Euro)", "BTC-USD (Bitcoin)", "XAU/USD (Gold)", "USD/ZAR (Dollar/Rand)", "GBP/USD (Pound)"])
symbols = {"EUR/USD (Euro)":"EURUSD=X", "BTC-USD (Bitcoin)":"BTC-USD", "XAU/USD (Gold)":"GC=F", "USD/ZAR (Dollar/Rand)":"USDZAR=X", "GBP/USD (Pound)":"GBPUSD=X"}
symbol = symbols[asset]

if st.button("🔍 SCAN NOW - Calculate My Risk", use_container_width=True):
    with st.spinner(f"Pulling real {interval} candles for {asset}..."):
        df = yf.download(symbol, period=period, interval=interval, progress=False)
        if df.empty:
            st.error("Market closed or no data. For Forex, try Mon-Fri. BTC works 24/7.")
        else:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            close = df['Close']
            # RSI
            delta = close.diff()
            gain = delta.where(delta>0, 0).rolling(14).mean()
            loss = -delta.where(delta<0, 0).rolling(14).mean()
            rs = gain / loss.replace(0, 0.0001)
            rsi = 100 - (100/(1+rs))
            curr_rsi = float(rsi.iloc[-1])
            price = float(close.iloc[-1])
            ma20 = float(close.rolling(20).mean().iloc[-1])
            ma50 = float(close.rolling(50).mean().iloc[-1]) if len(close)>50 else ma20
            # Volume
            vol = float(df['Volume'].iloc[-1]) if 'Volume' in df else 0
            avg_vol = float(df['Volume'].rolling(20).mean().iloc[-1]) if 'Volume' in df else 1
            vol_ok = vol > avg_vol

            score = 0
            reasons = []
            if price > ma20:
                score += 25
                reasons.append("✅ Price above MA20 - Uptrend")
            else:
                reasons.append("❌ Price below MA20 - Downtrend")
            if ma20 > ma50:
                score += 20
                reasons.append("✅ Short trend stronger than long trend")
            else:
                reasons.append("❌ Long trend still stronger")
            if curr_rsi < rsi_buy:
                score += 25
                reasons.append(f"✅ RSI {curr_rsi:.1f} - Oversold, good value")
            elif curr_rsi > rsi_sell:
                reasons.append(f"❌ RSI {curr_rsi:.1f} - Overbought, too expensive")
            else:
                score += 10
                reasons.append(f"⚠️ RSI {curr_rsi:.1f} - Neutral zone")
            if vol_ok:
                score += 15
                reasons.append("✅ Volume Strong - Real buyers")
            else:
                reasons.append("❌ Volume Low - Weak move")
            if "SCALP" in mode:
                # Scalp is stricter - need high score
                if score >= 70:
                    verdict, color = "✅ SCALP - GO", "green"
                elif score >= 50:
                    verdict, color = "⚠️ SCALP - RISKY, SMALL SIZE", "orange"
                else:
                    verdict, color = "🛑 WAIT - NO SCALP", "red"
            else:
                if score >= 70:
                    verdict, color = "✅ STRONG BUY", "green"
                elif score >= 50:
                    verdict, color = "⚠️ CAUTIOUS - SMALL SIZE", "orange"
                else:
                    verdict, color = "🛑 WAIT - NO TRADE", "red"

            col1, col2 = st.columns(2)
            col1.metric("Price", f"{price:,.2f}")
            col1.metric("4GENT Score", f"{score}/100")
            col2.metric("RSI (14)", f"{curr_rsi:.1f}")

            st.markdown(f"### <span style='color:{color}'>{verdict}</span>", unsafe_allow_html=True)
            for r in reasons:
                st.write(r)

            # --- HEIKEN-ASHI CHART ---
            ha_close = (df['Open'] + df['High'] + df['Low'] + df['Close']) / 4
            ha_open = [df['Open'].iloc[0]]
            for i in range(1, len(df)):
                ha_open.append((ha_open[-1] + ha_close.iloc[i-1]) / 2)
            ha_open = pd.Series(ha_open, index=df.index)
            ha_high = pd.concat([df['High'], ha_open, ha_close], axis=1).max(axis=1)
            ha_low = pd.concat([df['Low'], ha_open, ha_close], axis=1).min(axis=1)

            import plotly.graph_objects as go
            fig_ha = go.Figure(data=[go.Candlestick(
                x=df.index,
                open=ha_open, high=ha_high, low=ha_low, close=ha_close,
                increasing_line_color='#8aff00', decreasing_line_color='#ff2d2d'
            )])
            fig_ha.update_layout(title="Heiken-Ashi - Smooth Trend", height=350, template="plotly_dark", xaxis_rangeslider_visible=False)
            st.plotly_chart(fig_ha, use_container_width=True)

            st.markdown("---")
            st.markdown("**🛡️ RISK AGENT:**")
            if "WAIT" in verdict:
                st.write("Protect capital. Best trade is no trade.")
            else:
                st.write(f"Calculated risk in {mode}. Risk only what you can afford.")
            st.caption("4GENT - Richmond | Education | Not financial advice")
