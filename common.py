# -*- coding: utf-8 -*-
"""Hàm và đường dẫn dùng chung cho các trang."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # vẽ không cần cửa sổ (chạy trên máy chủ)
import matplotlib.pyplot as plt
import streamlit as st

GOC = Path(__file__).resolve().parent
DATA = GOC / "data"
ASSETS = GOC / "assets"


def hien_hinh(fig):
    """Đưa hình matplotlib lên trang rồi giải phóng bộ nhớ."""
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)


def the_html(html: str):
    st.markdown(html, unsafe_allow_html=True)
