# -*- coding: utf-8 -*-
"""
================================================================
作用：色散波包 21 个单色成分等振幅叠加模拟器
================================================================
· 红点 = 解析定位 x0 + vg·t 处的包络值
· 蓝点 = 解析定位 x0 + vp·t 处的 ψ 值
· 播放：blit 只重绘 5 个 artist + slider 的 poly/valtext
· 初始进入为模式 1
· 模式 2 / 模式 5 的速度已加大差异，肉眼明显
================================================================
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False
rcParams['mathtext.fontset'] = 'cm'

N = 21
X_MIN, X_MAX = -20.0, 20.0
T_MAX = 6.0
X0 = 0.0
BOX_WIDTH = 1.0

PRESETS = [
    (r"1: $v_p=0$",     "3.0*(k-k0)",           r"3\,(k-k_0)",                5.0),
    (r"2: $v_g=0$",     "15.0+0.5*(k-k0)**2",   r"15+\frac{1}{2}(k-k_0)^2",   5.0),
    (r"3: $v_p=v_g$",   "1.5*k",                r"1.5\,k",                    5.0),
    (r"4: $v_p=-v_g$",  "3.0*(2*k0-k)",         r"3\,(2k_0-k)",               5.0),
    (r"5: $v_p>v_g$",   "np.sqrt(k**2+100.0)",  r"\sqrt{k^2+100}",            5.0),
    (r"6: $v_p<v_g$",   "0.25*k**2",            r"0.25\,k^2",                 5.0),
]

def omega_of(k, expr, k0):
    return eval(expr, {"__builtins__": {}}, {"np": np, "k": k, "k0": k0})

def components(expr, k0):
    ks = np.linspace(k0 - BOX_WIDTH / 2, k0 + BOX_WIDTH / 2, N)
    ws = np.asarray(omega_of(ks, expr, k0), dtype=float)
    w0 = float(omega_of(k0, expr, k0))
    eps = 1e-5
    vg = (float(omega_of(k0 + eps, expr, k0)) - float(omega_of(k0 - eps, expr, k0))) / (2 * eps)
    vp = w0 / k0 if abs(k0) > 1e-12 else np.inf
    return ks, ws, w0, vp, vg

def mode_str(vp, vg):
    if abs(vp) < 1e-6 and abs(vg) < 1e-6: return r"$v_p\approx v_g\approx 0$"
    if abs(vp) < 1e-6: return r"$v_p=0,\ v_g\neq 0$"
    if abs(vg) < 1e-6: return r"$v_g=0,\ v_p\neq 0$"
    if abs(vp - vg) < 1e-3: return r"$v_p=v_g$"
    if abs(vp + vg) < 1e-3: return r"$v_p=-v_g$"
    if vp > vg: return r"$v_p>v_g$"
    return r"$v_p<v_g$"

x = np.linspace(X_MIN, X_MAX, 900)

fig = plt.figure(figsize=(15, 8))
fig.suptitle(
    r"色散波包：21 成分等幅叠加  |  "
    r"$N=21,\ \Delta k=1.0,\ x_0=0,\ t\in[0,6]$",
    fontsize=13, fontweight='bold', y=0.97
)

ax_wave = fig.add_axes([0.06, 0.34, 0.63, 0.56])
line_psi, = ax_wave.plot([], [], color='#222222', lw=1.1, label=r'$\psi(x,t)$')
line_e1,  = ax_wave.plot([], [], color='#aaaaaa', lw=0.9, ls='--', label=r'$\pm E(x,t)$')
line_e2,  = ax_wave.plot([], [], color='#aaaaaa', lw=0.9, ls='--')
pt_red,   = ax_wave.plot([], [], 'ro', ms=9, label=r'包络点 $x_0+v_g t$')
pt_blue,  = ax_wave.plot([], [], 'bo', ms=9, label=r'相位点 $x_0+v_p t$')

txt_static = ax_wave.text(0.012, 0.97, "", transform=ax_wave.transAxes, va='top', fontsize=10,
                          bbox=dict(boxstyle='round', fc='white', alpha=0.9, ec='#cccccc'))

ax_wave.set_xlim(X_MIN, X_MAX)
ax_wave.set_ylim(-1.15, 1.15)
ax_wave.set_xlabel(r"$x$", fontsize=11)
ax_wave.set_ylabel(r"$\psi(x,t)$", fontsize=11)
ax_wave.grid(True, alpha=0.25)
ax_wave.legend(loc='upper right', ncol=2, fontsize=9, framealpha=0.92)

# ---- 右侧静态色散对照表 ----
ax_tbl = fig.add_axes([0.71, 0.30, 0.28, 0.48])
ax_tbl.axis('off')
ax_tbl.set_title(r"六种色散关系", fontsize=14, fontweight='bold', pad=4)
col_labels = ["#", r"$\omega(k)$", r"$\omega(k_0)$", r"$v_p$",
              r"$\omega'(k)$", r"$v_g$", "结论"]
table_data = [
    [r"$1$", r"$3(k-k_0)$",              r"$0$",     r"$0$",
     r"$3$",                   r"$3$",     r"$v_p=0$"],
    [r"$2$", r"$15+\frac{1}{2}(k-k_0)^2$",r"$15$",   r"$3$",
     r"$k-k_0$",               r"$0$",     r"$v_g=0$"],
    [r"$3$", r"$1.5\,k$",                 r"$7.5$",   r"$1.5$",
     r"$1.5$",                 r"$1.5$",   r"$v_p=v_g$"],
    [r"$4$", r"$3(2k_0-k)$",              r"$15$",    r"$3$",
     r"$-3$",                  r"$-3$",    r"$v_p=-v_g$"],
    [r"$5$", r"$\sqrt{k^2+100}$",         r"$11.180$",r"$2.236$",
     r"$k/\sqrt{k^2+100}$",    r"$0.447$", r"$v_p>v_g$"],
    [r"$6$", r"$0.25\,k^2$",              r"$6.25$",  r"$1.25$",
     r"$0.5\,k$",              r"$2.5$",   r"$v_p<v_g$"],
]
tbl = ax_tbl.table(cellText=table_data, colLabels=col_labels,
                   loc='center', cellLoc='center',
                   colWidths=[0.05, 0.24, 0.13, 0.12, 0.20, 0.11, 0.15])
tbl.auto_set_font_size(False)
tbl.set_fontsize(8.5)
tbl.scale(1.0, 1.62)

# ---- 控件 ----
ax_sl = fig.add_axes([0.10, 0.22, 0.42, 0.035])
slider = Slider(ax_sl, r"$t$", 0.0, T_MAX, valinit=0.0, valfmt="%.2f")

ax_pl = fig.add_axes([0.55, 0.21, 0.08, 0.055])
btn_play = Button(ax_pl, "播放")

btn_w, btn_gap = 0.135, 0.012
total = btn_w * 6 + btn_gap * 5
start_x = 0.5 - total / 2
btns = []
for i, (label, _, _, _) in enumerate(PRESETS):
    ax_b = fig.add_axes([start_x + i * (btn_w + btn_gap), 0.03, btn_w, 0.055])
    btns.append(Button(ax_b, label))

state = {"idx": 0, "expr": PRESETS[0][1], "latex": PRESETS[0][2], "k0": PRESETS[0][3]}
cached = {"data": None, "KX": None, "bg": None,
          "dyn": [line_psi, line_e1, line_e2, pt_red, pt_blue],
          "sl_parts": [slider.poly, slider.valtext]}
playing = [False]

for i, b in enumerate(btns):
    color = '#aaddff' if i == state["idx"] else '#f0f0f0'
    b.color = color
    b.ax.set_facecolor(color)

def refresh():
    ks, ws, w0, vp, vg = components(state["expr"], state["k0"])
    cached["data"] = (ks, ws, w0, vp, vg)
    cached["KX"] = ks[:, None] * (x[None, :] - X0)
    txt_static.set_text(
        r"$\omega(k) = " + state["latex"] + r"$" + "\n"
        + r"$k_0 = %.2f$   模式: %s" % (state["k0"], mode_str(vp, vg))
    )

def compute_and_update(t):
    if cached["data"] is None or cached["KX"] is None:
        refresh()
    ks, ws, w0, vp, vg = cached["data"]
    KX = cached["KX"]

    phases = KX - ws[:, None] * t
    c = np.cos(phases)
    s = np.sin(phases)
    psi = c.mean(axis=0)
    env = np.hypot(c.mean(axis=0), s.mean(axis=0))

    line_psi.set_data(x, psi)
    line_e1.set_data(x, env)
    line_e2.set_data(x, -env)

    x_c = X0 + vg * t
    if X_MIN <= x_c <= X_MAX:
        y_c = float(np.interp(x_c, x, env))
        pt_red.set_data([x_c], [y_c])
    else:
        pt_red.set_data([], [])

    x_b = X0 + vp * t
    if X_MIN <= x_b <= X_MAX:
        y_b = float(np.interp(x_b, x, psi))
        pt_blue.set_data([x_b], [y_b])
    else:
        pt_blue.set_data([], [])

def silent_set_slider(v):
    old_e = slider.eventson
    old_d = slider.drawon
    slider.eventson = False
    slider.drawon = False
    try:
        slider.set_val(v)
    finally:
        slider.eventson = old_e
        slider.drawon = old_d

def blit_frame(t):
    compute_and_update(t)
    silent_set_slider(t)
    fig.canvas.restore_region(cached["bg"])
    for a in cached["dyn"]:
        ax_wave.draw_artist(a)
    for a in cached["sl_parts"]:
        ax_sl.draw_artist(a)
    fig.canvas.blit(fig.bbox)

def update_time_full(t):
    compute_and_update(t)
    fig.canvas.draw_idle()

def capture_bg(t_current):
    all_dyn = cached["dyn"] + cached["sl_parts"]
    vis = [a.get_visible() for a in all_dyn]
    for a in all_dyn:
        a.set_visible(False)
    try:
        fig.canvas.draw()
        cached["bg"] = fig.canvas.copy_from_bbox(fig.bbox)
    except Exception as e:
        print("[capture_bg fail]", e)
        cached["bg"] = None
    finally:
        for a, v in zip(all_dyn, vis):
            a.set_visible(v)
    if cached["bg"] is not None:
        try:
            blit_frame(t_current)
        except Exception as e:
            print("[blit init fail]", e)
            fig.canvas.draw_idle()

slider.on_changed(lambda v: update_time_full(v))

def tick():
    if playing[0]:
        v = slider.val + 0.04
        if v > T_MAX:
            v = 0.0
        if cached["bg"] is not None:
            try:
                blit_frame(v)
                return
            except Exception as e:
                print("[blit fallback]", e)
        slider.set_val(v)

timer = fig.canvas.new_timer(interval=40)
timer.add_callback(tick)
timer.start()

def on_play(event):
    playing[0] = not playing[0]
    btn_play.label.set_text("暂停" if playing[0] else "播放")
    if playing[0]:
        capture_bg(slider.val)

btn_play.on_clicked(on_play)

def on_preset(idx):
    if idx == state["idx"]:
        return
    btns[state["idx"]].color = '#f0f0f0'
    btns[state["idx"]].ax.set_facecolor('#f0f0f0')
    btns[idx].color = '#aaddff'
    btns[idx].ax.set_facecolor('#aaddff')
    _, expr, latex, k0 = PRESETS[idx]
    state["expr"] = expr
    state["latex"] = latex
    state["k0"] = k0
    state["idx"] = idx
    playing[0] = False
    btn_play.label.set_text("播放")
    refresh()
    silent_set_slider(0.0)
    update_time_full(0.0)
    capture_bg(0.0)

for i, b in enumerate(btns):
    b.on_clicked(lambda event, idx=i: on_preset(idx))

refresh()
update_time_full(0.0)
capture_bg(0.0)
plt.show()