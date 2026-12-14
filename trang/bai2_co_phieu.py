# -*- coding: utf-8 -*-
"""
BÀI 2 · Bảng điều khiển phân tích biến động giá cổ phiếu ABC.
Chuyển từ ipywidgets (notebook) sang Streamlit; phần tính toán và vẽ giữ nguyên
pandas + matplotlib như bai2_dashboard.py.
"""
import datetime as dt

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import streamlit as st

from common import DATA, hien_hinh, the_html

FILE = "abc-15.csv"
START_DATE = "2025-01-01"   # ngày gán cho phiên đầu tiên (giả định)

INK, MUTED, LINE, ACCENT = "#111111", "#8a8a8a", "#e6e6e6", "#2f5bea"
UP, DOWN = "#1a9e5a", "#d6453d"
KIEU_MPL = {
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": LINE, "axes.labelcolor": MUTED,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": LINE, "grid.linewidth": 0.6,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.titlecolor": INK, "axes.titlelocation": "left",
    "legend.frameon": False, "legend.fontsize": 8,
}


# ---------------------------------------------------------------- 0 · Dữ liệu
@st.cache_data
def doc_du_lieu():
    raw = pd.read_csv(DATA / FILE, header=None).dropna(how="all")
    raw.columns = [f"P{i}" for i in range(1, raw.shape[1] + 1)]
    df = raw.copy()
    df.index = pd.date_range(START_DATE, periods=len(df), freq="D", name="Ngày")
    df["Open"] = raw["P1"].values
    df["Close"] = raw.iloc[:, -1].values
    df["High"] = raw.max(axis=1).values
    df["Low"] = raw.min(axis=1).values
    df["Mean"] = raw.mean(axis=1).values
    df["Range%"] = (df["High"] - df["Low"]) / df["Low"] * 100
    return raw, df


raw, df = doc_du_lieu()

PRICE_LABELS = {"Đóng cửa": "Close", "Mở cửa": "Open", "Cao nhất": "High",
                "Thấp nhất": "Low", "Trung bình": "Mean",
                **{f"Giá {c}": c for c in raw.columns}}
SORTS = {"Mới nhất": ("Ngày", False), "Cũ nhất": ("Ngày", True),
         "% tăng mạnh nhất": ("%", False), "% giảm mạnh nhất": ("%", True),
         "Biên độ lớn nhất": ("Range%", False)}
ROWS = {"10": 10, "20": 20, "50": 50, "100": 100, "Tất cả": 0}

NGAY_DAU, NGAY_CUOI = df.index[0].date(), df.index[-1].date()
DEFAULTS = {
    "b2_range": (NGAY_DAU, NGAY_CUOI), "b2_price": "Đóng cửa", "b2_chart": "Đường",
    "b2_ma_on": True, "b2_ma": 20, "b2_bb": False, "b2_thr": 0.0,
    "b2_dir": "Tất cả", "b2_sort": "Mới nhất", "b2_rows": "10",
}
for khoa, gt in DEFAULTS.items():
    st.session_state.setdefault(khoa, gt)


def dat_lai():
    for khoa, gt in DEFAULTS.items():
        st.session_state[khoa] = gt


def fmt(x):
    return f"{x:,.0f}".replace(",", ".")


# ---------------------------------------------------------------- Giao diện
st.title("Bài 2 · Phân tích biến động giá cổ phiếu ABC")
st.caption(f"{FILE} · {len(df)} phiên · {NGAY_DAU:%d/%m/%Y} → {NGAY_CUOI:%d/%m/%Y}. "
           "Mỗi dòng là một phiên, 7 cột là 7 mức giá trong phiên (P1…P7): "
           "Mở cửa = P1, Đóng cửa = P7, Cao/Thấp = max/min, Biên độ = (High − Low)/Low.")

cot_trai, cot_phai = st.columns([1, 3.2], gap="large")

# ① Bộ lọc & nút điều khiển
with cot_trai:
    st.markdown("##### ① Bộ lọc & điều khiển")
    st.slider("Khoảng thời gian", min_value=NGAY_DAU, max_value=NGAY_CUOI,
              format="DD/MM/YY", key="b2_range")
    st.selectbox("Chỉ tiêu giá", list(PRICE_LABELS), key="b2_price")
    st.radio("Kiểu biểu đồ", ["Đường", "Nến", "Phân phối"], horizontal=True, key="b2_chart")
    st.markdown("**Chỉ báo**")
    st.checkbox("Đường trung bình động (MA)", key="b2_ma_on")
    st.slider("Số phiên MA", 3, 60, key="b2_ma",
              disabled=not (st.session_state.b2_ma_on or st.session_state.b2_bb))
    st.checkbox("Dải Bollinger (MA ± 2σ)", key="b2_bb")
    st.slider("Lọc phiên có |% thay đổi| ≥", 0.0, 15.0, step=0.5, format="%.1f", key="b2_thr")
    st.radio("Chiều biến động", ["Tất cả", "Tăng", "Giảm"], horizontal=True, key="b2_dir")
    st.selectbox("Sắp xếp bảng", list(SORTS), key="b2_sort")
    st.selectbox("Số dòng hiển thị", list(ROWS), key="b2_rows")

