# -*- coding: utf-8 -*-
"""
BÀI 1 · Chuyển động Brown của các hạt bụi trong một hộp kín 3 chiều.

Thuật toán giữ nguyên từ bai1_brownian_box.py:
  r_{k+1} = r_k + sigma * sqrt(dt) * Z_k,   Z_k ~ N(0, I_3)
  Khi vượt thành hộp [-L, L]^3, hạt bị phản xạ gương vào trong (hàm reflect).
"""
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import streamlit as st
from matplotlib.colors import Normalize
from matplotlib.gridspec import GridSpec

from common import ASSETS, hien_hinh

CMAPS = ["Blues", "Reds", "Greens", "Purples", "Oranges", "Greys"]
HEAD_COLORS = ["darkblue", "darkred", "darkgreen", "indigo", "darkorange", "dimgray"]


# ----------------------------------------------------------------------------
# THUẬT TOÁN (giống hệt bản gốc)
# ----------------------------------------------------------------------------
def reflect(x, L):
    """Phản xạ gương các toạ độ x vào đoạn [-L, L] (thành hộp phản xạ đàn hồi)."""
    y = np.mod(x + L, 4.0 * L)                 # đưa về [0, 4L)
    y = np.where(y > 2.0 * L, 4.0 * L - y, y)  # gấp nửa sau lại -> [0, 2L]
    return y - L                               # dịch về [-L, L]


@st.cache_data(show_spinner="Python đang mô phỏng...")
def simulate(n_particles, n_steps, dt, sigma, L, seed):
    """pos: (n_steps+1, n_particles, 3) · hits: (n_steps+1, n_particles)"""
    rng = np.random.default_rng(seed)
    x0 = np.zeros(3)
    pos = np.empty((n_steps + 1, n_particles, 3))
    hits = np.zeros((n_steps + 1, n_particles), dtype=int)
    pos[0] = x0
    dW = rng.normal(0.0, np.sqrt(dt), size=(n_steps, n_particles, 3))
    for k in range(n_steps):
        trial = pos[k] + sigma * dW[k]
        hit = np.any(np.abs(trial) > L, axis=1)
        pos[k + 1] = reflect(trial, L)
        hits[k + 1] = hits[k] + hit
    return pos, hits


