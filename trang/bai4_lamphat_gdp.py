# -*- coding: utf-8 -*-
"""
BÀI 4 · Lạm phát và tăng trưởng GDP của Việt Nam (seaborn + scipy).
Các biểu đồ được vẽ lại trực tiếp bằng Python mỗi khi mở trang (giữ nguyên bai4_lamphat_gdp.py).
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from scipy import stats

from common import DATA, hien_hinh

MAU_GDP, MAU_LP, MAU_PHU, XAM = "#257de0", "#f47230", "#00b894", "#8a8a8a"


def kieu():
    """Giao diện như sns.set_theme(style='whitegrid', context='notebook') nhưng không đổi cấu hình toàn cục."""
    rc = {}
    rc.update(sns.axes_style("whitegrid"))
    rc.update(sns.plotting_context("notebook"))
    rc.update({"font.family": "DejaVu Sans", "figure.dpi": 110,
               "axes.spines.top": False, "axes.spines.right": False,
               "grid.color": "#e6e6e6", "axes.titleweight": "bold", "axes.titlesize": 13})
    return plt.rc_context(rc)


# ---------------------------------------------------------------- 1 · Dữ liệu
@st.cache_data
def doc_du_lieu():
    gdp = pd.read_csv(DATA / "vietnam_gdp_growth_1985_2024.csv")
    lp = pd.read_csv(DATA / "vietnam_inflation_1996_2024.csv")
    gdp.columns = ["Nam", "GDP"]
    lp.columns = ["Nam", "LamPhat"]
    df = pd.merge(gdp, lp, on="Nam", how="inner")
    bins = [1995, 2007, 2012, 2019, 2021, 2024]
    nhan = ["1996–2007\nHội nhập, tăng tốc", "2008–2012\nLạm phát cao", "2013–2019\nỔn định vĩ mô",
            "2020–2021\nCOVID-19", "2022–2024\nPhục hồi"]
    df["GiaiDoan"] = pd.cut(df["Nam"], bins=bins, labels=nhan)
    df["ChenhLech"] = df["GDP"] - df["LamPhat"]
    return gdp, lp, df


gdp, lp, df = doc_du_lieu()

st.title("Bài 4 · Lạm phát và tăng trưởng GDP của Việt Nam")
st.markdown("Vẽ biểu đồ bằng **seaborn** và phân tích tình hình lạm phát ở Việt Nam trong mối liên hệ "
            "với tăng trưởng GDP. Dữ liệu: tăng trưởng GDP thực (%/năm) 1985–2024 và lạm phát CPI (%/năm) 1996–2024.")

muc = st.radio("Phần", ["1. Dữ liệu", "2. GDP", "3. Lạm phát", "4. So sánh", "5. Tương quan",
                        "6. Theo giai đoạn", "7. Tương quan trượt", "8. Kết luận"],
               horizontal=True, label_visibility="collapsed")

# ---------------------------------------------------------------- 1
if muc == "1. Dữ liệu":
    st.subheader("1. Chuẩn bị dữ liệu")
    c = st.columns(3)
    c[0].markdown(f"**GDP** · {gdp.shape[0]} năm ({gdp.Nam.min()}–{gdp.Nam.max()})")
    c[0].dataframe(gdp, hide_index=True, height=300)
    c[1].markdown(f"**Lạm phát** · {lp.shape[0]} năm ({lp.Nam.min()}–{lp.Nam.max()})")
    c[1].dataframe(lp, hide_index=True, height=300)
    c[2].markdown(f"**Ghép theo năm** · {len(df)} năm trùng nhau")
    c[2].dataframe(df[["GDP", "LamPhat"]].describe().round(2).T)
    c[2].caption(f"Giá trị thiếu: {df[['GDP', 'LamPhat']].isna().sum().to_dict()}")
    st.markdown(
        """
