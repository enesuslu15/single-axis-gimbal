"""Rapor ve sunum için şema şekillerini üretir -> rapor/sekiller/*.png

  sistem_blok.png      : donanım blok şeması
  durum_makinesi.png   : kontrol durum makinesi
  kontrol_yapisi.png   : tekli PID ve kaskad PID blok şemaları
Çalıştırma: python rapor/sekil_uret.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

CIKTI = Path(__file__).resolve().parent / "sekiller"
CIKTI.mkdir(exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"

MAVI, YESIL, TURUNCU, GRI, KIRMIZI, MOR = "#dbe8f6", "#dff2e1", "#fde9d4", "#eeeeee", "#f8d7d7", "#ece2f6"


def kutu(ax, x, y, w, h, metin, renk=GRI, boyut=9, kalin=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=renk, ec="#333", lw=1.2))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=boyut,
            fontweight="bold" if kalin else "normal", wrap=True)


def ok(ax, a, b, metin="", renk="#333", stil="-|>", kavis=0.0, boyut=7.5, ofset=(0, 0.12)):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=stil, mutation_scale=12, lw=1.2, color=renk,
                                 connectionstyle=f"arc3,rad={kavis}"))
    if metin:
        ax.text((a[0] + b[0]) / 2 + ofset[0], (a[1] + b[1]) / 2 + ofset[1], metin, ha="center",
                va="bottom", fontsize=boyut, color="#222")


# ---------------------------------------------------------------- sistem blok şeması
fig, ax = plt.subplots(figsize=(11, 6.2))
ax.set_xlim(0, 11); ax.set_ylim(0, 6.2); ax.axis("off")
kutu(ax, 4.2, 2.3, 2.6, 1.6, "STM32F103C8T6\n72 MHz Cortex-M3\n1 kHz kontrol döngüsü", MAVI, 10, True)
kutu(ax, 0.3, 4.6, 2.4, 1.0, "MPU6500 (GY-521)\nivme + gyro\n(platformun üstünde)", YESIL)
kutu(ax, 0.3, 3.0, 2.4, 1.0, "10 kΩ potansiyometre\n(platform mili, tabana\ngöre açı)", YESIL)
kutu(ax, 0.3, 1.4, 2.4, 1.0, "2 × limit switch\n(±36,8°)", YESIL)
kutu(ax, 8.3, 4.6, 2.4, 1.0, "TB6612FNG\nmotor sürücü", TURUNCU)
kutu(ax, 8.3, 3.0, 2.4, 1.0, "12 V redüktörlü DC motor\n130 rpm", TURUNCU)
kutu(ax, 8.3, 1.4, 2.4, 1.0, "Platform\n(LW-PLA, 126×50 mm)", GRI)
kutu(ax, 4.2, 0.2, 2.6, 1.0, "USB-TTL adaptör\n→ PC: Python GUI / MATLAB", MOR)
kutu(ax, 4.2, 4.9, 2.6, 0.9, "12 V adaptör → LM2596 5 V\n→ kart 3,3 V", KIRMIZI, 8.5)
ok(ax, (2.7, 5.1), (4.2, 3.6))
ax.text(3.75, 4.3, "I2C1 400 kHz\n+ DMA", fontsize=7.5, ha="left")
ok(ax, (2.7, 3.5), (4.2, 3.1))
ax.text(3.0, 3.55, "ADC1 + DMA", fontsize=7.5)
ok(ax, (2.7, 1.9), (4.2, 2.6))
ax.text(2.85, 2.45, "GPIO (pull-up)", fontsize=7.5, rotation=24)
ok(ax, (6.8, 3.5), (8.3, 5.0))
ax.text(6.55, 4.55, "TIM1 PWM 20 kHz\n+ AIN1/AIN2/STBY", fontsize=7.5, ha="left")
ok(ax, (9.5, 4.6), (9.5, 4.0))
ok(ax, (9.5, 3.0), (9.5, 2.4), "redüktör\n(~10° boşluk)", ofset=(0.75, -0.05))
ok(ax, (5.5, 2.3), (5.5, 1.2), "USART1 115200\nDMA + IDLE", stil="<|-|>", ofset=(0.95, -0.25))
ok(ax, (5.5, 4.9), (5.5, 3.9))
ax.text(5.5, 6.05, "Sistem blok şeması", ha="center", fontsize=12, fontweight="bold")
fig.savefig(CIKTI / "sistem_blok.png", dpi=170, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- durum makinesi
fig, ax = plt.subplots(figsize=(11, 6.0))
ax.set_xlim(0, 11); ax.set_ylim(-0.2, 6.0); ax.axis("off")
KR = "#c0392b"
kutu(ax, 0.2, 2.6, 2.0, 1.0, "KALİB\n(gyro kayması, 1 s)", YESIL, 9, True)
kutu(ax, 3.1, 2.6, 1.9, 1.0, "HAZIR\n(motor kapalı)", MAVI, 9, True)
kutu(ax, 6.3, 4.4, 2.0, 1.0, "ÇALIŞ\n(tekli / kaskad PID)", TURUNCU, 9, True)
kutu(ax, 6.3, 2.6, 2.0, 1.0, "EŞİK\n(kalkış eşiği ölçümü)", TURUNCU, 9, True)
kutu(ax, 6.3, 0.8, 2.0, 1.0, "MANUEL\n(süreli açık çevrim)", TURUNCU, 9, True)
kutu(ax, 9.4, 2.6, 1.4, 1.0, "HATA\n(kod 1–8)", KIRMIZI, 9, True)
ok(ax, (2.2, 3.1), (3.1, 3.1), "1 s sakin")
# HAZIR <-> ÇALIŞ : iki paralel ok
ok(ax, (4.85, 3.6), (6.3, 4.75)); ax.text(5.3, 4.35, "go", fontsize=8)
ok(ax, (6.3, 4.5), (5.0, 3.45)); ax.text(5.85, 3.8, "s", fontsize=8)
ok(ax, (5.0, 3.1), (6.3, 3.1))
ax.text(5.65, 2.75, "e+ / e−\n(bitince geri)", ha="center", va="top", fontsize=7.5)
# HAZIR <-> MANUEL
ok(ax, (4.85, 2.6), (6.3, 1.45)); ax.text(4.6, 1.75, "f<n> / r<n>", fontsize=8)
ok(ax, (6.3, 1.2), (5.0, 2.75)); ax.text(5.75, 2.1, "süre bitti\nya da s", fontsize=8)
# her çalışan durumdan HATA'ya
for y in (4.9, 3.1, 1.3):
    ok(ax, (8.3, y), (9.4, 3.1 + (y - 3.1) * 0.25), "", renk=KR)
ax.text(8.45, 5.15, "switch, açı sınırı, IMU yok,\nivme, çapraz doğrulama,\npot kopuk / sıkışma", fontsize=7.5, color=KR)
# HATA -> KALİB: clr (alttan dolaşan dik açılı çizgi)
ax.plot([10.1, 10.1, 1.2], [2.6, 0.1, 0.1], color=KR, lw=1.2)
ok(ax, (1.2, 0.1), (1.2, 2.6), "", renk=KR)
ax.text(5.6, 0.18, "clr  →  yeniden kalibrasyon", ha="center", fontsize=8, color=KR)
ax.text(5.5, 5.8, "Kontrol durum makinesi (control.c)", ha="center", fontsize=12, fontweight="bold")
fig.savefig(CIKTI / "durum_makinesi.png", dpi=170, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- kontrol yapıları
fig, axs = plt.subplots(2, 1, figsize=(11, 6.4))
for a in axs:
    a.set_xlim(0, 11); a.set_ylim(0, 3); a.axis("off")
ax = axs[0]
ax.text(0.1, 2.75, "(a) Tekli PID", fontsize=11, fontweight="bold")
ax.add_patch(plt.Circle((1.6, 1.5), 0.2, fc="white", ec="#333")); ax.text(1.6, 1.5, "Σ", ha="center", va="center")
kutu(ax, 2.6, 1.0, 2.0, 1.0, "PID\nKp e + Ki∫e − Kd ω\n(integral ayırma)", MAVI, 8.5)
kutu(ax, 5.3, 1.0, 1.9, 1.0, "Ölü bant\nkompanzasyonu\n+ doyum", TURUNCU, 8.5)
kutu(ax, 7.9, 1.0, 1.9, 1.0, "Motor +\nredüktör +\nplatform", GRI, 8.5)
ok(ax, (0.3, 1.5), (1.4, 1.5), "θref")
ok(ax, (1.8, 1.5), (2.6, 1.5), "e")
ok(ax, (4.6, 1.5), (5.3, 1.5)); ok(ax, (7.2, 1.5), (7.9, 1.5), "u")
ok(ax, (9.8, 1.5), (10.7, 1.5), "θ")
ax.plot([10.3, 10.3, 1.6], [1.5, 0.3, 0.3], color="#333", lw=1.2)
ok(ax, (1.6, 0.3), (1.6, 1.3), "")
ax.text(5.5, 0.08, "θ (tamamlayıcı filtre)  ve  ω = −gy (türev, ölçüm üzerinden)", ha="center", fontsize=8)
ax = axs[1]
ax.text(0.1, 2.75, "(b) Kaskad PID", fontsize=11, fontweight="bold")
ax.add_patch(plt.Circle((1.2, 1.5), 0.2, fc="white", ec="#333")); ax.text(1.2, 1.5, "Σ", ha="center", va="center")
kutu(ax, 1.8, 1.0, 1.6, 1.0, "Dış çevrim\nP (kpo)\n±80 °/s", MAVI, 8.5)
ax.add_patch(plt.Circle((4.0, 1.5), 0.2, fc="white", ec="#333")); ax.text(4.0, 1.5, "Σ", ha="center", va="center")
kutu(ax, 4.6, 1.0, 1.6, 1.0, "İç çevrim\nPI (kpi, kii)\nhız", MAVI, 8.5)
kutu(ax, 6.6, 1.0, 1.5, 1.0, "Ölü bant\nkomp. +\ndoyum", TURUNCU, 8.5)
kutu(ax, 8.5, 1.0, 1.6, 1.0, "Motor +\nredüktör +\nplatform", GRI, 8.5)
ok(ax, (0.2, 1.5), (1.0, 1.5), "θref"); ok(ax, (1.4, 1.5), (1.8, 1.5))
ok(ax, (3.4, 1.5), (3.8, 1.5), "ωref", ofset=(0, 0.1)); ok(ax, (4.2, 1.5), (4.6, 1.5))
ok(ax, (6.2, 1.5), (6.6, 1.5)); ok(ax, (8.1, 1.5), (8.5, 1.5), "u")
ok(ax, (10.1, 1.5), (10.8, 1.5), "θ")
ax.plot([10.45, 10.45, 4.0], [1.5, 0.55, 0.55], color="#2a6", lw=1.2); ok(ax, (4.0, 0.55), (4.0, 1.3), "", renk="#2a6")
ax.text(7.2, 0.6, "ω (gyro) — iç çevrim", fontsize=8, color="#2a6")
ax.plot([10.6, 10.6, 1.2], [1.5, 0.2, 0.2], color="#333", lw=1.2); ok(ax, (1.2, 0.2), (1.2, 1.3), "")
ax.text(5.5, 0.03, "θ (tamamlayıcı filtre) — dış çevrim", ha="center", fontsize=8)
fig.tight_layout()
fig.savefig(CIKTI / "kontrol_yapisi.png", dpi=170, bbox_inches="tight")
plt.close(fig)
print("Şekiller:", sorted(p.name for p in CIKTI.glob("*.png")))
