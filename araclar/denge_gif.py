"""Bozucu kaydindan denge animasyonu (GIF) uretir.

Kullanim:  python araclar\\denge_gif.py [csv] [cikis.gif]
Varsayilan: veri/20261129_214404_kaskad_bozucu.csv -> docs/images/balance.gif

Sol: yandan gorunus. Taban (tahta) elle egiliyor; platform yere gore duz kaliyor.
Kesikli cizgi: kontrol olmasaydi platformun duracagi aci (tabanla ayni).
Sag: taban acisi ve platform acisi (yere gore) zamanla.
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

KOK = Path(__file__).resolve().parent.parent
csv = Path(sys.argv[1]) if len(sys.argv) > 1 else KOK / "veri" / "20261129_214404_kaskad_bozucu.csv"
cikis = Path(sys.argv[2]) if len(sys.argv) > 2 else KOK / "docs" / "images" / "balance.gif"

d = np.genfromtxt(csv, delimiter=",", names=True)
t = (d["ms"] - d["ms"][0]) / 1000.0
aci = d["aci"] / 10.0                 # platform, yere gore (MPU)
pot = d["pot"] / 10.0                 # platform, tabana gore
taban = aci - pot                     # taban, yere gore
taban -= np.median(taban[:50])        # baslangictaki masa/montaj ofsetini at
aci_g = aci - np.median(aci[:50]) + 0  # ref = 0 cevresinde

FPS = 25
adim = int(round(1.0 / FPS / np.median(np.diff(t))))
idx = np.arange(0, len(t), adim)

plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(9, 3.6), dpi=90)
ax1 = fig.add_axes([0.02, 0.08, 0.40, 0.84])
ax2 = fig.add_axes([0.52, 0.16, 0.45, 0.72])

ax1.set_xlim(-1.3, 1.3); ax1.set_ylim(-0.9, 1.0); ax1.set_aspect("equal"); ax1.axis("off")
ax1.axhline(-0.75, color="#bbbbbb", lw=1)
(taban_cizgi,) = ax1.plot([], [], color="#8d6e63", lw=8, solid_capstyle="butt")
(direk1,) = ax1.plot([], [], color="#9e9e9e", lw=3)
(hayalet,) = ax1.plot([], [], color="#e57373", lw=3, ls="--")
(platform,) = ax1.plot([], [], color="#1e88e5", lw=7, solid_capstyle="butt")
(mil,) = ax1.plot([], [], "o", color="#424242", ms=7)
yazi = ax1.text(0, 0.88, "", ha="center", fontsize=10)
ax1.text(-1.25, -0.88, "— — without control", color="#e57373", fontsize=8)
ax1.text(0.15, -0.88, "▬ platform (closed loop)", color="#1e88e5", fontsize=8)

ax2.set_xlim(0, t[-1]); ax2.set_ylim(min(taban.min(), aci_g.min()) - 2, max(taban.max(), aci_g.max()) + 2)
ax2.set_xlabel("time [s]"); ax2.set_ylabel("angle w.r.t. gravity [°]")
ax2.set_title("Cascaded PID — base shaken by hand", fontsize=10)
ax2.grid(alpha=0.3)
(l_taban,) = ax2.plot([], [], color="#8d6e63", lw=1.5, label="base")
(l_aci,) = ax2.plot([], [], color="#1e88e5", lw=1.8, label="platform")
ax2.legend(loc="upper right", fontsize=8)

H = 0.55  # mil yuksekligi (tabandan)


def rot(x, y, a):
    r = np.radians(a)
    return x * np.cos(r) - y * np.sin(r), x * np.sin(r) + y * np.cos(r)


def ciz(k):
    i = idx[k]
    tb, pl = taban[i], aci_g[i]
    merkez = (0.0, -0.45)
    bx, by = rot(np.array([-1.1, 1.1]), np.array([0.0, 0.0]), tb)
    taban_cizgi.set_data(bx + merkez[0], by + merkez[1])
    mx, my = rot(0.0, H, tb)
    mx += merkez[0]; my += merkez[1]
    dx, dy = rot(np.array([0.0, 0.0]), np.array([0.0, H]), tb)
    direk1.set_data(dx + merkez[0], dy + merkez[1])
    px, py = rot(np.array([-0.75, 0.75]), np.array([0.0, 0.0]), pl)
    platform.set_data(px + mx, py + my)
    gx, gy = rot(np.array([-0.75, 0.75]), np.array([0.0, 0.0]), tb)
    hayalet.set_data(gx + mx, gy + my)
    mil.set_data([mx], [my])
    yazi.set_text(f"base {tb:+5.1f}°   platform {pl:+5.1f}°")
    l_taban.set_data(t[: i + 1], taban[: i + 1])
    l_aci.set_data(t[: i + 1], aci_g[: i + 1])
    return taban_cizgi, direk1, hayalet, platform, mil, yazi, l_taban, l_aci


cikis.parent.mkdir(parents=True, exist_ok=True)
anim = FuncAnimation(fig, ciz, frames=len(idx), blit=False)
anim.save(cikis, writer=PillowWriter(fps=FPS))
print(f"{cikis}  ({len(idx)} kare, {cikis.stat().st_size / 1024:.0f} KB)")
print(f"taban araligi {taban.min():.1f}..{taban.max():.1f} deg, platform RMS {np.sqrt(np.mean(aci_g**2)):.2f} deg")