**Nhận xét ban đầu (1996–2024, 29 năm):**
- Tăng trưởng GDP trung bình khoảng **6,4%/năm** và khá ổn định (độ lệch chuẩn chỉ 1,4 điểm %).
- Lạm phát trung bình khoảng **5,6%/năm** nhưng **biến động gấp hơn 3 lần** (độ lệch chuẩn 5,1 điểm %), dao động từ **−1,7%** (giảm phát năm 2000) đến **23,1%** (năm 2008).
- Trung vị lạm phát (3,8%) thấp hơn hẳn trung bình (5,6%) → phân phối lệch phải: phần lớn các năm lạm phát thấp, chỉ vài năm đột biến kéo trung bình lên.
"""
    )

# ---------------------------------------------------------------- 2
elif muc == "2. GDP":
    st.subheader("2. Tăng trưởng GDP của Việt Nam, 1985–2024")
    with kieu():
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.axvspan(1997, 1999, color=XAM, alpha=0.12, lw=0)
        ax.axvspan(2008, 2009, color=XAM, alpha=0.12, lw=0)
        ax.axvspan(2020, 2021, color=XAM, alpha=0.12, lw=0)
        sns.lineplot(data=gdp, x="Nam", y="GDP", color=MAU_GDP, lw=2, marker="o", ms=5, ax=ax)
        tb = gdp["GDP"].mean()
        ax.hlines(tb, 1984, 2024.5, color=XAM, ls="--", lw=1)
        ax.text(2024.8, tb, f"Trung bình\n1985–2024:\n{tb:.1f}%".replace(".", ","), color="#555", fontsize=9, va="center")
        ghi_chu = {
            1986: ("Đổi Mới", (0, -28)), 1995: ("Đỉnh 9,5%", (-10, 12)),
            1999: ("Khủng hoảng\ntài chính châu Á", (0, -38)),
            2009: ("Khủng hoảng\ntài chính toàn cầu", (0, -38)),
            2021: ("COVID-19: 2,6%", (-60, -6)), 2022: ("Phục hồi 8,5%", (8, 8)),
        }
        for nam, (txt, off) in ghi_chu.items():
            y = gdp.loc[gdp.Nam == nam, "GDP"].iloc[0]
            ax.annotate(txt, (nam, y), xytext=off, textcoords="offset points", ha="center", fontsize=9, color="#333")
        ax.set(title="Tăng trưởng GDP thực của Việt Nam, 1985–2024",
               xlabel="Năm", ylabel="Tăng trưởng GDP (%)", ylim=(0, 11), xlim=(1984, 2028))
        ax.set_xticks(range(1985, 2025, 5))
        plt.tight_layout()
        hien_hinh(fig)
    st.markdown(
        """
**Phân tích:**
- **1986–1995:** Sau Đổi Mới (1986), tăng trưởng tăng tốc từ 2,8% lên đỉnh **9,5% năm 1995**, nhờ mở cửa, phát triển kinh tế nhiều thành phần và thu hút đầu tư nước ngoài.
- **1997–1999:** Khủng hoảng tài chính châu Á làm tăng trưởng giảm còn **4,8% (1999)**.
- **2000–2007:** Phục hồi và giữ mức 6–7,6%, gắn với quá trình hội nhập (Hiệp định thương mại Việt – Mỹ, gia nhập WTO năm 2007).
- **2008–2013:** Khủng hoảng tài chính toàn cầu và bất ổn vĩ mô trong nước kéo tăng trưởng xuống quanh **5,4–6,4%**.
- **2014–2019:** Tăng trưởng hồi phục lên **7–7,5%**.
- **2020–2021:** Đại dịch COVID-19 làm tăng trưởng giảm mạnh còn **2,9% và 2,6%**, thấp nhất trong cả chuỗi 40 năm.
- **2022–2024:** Bật tăng **8,5% năm 2022** (một phần do nền thấp năm 2021), sau đó 5,1% (2023) và 7,1% (2024).

