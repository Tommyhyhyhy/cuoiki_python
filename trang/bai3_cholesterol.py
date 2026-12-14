# -*- coding: utf-8 -*-
"""
BÀI 3 · Hồi quy tuyến tính Cholesterol theo tuổi và BMI (scikit-learn).
Phần tính toán giữ nguyên bai3_hoi_quy_cholesterol.py; widget ipywidgets → Streamlit.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import LeaveOneOut, cross_val_predict, train_test_split

from common import DATA, hien_hinh, the_html

INK, MUTED, LINE = "#111111", "#9a9a9a", "#e6e6e6"
KIEU_MPL = {
    "figure.dpi": 110, "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": LINE, "grid.linewidth": 0.6,
    "axes.titleweight": "regular", "axes.titlesize": 11,
}


# ---------------------------------------------------------------- 1 · Dữ liệu
@st.cache_data
def doc_du_lieu():
    df = pd.read_csv(DATA / "health.csv")

    def find(*keys):
        for c in df.columns:
            if any(k in c.lower().replace(" ", "") for k in keys):
                return c
        raise KeyError(f"Không tìm thấy cột chứa {keys} trong {list(df.columns)}")

    df = df.rename(columns={find("bmi"): "BMI",
                            find("age", "tuoi", "tuổi"): "Age",
                            find("chol"): "Cholesterol"})
    return df[["Age", "BMI", "Cholesterol"]].apply(pd.to_numeric, errors="coerce").dropna()


df = doc_du_lieu()


def muc_do(r):
    a = abs(r)
    s = "rất yếu" if a < .2 else "yếu" if a < .4 else "trung bình" if a < .6 else "mạnh" if a < .8 else "rất mạnh"
    return f"{s}, {'thuận' if r > 0 else 'nghịch'}"


# ---------------------------------------------------------------- 3 · Hồi quy
def fit(features, target="Cholesterol"):
    X, y = df[features], df[target]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    m = LinearRegression().fit(X_tr, y_tr)
    pred = m.predict(X_te)
    terms = " ".join(f"{b:+.3f}·{f}" for f, b in zip(features, m.coef_))
    return m, {
        "Mô hình": f"Chol ~ {' + '.join(features)}",
        "Phương trình": f"Chol = {m.intercept_:.3f} {terms}",
        "R² (test)": round(r2_score(y_te, pred), 4),
        "RMSE (test)": round(mean_squared_error(y_te, pred) ** 0.5, 3),
    }


m_age, r_age = fit(["Age"])
m_bmi, r_bmi = fit(["BMI"])
m_both, r_both = fit(["Age", "BMI"])
summary = pd.DataFrame([r_age, r_bmi, r_both]).set_index("Mô hình")

rows = []
for feats in (["Age"], ["BMI"], ["Age", "BMI"]):
    X, y = df[feats], df["Cholesterol"]
    pred_loo = cross_val_predict(LinearRegression(), X, y, cv=LeaveOneOut())
    full = LinearRegression().fit(X, y)
    rows.append({"Mô hình": f"Chol ~ {' + '.join(feats)}",
                 "R² (toàn bộ dữ liệu)": round(full.score(X, y), 4),
                 "R² (LOO)": round(r2_score(y, pred_loo), 4),
                 "RMSE (LOO)": round(mean_squared_error(y, pred_loo) ** 0.5, 3)})
cv_table = pd.DataFrame(rows).set_index("Mô hình")


def bmi(height_cm, weight_kg):
    return weight_kg / (height_cm / 100) ** 2


def bmi_class(v):
    for limit, cat, risk in [(18.5, "Underweight", "Low"), (25, "Normal", "Average"),
                             (30, "Overweight", "Mildly increased"), (35, "Obese class I", "Moderate"),
                             (40, "Obese class II", "Severe")]:
        if v < limit:
            return cat, risk
    return "Obese class III", "Very Severe"


def card(big, unit, lines):
    rows_ = "".join(f"<div style='color:#8a8a8a;font-size:13px;margin-top:2px'>{l}</div>" for l in lines)
    the_html(f"""
    <div style="border-left:2px solid #111;padding:6px 0 6px 14px;margin-top:10px">
      <div style="font-size:34px;font-weight:300;color:#111;letter-spacing:-0.5px">{big}
        <span style="font-size:13px;color:#8a8a8a">{unit}</span></div>{rows_}
    </div>""")


# ================================================================= GIAO DIỆN
st.title("Bài 3 · Hồi quy tuyến tính Cholesterol")
st.markdown(f"Dữ liệu `health.csv` gồm tuổi, BMI và cholesterol của **{len(df)} người**. "
            "Dùng `LinearRegression` của scikit-learn, chia 80% huấn luyện, 20% kiểm tra.")

t1, t2, t3, t4 = st.tabs(["1 · Dữ liệu & tương quan", "2 · Ba mô hình hồi quy",
                          "3 · Máy tính BMI", "4 · Dự đoán cholesterol"])

# ---------------------------------------------------------------- Tab 1
with t1:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**5 dòng đầu**")
        st.dataframe(df.head(), hide_index=True)
    with c2:
        st.markdown("**Thống kê mô tả**")
        st.dataframe(df.describe().round(2))

    corr = df.corr().round(3)
    c1, c2 = st.columns([1, 2])
    with c1:
        with plt.rc_context(KIEU_MPL):
            fig, ax = plt.subplots(figsize=(3.6, 3.2))
            ax.imshow(corr, cmap="Greys", vmin=-1, vmax=1)
            ax.set_xticks(range(3), corr.columns); ax.set_yticks(range(3), corr.columns)
            ax.grid(False)
            for s in ax.spines.values():
                s.set_visible(False)
            for i in range(3):
                for j in range(3):
                    v = corr.iloc[i, j]
                    ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                            color="white" if abs(v) > 0.6 else INK)
            ax.set_title("Ma trận tương quan (Pearson)")
            plt.tight_layout()
            hien_hinh(fig)
    with c2:
        pairs = [("Age", "BMI"), ("Age", "Cholesterol"), ("BMI", "Cholesterol")]
        for x, y in pairs:
            r = df[x].corr(df[y])
            st.markdown(f"- **{x} – {y}**: r = {r:+.3f} → tương quan {muc_do(r)}")
        st.info("|r| càng gần 1 thì quan hệ tuyến tính càng chặt; dấu + nghĩa là biến này tăng thì "
                "biến kia tăng. Biến nào tương quan mạnh với Cholesterol sẽ cho mô hình hồi quy đơn có R² cao hơn.")

    with plt.rc_context(KIEU_MPL):
        fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
        for ax, (x, y) in zip(axes, pairs):
            ax.scatter(df[x], df[y], s=14, color=INK, alpha=0.45, linewidths=0)
            ax.set_xlabel(x); ax.set_ylabel(y)
            ax.set_title(f"r = {df[x].corr(df[y]):.2f}", loc="left", color=MUTED)
        plt.tight_layout()
        hien_hinh(fig)

# ---------------------------------------------------------------- Tab 2
with t2:
    st.markdown("**Kết quả trên tập kiểm tra (20%, random_state = 42)**")
    st.dataframe(summary)
    st.markdown("**Kiểm định chéo Leave-One-Out (LOO)** — lần lượt để riêng từng người làm tập kiểm tra, "
                f"huấn luyện trên {len(df) - 1} người còn lại, nên đánh giá ổn định hơn tập test chỉ có vài người.")
    st.dataframe(cv_table)

    def plot_simple(model, x):
        xs = np.linspace(df[x].min(), df[x].max(), 100)
        with plt.rc_context(KIEU_MPL):
            fig, ax = plt.subplots(figsize=(5.5, 3.4))
            ax.scatter(df[x], df["Cholesterol"], s=14, color=MUTED, alpha=0.6, linewidths=0)
            ax.plot(xs, model.predict(pd.DataFrame({x: xs})), color=INK, lw=1.6)
            ax.set_xlabel(x); ax.set_ylabel("Cholesterol")
            b, a = model.coef_[0], model.intercept_
            ax.set_title(f"Chol = {a:.2f} {b:+.3f}·{x}", loc="left")
            plt.tight_layout()
            hien_hinh(fig)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**3a · Cholesterol theo tuổi**")
        plot_simple(m_age, "Age")
    with c2:
        st.markdown("**3b · Cholesterol theo BMI**")
        plot_simple(m_bmi, "BMI")

    st.markdown("**3c · Cholesterol theo tuổi và BMI** (kéo thanh trượt để xoay góc nhìn)")
    g1, g2 = st.columns(2)
    elev = g1.slider("Góc nâng (elev)", 0, 90, 18)
    azim = g2.slider("Góc quay (azim)", -180, 180, -60)
    a_grid, b_grid = np.meshgrid(np.linspace(df.Age.min(), df.Age.max(), 20),
                                 np.linspace(df.BMI.min(), df.BMI.max(), 20))
    z = m_both.predict(pd.DataFrame({"Age": a_grid.ravel(), "BMI": b_grid.ravel()})).reshape(a_grid.shape)
    with plt.rc_context(KIEU_MPL):
        fig = plt.figure(figsize=(6.5, 4.8))
        ax = fig.add_subplot(projection="3d")
        ax.scatter(df.Age, df.BMI, df.Cholesterol, s=10, color=INK, alpha=0.6)
        ax.plot_surface(a_grid, b_grid, z, color=MUTED, alpha=0.25, edgecolor=LINE, linewidth=0.3)
        ax.set_xlabel("Age"); ax.set_ylabel("BMI"); ax.set_zlabel("Cholesterol")
        for p in (ax.xaxis, ax.yaxis, ax.zaxis):
            p.pane.fill = False
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(r_both["Phương trình"], fontsize=9)
        plt.tight_layout()
        c1, _ = st.columns([3, 2])
        with c1:
            hien_hinh(fig)

    best = summary["R² (test)"].idxmax()
    st.success(f"Mô hình tốt nhất theo R² trên tập test: **{best}**. Hệ số mô hình 2 biến: "
               f"Age {m_both.coef_[0]:+.4f} | BMI {m_both.coef_[1]:+.4f} | hệ số tự do {m_both.intercept_:.4f}")
    st.markdown(
        """