ss = st.session_state
ten_gia = ss.b2_price
n_ma = ss.b2_ma
nguong = ss.b2_thr


# ---------------------------------------------------------------- 3 · Tính toán theo bộ lọc
def compute():
    col = PRICE_LABELS[ten_gia]
    start, end = (pd.Timestamp(x) for x in ss.b2_range)
    d = df.copy()
    d["Giá"] = d[col]
    d["Thay đổi"] = d["Giá"].diff()
    d["%"] = d["Giá"].pct_change() * 100
    d["MA"] = d["Giá"].rolling(n_ma).mean()
    d["SD"] = d["Giá"].rolling(n_ma).std()
    d = d.loc[start:end]       # tính MA trên toàn chuỗi rồi mới cắt → không mất MA đầu kỳ

    m = d["%"].abs() >= nguong
    if ss.b2_dir == "Tăng":
        m &= d["%"] > 0
    elif ss.b2_dir == "Giảm":
        m &= d["%"] < 0
    return d, d[m]


d, sel = compute()

with cot_trai:
    b1, b2 = st.columns(2)
    b1.button("↺ Đặt lại", on_click=dat_lai, width="stretch")
    s, e = ss.b2_range
    b2.download_button(
        "⬇ Xuất CSV",
        data=sel.drop(columns=["SD"]).to_csv(encoding="utf-8-sig").encode("utf-8-sig"),
        file_name=f"abc_loc_{s:%Y%m%d}_{e:%Y%m%d}.csv",
        mime="text/csv", type="primary", width="stretch",
    )


# ---------------------------------------------------------------- KPI
def kpi_card(name, value, color=INK):
    return (f'<div style="flex:1;min-width:120px;padding:10px 14px;border:1px solid {LINE};border-radius:6px">'
            f'<div style="font-size:11px;color:{MUTED}">{name}</div>'
            f'<div style="font-size:18px;font-weight:600;color:{color};margin-top:2px">{value}</div></div>')


def render_kpi(d):
    p = d["Giá"]
    chg = (p.iloc[-1] / p.iloc[0] - 1) * 100
    r = d["%"].dropna()
    cards = [
        kpi_card("Giá đầu kỳ", fmt(p.iloc[0])),
        kpi_card("Giá cuối kỳ", fmt(p.iloc[-1])),
        kpi_card("Thay đổi kỳ", f"{chg:+.2f}%", UP if chg >= 0 else DOWN),
        kpi_card("Cao nhất", fmt(d["High"].max())),
        kpi_card("Thấp nhất", fmt(d["Low"].min())),
        kpi_card("Độ biến động σ/ngày", f"{r.std():.2f}%"),
        kpi_card("Phiên tăng / giảm", f'<span style="color:{UP}">{(r > 0).sum()}</span>'
                                       f' / <span style="color:{DOWN}">{(r < 0).sum()}</span>'),
    ]
    the_html(f'<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px">{"".join(cards)}</div>')


# ---------------------------------------------------------------- ③ Biểu đồ
def draw_candles(ax, d):
    up = d["Close"] >= d["Open"]
    width = 0.7 if len(d) < 120 else 0.9
    x = mdates.date2num(d.index)
    for ok, c in ((up, UP), (~up, DOWN)):
        ax.vlines(x[ok], d["Low"][ok], d["High"][ok], color=c, linewidth=0.7)
        ax.bar(x[ok], (d["Close"] - d["Open"])[ok].abs().clip(lower=1e-9),
               bottom=d[["Open", "Close"]].min(axis=1)[ok], width=width, color=c, linewidth=0)
    ax.xaxis_date()