→ Ngoài những cú sốc từ bên ngoài, tăng trưởng GDP của Việt Nam khá ổn định ở mức 6–7%/năm.
"""
    )

# ---------------------------------------------------------------- 3
elif muc == "3. Lạm phát":
    st.subheader("3. Lạm phát ở Việt Nam, 1996–2024")
    with kieu():
        fig, ax = plt.subplots(figsize=(12, 5))
        sns.barplot(data=lp, x="Nam", y="LamPhat", color=MAU_LP, ax=ax, width=0.75)
        ax.axhline(0, color="#333", lw=0.8)
        ax.axhline(10, color=XAM, ls="--", lw=1)
        ax.text(-0.4, 10.4, "Ngưỡng lạm phát 2 con số (10%)", color="#555", fontsize=9)
        ax.axhline(4, color=XAM, ls=":", lw=1)
        ax.text(19.6, 4.4, "Mức mục tiêu ~4% những năm gần đây", color="#555", fontsize=9)
        for i, (nam, v) in enumerate(zip(lp.Nam, lp.LamPhat)):
            if nam in (2000, 2001, 2008, 2011, 2015):
                ax.text(i, v + (0.5 if v >= 0 else -1.4), f"{v:.1f}%".replace(".", ","),
                        ha="center", fontsize=9, fontweight="bold", color="#333")
        ax.set(title="Tỉ lệ lạm phát của Việt Nam, 1996–2024", xlabel="Năm", ylabel="Lạm phát (%)", ylim=(-3.5, 25))
        ax.tick_params(axis="x", rotation=90)
        plt.tight_layout()
        hien_hinh(fig)
    st.markdown(
        """
**Phân tích:**
- **1996–2003 — lạm phát thấp, có giảm phát:** Lạm phát chủ yếu dưới 6%; năm **2000 (−1,7%) và 2001 (−0,4%)** xảy ra giảm phát do giá nông sản thấp và cầu trong nước yếu sau khủng hoảng châu Á.
- **2004–2007 — lạm phát tăng dần lên 7–8%:** Kinh tế tăng trưởng nóng, tín dụng mở rộng mạnh, dòng vốn đổ vào nhiều sau khi gia nhập WTO, cộng với giá hàng hóa thế giới tăng.
- **2008 — đỉnh 23,1%:** Mức cao nhất cả chuỗi, do giá dầu và lương thực thế giới tăng vọt cộng với việc cung tiền và tín dụng tăng rất nhanh năm 2007.
- **2011 — đợt lạm phát 2 con số thứ hai (18,7%):** Hệ quả của gói kích thích kinh tế 2009–2010, việc phá giá VND và điều chỉnh giá xăng dầu, điện. Chính phủ ban hành **Nghị quyết 11/NQ-CP (2/2011)** ưu tiên kiềm chế lạm phát, ổn định vĩ mô.
- **2012–2015 — giảm dần:** 9,1% → 6,6% → 4,1% → **0,6% (2015)**, mức thấp nhất trong hơn một thập kỷ (giá dầu thế giới giảm mạnh).
- **2016–2024 — ổn định:** Lạm phát chỉ dao động **1,8–3,6%**, luôn dưới 4%, kể cả năm 2022 khi nhiều nước gặp lạm phát cao.

→ Lạm phát Việt Nam đã chuyển từ trạng thái **biến động mạnh (trước 2012)** sang **thấp và ổn định (sau 2013)**.
"""
    )

# ---------------------------------------------------------------- 4
elif muc == "4. So sánh":
    st.subheader("4. Lạm phát và tăng trưởng GDP trên cùng một trục thời gian")
    df_dai = df.melt(id_vars="Nam", value_vars=["GDP", "LamPhat"], var_name="ChiSo", value_name="GiaTri")
    df_dai["ChiSo"] = df_dai["ChiSo"].map({"GDP": "Tăng trưởng GDP", "LamPhat": "Lạm phát"})
    with kieu():
        fig, ax = plt.subplots(figsize=(12, 5.5))
        ax.fill_between(df.Nam, df.GDP, df.LamPhat, where=df.LamPhat > df.GDP, interpolate=True,
                        color=MAU_LP, alpha=0.15, lw=0, label="Lạm phát > tăng trưởng")
        sns.lineplot(data=df_dai, x="Nam", y="GiaTri", hue="ChiSo",
                     palette={"Tăng trưởng GDP": MAU_GDP, "Lạm phát": MAU_LP}, lw=2, marker="o", ms=5, ax=ax)
        ax.axhline(0, color="#333", lw=0.8)
        ax.text(2024.4, df.GDP.iloc[-1], "Tăng trưởng GDP", color="#333", va="center", fontsize=9)
        ax.text(2024.4, df.LamPhat.iloc[-1] - 0.6, "Lạm phát", color="#333", va="center", fontsize=9)
        ax.set(title="Lạm phát và tăng trưởng GDP của Việt Nam, 1996–2024",
               xlabel="Năm", ylabel="Tỉ lệ (%)", xlim=(1995.5, 2027))
        ax.set_xticks(range(1996, 2025, 2))
        ax.legend(title=None, loc="upper left", frameon=False)
        plt.tight_layout()
        hien_hinh(fig)
    nam_lp_cao_hon = df.loc[df.LamPhat > df.GDP, "Nam"].tolist()
    st.info(f"Số năm lạm phát cao hơn tăng trưởng: **{len(nam_lp_cao_hon)}/{len(df)}** → {nam_lp_cao_hon}")
    st.markdown(
        """