**Nhận xét**
- Trên tập kiểm tra (4 người), mô hình 2 biến có R² cao nhất (≈ 0,715), nhỉnh hơn mô hình chỉ có tuổi (≈ 0,700); mô hình chỉ có BMI rất kém (R² ≈ 0,02).
- Kiểm định chéo LOO cho thấy **tuổi là biến giải thích chính**: thêm BMI gần như không cải thiện (R² LOO của `Chol ~ Age` còn nhỉnh hơn `Chol ~ Age + BMI`), vì BMI tương quan khá mạnh với tuổi (r ≈ 0,69) nên phần thông tin BMI mang lại phần lớn đã có trong tuổi.
- Hệ số của mỗi biến cho biết cholesterol thay đổi bao nhiêu khi biến đó tăng 1 đơn vị (giữ biến còn lại không đổi): tuổi +0,055/năm, BMI +0,012/(kg/m²).
- Theo yêu cầu đề, mô hình 2 biến `Chol ~ Age + BMI` được dùng cho phần dự đoán.
"""
    )

# ---------------------------------------------------------------- Tab 3 · BMI
with t3:
    st.markdown("BMI = cân nặng (kg) / chiều cao (m)²")
    c1, c2 = st.columns([1, 2])
    with c1:
        h1 = st.number_input("Chiều cao (cm)", 50.0, 250.0, 165.0, step=0.5, key="h1")
        w1 = st.number_input("Cân nặng (kg)", 10.0, 300.0, 55.0, step=0.5, key="w1")
        v = bmi(h1, w1)
        cat, risk = bmi_class(v)
        card(f"{v:.1f}", "kg/m²", [f"{cat} · nguy cơ {risk.lower()}"])
    with c2:
        st.table(pd.DataFrame({
            "BMI": ["< 18.5", "18.5 – 24.9", "25 – 29.9", "30 – 34.9", "35 – 39.9", "≥ 40"],
            "Phân loại": ["Underweight", "Normal", "Overweight", "Obese class I", "Obese class II", "Obese class III"],
            "Nguy cơ": ["Low", "Average", "Mildly increased", "Moderate", "Severe", "Very Severe"],
        }).set_index("BMI"))

# ---------------------------------------------------------------- Tab 4 · Dự đoán
with t4:
    st.markdown("Chiều cao + cân nặng → BMI → mô hình `Chol ~ Age + BMI` → cholesterol dự đoán.")
    c1, c2 = st.columns([1, 2])
    with c1:
        h2 = st.number_input("Chiều cao (cm)", 50.0, 250.0, 165.0, step=0.5, key="h2")
        w2 = st.number_input("Cân nặng (kg)", 10.0, 300.0, 55.0, step=0.5, key="w2")
        a2 = st.number_input("Tuổi", 1, 120, 30, key="a2")
    v = bmi(h2, w2)
    chol = m_both.predict(pd.DataFrame({"Age": [a2], "BMI": [v]}))[0]
    cat, _ = bmi_class(v)
    note = []
    if not (df.Age.min() <= a2 <= df.Age.max() and df.BMI.min() <= v <= df.BMI.max()):
        note = ["⚠ ngoài phạm vi dữ liệu huấn luyện — kết quả chỉ mang tính ngoại suy"]
    with c2:
        card(f"{chol:.2f}", "cholesterol dự đoán", [f"BMI {v:.1f} · {cat}", f"Tuổi {a2}"] + note)
        st.caption(f"Phạm vi dữ liệu huấn luyện: tuổi {df.Age.min():g}–{df.Age.max():g}, "
                   f"BMI {df.BMI.min():g}–{df.BMI.max():g}. Đơn vị cholesterol theo đơn vị trong health.csv. "
                   "Kết quả là ước lượng từ mô hình tuyến tính, không thay cho xét nghiệm.")
