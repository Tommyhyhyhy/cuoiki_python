# -*- coding: utf-8 -*-
import streamlit as st

from common import ASSETS

c1, c2 = st.columns([1, 6], vertical_alignment="center")
with c1:
    st.image(str(ASSETS / "logo_ued.png"), width=110)
with c2:
    st.title("Lập trình Python nâng cao")
    st.markdown("**Huỳnh Tuấn Kiệt** · Lớp 25CKDL · Bài tập cuối kỳ")

st.markdown(
    """
Trang web này đưa toàn bộ bốn bài lên mạng. Khác với bản HTML + JavaScript trước đây,
**mọi phép tính đều do chính code Python của bài chạy trên máy chủ**:
`numpy`, `pandas`, `scipy`, `scikit-learn`, `matplotlib`, `seaborn`.
Các nút điều khiển (thay cho `ipywidgets` trong notebook) được làm bằng **Streamlit**;
mỗi lần bạn đổi một tham số, Python tính lại và vẽ lại kết quả.
"""
)

st.divider()

bai = [
    ("trang/bai1_brown.py", "Bài 1 · Chuyển động Brown",
     "Mô phỏng hạt bụi chuyển động Brown trong hộp kín 3 chiều, phản xạ ở thành hộp. "
     "Đổi số hạt, số bước, σ, kích thước hộp và xem đường đi theo từng bước."),
    ("trang/bai2_co_phieu.py", "Bài 2 · Cổ phiếu ABC",
     "Bảng điều khiển phân tích giá cổ phiếu ABC (365 phiên): lọc theo thời gian, MA, "
     "dải Bollinger, biểu đồ đường/nến/phân phối, bảng số liệu và xuất CSV."),
    ("trang/bai3_cholesterol.py", "Bài 3 · Hồi quy Cholesterol",
     "Tương quan, ba mô hình hồi quy tuyến tính (scikit-learn), kiểm định chéo LOO, "
     "máy tính BMI và dự đoán cholesterol."),
    ("trang/bai4_lamphat_gdp.py", "Bài 4 · Lạm phát và GDP",
     "Trực quan hóa bằng seaborn và phân tích quan hệ giữa lạm phát và tăng trưởng GDP "
     "của Việt Nam 1996–2024, kèm kiểm định Pearson/Spearman và tương quan trượt."),
]

cot = st.columns(2)
for i, (duong_dan, ten, mo_ta) in enumerate(bai):
    with cot[i % 2]:
        with st.container(border=True):
            st.subheader(ten)
            st.write(mo_ta)
            st.page_link(duong_dan, label="Mở bài", icon=":material/arrow_forward:")

st.caption("Mã nguồn gốc của từng bài nằm trong thư mục `nop_bai/ma_nguon` của dự án.")
