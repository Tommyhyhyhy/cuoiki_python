# -*- coding: utf-8 -*-
"""
Ứng dụng web Streamlit cho bài cuối kỳ Lập trình Python nâng cao.
Mọi thuật toán (mô phỏng, thống kê, hồi quy, vẽ biểu đồ) đều chạy bằng Python
trên máy chủ: numpy, pandas, scipy, scikit-learn, matplotlib, seaborn.

Chạy trên máy:   streamlit run app.py
"""
import streamlit as st

st.set_page_config(
    page_title="Lập trình Python nâng cao · Huỳnh Tuấn Kiệt",
    page_icon="🐍",
    layout="wide",
)

trang = st.navigation(
    [
        st.Page("trang/trang_chu.py", title="Trang chủ", icon=":material/home:", default=True),
        st.Page("trang/bai1_brown.py", title="Bài 1 · Chuyển động Brown", icon=":material/scatter_plot:"),
        st.Page("trang/bai2_co_phieu.py", title="Bài 2 · Cổ phiếu ABC", icon=":material/candlestick_chart:"),
        st.Page("trang/bai3_cholesterol.py", title="Bài 3 · Hồi quy Cholesterol", icon=":material/monitor_heart:"),
        st.Page("trang/bai4_lamphat_gdp.py", title="Bài 4 · Lạm phát và GDP", icon=":material/trending_up:"),
    ]
)

with st.sidebar:
    st.caption("Huỳnh Tuấn Kiệt · Lớp 25CKDL")
    st.caption("Thuật toán chạy bằng Python trên máy chủ Streamlit.")

trang.run()