**Phân tích:**
- Đường tăng trưởng GDP **phẳng và ổn định**, còn đường lạm phát **dao động rất mạnh** — hai chỉ số không di chuyển cùng nhịp một cách đơn giản.
- Có **12/29 năm lạm phát cao hơn tăng trưởng**: năm **1998**, cả giai đoạn **2004–2013** và năm **2020**. Đặc biệt năm **2008** (lạm phát 23,1% so với tăng trưởng 5,7%) và **2011** (18,7% so với 6,4%) khoảng cách lên tới 12–17 điểm %.
- **2004–2007:** Cả hai cùng cao (tăng trưởng 7–7,6%, lạm phát 7,4–8,3%) → dấu hiệu **tăng trưởng nóng, lạm phát do cầu kéo**.
- **2008 và 2011:** Lạm phát bùng nổ nhưng tăng trưởng **giảm** → dạng **"lạm phát đi kèm suy giảm tăng trưởng"** do cú sốc chi phí (giá dầu, lương thực, tỉ giá) và chính sách thắt chặt sau đó.
- **Từ 2014 trở đi:** Tăng trưởng luôn cao hơn lạm phát (trừ 2020 do COVID), khoảng cách 2–6 điểm % → đây là giai đoạn **"tăng trưởng khá, lạm phát thấp"** lành mạnh nhất.
"""
    )

# ---------------------------------------------------------------- 5
elif muc == "5. Tương quan":
    st.subheader("5. Tương quan giữa lạm phát và tăng trưởng GDP")

    def nhom(nam):
        if nam in (2008, 2011):
            return "Lạm phát > 10% (2008, 2011)"
        if nam in (2020, 2021):
            return "COVID-19 (2020–2021)"
        return "Các năm còn lại"

    d5 = df.copy()
    d5["Nhom"] = d5["Nam"].apply(nhom)
    r, p = stats.pearsonr(d5.LamPhat, d5.GDP)
    rho, p_s = stats.spearmanr(d5.LamPhat, d5.GDP)
    with kieu():
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.regplot(data=d5, x="LamPhat", y="GDP", scatter=False, ci=95, color=XAM,
                    line_kws={"lw": 1.5, "ls": "--"}, ax=ax)
        sns.scatterplot(data=d5, x="LamPhat", y="GDP", hue="Nhom", style="Nhom",
                        palette={"Các năm còn lại": MAU_GDP, "Lạm phát > 10% (2008, 2011)": MAU_LP,
                                 "COVID-19 (2020–2021)": MAU_PHU},
                        markers={"Các năm còn lại": "o", "Lạm phát > 10% (2008, 2011)": "s",
                                 "COVID-19 (2020–2021)": "D"},
                        s=80, edgecolor="white", linewidth=1.5, ax=ax)
        for nam in (1996, 2000, 2008, 2011, 2015, 2020, 2021, 2022):
            hang = d5.loc[d5.Nam == nam].iloc[0]
            ax.annotate(str(nam), (hang.LamPhat, hang.GDP), xytext=(6, 4), textcoords="offset points",
                        fontsize=9, color="#333")
        ax.set(title=f"Lạm phát và tăng trưởng GDP, 1996–2024 (Pearson r = {r:.2f}, p = {p:.2f})".replace(".", ","),
               xlabel="Lạm phát (%)", ylabel="Tăng trưởng GDP (%)")
        ax.legend(title=None, frameon=False, loc="lower right")
        plt.tight_layout()
        c1, _ = st.columns([5, 1])
        with c1:
            hien_hinh(fig)

    tt = d5.copy()
    tt["GDP_nam_sau"] = tt["GDP"].shift(-1)
    x = tt.dropna(subset=["GDP_nam_sau"])
    r_tre, p_tre = stats.pearsonr(x.LamPhat, x.GDP_nam_sau)
    y = d5[~d5.Nam.isin([2008, 2011])]
    r_bo, p_bo = stats.pearsonr(y.LamPhat, y.GDP)
    bang = pd.DataFrame({
        "Kiểm định": ["Pearson (cùng năm)", "Spearman (cùng năm)", "Lạm phát năm t với GDP năm t+1", "Bỏ 2008 và 2011"],
        "Hệ số": [r, rho, r_tre, r_bo],
        "p-value": [p, p_s, p_tre, p_bo],
    }).round(3)
    st.markdown("**Kiểm định bằng scipy.stats**")
    st.dataframe(bang, hide_index=True)
    st.markdown(
        """
