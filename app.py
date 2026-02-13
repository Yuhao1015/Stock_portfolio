"""
Stock Portfolio Manager — personal holding tracker & AI analyst.
Run:  streamlit run app.py
"""

import streamlit as st
import pandas as pd

import database as db
import data_fetcher as fetcher
import charts
from ai_assistant import AIAssistant, HAS_GENAI

# ═══════════════════════════════════════════════════════════════════
#  Page config
# ═══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Portfolio Manager",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════════
#  Custom CSS — Robinhood-inspired Light Theme
# ═══════════════════════════════════════════════════════════════════
st.markdown("""<style>
/* ── Base ─────────────────────────────────────────────────────── */
.stApp { background: #F7F8FA !important; }
.block-container { padding-top: 1.5rem; padding-bottom: 1rem; }

/* ── Sidebar ──────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid #E8ECF0;
    min-width: 250px; max-width: 280px;
}
section[data-testid="stSidebar"] [data-testid="stMarkdown"] h2 {
    color: #1A1A2E !important;
    font-weight: 700;
    -webkit-text-fill-color: #1A1A2E !important;
    background: none !important;
}

/* ── Sidebar Nav — gradient-bordered cards ────────────────────── */
section[data-testid="stSidebar"] [data-baseweb="radio"] {
    margin-bottom: 5px;
}
section[data-testid="stSidebar"] [data-baseweb="radio"] > label {
    padding: 11px 16px !important;
    border-radius: 12px !important;
    border: 1.5px solid #E8ECF0 !important;
    background: #FFFFFF !important;
    transition: all 0.2s ease;
    cursor: pointer;
}
section[data-testid="stSidebar"] [data-baseweb="radio"] > label:hover {
    border-color: #00C805 !important;
    background: #F8FFF8 !important;
}
/* hide default radio dot */
section[data-testid="stSidebar"] [data-baseweb="radio"] > label > div:first-child {
    display: none !important;
}
/* selected state: gradient border */
section[data-testid="stSidebar"] [data-baseweb="radio"]:has(input:checked) > label {
    border: 1.5px solid transparent !important;
    background:
        linear-gradient(#F0FFF4, #F0FFF4) padding-box,
        linear-gradient(135deg, #00C805, #00A3FF) border-box !important;
    font-weight: 600;
}
/* radio option text color */
section[data-testid="stSidebar"] [data-baseweb="radio"] label div {
    color: #374151 !important;
}
section[data-testid="stSidebar"] [data-baseweb="radio"]:has(input:checked) label div {
    color: #1A1A2E !important;
}

/* ── Sidebar labels & selectbox ───────────────────────────────── */
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stTextInput label {
    color: #6B7280 !important; font-size: 0.82rem;
}
section[data-testid="stSidebar"] .stSelectbox > div > div,
section[data-testid="stSidebar"] .stTextInput > div > div {
    border-radius: 10px !important;
    border-color: #E8ECF0 !important;
    background: #FFFFFF !important;
}

/* ── Metric Cards ─────────────────────────────────────────────── */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #F0F2F5;
    border-radius: 12px;
    padding: 20px 24px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    transition: all 0.2s ease;
}
[data-testid="stMetric"]:hover {
    box-shadow: 0 4px 12px rgba(0,0,0,0.07);
}
[data-testid="stMetricValue"] {
    font-size: 1.6rem !important; font-weight: 700 !important;
    color: #1A1A2E !important;
}
[data-testid="stMetricLabel"] {
    font-size: 0.82rem !important; text-transform: uppercase;
    letter-spacing: 0.8px; color: #9CA3AF !important;
}

/* ── Stock Cards ──────────────────────────────────────────────── */
.stock-card {
    background: #FFFFFF;
    border: 1px solid #F0F2F5;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 10px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    transition: all 0.2s ease;
    position: relative; overflow: hidden;
}
.stock-card:hover {
    box-shadow: 0 4px 16px rgba(0,0,0,0.08);
    transform: translateY(-1px);
}
.stock-card .accent-bar {
    position: absolute; top: 0; left: 16px; right: 16px;
    height: 2.5px; border-radius: 0 0 2px 2px;
}
.accent-bar.up   { background: linear-gradient(90deg, #00C805, #34D399); }
.accent-bar.down { background: linear-gradient(90deg, #FF5000, #FF7043); }
.card-header {
    display: flex; justify-content: space-between;
    align-items: center; margin-bottom: 4px;
}
.stock-sym {
    font-size: 1.05rem; font-weight: 700;
    color: #1A1A2E; letter-spacing: 0.3px;
}
.stock-badge {
    font-size: 0.75rem; font-weight: 600;
    padding: 3px 10px; border-radius: 8px;
}
.stock-badge.up   { color: #00C805; background: rgba(0,200,5,0.08); }
.stock-badge.down { color: #FF5000; background: rgba(255,80,0,0.08); }
.stock-nm {
    font-size: 0.78rem; color: #9CA3AF;
    margin-bottom: 12px;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.stock-price {
    font-size: 1.35rem; font-weight: 700;
    color: #1A1A2E; margin-bottom: 14px;
}
.card-info { border-top: 1px solid #F0F2F5; padding-top: 10px; }
.info-row {
    display: flex; justify-content: space-between;
    padding: 4px 0; font-size: 0.82rem;
}
.info-label { color: #9CA3AF; }
.info-val   { color: #374151; font-weight: 500; }
.val-up   { color: #00C805 !important; }
.val-down { color: #FF5000 !important; }

/* ── Section Title ────────────────────────────────────────────── */
.section-title {
    font-size: 1rem; font-weight: 600;
    color: #374151;
    margin-bottom: 16px; letter-spacing: 0.3px;
}

/* ── News ─────────────────────────────────────────────────────── */
.news-item { padding: 8px 0; border-bottom: 1px solid #F0F2F5; }
.news-item a { color: #6366F1; text-decoration: none; font-weight: 500; }
.news-item a:hover { color: #4F46E5; text-decoration: underline; }

/* ── Misc ─────────────────────────────────────────────────────── */
[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #F0F2F5; border-radius: 12px;
}
hr { border-color: #F0F2F5 !important; }
.chat-area { max-height: 520px; overflow-y: auto; }
.stSelectbox > div > div,
.stTextInput > div > div,
.stNumberInput > div > div {
    border-radius: 10px !important;
    border-color: #E8ECF0 !important;
}

/* ── Headers ──────────────────────────────────────────────────── */
h1, h2, h3 { color: #1A1A2E !important; }
[data-testid="stSubheader"] { color: #374151 !important; }
</style>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════
#  Init DB & session state
# ═══════════════════════════════════════════════════════════════════
db.init_db()

_defaults = {
    "chat_history": [],
    "ai": None,
    "_api_key": "",
}
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ═══════════════════════════════════════════════════════════════════
#  Cached data helpers
# ═══════════════════════════════════════════════════════════════════

@st.cache_data(ttl=300, show_spinner="正在获取行情...")
def _quotes(symbols_tuple: tuple) -> dict:
    return fetcher.get_batch_quotes(list(symbols_tuple))

@st.cache_data(ttl=3600, show_spinner=False)
def _rates() -> dict:
    return fetcher.get_exchange_rates()

@st.cache_data(ttl=300, show_spinner=False)
def _history(symbol: str, period: str = "6mo") -> pd.DataFrame:
    return fetcher.get_history(symbol, period)

@st.cache_data(ttl=600, show_spinner=False)
def _news(symbol: str) -> list[dict]:
    return fetcher.get_news(symbol)

@st.cache_data(ttl=300, show_spinner="搜索中...")
def _search(query: str) -> list[dict]:
    return fetcher.search_symbols(query)

# ═══════════════════════════════════════════════════════════════════
#  Left sidebar — navigation & settings
# ═══════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## Portfolio Manager")
    st.caption("个人持仓管理与分析")
    st.divider()

    page = st.radio(
        "导航",
        ["🏠 Dashboard", "📰 News", "📈 Market Overview", "🔍 Search & Add"],
        label_visibility="collapsed",
    )

    st.divider()
    display_currency = st.selectbox("显示币种", ["CNY", "USD"], index=0)

    st.divider()
    with st.expander("🤖 AI 设置", expanded=False):
        api_key = st.text_input("Gemini API Key", type="password",
                                placeholder="AIza...")
        model_name = st.selectbox("模型",
                                  ["gemini-2.0-flash", "gemini-1.5-pro",
                                   "gemini-1.5-flash"])
        if api_key and HAS_GENAI:
            if (st.session_state.ai is None
                    or st.session_state._api_key != api_key):
                try:
                    st.session_state.ai = AIAssistant(api_key, model_name)
                    st.session_state._api_key = api_key
                    st.success("AI 已连接")
                except Exception as e:
                    st.error(f"连接失败: {e}")
        elif not HAS_GENAI:
            st.caption("需安装 google-genai")

# ═══════════════════════════════════════════════════════════════════
#  Load portfolio data & currency conversion
# ═══════════════════════════════════════════════════════════════════
holdings = db.get_all_holdings()
symbols = [h["symbol"] for h in holdings]
quotes = _quotes(tuple(symbols)) if symbols else {}
rates_dict = _rates()

cs = "¥" if display_currency == "CNY" else "$"

_CURRENCY_ALIAS = {"CNH": "CNY"}  # offshore RMB → CNY


def _convert(amount: float, src_currency: str) -> float:
    """Convert amount from src_currency to display_currency via USD base."""
    src = _CURRENCY_ALIAS.get(src_currency.upper(), src_currency.upper())
    dst = _CURRENCY_ALIAS.get(display_currency.upper(), display_currency.upper())
    if src == dst:
        return amount

    usd_cny = rates_dict.get("USDCNY", 7.25)
    usd_hkd = rates_dict.get("USDHKD", 7.80)

    # Step 1: Convert to USD (base currency)
    if src == "USD":
        usd_val = amount
    elif src == "CNY":
        usd_val = amount / usd_cny
    elif src == "HKD":
        usd_val = amount / usd_hkd
    else:
        usd_val = amount  # unknown currency, treat as USD

    # Step 2: Convert from USD to target
    if dst == "USD":
        return usd_val
    elif dst == "CNY":
        return usd_val * usd_cny
    elif dst == "HKD":
        return usd_val * usd_hkd
    return usd_val


def _portfolio_data() -> tuple[list[dict], float, float, float, float]:
    """Compute enriched portfolio rows + aggregate metrics."""
    rows = []
    total_val = total_cost = daily_pnl = 0.0

    for h in holdings:
        sym = h["symbol"]
        q = quotes.get(sym, {})
        price = q.get("current_price", 0)
        prev = q.get("previous_close", price)
        cur = q.get("currency", h.get("currency", "USD"))

        mv = price * h["quantity"]
        cost = h["cost_basis"] * h["quantity"]
        pnl = mv - cost
        pnl_pct = (pnl / cost * 100) if cost else 0.0
        daily = (price - prev) * h["quantity"]
        daily_pct = ((price - prev) / prev * 100) if prev else 0.0

        mv_d = _convert(mv, cur)
        cost_d = _convert(cost, cur)
        pnl_d = _convert(pnl, cur)
        daily_d = _convert(daily, cur)

        total_val += mv_d
        total_cost += cost_d
        daily_pnl += daily_d

        rows.append({
            "symbol": sym,
            "name": q.get("name", h.get("name", sym)),
            "quantity": h["quantity"],
            "cost_basis": h["cost_basis"],
            "current_price": price,
            "market_value": mv_d,
            "pnl": pnl_d,
            "pnl_pct": pnl_pct,
            "daily_change": daily_d,
            "daily_pct": daily_pct,
            "currency": cur,
            "sector": q.get("sector", "N/A"),
            "industry": q.get("industry", "N/A"),
        })

    total_pnl = total_val - total_cost
    total_pnl_pct = (total_pnl / total_cost * 100) if total_cost else 0.0
    return rows, total_val, total_pnl, total_pnl_pct, daily_pnl


# ── Stock card HTML renderer ─────────────────────────────────────

_CUR_SYMBOLS = {"USD": "$", "CNY": "¥", "HKD": "HK$", "CNH": "¥"}


def _stock_card_html(row: dict) -> str:
    """Render a single stock holding as a clean card."""
    sym = row["symbol"]
    name = row["name"]
    price = row["current_price"]
    qty = row["quantity"]
    mv = row["market_value"]
    pnl = row["pnl"]
    pnl_pct = row["pnl_pct"]
    dp = row["daily_pct"]
    cur = row["currency"]
    ncs = _CUR_SYMBOLS.get(cur.upper(), "$")

    accent = "up" if pnl >= 0 else "down"
    badge_cls = "up" if dp >= 0 else "down"
    pnl_cls = "val-up" if pnl >= 0 else "val-down"

    if pnl >= 0:
        pnl_str = f"+{cs}{pnl:,.2f}"
    else:
        pnl_str = f"-{cs}{abs(pnl):,.2f}"

    return (
        f'<div class="stock-card">'
        f'  <div class="accent-bar {accent}"></div>'
        f'  <div class="card-header">'
        f'    <span class="stock-sym">{sym}</span>'
        f'    <span class="stock-badge {badge_cls}">{dp:+.2f}%</span>'
        f'  </div>'
        f'  <div class="stock-nm">{name}</div>'
        f'  <div class="stock-price">{ncs}{price:,.2f}</div>'
        f'  <div class="card-info">'
        f'    <div class="info-row">'
        f'      <span class="info-label">持仓</span>'
        f'      <span class="info-val">{qty:,.0f} 股</span>'
        f'    </div>'
        f'    <div class="info-row">'
        f'      <span class="info-label">市值</span>'
        f'      <span class="info-val">{cs}{mv:,.2f}</span>'
        f'    </div>'
        f'    <div class="info-row">'
        f'      <span class="info-label">盈亏</span>'
        f'      <span class="info-val {pnl_cls}">'
        f'{pnl_str} ({pnl_pct:+.1f}%)</span>'
        f'    </div>'
        f'  </div>'
        f'</div>'
    )


# ═══════════════════════════════════════════════════════════════════
#  Page renderers
# ═══════════════════════════════════════════════════════════════════

def page_dashboard():
    rows, total_val, total_pnl, total_pnl_pct, daily_pnl = _portfolio_data()

    # ── Top metrics ──────────────────────────────────────────
    m1, m2, m3 = st.columns(3)
    m1.metric("总资产", f"{cs}{total_val:,.2f}")
    m2.metric("今日盈亏", f"{cs}{daily_pnl:+,.2f}",
              delta=f"{daily_pnl:+,.2f}", delta_color="inverse")
    m3.metric("总盈亏", f"{cs}{total_pnl:+,.2f}",
              delta=f"{total_pnl_pct:+.1f}%", delta_color="inverse")

    st.divider()

    if not holdings:
        st.info("暂无持仓，请前往 **Search & Add** 添加标的。")
        return

    # ── Holdings cards + Pie chart ────────────────────────────
    cards_col, pie_col = st.columns([3, 2])

    with cards_col:
        st.markdown('<div class="section-title">持仓明细</div>',
                    unsafe_allow_html=True)
        for i in range(0, len(rows), 2):
            cols = st.columns(2)
            for j, col in enumerate(cols):
                if i + j < len(rows):
                    with col:
                        st.markdown(
                            _stock_card_html(rows[i + j]),
                            unsafe_allow_html=True,
                        )

    with pie_col:
        pie = charts.portfolio_pie(rows)
        if pie:
            st.plotly_chart(pie, use_container_width=True)

    # ── K-line chart ─────────────────────────────────────────
    st.divider()
    kc1, kc2, kc3, kc4 = st.columns([3, 1.5, 1, 1])
    with kc1:
        sel = st.selectbox("选择标的查看K线", symbols, key="kline_sel")
    with kc2:
        period = st.selectbox("周期", ["1mo", "3mo", "6mo", "1y", "ytd"],
                              index=2, key="kline_period")
    with kc3:
        show_vol = st.checkbox("成交量", value=True, key="kline_vol")
    with kc4:
        show_bb = st.checkbox("布林带", value=False, key="kline_bb")

    if sel:
        hist = _history(sel, period)
        if not hist.empty:
            fig = charts.kline_chart(hist, sel,
                                     show_volume=show_vol,
                                     show_bollinger=show_bb)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning(f"无法获取 {sel} 的历史数据")

    # ── Manage holdings ──────────────────────────────────────
    with st.expander("管理持仓 (编辑 / 删除)"):
        for h in holdings:
            c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
            sym = h["symbol"]
            with c1:
                st.text(f"{sym} ({h.get('name', '')})")
            with c2:
                new_cost = st.number_input(
                    "成本", value=float(h["cost_basis"]),
                    min_value=0.0, step=0.01, key=f"cost_{sym}")
            with c3:
                new_qty = st.number_input(
                    "数量", value=float(h["quantity"]),
                    min_value=0.0, step=1.0, key=f"qty_{sym}")
            with c4:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("删除", key=f"del_{sym}"):
                    db.delete_holding(sym)
                    st.cache_data.clear()
                    st.rerun()
            if (new_cost != h["cost_basis"] or new_qty != h["quantity"]):
                db.update_holding(sym, cost_basis=new_cost, quantity=new_qty)


def page_news():
    st.header("📰 新闻资讯")

    if not symbols:
        st.info("暂无持仓，添加标的后将自动聚合相关新闻。")
        return

    # ── Group stocks by sector ───────────────────────────────
    sectors: dict[str, list[str]] = {}
    for sym in symbols:
        sec = quotes.get(sym, {}).get("sector", "其他")
        sectors.setdefault(sec, []).append(sym)

    # ── Per-stock / sector news ──────────────────────────────
    for sector, syms in sectors.items():
        st.subheader(f"🏢 {sector}")
        for sym in syms:
            q = quotes.get(sym, {})
            news = _news(sym)
            name = q.get("name", sym)
            if news:
                st.markdown(f"**{sym}** — {name}")
                for n in news[:5]:
                    title = n["title"]
                    link = n.get("link", "")
                    pub = n.get("publisher", "")
                    if link:
                        st.markdown(
                            f'<div class="news-item">'
                            f'<a href="{link}" target="_blank">{title}</a>'
                            f' <small style="color:#9CA3AF">— {pub}</small></div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.markdown(f"- {title} *— {pub}*")
            else:
                st.caption(f"{sym} ({name}): 暂无新闻")
        st.divider()

    # ── Macro news ───────────────────────────────────────────
    st.subheader("🌍 宏观市场新闻")
    for idx_sym, idx_name in [("^GSPC", "S&P 500"), ("^IXIC", "NASDAQ")]:
        news = _news(idx_sym)
        if news:
            st.markdown(f"**{idx_name}**")
            for n in news[:5]:
                title = n["title"]
                link = n.get("link", "")
                pub = n.get("publisher", "")
                if link:
                    st.markdown(
                        f'<div class="news-item">'
                        f'<a href="{link}" target="_blank">{title}</a>'
                        f' <small style="color:#9CA3AF">— {pub}</small></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(f"- {title} *— {pub}*")


def page_market():
    st.header("📈 大盘走势")

    period = st.selectbox("时间范围", ["1mo", "3mo", "6mo", "1y", "2y", "ytd"],
                          index=2, key="mkt_period")

    indices = [
        ("^GSPC",     "S&P 500 (标普500)",  "#6366F1"),
        ("^IXIC",     "NASDAQ (纳斯达克)",   "#EC4899"),
        ("BTC-USD",   "BTC (比特币)",        "#F59E0B"),
        ("ETH-USD",   "ETH (以太坊)",        "#8B5CF6"),
        ("000001.SS", "上证指数",            "#EF4444"),
        ("000300.SS", "沪深300",             "#00C805"),
        ("399001.SZ", "深证成指",            "#06B6D4"),
        ("^HSTECH",   "恒生科技指数",         "#14B8A6"),
    ]

    for i in range(0, len(indices), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            if i + j < len(indices):
                sym, name, color = indices[i + j]
                with col:
                    with st.spinner(f"加载 {name}..."):
                        hist = _history(sym, period)
                        fig = charts.index_chart(hist, name, color)
                        if fig:
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.warning(f"无法加载 {name}")


def page_search():
    st.header("🔍 搜索与添加")

    # ── Search ───────────────────────────────────────────────
    query = st.text_input("输入股票代码或名称",
                          placeholder="例: AAPL, TSLA, 腾讯, 600519...")
    if query:
        results = _search(query)
        if results:
            st.markdown("**搜索结果:**")
            for r in results:
                sym = r["symbol"]
                name = r.get("name", "")
                exch = r.get("exchange", "")
                typ = r.get("type", "")
                st.markdown(
                    f"&nbsp;&nbsp;`{sym}` — {name} &nbsp; "
                    f"<small style='color:#9CA3AF'>({exch} · {typ})</small>",
                    unsafe_allow_html=True,
                )
        else:
            st.warning("未找到结果，请尝试输入准确的股票代码。")

    st.divider()

    # ── Add form ─────────────────────────────────────────────
    st.subheader("添加持仓")
    with st.form("add_form", clear_on_submit=True):
        fc1, fc2 = st.columns(2)
        with fc1:
            add_sym = st.text_input("股票代码 *", placeholder="AAPL")
        with fc2:
            add_cur = st.selectbox("币种", ["USD", "CNY", "HKD"])

        fc3, fc4 = st.columns(2)
        with fc3:
            add_cost = st.number_input("持仓成本 (每股)", min_value=0.0,
                                       step=0.01, format="%.4f")
        with fc4:
            add_qty = st.number_input("持仓数量", min_value=0.0,
                                      step=1.0, format="%.0f")

        submitted = st.form_submit_button("添加到持仓",
                                          type="primary",
                                          use_container_width=True)
        if submitted:
            sym_clean = add_sym.strip().upper()
            if not sym_clean:
                st.error("请输入股票代码。")
            elif add_cost <= 0 or add_qty <= 0:
                st.error("成本和数量必须大于 0。")
            else:
                with st.spinner(f"验证 {sym_clean}..."):
                    info = fetcher.get_stock_info(sym_clean)
                name = info["name"] if info else sym_clean
                db.add_holding(sym_clean, name, add_cost, add_qty, add_cur)
                st.cache_data.clear()
                st.success(f"已添加 **{sym_clean}** ({name}) 到持仓！")
                st.rerun()

    # ── Current holdings reference ───────────────────────────
    if holdings:
        st.divider()
        st.subheader("当前持仓")
        for h in holdings:
            st.markdown(
                f"- **{h['symbol']}** ({h.get('name', '')}) — "
                f"成本: {h['cost_basis']}, 数量: {h['quantity']}, "
                f"币种: {h.get('currency', 'USD')}"
            )


# ═══════════════════════════════════════════════════════════════════
#  AI Chat (right column)
# ═══════════════════════════════════════════════════════════════════

def render_ai_chat():
    st.markdown("### 🤖 AI 投顾助手")

    # message display area
    chat_box = st.container(height=460)
    with chat_box:
        if not st.session_state.chat_history:
            st.caption("输入问题开始对话，AI 会自动结合你的持仓数据进行分析。")
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # input form
    with st.form("chat_form", clear_on_submit=True):
        user_msg = st.text_area(
            "提问", height=72,
            placeholder="例: 我的持仓风险如何？应该如何调仓？",
            label_visibility="collapsed",
        )
        bc1, bc2 = st.columns(2)
        with bc1:
            send = st.form_submit_button("发送", use_container_width=True)
        with bc2:
            clear = st.form_submit_button("清空", use_container_width=True)

    if clear:
        st.session_state.chat_history = []
        # reset Gemini chat context
        if api_key and HAS_GENAI:
            try:
                st.session_state.ai = AIAssistant(api_key, model_name)
            except Exception:
                pass
        st.rerun()

    if send and user_msg.strip():
        st.session_state.chat_history.append(
            {"role": "user", "content": user_msg.strip()}
        )
        if st.session_state.ai:
            usd_cny = rates_dict.get("USDCNY", 7.25)
            ctx = st.session_state.ai.build_context(holdings, quotes, usd_cny)
            with st.spinner("AI 思考中..."):
                reply = st.session_state.ai.ask(user_msg.strip(), ctx)
            st.session_state.chat_history.append(
                {"role": "assistant", "content": reply}
            )
        else:
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": "请先在左侧 **AI 设置** 中配置 Gemini API Key。\n\n"
                           "如未安装依赖，请运行: `pip install google-genai`",
            })
        st.rerun()


# ═══════════════════════════════════════════════════════════════════
#  Main layout
# ═══════════════════════════════════════════════════════════════════

main_col, ai_col = st.columns([7, 3])

with ai_col:
    render_ai_chat()

with main_col:
    if "Dashboard" in page:
        page_dashboard()
    elif "News" in page:
        page_news()
    elif "Market" in page:
        page_market()
    elif "Search" in page:
        page_search()