# ----------------------------------------------------------------------------
# VẼ MỘT KHUNG HÌNH (giống hàm update(k) của bản gốc)
# ----------------------------------------------------------------------------
def ve_khung(pos, hits, k, L, dt, n_steps):
    n_particles = pos.shape[1]
    fig = plt.figure(figsize=(9.5, 7.4), dpi=110)
    gs = GridSpec(3, 2, width_ratios=[3.2, 1], figure=fig,
                  left=0.02, right=0.97, top=0.93, bottom=0.10, wspace=0.12, hspace=0.45)

    ax3d = fig.add_subplot(gs[:, 0], projection="3d")
    ax3d.set_xlim(-L, L); ax3d.set_ylim(-L, L); ax3d.set_zlim(-L, L)
    ax3d.set_xlabel("x"); ax3d.set_ylabel("y"); ax3d.set_zlabel("z")
    ax3d.set_box_aspect((1, 1, 1))
    ax3d.grid(False)
    corners = np.array([[sx, sy, sz] for sx in (-L, L) for sy in (-L, L) for sz in (-L, L)])
    for i in range(8):
        for j in range(i + 1, 8):
            if np.sum(corners[i] != corners[j]) == 1:
                ax3d.plot(*zip(corners[i], corners[j]), color="k", lw=0.8, alpha=0.6)

    proj_dims = [(0, 1, "xy"), (1, 2, "yz"), (0, 2, "xz")]
    proj_axes = []
    for r, (_, _, name) in enumerate(proj_dims):
        ax = fig.add_subplot(gs[r, 1])
        pad = 0.06 * L
        ax.set_xlim(-L - pad, L + pad); ax.set_ylim(-L - pad, L + pad)
        ax.set_aspect("equal"); ax.set_title(name)
        ax.set_xticks([-L, 0, L]); ax.set_yticks([-L, 0, L])
        ax.grid(True, ls=":", color="0.6")
        ax.add_patch(plt.Rectangle((-L, -L), 2 * L, 2 * L, fill=False, ec="k", lw=1.2))
        proj_axes.append(ax)

    norm = Normalize(vmin=-0.3 * n_steps, vmax=n_steps)
    t = np.arange(k + 1)
    dong_chu = []
    for p in range(n_particles):
        path = pos[: k + 1, p, :]
        x, y, z = path[:, 0], path[:, 1], path[:, 2]
        cmap, mau = CMAPS[p % len(CMAPS)], HEAD_COLORS[p % len(HEAD_COLORS)]
        ax3d.plot(x, y, z, color=mau, lw=0.5, alpha=0.35)
        ax3d.scatter(x, y, z, c=t, cmap=cmap, norm=norm, s=10, lw=0, alpha=0.75, depthshade=False)
        ax3d.plot([x[-1]], [y[-1]], [z[-1]], "o", color=mau, ms=7, mec="k", mew=0.8)
        for ax, (i, j, _) in zip(proj_axes, proj_dims):
            ax.scatter(path[:, i], path[:, j], c=t, cmap=cmap, norm=norm, s=4, lw=0)
            ax.plot([path[-1, i]], [path[-1, j]], "o", color=mau, ms=4, mec="k", mew=0.5)
        dong_chu.append((mau, f"({x[-1]:.2f}, {y[-1]:.2f}, {z[-1]:.2f})   va chạm thành: {hits[k, p]}"))

    # nhãn toạ độ: tối đa 3 dòng dưới hình, còn lại hiển thị ở bảng bên ngoài
    label_pos = [(0.03, 0.955), (0.03, 0.035), (0.40, 0.035)]
    for (mau, chu), (lx, ly) in zip(dong_chu, label_pos):
        fig.text(lx, ly, "●", color=mau, fontsize=13, va="center")
        fig.text(lx + 0.025, ly, chu, fontsize=10, va="center")
    fig.text(0.40, 0.955, f"Bước n = {k}/{n_steps}    t = {k * dt:g}    hộp [-{L:g}, {L:g}]³",
             fontsize=10, va="center")
    return fig


