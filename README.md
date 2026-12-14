# Lập trình Python nâng cao · Web Streamlit

Ứng dụng web cho 4 bài cuối kỳ. Mọi thuật toán chạy bằng **Python trên máy chủ**
(numpy, pandas, scipy, scikit-learn, matplotlib, seaborn), giao diện làm bằng Streamlit.

```
streamlit_app/
├── app.py                 ← tệp chính (điều hướng giữa các trang)
├── common.py              ← hàm dùng chung
├── requirements.txt       ← thư viện cần cài
├── .streamlit/config.toml ← màu giao diện
├── trang/                 ← 5 trang: trang chủ + 4 bài
├── data/                  ← 4 tệp CSV
└── assets/                ← logo, video bài 1
```

## Chạy thử trên máy

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```
Trình duyệt sẽ mở http://localhost:8501

## Đưa lên web (miễn phí, Streamlit Community Cloud)

1. **Tạo repo GitHub**: vào https://github.com/new, đặt tên (ví dụ `python-nang-cao`), chọn **Public**, bấm *Create repository*.
2. **Tải code lên**: trong repo mới bấm *uploading an existing file*, kéo **toàn bộ nội dung bên trong** thư mục `streamlit_app`
   (gồm `app.py`, `common.py`, `requirements.txt`, các thư mục `trang`, `data`, `assets`, `.streamlit`) vào, rồi *Commit changes*.
   - Thư mục `.streamlit` bị Windows ẩn khi kéo thả: nếu thiếu, bấm *Add file → Create new file*, gõ tên `.streamlit/config.toml` và dán nội dung tệp đó vào. (Thiếu tệp này app vẫn chạy, chỉ khác màu.)
3. **Deploy**: vào https://share.streamlit.io, đăng nhập bằng GitHub → *Create app* → *Deploy a public app from GitHub*:
   - Repository: `<tên GitHub>/python-nang-cao`
   - Branch: `main`
   - Main file path: `app.py`
   - (Advanced settings) Python version: 3.12
   - Đặt địa chỉ tuỳ ý, ví dụ `python-nang-cao-kiet.streamlit.app`, rồi bấm **Deploy**.
4. Chờ 2–5 phút để máy chủ cài thư viện. Xong sẽ có đường link gửi cho thầy/cô và bạn bè.

Mỗi lần sửa code và đẩy lên GitHub, trang web tự cập nhật. App không có người dùng vài ngày sẽ "ngủ";
lần mở sau bấm *Yes, get this app back up* và đợi khoảng 30 giây.
