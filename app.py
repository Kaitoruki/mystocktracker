import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime

# 页面基础设置
st.set_page_config(page_title="美股开盘前哨站", layout="wide")
st.title("🦅 美股开盘前哨站 - 每日五步法")
st.write(f"当前时间 (系统): {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# 获取数据的函数 (加入缓存，避免频繁请求被限制)
@st.cache_data(ttl=60) # 缓存60秒
def get_market_data(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    todays_data = ticker.history(period='5d')
    if todays_data.empty:
        return None, None
    current_price = todays_data['Close'].iloc[-1]
    prev_close = todays_data['Close'].iloc[-2]
    pct_change = ((current_price - prev_close) / prev_close) * 100
    return current_price, pct_change

# 定义你需要监控的资产清单
MACRO_TICKERS = {"10年期美债收益率": "^TNX", "2年期美债收益率": "^IRX", "美元指数": "DX-Y.NYB"}
FUTURES_TICKERS = {"标普500期货": "ES=F", "纳斯达克100期货": "NQ=F", "VIX恐慌指数": "^VIX"}
TECH_LEADERS = {"英伟达 (NVDA)": "NVDA", "苹果 (AAPL)": "AAPL", "微软 (MSFT)": "MSFT"}

# 渲染看板界面
st.divider()

# 第一步 & 第二步：宏观水温 (美债、美元、期货)
st.header("1️⃣ & 2️⃣ 宏观水温与市场情绪")
col1, col2, col3, col4, col5 = st.columns(5)

all_macro = {**MACRO_TICKERS, **FUTURES_TICKERS}
cols = [col1, col2, col3, col4, col5, col1] 
for i, (name, symbol) in enumerate(all_macro.items()):
    price, change = get_market_data(symbol)
    if price is not None:
        cols[i].metric(label=name, value=f"{price:.2f}", delta=f"{change:.2f}%")

st.divider()

# 第三步：关键宏观数据提醒
st.header("3️⃣ 宏观预期排雷")
st.info("💡 提示：重点关注本周重大数据发布时间。具体数据公布前后请警惕 VIX 飙升。")

st.divider()

# 第四步：行业龙头表现
st.header("4️⃣ 行业龙头风向标")
t_col1, t_col2, t_col3 = st.columns(3)
tech_cols = [t_col1, t_col2, t_col3]

for i, (name, symbol) in enumerate(TECH_LEADERS.items()):
    price, change = get_market_data(symbol)
    if price is not None:
        tech_cols[i].metric(label=name, value=f"${price:.2f}", delta=f"{change:.2f}%")
        
st.divider()

# 侧边栏：加入一些分析解读逻辑
st.sidebar.header("🤖 盘面AI解读判定")
_, tnx_change = get_market_data("^TNX")
_, dx_change = get_market_data("DX-Y.NYB")
_, vix_price = get_market_data("^VIX")

if tnx_change and dx_change:
    if tnx_change > 1.0 and dx_change > 0.5:
        st.sidebar.error("🔴 极度警惕：美债与美元双杀，资金在撤退，科技股大概率承压。")
    elif tnx_change < -1.0 and dx_change < -0.5:
        st.sidebar.success("🟢 风险偏好上升：利率端与汇率端双重利好，适合进攻。")
    else:
        st.sidebar.warning("🟡 宏观震荡：未见单边趋势，需结合重要财报与数据决定。")
        
if vix_price and vix_price > 20:
    st.sidebar.error("⚠️ VIX 超过 20，市场恐慌情绪抬头，期权等衍生品变贵，注意控制仓位！")
