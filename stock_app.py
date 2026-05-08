import os
import base64
import html
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import textwrap

# 1. Page Config & CSS
st.set_page_config(layout="wide", page_title="Portfolio Strategist")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,600;1,700&family=Inter:wght@400;500;600;700;800&display=swap');
    :root {
        --ink: #050505;
        --navy: #08284a;
        --orange: #f2a21a;
        --paper: #e9e8e2;
        --panel: #f6f3eb;
        --line: rgba(5,5,5,0.14);
        --muted: rgba(5,5,5,0.62);
    }
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; background: var(--paper); color: var(--ink); }
    .stApp { margin-top: -50px; background: var(--paper); color: var(--ink); }
    .css-1lcbmhc.e1fqkh3o4 { background: var(--paper); }
    h1, h2, h3, [data-testid="stMarkdownContainer"] h1, [data-testid="stMarkdownContainer"] h2, [data-testid="stMarkdownContainer"] h3 {
        font-family: 'Cormorant Garamond', serif;
        color: var(--ink);
        letter-spacing: 0;
    }

    .support-card { padding: 16px; border-radius: 8px; text-align: center; color: var(--panel); margin-bottom: 10px; font-weight: 800; font-size: 1rem; border: 1px solid rgba(5,5,5,0.18); }
    .s1 { background-color: var(--navy); }
    .s2 { background-color: var(--orange); color: var(--ink); }
    .s3 { background-color: var(--ink); }
    .section-spacer { height: 18px; }
    .news-panel { margin-top: 0; }
    .news-header { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 10px; }
    .news-title { color: var(--ink); font-size: 1.04rem; font-weight: 800; }
    .news-badge { flex: 0 0 auto; padding: 6px 10px; border-radius: 999px; background: var(--navy); color: var(--panel); border: 1px solid rgba(5,5,5,0.18); font-size: 0.8rem; font-weight: 800; }
    .news-insight { margin: 0 0 12px; padding: 12px 14px; border-radius: 8px; background: rgba(242,162,26,0.18); color: var(--ink); border: 1px solid rgba(242,162,26,0.42); line-height: 1.55; }
    .news-item { padding: 12px 0; border-bottom: 1px solid var(--line); }
    .news-item:last-child { border-bottom: 0; padding-bottom: 0; }
    .news-item a { color: var(--navy); text-decoration: none; font-size: 0.98rem; font-weight: 800; line-height: 1.45; }
    .news-item a:hover { color: var(--orange); text-decoration: underline; }
    .news-meta { margin-top: 6px; color: var(--muted); font-size: 0.84rem; }
    .news-empty { margin-top: 12px; padding: 14px; border-radius: 8px; background: rgba(5,5,5,0.04); border: 1px dashed var(--line); color: var(--muted); }

    .strategy-box {
        padding: 24px;
        border-radius: 8px;
        background-color: var(--panel);
        border: 1px solid var(--line);
        box-shadow: 0 18px 40px rgba(5,5,5,0.08);
        margin-top: 14px;
    }
    .stDataFrame, .stTable { border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--panel); }
    .page-header { padding: 30px 32px; border-radius: 8px; background: var(--panel); color: var(--ink); margin-bottom: 28px; box-shadow: 0 22px 55px rgba(5,5,5,.10); border: 1px solid var(--line); position: relative; overflow: hidden; }
    .page-header::before { content: ""; position: absolute; inset: 0 auto 0 0; width: 10px; background: linear-gradient(180deg, var(--ink), var(--navy), var(--orange)); }
    .brand-mark { font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 1.45rem; color: var(--navy); margin-bottom: 12px; }
    .hero-title { font-family: 'Cormorant Garamond', serif; margin: 0; font-size: 3rem; font-style: italic; line-height: 0.95; font-weight: 700; color: var(--ink); }
    .hero-copy { margin: 0.85rem 0 0; color: var(--muted); line-height: 1.6; max-width: 720px; }
    .page-header > h1, .page-header > p { display: none; }
    .page-header h1 { margin: 0; font-size: 3rem; font-style: italic; line-height: 0.95; }
    .page-header p { margin: 0.85rem 0 0; color: var(--muted); line-height: 1.6; max-width: 720px; }
    .asset-table-wrapper { background: var(--panel); border-radius: 8px; padding: 20px; box-shadow: 0 18px 40px rgba(5,5,5,.08); margin-bottom: 24px; overflow-x: auto; border: 1px solid var(--line); }
    .asset-table { width: 100%; border-collapse: collapse; font-size: 0.97rem; color: var(--ink); min-width: 720px; }
    .asset-table thead th { text-align: left; padding: 16px 14px; font-size: 0.95rem; font-weight: 800; color: var(--navy); border-bottom: 1px solid var(--line); }
    .asset-table tbody tr { transition: background 0.2s ease; }
    .asset-table tbody tr:hover { background: rgba(242,162,26,0.10); }
    .asset-table td { padding: 16px 14px; vertical-align: middle; border-bottom: 1px solid rgba(5,5,5,0.08); }
    .asset-name { display: flex; align-items: center; gap: 12px; }
    .asset-logo { width: 44px; height: 44px; border-radius: 50%; object-fit: cover; border: 1px solid var(--line); box-shadow: 0 8px 18px rgba(5,5,5,0.12); }
    .asset-title { font-size: 0.99rem; font-weight: 800; color: var(--ink); }
    .asset-subtitle { font-size: 0.88rem; color: var(--muted); margin-top: 2px; }
    .asset-value { font-weight: 700; }
    .asset-value.positive { color: var(--navy); }
    .asset-value.negative { color: #9d3b12; }
    .input-card { padding: 16px 14px; border-radius: 8px; background: rgba(5,5,5,0.035); border: 1px solid var(--line); text-align: center; margin-bottom: 10px; }
    .input-card .label { display: block; font-size: 0.95rem; font-weight: 800; color: var(--navy); margin-bottom: 10px; }
    .stButton>button { border-radius: 8px; padding: 10px 16px; background: var(--ink); color: var(--panel); }
    div[data-baseweb="select"] > div {
        background: #ffffff !important;
        border: 1px solid var(--line) !important;
        color: var(--ink) !important;
        min-height: 52px !important;
        font-size: 1.08rem !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="select"] div[role="button"] {
        color: var(--ink) !important;
    }
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input {
        color: var(--ink) !important;
        font-size: 1.08rem !important;
        font-weight: 700 !important;
    }
    div[data-testid="stSelectbox"] label,
    div[data-testid="stRadio"] label {
        color: var(--ink) !important;
        font-size: 1.08rem !important;
        font-weight: 800 !important;
    }
    div[data-testid="stSelectbox"] label p,
    div[data-testid="stRadio"] label p {
        color: var(--ink) !important;
        font-size: 1.08rem !important;
        font-weight: 800 !important;
    }
    div[role="radiogroup"] {
        gap: 8px !important;
        margin-top: 8px;
    }
    div[role="radiogroup"] label {
        min-height: 44px;
        padding: 8px 12px;
        border-radius: 8px;
        background: #ffffff;
        border: 1px solid var(--line);
    }
    div[role="radiogroup"] label p {
        color: var(--ink) !important;
        font-size: 1rem !important;
        font-weight: 800 !important;
    }
    .css-1hwfws3 { color: var(--ink) !important; }
    .css-1hwfws3 svg { fill: var(--ink) !important; }
    .st-bk { background: var(--paper) !important; }
    </style>
    """, unsafe_allow_html=True)

# 2. Asset Config
LOGO_DIR = os.path.join(os.path.dirname(__file__), "logos")

stock_configs = {
    "GC=F": {
        "name": "Gold",
        "logo_name": "GC=F",
        "logo_url": "https://img.icons8.com/color/96/gold-bars.png"
    },
    "QQQM": {
        "name": "Invesco Ndq 100",
        "logo_name": "QQQM",
        "logo_url": "https://img.icons8.com/color/96/stock-market.png"
    },
    "DGRO": {
        "name": "iShares Div Growth",
        "logo_name": "DGRO",
        "logo_url": "https://img.icons8.com/color/96/money-bag.png"
    },
    "SCHD": {
        "name": "Schwab US Dividend",
        "logo_name": "SCHD",
        "logo_url": "https://img.icons8.com/color/96/bank-building.png"
    },
    "JEPQ": {
        "name": "JPMorgan Equity",
        "logo_name": "JEPQ",
        "logo_url": "https://img.icons8.com/color/96/bank-cash.png"
    },
    "GPIQ": {
        "name": "Goldman Sachs NDQ",
        "logo_name": "GPIQ",
        "logo_url": "https://img.icons8.com/color/96/line-chart.png"
    },
    "GOOGL": {
        "name": "Alphabet Inc.",
        "logo_name": "GOOGL",
        "logo_url": "https://img.icons8.com/color/96/google-logo.png"
    },
    "TSM": {
        "name": "TSMC",
        "logo_name": "TSM",
        "logo_url": "https://img.icons8.com/color/96/microchip.png"
    },
    "VRT": {
        "name": "Vertiv Holdings",
        "logo_name": "VRT",
        "logo_url": "https://img.icons8.com/color/96/server-room.png"
    },
    "NVT": {
        "name": "nVent Electric",
        "logo_name": "NVT",
        "logo_url": "https://img.icons8.com/color/96/electricity.png"
    },
    "RKLB": {
        "name": "Rocket Lab USA",
        "logo_name": "RKLB",
        "logo_url": "https://img.icons8.com/color/96/rocket.png"
    }
}


def get_logo_path(symbol):
    if not os.path.isdir(LOGO_DIR):
        return None

    exact_candidates = [
        os.path.join(LOGO_DIR, f"{symbol}.png"),
        os.path.join(LOGO_DIR, f"{symbol}.jpg"),
        os.path.join(LOGO_DIR, f"{symbol}.jpeg"),
        os.path.join(LOGO_DIR, f"{symbol}.jfif")
    ]
    for path in exact_candidates:
        if os.path.exists(path):
            return path

    symbol_lower = symbol.lower()
    for fn in os.listdir(LOGO_DIR):
        name, ext = os.path.splitext(fn)
        if ext.lower() not in {'.png', '.jpg', '.jpeg', '.jfif'}:
            continue
        if name.lower() == symbol_lower or name.lower().startswith(symbol_lower) or symbol_lower in name.lower():
            return os.path.join(LOGO_DIR, fn)

    return None


def encode_logo_to_data_uri(path, fallback_url):
    if path and os.path.exists(path):
        ext = os.path.splitext(path)[1].lower()
        mime_type = 'image/png' if ext == '.png' else 'image/jpeg'
        try:
            with open(path, 'rb') as f:
                encoded = base64.b64encode(f.read()).decode('utf-8')
            return f"data:{mime_type};base64,{encoded}"
        except Exception:
            return fallback_url
    return fallback_url


def get_news_value(news_item, key, default=""):
    if key in news_item:
        return news_item.get(key, default) or default
    content = news_item.get("content", {})
    if isinstance(content, dict):
        return content.get(key, default) or default
    return default


def format_news_time(value):
    if not value:
        return ""
    try:
        if isinstance(value, str):
            return value.replace("T", " ").replace("Z", " UTC")[:20]
        return datetime.fromtimestamp(value).strftime("%d %b %Y %H:%M")
    except Exception:
        return ""


def normalize_news_item(news_item):
    title = get_news_value(news_item, "title")
    publisher = get_news_value(news_item, "publisher") or get_news_value(news_item, "provider")
    link = get_news_value(news_item, "link")
    publish_time = get_news_value(news_item, "providerPublishTime") or get_news_value(news_item, "pubDate")

    canonical_url = get_news_value(news_item, "canonicalUrl")
    if isinstance(canonical_url, dict):
        link = canonical_url.get("url") or link

    provider = get_news_value(news_item, "provider")
    if isinstance(provider, dict):
        publisher = provider.get("displayName") or publisher

    return {
        "title": title,
        "publisher": publisher or "Yahoo Finance",
        "link": link,
        "published": format_news_time(publish_time)
    }


@st.cache_data(ttl=86400)
def get_asset_news(symbol, limit=4):
    try:
        news_items = yf.Ticker(symbol).news or []
    except Exception:
        return []

    normalized = []
    for item in news_items:
        parsed = normalize_news_item(item)
        if parsed["title"]:
            normalized.append(parsed)
        if len(normalized) >= limit:
            break
    return normalized


def build_news_insight(news_items):
    if not news_items:
        return "No recent Yahoo Finance headlines were found for this asset."

    text = " ".join(item["title"].lower() for item in news_items)
    positive_words = ["beat", "growth", "upgrade", "surge", "record", "profit", "bullish", "raises", "strong"]
    negative_words = ["miss", "cut", "downgrade", "fall", "drop", "risk", "weak", "lawsuit", "warning"]
    positive_count = sum(word in text for word in positive_words)
    negative_count = sum(word in text for word in negative_words)

    if positive_count > negative_count:
        tone = "Constructive news tone"
    elif negative_count > positive_count:
        tone = "Cautious news tone"
    else:
        tone = "Mixed news tone"

    return f"{tone} based on the latest headlines. Read it alongside S1-S3 support levels and volume before making a decision."


def render_news_panel(symbol, asset_name):
    news_items = get_asset_news(symbol)
    insight = html.escape(build_news_insight(news_items))

    if news_items:
        rows = []
        for item in news_items:
            title = html.escape(item["title"])
            publisher = html.escape(item["publisher"])
            published = html.escape(item["published"])
            link = html.escape(item["link"] or "#")
            meta = " | ".join(part for part in [publisher, published] if part)
            rows.append(f"""
<div class='news-item'>
<a href='{link}' target='_blank' rel='noopener noreferrer'>{title}</a>
<div class='news-meta'>{meta}</div>
</div>""")
        content = "".join(rows)
    else:
        content = "<div class='news-empty'>No fresh headlines are available right now. Try refreshing again later.</div>"

    return f"""
<div class='news-panel'>
<div class='news-header'>
<div class='news-title'>Investor News: {html.escape(asset_name)}</div>
<div class='news-badge'>{html.escape(symbol)}</div>
</div>
<div class='news-insight'>{insight}</div>
{content}
</div>
""".strip()


@st.cache_data(ttl=60)
def get_master_data(symbols):
    rows = []
    for s in symbols:
        try:
            t = yf.Ticker(s)
            info = t.info
            hist = t.history(period="5d")
            curr = info.get("currentPrice") or info.get("navPrice") or hist['Close'].iloc[-1]
            logo_path = get_logo_path(s)
            logo_uri = encode_logo_to_data_uri(logo_path, stock_configs[s]["logo_url"])
            rows.append({
                "Logo": logo_uri,
                "Ticker": s,
                "Price": curr,
                "% Change": info.get("regularMarketChangePercent", 0) or 0,
                "Div Yield (%)": (info.get("trailingAnnualDividendYield", 0) or 0) * 100,
                "Market Cap (B)": (info.get("marketCap") or info.get("totalAssets") or 0) / 1e9
            })
        except: continue
    return pd.DataFrame(rows)

# 3. Sidebar & Logic 
# -------------------------------------------------------------------
# -------------------------------------------------------------------
fx_rate = st.sidebar.number_input("Exchange Rate (USD/THB):", value=36.5, step=0.1, key="sb_fx")
if "ps_usd" not in st.session_state:
    st.session_state.ps_usd = 1000.0
if "ps_thb" not in st.session_state:
    st.session_state.ps_thb = 1000.0 * fx_rate
    
if "dca_usd" not in st.session_state:
    st.session_state.dca_usd = 500.0
if "dca_thb" not in st.session_state:
    st.session_state.dca_thb = 500.0 * fx_rate

def sync_ps_from_usd():
    st.session_state.ps_thb = st.session_state.ps_usd * fx_rate

def sync_ps_from_thb():
    st.session_state.ps_usd = st.session_state.ps_thb / fx_rate

def sync_dca_from_usd():
    st.session_state.dca_thb = st.session_state.dca_usd * fx_rate

def sync_dca_from_thb():
    st.session_state.dca_usd = st.session_state.dca_thb / fx_rate
# -------------------------------------------------------------------

if 'ps_budget_usd' not in st.session_state: st.session_state.ps_budget_usd = 1000.0
if 'dca_budget_usd' not in st.session_state: st.session_state.dca_budget_usd = 500.0

def ps_usd_changed(): st.session_state.ps_budget_usd = st.session_state.ps_in_usd
def ps_thb_changed(): st.session_state.ps_budget_usd = st.session_state.ps_in_thb / fx_rate
def dca_usd_changed(): st.session_state.dca_budget_usd = st.session_state.dca_in_usd
def dca_thb_changed(): st.session_state.dca_budget_usd = st.session_state.dca_in_thb / fx_rate
# ----------------------------------------------------------------------

df = get_master_data(list(stock_configs.keys()))

st.markdown("""
<div class="page-header">
  <div class="brand-mark">Portfolio Atelier</div>
  <div class="hero-title">Strategy, Refined</div>
  <div class="hero-copy">Clean allocation, support levels, and daily market context for every asset in your watchlist.</div>
</div>
""", unsafe_allow_html=True)

asset_rows = []
for _, row in df.iterrows():
    ticker = row['Ticker']
    asset_name = stock_configs[ticker]['name']
    logo = row['Logo']
    change_color = "asset-value positive" if row['% Change'] >= 0 else "asset-value negative"
    asset_rows.append(f"""
<tr>
<td>
<div class='asset-name'>
<img src='{logo}' class='asset-logo' alt='{asset_name} logo'>
<div>
<div class='asset-title'>{asset_name}</div>
<div class='asset-subtitle'>{ticker}</div>
</div>
</div>
</td>
<td class='asset-value'>${row['Price']:,.2f}</td>
<td class='{change_color}'>{row['% Change']:+.2f}%</td>
<td>{row['Div Yield (%)']:,.2f}%</td>
<td>${row['Market Cap (B)']:,.2f}B</td>
</tr>""")

asset_html = f"""
<div class='asset-table-wrapper'>
<table class='asset-table'>
<thead>
<tr>
<th>Asset</th>
<th>Price</th>
<th>Change</th>
<th>Div Yield</th>
<th>Market Cap</th>
</tr>
</thead>
<tbody>
{''.join(asset_rows)}
</tbody>
</table>
</div>
""".strip()

st.markdown(asset_html, unsafe_allow_html=True)

# 4. Analysis & Chart Section
st.divider()
c1, c2 = st.columns([1.5, 2.5])

with c1:
    asset_options = [f"{stock_configs[s]['name']} ({s})" for s in stock_configs]
    selected_asset = st.selectbox("Select asset:", asset_options, key="main_target")
    target = selected_asset.split("(")[-1].replace(")", "")
    sel_p = st.radio("Timeframe:", ["1d","5d","1mo","3mo","6mo","1y"], index=0, horizontal=True, key="main_tf")
    
    try:
        current_row = df[df['Ticker'] == target].iloc[0]
        current_price = current_row['Price']
        change_pct = current_row['% Change']
    except:
        current_price = 0.0
        change_pct = 0.0
        st.warning("No price data is available for this asset.")
    
    change_color = "#08284a" if change_pct >= 0 else "#9d3b12"

    t_obj = yf.Ticker(target)
    h_data = pd.DataFrame()
    try:
        h_data = t_obj.history(period="1mo")
    except Exception:
        h_data = pd.DataFrame()

    if not h_data.empty and {'High', 'Low', 'Close'}.issubset(h_data.columns):
        high, low, close = h_data['High'].max(), h_data['Low'].min(), h_data['Close'].iloc[-1]
        pivot = (high + low + close) / 3
        s1 = (2 * pivot) - high
        s2 = pivot - (high - low)
        s3 = low - 2 * (high - pivot)
    else:
        high = low = close = current_price
        pivot = close
        s1 = s2 = s3 = close
        st.warning("No 1-month support analysis data is available for this asset.")

with c2:
    st.markdown(f"<h2 style='margin:0;'>{target} | ${current_price:,.2f} <span style='color:{change_color}; font-size:20px;'>({change_pct:+.2f}%)</span></h2>", unsafe_allow_html=True)

    chart_data = pd.DataFrame()
    try:
        chart_data = t_obj.history(period="1d", interval="60m") if sel_p == "1d" else t_obj.history(period=sel_p)
    except Exception:
        chart_data = pd.DataFrame()

    if sel_p == "1d" and chart_data.empty:
        try:
            chart_data = t_obj.history(period="5d", interval="60m")
        except Exception:
            chart_data = pd.DataFrame()

    delta_info = None
    if sel_p == "1d" and not chart_data.empty and 'Open' in chart_data.columns:
        open_price = chart_data['Open'].iloc[0]
        last_price = chart_data['Close'].iloc[-1]
        today_delta = last_price - open_price
        today_delta_pct = today_delta / open_price * 100 if open_price else 0
        today_color = "#08284a" if today_delta >= 0 else "#9d3b12"
        today_icon = "UP" if today_delta >= 0 else "DOWN"
        st.markdown(
            f"<div style='margin:12px 0 8px; padding:16px 18px; border-radius:8px; background:#f6f3eb; display:flex; justify-content:space-between; align-items:center; border:1px solid rgba(5,5,5,0.14);'>"
            f"<span style='font-size:0.96rem; color:#050505; font-weight:800;'>Today (open to current/close)</span>"
            f"<span style='font-size:0.98rem; color:{today_color}; font-weight:700;'>{today_icon} ${today_delta:,.2f} ({today_delta_pct:+.2f}%)</span>"
            f"</div>", unsafe_allow_html=True)
        delta_info = (open_price, today_color)

    if chart_data.empty:
        st.warning("No chart data is available for this asset.")
    else:
        # Check required columns
        required_cols = ['Close', 'Volume', 'Open']
        if not all(col in chart_data.columns for col in required_cols):
            st.warning("Chart data is incomplete for this asset.")
        else:
            y_range = [chart_data['Close'].min() * 0.999, chart_data['Close'].max() * 1.001]

            fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.72, 0.28], vertical_spacing=0.08)
            fig.add_trace(
                go.Scatter(
                    x=chart_data.index,
                    y=chart_data['Close'],
                    mode='lines+markers',
                    fill='tozeroy',
                    fillcolor='rgba(8,40,74,0.16)' if change_color == '#08284a' else 'rgba(242,162,26,0.20)',
                    marker=dict(color=change_color, size=6),
                    line=dict(color=change_color, width=3),
                    showlegend=False,
                    hovertemplate='%{x}<br><b>%{y:$,.2f}</b><extra></extra>'
                ),
                row=1, col=1
            )

            volume_color = ["#08284a" if chart_data['Close'].iloc[i] >= chart_data['Open'].iloc[i] else "#f2a21a" for i in range(len(chart_data))]
            fig.add_trace(
                go.Bar(
                    x=chart_data.index,
                    y=chart_data['Volume'],
                    marker_color=volume_color,
                    name='Volume',
                    hovertemplate='%{x}<br><b>%{y:,.0f}</b><extra></extra>'
                ),
                row=2, col=1
            )

            if sel_p == "1d" and delta_info:
                open_price, _ = delta_info
                fig.add_hline(
                    y=open_price,
                    line=dict(color="#050505", width=1, dash="dash"),
                    annotation_text="Market Open",
                    annotation_position="bottom right",
                    row=1, col=1
                )

            fig.update_layout(
                height=420,
                margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor='#e9e8e2',
                plot_bgcolor='#e9e8e2',
                template='plotly_white',
                font=dict(color='#050505', family='Inter'),
                xaxis=dict(showgrid=True, gridcolor='rgba(5,5,5,0.10)', showline=False, zeroline=False, color='#050505'),
                xaxis2=dict(showgrid=False, showline=False, zeroline=False, color='#050505'),
                yaxis=dict(showgrid=True, gridcolor='rgba(5,5,5,0.10)', title='Price', color='#050505', range=y_range, ticks='outside', showline=False),
                yaxis2=dict(showgrid=False, title='Volume', tickformat=',.0f', color='#050505'),
                legend=dict(font=dict(color='#050505'), orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
            )
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

# 5. Position Sizing & DCA
st.divider()
with st.container():
    plan1, plan2 = st.columns(2, gap="large")
    with plan1:
        st.subheader("Position Sizing")
        st.markdown("<div class='strategy-box'>", unsafe_allow_html=True)

        col_u, col_t = st.columns(2, gap="small")
        with col_u:
            st.markdown("<div class='input-card'><span class='label'>USD</span></div>", unsafe_allow_html=True)
            st.number_input("ps_usd_input", key="ps_usd", step=100.0, on_change=sync_ps_from_usd, label_visibility="collapsed")

        with col_t:
            st.markdown("<div class='input-card'><span class='label'>THB</span></div>", unsafe_allow_html=True)
            st.number_input("ps_thb_input", key="ps_thb", step=1000.0, on_change=sync_ps_from_thb, label_visibility="collapsed")

        budget_usd = st.session_state.ps_usd
        strategy = st.selectbox("Entry plan:", ["30:30:40", "40:60", "Custom"], key="ps_strat")
        ratios = [30, 30, 40] if strategy == "30:30:40" else [40, 60] if strategy == "40:60" else [100]

        st.write("**Planned entries:**")
        for i, r in enumerate(ratios):
            amt = budget_usd * (r/100)
            st.write(f"**Entry {i+1} ({r}%):** THB {amt*fx_rate:,.2f} (${amt:,.2f})")

        st.markdown("</div>", unsafe_allow_html=True)

    with plan2:
        st.subheader("DCA Allocation")
        st.markdown("<div class='strategy-box'>", unsafe_allow_html=True)

        col_du, col_dt = st.columns(2, gap="small")
        with col_du:
            st.markdown("<div class='input-card'><span class='label'>USD</span></div>", unsafe_allow_html=True)
            st.number_input("dca_usd_input", key="dca_usd", step=50.0, on_change=sync_dca_from_usd, label_visibility="collapsed")

        with col_dt:
            st.markdown("<div class='input-card'><span class='label'>THB</span></div>", unsafe_allow_html=True)
            st.number_input("dca_thb_input", key="dca_thb", step=1000.0, on_change=sync_dca_from_thb, label_visibility="collapsed")

        dca_usd = st.session_state.dca_usd
        selected_dca = st.multiselect("Assets for DCA:", list(stock_configs.keys()), default=["QQQM", "SCHD"], key="dca_select")

        if selected_dca:
            dca_data = []
            for asset in selected_dca:
                each_usd = dca_usd / len(selected_dca)
                dca_data.append({
                    "Ticker": asset,
                    "THB": f"THB {each_usd*fx_rate:,.2f}",
                    "USD": f"${each_usd:,.2f}"
                })
            st.dataframe(pd.DataFrame(dca_data), use_container_width=True)
        else:
            st.info("Select at least one asset to build a DCA plan.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-spacer'></div>", unsafe_allow_html=True)
    support_col, news_col = st.columns(2, gap="large")

    with support_col:
        st.subheader("Key Support Levels")
        st.markdown("<div class='strategy-box'>", unsafe_allow_html=True)
        st.markdown(f"<div class='support-card s1'>S1: ${s1:,.2f} (THB {s1*fx_rate:,.0f})</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='support-card s2'>S2: ${s2:,.2f} (THB {s2*fx_rate:,.0f})</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='support-card s3'>S3: ${s3:,.2f} (THB {s3*fx_rate:,.0f})</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with news_col:
        st.subheader("Latest News")
        st.markdown("<div class='strategy-box'>", unsafe_allow_html=True)
        news_asset_options = [f"{stock_configs[s]['name']} ({s})" for s in stock_configs]
        selected_news_asset = st.selectbox("News asset:", news_asset_options, key="news_target")
        news_target = selected_news_asset.split("(")[-1].replace(")", "")
        st.markdown(render_news_panel(news_target, stock_configs[news_target]["name"]), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

st.caption(f"Update: {datetime.now().strftime('%H:%M:%S')} | FX: 1 USD = {fx_rate} THB | Data by Yahoo Finance")