**Phân tích:**
- Hệ số tương quan Pearson **r ≈ −0,02 (p ≈ 0,91)**, Spearman **ρ ≈ −0,04** → trên toàn giai đoạn 1996–2024 **không có mối quan hệ tuyến tính có ý nghĩa thống kê** giữa lạm phát và tăng trưởng GDP. Đường hồi quy gần như nằm ngang.
- Ngay cả khi xét **độ trễ** (lạm phát năm nay với tăng trưởng năm sau: r ≈ −0,15) hoặc **loại bỏ hai năm đột biến 2008 và 2011** (r ≈ 0,09), kết quả vẫn không có ý nghĩa (p > 0,4).
- Các điểm phân tán thành **những cụm khác nhau**:
  - Hai năm **lạm phát > 10% (2008, 2011)** nằm xa bên phải nhưng tăng trưởng chỉ 5,7–6,4%, **không cao hơn** các năm khác → lạm phát cao **không "mua" được tăng trưởng cao**.
  - Hai năm **COVID-19** nằm ở góc dưới bên trái: cả tăng trưởng và lạm phát đều thấp → cú sốc làm **cầu suy giảm**.
  - Phần lớn các năm còn lại tập trung ở vùng **lạm phát 0–9%, tăng trưởng 5,5–8,5%**.

→ Tương quan gần bằng 0 **không có nghĩa là hai biến không liên quan**, mà vì mối quan hệ **đổi chiều theo từng giai đoạn** (lúc cùng chiều, lúc ngược chiều) nên khi gộp lại thì triệt tiêu nhau. Phần 6 và 7 sẽ làm rõ điều này.
"""
    )

# ---------------------------------------------------------------- 6
elif muc == "6. Theo giai đoạn":
    st.subheader("6. So sánh theo giai đoạn")
    df_gd = df.melt(id_vars=["Nam", "GiaiDoan"], value_vars=["GDP", "LamPhat"], var_name="ChiSo", value_name="GiaTri")
    df_gd["ChiSo"] = df_gd["ChiSo"].map({"GDP": "Tăng trưởng GDP", "LamPhat": "Lạm phát"})
    with kieu():
        fig, ax = plt.subplots(figsize=(12, 5.5))
        sns.barplot(data=df_gd, x="GiaiDoan", y="GiaTri", hue="ChiSo",
                    palette={"Tăng trưởng GDP": MAU_GDP, "Lạm phát": MAU_LP}, errorbar=None, gap=0.1, ax=ax)
        for cont in ax.containers:
            ax.bar_label(cont, labels=[f"{v:.1f}".replace(".", ",") for v in cont.datavalues],
                         padding=3, fontsize=10, color="#333")
        ax.set(title="Tăng trưởng GDP và lạm phát trung bình theo giai đoạn, 1996–2024",
               xlabel=None, ylabel="Trung bình (%/năm)")
        ax.legend(title=None, frameon=False)
        plt.tight_layout()
        hien_hinh(fig)
    tong_hop = (df.groupby("GiaiDoan", observed=True)
                  .agg(GDP_TB=("GDP", "mean"), GDP_DLC=("GDP", "std"),
                       LP_TB=("LamPhat", "mean"), LP_DLC=("LamPhat", "std"), So_nam=("Nam", "count"))
                  .round(2))
    tong_hop.index = [s.replace("\n", " – ") for s in tong_hop.index]
    st.dataframe(tong_hop)
    st.markdown(
        """
