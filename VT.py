import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="無限流銷售系統 v1.0", page_icon="⚡", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0d1117; color: #f8fafc; }
    [data-testid="stSidebar"] { background-color: #161b22; border-right: 1px solid #30363d; }
    div[data-testid="stMetric"] { background-color: #1e293b; padding: 20px; border-radius: 12px; border: 1px solid #334155; }
</style>
""", unsafe_allow_html=True)

st.title("⚡ 無限流資產配置模擬器 — 商業標準版")

# 1. 基礎參數設定
st.sidebar.header("💰 1. 基礎資金設定")
init_amount = st.sidebar.number_input("初始資金 (元)", min_value=100000, value=5000000, step=500000)
annual_deposit = st.sidebar.number_input("每年投入本金 (元)", min_value=0, value=300000, step=50000)
years = st.sidebar.slider("投資時間 (年)", min_value=3, max_value=30, value=15)

st.sidebar.markdown("---")

# 🔑 商業化核心：VIP 密鑰鎖定系統
st.sidebar.header("🔒 2. 解鎖 VIP 高階模組")
vip_token = st.sidebar.text_input("請輸入付費解鎖密鑰 (測試請輸入: AI_VIP_2026)", type="password")

# 預設非 VIP 狀態
is_vip = (vip_token == "AI_VIP_2026")

st.sidebar.markdown("---")
st.sidebar.header("🤖 3. 科技革命：AI 大行情設定")

# 根據是否為 VIP 限制功能
if not is_vip:
    st.sidebar.warning("🔒 啟動 AI 世紀超級大行情 (此為 VIP 專屬功能)")
    st.sidebar.info("💡 想要解鎖 AI 暴噴模式與自訂 CAGR 觀測？請至下方連結訂閱獲取密鑰。")
    st.sidebar.markdown("[👉 點我付費解鎖終極無限流策略](https://your-sales-page.com)")
    ai_mode = False
else:
    st.sidebar.success("🎉 VIP 認證成功！已解鎖所有高階功能。")
    ai_mode = st.sidebar.toggle("🔥 啟動 AI 世紀超級大行情", value=True)

# 為了簡化銷售版，固定執行日常模型
mode_choice = "⚡ 執行日常質押套利模型"

if ai_mode and is_vip:
    ai_years = st.sidebar.slider("AI 爆發期持續幾年？", min_value=1, max_value=10, value=5)
    ai_market_return = st.sidebar.number_input("AI 爆發期大盤年報酬 (%)", value=25.0)
else:
    ai_years = 0
    ai_market_return = 11.5

# 鐵律資產配置
p_gold, p_cash, p_us, p_00502 = 10, 10, 40, 40

# 股票質押設定
st.sidebar.markdown("---")
st.sidebar.header("🏦 4. 股票質押設定")
leverage_rate = st.sidebar.slider("日常股票質押率 (%)", 0, 50, 30)
interest_rate = st.sidebar.number_input("股票質押年利率 (%)", value=2.7, step=0.1)

# 各資產正常年報酬率
r_us = 13.5
r_tw_base = 11.5
r_gold = 5.0
r_cash = 1.5
withdrawal_rate = 4.0

# 核心模擬計算邏輯
v_us = init_amount * (p_us / 100)
v_00502 = init_amount * (p_00502 / 100)
v_gold = init_amount * (p_gold / 100)
v_cash = init_amount * (p_cash / 100)

loan_balance = 0           
total_input_flow = init_amount  
data = []

for year in range(1, years + 1):
    is_ai_boost = ai_mode and (year <= ai_years)
    status = "🤖 AI 狂潮" if is_ai_boost else "📈 正常"
    current_tw_return = ai_market_return / 100 if is_ai_boost else r_tw_base / 100

    v_us += annual_deposit * (p_us / 100)
    v_00502 += annual_deposit * (p_00502 / 100)
    v_gold += annual_deposit * (p_gold / 100)
    v_cash += annual_deposit * (p_cash / 100)
    total_input_flow += annual_deposit
    
    stk_val = v_us + v_00502
    target_loan = stk_val * (leverage_rate / 100)
    new_loan_frozen = target_loan - loan_balance
    
    if new_loan_frozen > 0:
        loan_balance = target_loan
        v_us += new_loan_frozen * (p_us / 100)
        v_00502 += new_loan_frozen * (p_00502 / 100)
        v_gold += new_loan_frozen * (p_gold / 100)
        v_cash += new_loan_frozen * (p_cash / 100)

    v_us *= (1 + (r_us / 100))
    v_00502 *= (1 + (current_tw_return * 2))
    v_gold *= (1 + (r_gold / 100))
    v_cash *= (1 + (r_cash / 100))
    
    total_before_rebalance = v_us + v_00502 + v_gold + v_cash
    target_gold_val = total_before_rebalance * 0.10
    target_cash_val = total_before_rebalance * 0.10
    
    gold_surplus = v_gold - target_gold_val
    cash_surplus = v_cash - target_cash_val
    rebalance_ammo = gold_surplus + cash_surplus
    
    v_gold = target_gold_val
    v_cash = target_cash_val
    v_us += rebalance_ammo * 0.5
    v_00502 += rebalance_ammo * 0.5
    
    total_market_value = v_us + v_00502 + v_gold + v_cash
    total_interest_cost = loan_balance * (interest_rate / 100)
    
    current_stock_value = v_us + v_00502
    maintenance_ratio = (current_stock_value / loan_balance) * 100 if loan_balance > 0 else float('inf')
    current_cagr = ((total_market_value / total_input_flow) ** (1 / year) - 1) * 100

    annual_withdrawal = total_market_value * (withdrawal_rate / 100)
    net_annual_withdrawal = max(0, annual_withdrawal - total_interest_cost)
    monthly_income = net_annual_withdrawal / 12
    monthly_interest = total_interest_cost / 12
        
    data.append({
        "年數": year, "狀況": status, "CAGR(%)": round(current_cagr, 2), "總資產": round(total_market_value),
        "0050正二": round(v_00502), "美股": round(v_us), "黃金": round(v_gold), "現金": round(v_cash),
        "總負債": round(loan_balance), "月收入": round(monthly_income), "月利息": round(monthly_interest),
        "維持率(%)": round(maintenance_ratio) if maintenance_ratio != float('inf') else 999
    })

df = pd.DataFrame(data)
last_year = df.iloc[-1]

# 4. 前端指標呈現
st.subheader(f"📊 策略期末指標 (第 {years} 年結算)")
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("🏆 最終策略複合成長率 (CAGR)", f"{last_year['CAGR(%)']}%")
with c2:
    st.metric("總資產期末價值", f"${last_year['總資產']:}元")
with c3:
    st.metric("💡 扣息後實領月收入", f"${last_year['月收入']:} / 月")
with c4:
    min_ratio = df['維持率(%)'].min()
    st.metric("🚨 歷史最低股票維持率", f"{min_ratio}%", delta="安全")

st.markdown("---")

# 5. 第一層雙圖表區
st.subheader("📈 核心指標監控圖表")
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    fig_cagr = px.line(df, x="年數", y="CAGR(%)", text="CAGR(%)", title="1. 策略整體資產之『複合年化增長率 (CAGR %)』演進趨勢", template="plotly_dark")
    fig_cagr.update_traces(line=dict(color="#10b981", width=3), marker=dict(size=8), textposition="top center")
    st.plotly_chart(fig_cagr, use_container_width=True)

with col_chart2:
    fig_ratio = go.Figure()
    fig_ratio.add_trace(go.Scatter(x=df["年數"], y=df["維持率(%)"], mode="lines+markers", name="實際維持率", line=dict(color="#00f2ff", width=3), marker=dict(size=8)))
    fig_ratio.add_shape(type="line", x0=df["年數"].min(), x1=df["年數"].max(), y0=130, y1=130, line=dict(color="#ef4444", width=3, dash="dash"), name="130% 斷頭線")
    fig_ratio.update_layout(title="2. 股票維持率水準監控", xaxis_title="年數", yaxis_title="維持率 (%)", template="plotly_dark")
    st.plotly_chart(fig_ratio, use_container_width=True)

st.markdown("---")

# 6. 第二層圖表區
st.subheader("💰 資產分布與現金流健康度")
col_chart3, col_chart4 = st.columns(2)

with col_chart3:
    fig_area = px.area(df, x="年數", y=["0050正二", "美股", "黃金", "現金"], title="3. 四大資產名目金額增長規模", template="plotly_dark")
    st.plotly_chart(fig_area, use_container_width=True)

with col_chart4:
    fig_cashflow = px.bar(df, x="年數", y=["月收入", "月利息"], barmode="group", title="4. 每月淨提領額 vs 質押利息支出", color_discrete_map={"月收入": "#10b981", "月利息": "#f59e0b"}, template="plotly_dark")
    st.plotly_chart(fig_cashflow, use_container_width=True)