def render_chart(d, sel):
    with plt.rc_context(KIEU_MPL):
        if ss.b2_chart == "Phân phối":
            r = d["%"].dropna()
            fig, ax = plt.subplots(figsize=(10, 4.6))
            ax.hist(r, bins=40, color=ACCENT, alpha=.85, edgecolor="white", linewidth=.5)
            for v, ls, txt in ((r.mean(), "-", "TB"), (r.mean() + r.std(), ":", "+1σ"),
                               (r.mean() - r.std(), ":", "−1σ")):
                ax.axvline(v, color=INK, linestyle=ls, linewidth=.8)
                ax.text(v, ax.get_ylim()[1] * .97, f" {txt} {v:+.2f}% ", fontsize=8, color=INK, va="top",
                        ha="right" if txt == "+1σ" else "left")
            if nguong > 0:
                ax.axvspan(r.min() - 1, -nguong, color=DOWN, alpha=.06)
                ax.axvspan(nguong, r.max() + 1, color=UP, alpha=.06)
                ax.set_xlim(r.min() - .5, r.max() + .5)
            ax.set_title(f"Phân phối % thay đổi theo phiên — {ten_gia}")
            ax.set_xlabel("% thay đổi"); ax.set_ylabel("Số phiên")
            hien_hinh(fig)
            return

        fig, (ax, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True,
                                      gridspec_kw={"height_ratios": [3, 1], "hspace": .08})
        if ss.b2_chart == "Nến":
            draw_candles(ax, d)
        else:
            ax.plot(d.index, d["Giá"], color=INK, linewidth=1.2, label=ten_gia)
            ax.fill_between(d.index, d["Low"], d["High"], color=INK, alpha=.06,
                            linewidth=0, label="Biên độ trong phiên")
        if ss.b2_ma_on:
            ax.plot(d.index, d["MA"], color=ACCENT, linewidth=1.2, label=f"MA{n_ma}")
        if ss.b2_bb:
            ax.fill_between(d.index, d["MA"] - 2 * d["SD"], d["MA"] + 2 * d["SD"],
                            color=ACCENT, alpha=.08, linewidth=0, label="Bollinger ±2σ")
        if len(sel) and (nguong > 0 or ss.b2_dir != "Tất cả"):
            ax.scatter(sel.index, sel["Giá"], s=16, zorder=5, color=np.where(sel["%"] > 0, UP, DOWN),
                       label="Phiên thoả bộ lọc")
        ax.set_title(f"Diễn biến giá — {ten_gia}")
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: fmt(v)))
        ax.legend(loc="upper left", ncol=3)

        ax2.bar(d.index, d["%"], color=np.where(d["%"] >= 0, UP, DOWN), width=.8)
        if nguong > 0:
            for s_ in (1, -1):
                ax2.axhline(s_ * nguong, color=MUTED, linestyle="--", linewidth=.7)
        ax2.axhline(0, color=INK, linewidth=.6)
        ax2.set_ylabel("% / phiên")
        loc = mdates.AutoDateLocator(minticks=4, maxticks=8)
        ax2.xaxis.set_major_locator(loc)
        ax2.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc, show_offset=False))
        hien_hinh(fig)


# ---------------------------------------------------------------- ② Bảng số liệu
def render_table(sel):
    key, asc = SORTS[ss.b2_sort]
    t = sel.reset_index().sort_values(key, ascending=asc)
    so_dong = ROWS[ss.b2_rows]
    if so_dong:
        t = t.head(so_dong)
    t = t[["Ngày", "Open", "High", "Low", "Close", "Giá", "Thay đổi", "%", "Range%"]]
    cot_gia = ten_gia
    t.columns = ["Ngày", "Mở", "Cao", "Thấp", "Đóng", cot_gia, "± Giá", "± %", "Biên độ %"]

    color = lambda v: f"color:{UP}" if v > 0 else (f"color:{DOWN}" if v < 0 else "")
    sty = (t.style.hide(axis="index")
           .format({"Ngày": "{:%d/%m/%Y}", "± %": "{:+.2f}", "Biên độ %": "{:.2f}",
                    "± Giá": lambda v: "" if pd.isna(v) else f"{v:+,.0f}".replace(",", "."),
                    **{c: fmt for c in ["Mở", "Cao", "Thấp", "Đóng", cot_gia]}},
                   na_rep="—")
           .map(color, subset=["± Giá", "± %"])
           .set_table_styles([
               {"selector": "", "props": "border-collapse:collapse;width:100%;font-size:12px;"
                                         "font-variant-numeric:tabular-nums"},
               {"selector": "th", "props": f"text-align:right;font-weight:500;color:{MUTED};"
                                           f"padding:6px 10px;border-bottom:1px solid {INK}"},
               {"selector": "td", "props": f"text-align:right;padding:5px 10px;border-bottom:1px solid {LINE}"},
               {"selector": "th:first-child, td:first-child", "props": "text-align:left"},
           ]))
    st.caption(f"{len(sel)} phiên thoả bộ lọc · hiển thị {len(t)}")
    the_html(f'<div style="max-height:520px;overflow:auto">{sty.to_html()}</div>')


with cot_phai:
    st.markdown("##### Tổng quan kỳ")
    if len(d) < 2:
        st.warning("Khoảng thời gian quá ngắn, hãy chọn ít nhất 2 phiên.")
        st.stop()
    render_kpi(d)
    st.markdown("##### ③ Biểu đồ")
    render_chart(d, sel)
    st.markdown("##### ② Bảng số liệu")
    render_table(sel)