**Phân tích:**

| Giai đoạn | Tăng trưởng TB | Lạm phát TB | Đặc điểm |
|---|---|---|---|
| 1996–2007 | ~7,0% | ~4,8% | Tăng trưởng cao, lạm phát vừa phải nhưng tăng dần về cuối |
| 2008–2012 | ~5,9% | **~13,4%** | Lạm phát cao và bất ổn nhất, tăng trưởng giảm |
| 2013–2019 | ~6,8% | ~3,4% | Lạm phát thấp, tăng trưởng hồi phục → ổn định vĩ mô |
| 2020–2021 | ~2,8% | ~2,5% | Cú sốc COVID-19: cả hai đều thấp |
| 2022–2024 | ~6,9% | ~3,4% | Phục hồi, lạm phát vẫn được kiểm soát |

- Giai đoạn **lạm phát cao nhất (2008–2012)** cũng là giai đoạn có **tăng trưởng thấp nhất** (nếu không tính COVID): thấp hơn khoảng **1 điểm %** so với giai đoạn trước và sau.
- Giai đoạn **2013–2019** cho thấy lạm phát giảm gần 10 điểm % so với 2008–2012 nhưng tăng trưởng lại **cao hơn** → kiểm soát lạm phát **không làm mất** tăng trưởng trong trung hạn.
- Độ lệch chuẩn của lạm phát giai đoạn 2008–2012 rất lớn (~7,1 điểm %, xem bảng trên) → giai đoạn này không chỉ lạm phát cao mà còn **rất khó dự đoán**, gây bất lợi cho đầu tư và tiêu dùng.
"""
    )

# ---------------------------------------------------------------- 7
elif muc == "7. Tương quan trượt":
    st.subheader("7. Mối quan hệ thay đổi theo thời gian — tương quan trượt")
    CUA_SO = st.slider("Độ rộng cửa sổ (năm)", 4, 15, 8,
                       help="Bài gốc dùng 8 năm. Đổi để xem kết luận có vững không.")
    d7 = df.copy()
    d7["TuongQuanTruot"] = d7["GDP"].rolling(CUA_SO).corr(d7["LamPhat"])
    tq = d7.dropna(subset=["TuongQuanTruot"])
    with kieu():
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.axhspan(0, 1, color=MAU_GDP, alpha=0.06, lw=0)
        ax.axhspan(-1, 0, color=MAU_LP, alpha=0.06, lw=0)
        sns.lineplot(data=tq, x="Nam", y="TuongQuanTruot", color="#333", lw=2, marker="o", ms=6, ax=ax)
        ax.axhline(0, color="#333", lw=0.8)
        x0 = tq.Nam.min() + 0.2
        ax.text(x0, 0.88, "Cùng chiều: tăng trưởng cao đi kèm lạm phát cao", fontsize=9, color="#333")
        ax.text(x0, -0.94, "Ngược chiều: lạm phát cao đi kèm tăng trưởng thấp", fontsize=9, color="#333")
        for nam in (2007, 2011, 2019, 2024):
            if nam in tq.Nam.values:
                v = tq.loc[tq.Nam == nam, "TuongQuanTruot"].iloc[0]
                ax.annotate(f"{v:.2f}".replace(".", ","), (nam, v), xytext=(0, 10 if v > 0 else -16),
                            textcoords="offset points", ha="center", fontsize=9, fontweight="bold")
        ax.set(title=f"Tương quan trượt {CUA_SO} năm giữa lạm phát và tăng trưởng GDP "
                     f"(mỗi điểm = {CUA_SO} năm kết thúc tại năm đó)",
               xlabel=f"Năm cuối của cửa sổ {CUA_SO} năm", ylabel="Hệ số tương quan r", ylim=(-1, 1))
        ax.set_xticks(range(int(tq.Nam.min()), 2025))
        ax.tick_params(axis="x", rotation=90)
        plt.tight_layout()
        hien_hinh(fig)
    if CUA_SO != 8:
        st.warning("Phần phân tích dưới đây viết cho cửa sổ 8 năm (như bài gốc).")
    st.markdown(
        """