def hinh_plotly(pos, k, L):
    """Hình 3D xoay được bằng chuột (Plotly)."""
    fig = go.Figure()
    # 12 cạnh hộp
    corners = np.array([[sx, sy, sz] for sx in (-L, L) for sy in (-L, L) for sz in (-L, L)])
    for i in range(8):
        for j in range(i + 1, 8):
            if np.sum(corners[i] != corners[j]) == 1:
                fig.add_trace(go.Scatter3d(x=[corners[i, 0], corners[j, 0]], y=[corners[i, 1], corners[j, 1]],
                                           z=[corners[i, 2], corners[j, 2]], mode="lines",
                                           line=dict(color="black", width=2), showlegend=False,
                                           hoverinfo="skip"))
    for p in range(pos.shape[1]):
        path = pos[: k + 1, p, :]
        mau = HEAD_COLORS[p % len(HEAD_COLORS)]
        fig.add_trace(go.Scatter3d(x=path[:, 0], y=path[:, 1], z=path[:, 2], mode="lines",
                                   line=dict(color=mau, width=2), opacity=0.55, name=f"Hạt {p + 1}"))
        fig.add_trace(go.Scatter3d(x=[path[-1, 0]], y=[path[-1, 1]], z=[path[-1, 2]], mode="markers",
                                   marker=dict(color=mau, size=6, line=dict(color="black", width=1)),
                                   showlegend=False, name=f"Hạt {p + 1} (hiện tại)"))
    truc = dict(range=[-L, L], backgroundcolor="white", gridcolor="#e6e6e6")
    fig.update_layout(scene=dict(xaxis=truc, yaxis=truc, zaxis=truc, aspectmode="cube"),
                      height=620, margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h", y=1.02))
    return fig


# ----------------------------------------------------------------------------
# GIAO DIỆN
# ----------------------------------------------------------------------------
st.title("Bài 1 · Chuyển động Brown của hạt bụi trong hộp kín")
st.markdown(
    "Mô phỏng các hạt bụi chuyển động Brown trong hộp kín $[-L, L]^3$. Khi chạm thành hộp, "
    "hạt bị **phản xạ gương** vào trong nên không hạt nào ra khỏi hộp."
)

with st.expander("Cơ sở lý thuyết", expanded=False):
    st.markdown(
        r"""
- **Bước ngẫu nhiên Gauss:** $S_n = S_{n-1} + X_n$, với $X_n \sim N(0,1)$ độc lập, cùng phân phối.
- **Quá trình Wiener** $d$ chiều: gia số $W_{t+dt} - W_t \sim N(0, dt)$, các thành phần độc lập, $W_0 = x_0$ (tâm hộp).
- **Rời rạc hoá:** $r_{k+1} = r_k + \sigma\sqrt{dt}\,Z_k$, với $Z_k \sim N(0, I_3)$.
- **Phản xạ ở thành hộp:** nếu $x > L$ thì $x' = 2L - x$; nếu $x < -L$ thì $x' = -2L - x$.
  Hàm `reflect` "gấp" trục số với chu kỳ $4L$ nên đúng cả khi bước nhảy dài hơn bề rộng hộp.
"""
    )

# --- Tham số ---
st.subheader("Tham số mô phỏng")
c = st.columns(6)
n_particles = c[0].number_input("Số hạt", 1, 6, 3)
n_steps = c[1].number_input("Số bước", 50, 5000, 1000, step=50)
sigma = c[2].number_input("σ (khuếch tán)", 0.01, 3.0, 0.25, step=0.05, format="%.2f")
L = c[3].number_input("Nửa cạnh hộp L", 0.5, 20.0, 5.0, step=0.5)
dt = c[4].number_input("dt", 0.01, 5.0, 1.0, step=0.1)
seed = c[5].number_input("Hạt giống (seed)", 0, 10**6, 2025)

pos, hits = simulate(int(n_particles), int(n_steps), float(dt), float(sigma), float(L), int(seed))

ok = bool(np.all(np.abs(pos) <= L + 1e-12))
m = st.columns(3)
m[0].metric("Toạ độ lớn nhất |x|,|y|,|z|", f"{np.abs(pos).max():.3f}", f"≤ L = {L:g}" if ok else "VƯỢT HỘP!",
            delta_color="off")
m[1].metric("Tổng số va chạm thành hộp", int(hits[-1].sum()))
m[2].metric("Hạt nằm trong hộp?", "Đạt ✓" if ok else "Không đạt ✗",
            "không hạt nào ra khỏi hộp" if ok else "có hạt ra khỏi hộp", delta_color="off")

k = st.slider("Xem đường đi đến bước k", 0, int(n_steps), int(n_steps))

tab1, tab2, tab3 = st.tabs(["Khung hình matplotlib (như video)", "Hình 3D xoay được", "Video gốc (1000 bước)"])
with tab1:
    hien_hinh(ve_khung(pos, hits, k, float(L), float(dt), int(n_steps)))
with tab2:
    st.plotly_chart(hinh_plotly(pos, k, float(L)), width="stretch")
    st.caption("Kéo chuột để xoay, cuộn để phóng to. Dữ liệu do hàm simulate() bằng numpy tính ra.")
with tab3:
    st.video(str(ASSETS / "brownian_box.mp4"))
    st.caption("Video xuất bằng matplotlib.animation (FuncAnimation + FFMpegWriter) với tham số mặc định.")

st.subheader("Vị trí và số lần va chạm tại bước k")
st.dataframe(
    {
        "Hạt": [f"Hạt {p + 1}" for p in range(pos.shape[1])],
        "x": pos[k, :, 0].round(3), "y": pos[k, :, 1].round(3), "z": pos[k, :, 2].round(3),
        "Số lần va chạm thành": hits[k],
    },
    hide_index=True,
)

with st.expander("Đoạn code chính"):
    st.code(
        """def reflect(x, L):
    y = np.mod(x + L, 4.0 * L)
    y = np.where(y > 2.0 * L, 4.0 * L - y, y)
    return y - L

for k in range(n_steps):
    trial = pos[k] + sigma * dW[k]
    hit = np.any(np.abs(trial) > L, axis=1)
    pos[k + 1] = reflect(trial, L)
    hits[k + 1] = hits[k] + hit""",
        language="python",
    )
