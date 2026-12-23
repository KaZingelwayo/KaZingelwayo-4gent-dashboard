import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pytz

st.set_page_config(page_title="4GENT V2 BINARY", page_icon="🛡️", layout="wide")

# --- SAME COLOUR SCHEME - DO NOT CHANGE ---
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
        💸 4GENT - THE DASHBOARD v2 BINARY
    </h1>
    <p style='color:white; font-size:16px; margin-top:14px; margin-bottom:0;'>
        By KaZingelwayo | Built eRichmond | Fetch YOUR data | For IQ Option
    </p>
    <p style='color:#8aff00; font-size:16px; margin-top:8px; margin-bottom:0; font-weight:600;'>
        Protect the R100, Grow the R100
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<style>
    div[data-testid="stMetricValue"] {font-size: 20px !important;}
    div[data-testid="stMetricLabel"] {font-size: 13px !important;}
    h2 {font-size: 20px !important;}
    h3 {font-size: 18px !important;}
    .agent-box {border: 1px solid #8aff00; border-radius: 12px; padding: 12px; background: #0a2a4a; margin-bottom: 10px;}
    .call-box {background: #0a4d2e; border: 2px solid #8aff00; border-radius: 14px; padding: 16px; text-align: center;}
    .put-box {background: #3a0a0a; border: 2px solid #ff2d2d; border-radius: 14px; padding: 16px; text-align: center;}
    .wait-box {background: #2a2a0a; border: 2px solid #ffaa00; border-radius: 14px; padding: 16px; text-align: center;}
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE FOR TRADE JOURNAL ---
if "journal" not in st.session_state:
    st.session_state.journal = []
if "balance" not in st.session_state:
    st.session_state.balance = 100.0

# --- CONTROLS ---
col_top1, col_top2, col_top3 = st.columns(3)
with col_top1:
    mode = st.selectbox("🎯 Choose Your Battle:",
        ["⚡ TURBO (1m) - 1 Min Expiry",
         "⚡ QUICK (1m) - 2 Min Expiry",
         "🎯 BINARY (5m) - 5 Min Expiry"])
with col_top2:
    asset = st.selectbox("Select Asset:", ["EUR/USD (Euro)", "GBP/USD (Pound)", "USD/ZAR (Dollar/Rand)", "XAU/USD (Gold)", "BTC-USD (Bitcoin)", "EUR/GBP", "USD/JPY"])
with col_top3:
    payout = st.slider("IQ Option Payout % (check your screen)", 60, 95, 82)

symbols = {
    "EUR/USD (Euro)":"EURUSD=X", "GBP/USD (Pound)":"GBPUSD=X",
    "USD/ZAR (Dollar/Rand)":"USDZAR=X", "XAU/USD (Gold)":"GC=F",
    "BTC-USD (Bitcoin)":"BTC-USD", "EUR/GBP":"EURGBP=X", "USD/JPY":"USDJPY=X"
}
symbol = symbols[asset]

# Map mode -> interval / expiry
if "TURBO" in mode:
    interval, period, expiry_min = "1m", "1d", 1
elif "QUICK" in mode:
    interval, period, expiry_min = "1m", "1d", 2
else:
    interval, period, expiry_min = "5m", "5d", 5

col_a, col_b, col_c = st.columns(3)
with col_a:
    stake = st.number_input("💰 Stake per trade (R)", min_value=5.0, max_value=100.0, value=10.0, step=5.0)
with col_b:
    max_trades = st.number_input("🛑 Max trades this session", min_value=1, max_value=20, value=5)
with col_c:
    st.write(f"**Break-even win rate at {payout}% payout:**")
    breakeven = 100 / (100 + payout) * 100
    st.write(f"### {breakeven:.1f}% - You MUST win more than this")

st.warning("⚠️ IQ Option price ≠ Yahoo price. Only trade REAL market hours. NEVER trade OTC Gold / Forex on weekends. Always confirm price on IQ Option matches dashboard before you click.")

if st.button("🔍 SCAN NOW - Binary Signal", use_container_width=True):
    with st.spinner(f"Pulling real {interval} candles for {asset}..."):
        df = yf.download(symbol, period=period, interval=interval, progress=False, auto_adjust=False)
        if df.empty:
            st.error("Market closed or no data. Forex Mon-Fri. BTC works 24/7. Try again in market hours.")
        else:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            df = df.dropna()
            close = df['Close']
            open_p = df['Open']
            high = df['High']
            low = df['Low']
            vol = df['Volume'] if 'Volume' in df else pd.Series(0, index=df.index)

            price = float(close.iloc[-1])
            prev_close = float(close.iloc[-2])

            # --- INDICATORS ---
            # RSI
            delta = close.diff()
            gain = delta.where(delta > 0, 0).rolling(14).mean()
            loss = -delta.where(delta < 0, 0).rolling(14).mean()
            rs = gain / loss.replace(0, 0.0001)
            rsi = 100 - (100 / (1 + rs))
            curr_rsi = float(rsi.iloc[-1])

            # MACD
            ema12 = close.ewm(span=12).mean()
            ema26 = close.ewm(span=26).mean()
            macd = ema12 - ema26
            macd_sig = macd.ewm(span=9).mean()
            macd_val = float(macd.iloc[-1])
            macd_sig_val = float(macd_sig.iloc[-1])

            # Stochastic
            low14 = low.rolling(14).min()
            high14 = high.rolling(14).max()
            stoch = 100 * (close - low14) / (high14 - low14).replace(0, 0.0001)
            curr_stoch = float(stoch.iloc[-1])

            # MAs
            ma9 = float(close.rolling(9).mean().iloc[-1])
            ma20 = float(close.rolling(20).mean().iloc[-1])
            ma50 = float(close.rolling(50).mean().iloc[-1]) if len(close) > 50 else ma20

            # Bollinger
            bb_mid = close.rolling(20).mean()
            bb_std = close.rolling(20).std()
            bb_up = float((bb_mid + 2*bb_std).iloc[-1])
            bb_low = float((bb_mid - 2*bb_std).iloc[-1])

            # ATR for volatility filter
            tr = pd.concat([high-low, (high-close.shift()).abs(), (low-close.shift()).abs()], axis=1).max(axis=1)
            atr = float(tr.rolling(14).mean().iloc[-1])
            atr_pct = (atr / price) * 100

            # Volume
            vol_now = float(vol.iloc[-1]) if len(vol) > 0 else 0
            vol_avg = float(vol.rolling(20).mean().iloc[-1]) if len(vol) > 20 else 1
            vol_ok = vol_now > vol_avg
            vol_ratio = vol_now / vol_avg if vol_avg else 0

            # Last 3 candles direction
            last_3_up = sum(1 for i in range(1,4) if float(close.iloc[-i]) > float(open_p.iloc[-i]))

            # --- EXPIRY + CANDLE COUNTDOWN ---
            sa_tz = pytz.timezone("Africa/Johannesburg")
            now_sa = datetime.now(sa_tz)
            # Next candle close
            if interval == "1m":
                next_close = (now_sa + timedelta(minutes=1)).replace(second=0, microsecond=0)
            else:
                mins_to_next = 5 - (now_sa.minute % 5)
                next_close = (now_sa + timedelta(minutes=mins_to_next)).replace(second=0, microsecond=0)
            secs_to_close = (next_close - now_sa).seconds
            expiry_time = (now_sa + timedelta(minutes=expiry_min)).strftime("%H:%M:%S")

            st.markdown(f"### ⏰ SA Time: {now_sa.strftime('%H:%M:%S')} | Candle closes in: {secs_to_close}s | Signal expires: {expiry_time} ({expiry_min}m)")
            if secs_to_close < 15:
                st.error("🛑 TOO LATE - Candle closing in <15s. WAIT for next candle. Do NOT enter now.")

            # ========== 4GENT AGENTS ==========
            call_score = 0
            put_score = 0
            scout_reasons = []
            analyst_reasons = []
            risk_reasons = []

            # --- 1. SCOUT - Trend + Momentum + Volume (max 30) ---
            if price > ma9 > ma20:
                call_score += 15
                scout_reasons.append("✅ SCOUT: Price > MA9 > MA20 - Strong uptrend")
            elif price < ma9 < ma20:
                put_score += 15
                scout_reasons.append("🔴 SCOUT: Price < MA9 < MA20 - Strong downtrend")
            else:
                scout_reasons.append("⚠️ SCOUT: MAs mixed - No clear trend")

            if ma20 > ma50:
                call_score += 5
                scout_reasons.append("✅ SCOUT: MA20 > MA50 - Higher TF up")
            else:
                put_score += 5
                scout_reasons.append("🔴 SCOUT: MA20 < MA50 - Higher TF down")

            if last_3_up >= 2:
                call_score += 5
                scout_reasons.append(f"✅ SCOUT: {last_3_up}/3 last candles UP")
            else:
                put_score += 5
                scout_reasons.append(f"🔴 SCOUT: {3-last_3_up}/3 last candles DOWN")

            if vol_ok:
                if call_score >= put_score:
                    call_score += 5
                else:
                    put_score += 5
                scout_reasons.append(f"✅ SCOUT: Volume Strong ({vol_ratio:.1f}x avg) - Real move")
            else:
                scout_reasons.append(f"❌ SCOUT: Volume Weak ({vol_ratio:.1f}x) - Fake move possible")

            # --- 2. ANALYST - RSI + MACD + Stochastic + Bollinger (max 35) ---
            if curr_rsi < 35:
                call_score += 15
                analyst_reasons.append(f"✅ ANALYST: RSI {curr_rsi:.1f} Oversold - CALL value")
            elif curr_rsi > 65:
                put_score += 15
                analyst_reasons.append(f"🔴 ANALYST: RSI {curr_rsi:.1f} Overbought - PUT value")
            elif 40 <= curr_rsi <= 60:
                analyst_reasons.append(f"⚠️ ANALYST: RSI {curr_rsi:.1f} Neutral - No edge")
            else:
                # RSI 35-40 favours CALL a bit, 60-65 favours PUT a bit
                if curr_rsi < 50:
                    call_score += 5
                    analyst_reasons.append(f"✅ ANALYST: RSI {curr_rsi:.1f} Slightly low - Lean CALL")
                else:
                    put_score += 5
                    analyst_reasons.append(f"🔴 ANALYST: RSI {curr_rsi:.1f} Slightly high - Lean PUT")

            if macd_val > macd_sig_val:
                call_score += 10
                analyst_reasons.append("✅ ANALYST: MACD above Signal - Momentum UP")
            else:
                put_score += 10
                analyst_reasons.append("🔴 ANALYST: MACD below Signal - Momentum DOWN")

            if curr_stoch < 20:
                call_score += 5
                analyst_reasons.append(f"✅ ANALYST: Stochastic {curr_stoch:.1f} Oversold")
            elif curr_stoch > 80:
                put_score += 5
                analyst_reasons.append(f"🔴 ANALYST: Stochastic {curr_stoch:.1f} Overbought")
            else:
                analyst_reasons.append(f"⚠️ ANALYST: Stochastic {curr_stoch:.1f} Neutral")

            if price <= bb_low:
                call_score += 5
                analyst_reasons.append("✅ ANALYST: Price at LOWER Bollinger - Bounce CALL")
            elif price >= bb_up:
                put_score += 5
                analyst_reasons.append("🔴 ANALYST: Price at UPPER Bollinger - Rejection PUT")

            # --- 3. RISK AGENT - Binary-specific gates ---
            risk_pass = True
            # Volatility too low = chop, too high = spike risk
            if atr_pct < 0.01:
                risk_pass = False
                risk_reasons.append(f"🛑 RISK: ATR {atr_pct:.3f}% TOO LOW - Choppy, no movement, skip")
            elif atr_pct > 0.30:
                risk_pass = False
                risk_reasons.append(f"🛑 RISK: ATR {atr_pct:.3f}% TOO HIGH - News / spike risk, skip")
            else:
                risk_reasons.append(f"✅ RISK: Volatility OK - ATR {atr_pct:.3f}%")

            # Session filter - London/NY overlap best for EUR/USD, GBP/USD
            hour_sa = now_sa.hour
            if asset in ["EUR/USD (Euro)", "GBP/USD (Pound)", "EUR/GBP"]:
                if 9 <= hour_sa <= 19:
                    risk_reasons.append(f"✅ RISK: Good session - SA {hour_sa}:00 (London/NY)")
                else:
                    risk_pass = False
                    risk_reasons.append(f"🛑 RISK: Bad session - SA {hour_sa}:00 - Thin market, skip unless BTC")
            elif asset == "XAU/USD (Gold)":
                if 9 <= hour_sa <= 20:
                    risk_reasons.append("✅ RISK: Gold session OK")
                else:
                    risk_reasons.append("⚠️ RISK: Gold thin session - Reduce size")

            # Max trades
            if len(st.session_state.journal) >= max_trades:
                risk_pass = False
                risk_reasons.append(f"🛑 RISK: Max trades reached ({max_trades}) - STOP for today. Protect R100.")

            # Stake check - never risk >20% of balance per trade
            if stake > st.session_state.balance * 0.20 and st.session_state.balance > 0:
                risk_reasons.append(f"⚠️ RISK: Stake R{stake} is >20% of R{st.session_state.balance:.0f} balance - Reduce to R{st.session_state.balance*0.10:.0f}")
            else:
                risk_reasons.append(f"✅ RISK: Stake R{stake} OK - {stake/st.session_state.balance*100:.0f}% of balance")

            # --- 4. LEAD AGENT - Final Decision ---
            if call_score >= put_score:
                direction = "CALL"
                score = call_score
                other = put_score
                emoji = "🟢"
            else:
                direction = "PUT"
                score = put_score
                other = call_score
                emoji = "🔴"

            # Lead needs Risk PASS + Score 70+
            if not risk_pass:
                verdict, color, box = "🛑 WAIT - RISK BLOCKED IT", "red", "wait-box"
            elif secs_to_close < 15:
                verdict, color, box = "🛑 WAIT - TOO LATE FOR THIS CANDLE", "red", "wait-box"
            elif score >= 70:
                verdict, color, box = f"{emoji} {direction} - GO - {score}/100", "green", "call-box" if direction=="CALL" else "put-box"
            elif score >= 55:
                verdict, color, box = f"⚠️ {direction} - RISKY - Score {score}/100 - HALF SIZE OR WAIT", "orange", "wait-box"
            else:
                verdict, color, box = "🛑 WAIT - NO EDGE", "red", "wait-box"

            # --- DISPLAY ---
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Price", f"{price:,.2f}")
            c2.metric("RSI (14)", f"{curr_rsi:.1f}")
            c3.metric("CALL Score", f"{call_score}/100")
            c4.metric("PUT Score", f"{put_score}/100")

            st.markdown(f"<div class='{box}'><h2 style='color:white; margin:0;'>{verdict}</h2><p style='color:white; margin:5px 0 0 0;'>Winning: {direction} {score}/100 vs {other}/100 | Expiry: {expiry_min} min | Payout: {payout}% | Profit if Win: R{stake * payout/100:.0f} | Loss if Lose: -R{stake:.0f}</p></div>", unsafe_allow_html=True)
            st.write("")

            # Agents in 3 columns
            a1, a2, a3 = st.columns(3)
            with a1:
                st.markdown("### 🕵️ SCOUT - Trend")
                for r in scout_reasons: st.write(r)
            with a2:
                st.markdown("### 📊 ANALYST - Indicators")
                for r in analyst_reasons: st.write(r)
            with a3:
                st.markdown("### 🛡️ RISK - Protection")
                for r in risk_reasons: st.write(r)

            st.markdown("### 👑 LEAD - Final Call")
            if "WAIT" in verdict:
                st.write("LEAD: Protect capital. Best trade is no trade. Wait for next scan.")
            else:
                st.write(f"LEAD: Take {direction} on IQ Option NOW. Entry ~{price:,.2f}. Expiry {expiry_min} min at {expiry_time}. Stake R{stake}. If you miss entry by >10 seconds, SKIP - do not chase.")

            # --- CHART ---
            ha_close = (df['Open'] + df['High'] + df['Low'] + df['Close']) / 4
            ha_open = [df['Open'].iloc[0]]
            for i in range(1, len(df)):
                ha_open.append((ha_open[-1] + ha_close.iloc[i-1]) / 2)
            ha_open = pd.Series(ha_open, index=df.index)
            ha_high = pd.concat([df['High'], ha_open, ha_close], axis=1).max(axis=1)
            ha_low = pd.concat([df['Low'], ha_open, ha_close], axis=1).min(axis=1)

            fig = go.Figure(data=[go.Candlestick(
                x=df.index, open=ha_open, high=ha_high, low=ha_low, close=ha_close,
                increasing_line_color='#8aff00', decreasing_line_color='#ff2d2d'
            )])
            fig.add_hline(y=price, line_dash="dot", line_color="white", annotation_text=f"Entry {price:,.2f}")
            fig.add_hline(y=bb_up, line_dash="dot", line_color="#ffaa00")
            fig.add_hline(y=bb_low, line_dash="dot", line_color="#ffaa00")
            fig.update_layout(title=f"Heiken-Ashi {interval} - {asset} - Bollinger in Yellow", height=350, template="plotly_dark", xaxis_rangeslider_visible=False)
            st.plotly_chart(fig, use_container_width=True)

            # --- JOURNAL ---
            st.markdown("---")
            st.markdown("### 📓 Log This Trade (Demo First)")
            jc1, jc2 = st.columns(2)
            with jc1:
                if st.button(f"Log: I took {direction} @ R{stake}"):
                    st.session_state.journal.append({"Time": now_sa.strftime("%H:%M"), "Asset": asset, "Dir": direction, "Score": score, "Stake": stake, "Expiry": expiry_min, "Result": "Pending"})
                    st.success("Logged - update result after expiry")
            with jc2:
                if st.session_state.journal:
                    last = st.session_state.journal[-1]
                    res = st.selectbox("Result of last trade?", ["Pending", "WIN", "LOSS"], index=0)
                    if st.button("Update Last Result"):
                        st.session_state.journal[-1]["Result"] = res
                        if res == "WIN":
                            st.session_state.balance += stake * payout/100
                        elif res == "LOSS":
                            st.session_state.balance -= stake
                        st.rerun()

            if st.session_state.journal:
                jdf = pd.DataFrame(st.session_state.journal)
                st.dataframe(jdf, use_container_width=True)
                wins = len([x for x in st.session_state.journal if x["Result"]=="WIN"])
                losses = len([x for x in st.session_state.journal if x["Result"]=="LOSS"])
                total = wins + losses
                wr = (wins/total*100) if total else 0
                st.write(f"**Session: {wins}W - {losses}L | Win Rate: {wr:.1f}% | Need: {breakeven:.1f}% | Balance: R{st.session_state.balance:.2f}**")
                if total >= 5 and wr < breakeven:
                    st.error("LEAD WARNING: Win rate below break-even. STOP real money. Back to Demo.")
                if st.button("Reset Session"):
                    st.session_state.journal = []
                    st.session_state.balance = 100.0
                    st.rerun()

            st.caption("4GENT v2 Binary - Richmond | Education Only | Not financial advice | Binary is high-risk - most traders lose. Demo first, protect the R100.")