**Phân tích (cửa sổ 8 năm):**
- **Cửa sổ kết thúc trước 2008 (đến 2007: r ≈ +0,72):** Quan hệ **cùng chiều** — kinh tế càng tăng trưởng nhanh thì lạm phát càng cao. Đây là biểu hiện của **lạm phát do cầu kéo**, đúng với lý thuyết đường Phillips ngắn hạn (đánh đổi giữa tăng trưởng/việc làm và lạm phát).
- **Các cửa sổ kết thúc từ 2008 đến 2020 (r luôn âm, có lúc tới −0,82):** Quan hệ chuyển sang **ngược chiều**. Lạm phát cao (2008, 2011) đi kèm tăng trưởng chậm; khi lạm phát được kéo xuống (2012–2019) thì tăng trưởng lại đi lên. Mạnh nhất ở cửa sổ 2012–2019 (**r ≈ −0,82**).
- **Các cửa sổ kết thúc 2021–2024 (r chuyển sang dương, lên ~0,51–0,58 ở 2023–2024):** Lạm phát và tăng trưởng lại cùng chiều do cú sốc COVID-19 làm cả hai cùng giảm rồi cùng phục hồi. Tuy nhiên, biên độ lạm phát lúc này rất hẹp (1,8–3,6%), nên ý nghĩa kinh tế của hệ số này hạn chế.

→ Đây là lý do tương quan trên toàn giai đoạn gần bằng 0: **mối quan hệ giữa lạm phát và tăng trưởng ở Việt Nam phụ thuộc vào nguyên nhân gây ra lạm phát** (cầu kéo hay chi phí đẩy) và vào bối cảnh chính sách của từng giai đoạn.
"""
    )

# ---------------------------------------------------------------- 8
else:
    st.subheader("8. Kết luận")
    st.markdown(
        """
1. **Tăng trưởng GDP ổn định, lạm phát biến động mạnh.** Giai đoạn 1996–2024, tăng trưởng GDP dao động quanh 6–7%/năm (trừ các cú sốc 1999, 2020–2021), trong khi lạm phát dao động từ −1,7% đến 23,1%.

2. **Không có mối tương quan tuyến tính ổn định trên toàn giai đoạn** (r ≈ −0,02, p ≈ 0,91). Mối quan hệ **đổi chiều theo giai đoạn**:
   - *Trước 2008:* cùng chiều — tăng trưởng nóng kéo theo lạm phát (cầu kéo).
   - *2008–2019:* ngược chiều — lạm phát cao do sốc chi phí và mở rộng tiền tệ quá mức làm **giảm** tăng trưởng; khi ổn định được lạm phát thì tăng trưởng phục hồi.
   - *2020–2024:* cả hai cùng chịu tác động của cú sốc COVID-19 và đà phục hồi.

3. **Lạm phát cao không mang lại tăng trưởng cao hơn.** Giai đoạn lạm phát hai con số (2008–2012, TB ~13,4%) có tăng trưởng chỉ ~5,9%, thấp hơn giai đoạn lạm phát thấp 2013–2019 (lạm phát ~3,4%, tăng trưởng ~6,8%).

4. **Từ 2013, Việt Nam duy trì được trạng thái "tăng trưởng khá – lạm phát thấp"**: lạm phát ổn định dưới 4% trong khi tăng trưởng vẫn 6–7,5% (ngoài COVID). Đây là kết quả của việc ưu tiên ổn định kinh tế vĩ mô, điều hành chính sách tiền tệ và tỉ giá thận trọng hơn từ sau Nghị quyết 11/NQ-CP (2011).

5. **Hàm ý:** Giữ lạm phát ở mức thấp và ổn định là **điều kiện cho tăng trưởng bền vững**, chứ không phải là cái giá phải trả để có tăng trưởng. Bài học 2008 và 2011 cho thấy mở rộng tín dụng, cung tiền quá nhanh để thúc đẩy tăng trưởng có thể dẫn đến lạm phát cao và tăng trưởng sau đó còn chậm lại.

**Hạn chế của phân tích:** Chỉ có 29 quan sát theo năm; tương quan không phản ánh quan hệ nhân quả; tăng trưởng và lạm phát còn chịu ảnh hưởng của nhiều yếu tố khác (giá dầu, giá lương thực thế giới, tỉ giá, cung tiền, FDI, xuất khẩu…) chưa được đưa vào mô hình.
"""
    )
