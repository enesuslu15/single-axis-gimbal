"""Gimbal test kaydı (veri/*.csv) için basamak cevabı ölçütleri ve grafik.

Kullanım:
    python araclar/analiz.py veri/<dosya>.csv [veri/<dosya2>.csv ...]

Her dosya için:
  - ref'in değiştiği her an bir basamak sayılır;
  - %10-%90 yükselme süresi, aşım (%), %5 bandına yerleşme süresi, son değer, kalıcı hata hesaplanır;
  - aynı adla .png grafik çizilir (açı, ref, motor komutu, pot).
Birden çok dosya verilirse açı eğrileri ayrıca tek grafikte üst üste çizilir (karşılaştırma).
"""
import sys
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DURUM = {0: "KALIB", 1: "HAZIR", 2: "CALIS", 3: "ESIK", 4: "MANUEL", 5: "HATA"}


def oku(yol):
    with open(yol, newline="") as f:
        r = csv.DictReader(f)
        satirlar = [s for s in r]
    d = {k: np.array([float(s[k]) for s in satirlar]) for k in satirlar[0].keys()}
    d["t"] = (d["ms"] - d["ms"][0]) / 1000.0
    for k in ("ref", "aci", "ivme", "pot", "hiz", "wref"):
        d[k] = d[k] / 10.0
    return d


def basamaklar(d):
    """ref'in değiştiği indeksleri döndür."""
    return [i for i in range(1, len(d["ref"])) if d["ref"][i] != d["ref"][i - 1]]


def olcut(d, i0, i1):
    t = d["t"][i0:i1] - d["t"][i0]
    y = d["aci"][i0:i1]
    y0, r = d["aci"][i0], d["ref"][i0]
    adim = r - y0
    if abs(adim) < 0.5:
        return None
    n = (y - y0) / adim                       # 0 -> 1 normalize
    def ilk(kosul):
        idx = np.where(kosul)[0]
        return t[idx[0]] if len(idx) else float("nan")
    t10, t90 = ilk(n >= 0.1), ilk(n >= 0.9)
    asim = max(0.0, (n.max() - 1.0) * 100.0)
    son = y[-max(1, len(y) // 10):].mean()     # son %10'un ortalaması
    bant = 0.05 * abs(adim)
    disarida = np.where(np.abs(y - r) > bant)[0]
    yerlesme = t[disarida[-1] + 1] if len(disarida) and disarida[-1] + 1 < len(t) else (0.0 if not len(disarida) else float("nan"))
    return dict(baslangic=y0, ref=r, yukselme=t90 - t10, asim=asim, yerlesme=yerlesme,
                son=son, kalici_hata=r - son)


def ciz(d, baslik, png):
    fig, ax = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
    ax[0].plot(d["t"], d["ref"], "k--", lw=1, label="ref")
    ax[0].plot(d["t"], d["aci"], lw=1.5, label="açı (MPU, filtreli)")
    ax[0].plot(d["t"], d["pot"], lw=1, alpha=0.6, label="pot (tabana göre)")
    ax[0].set_ylabel("derece"); ax[0].legend(loc="best"); ax[0].grid(alpha=0.3)
    ax[1].plot(d["t"], d["hiz"], lw=1, label="açısal hız")
    if np.any(d["wref"] != 0):
        ax[1].plot(d["t"], d["wref"], lw=1, label="hız ref (kaskad)")
    ax[1].set_ylabel("°/s"); ax[1].legend(loc="best"); ax[1].grid(alpha=0.3)
    ax[2].plot(d["t"], d["u"] / 10.0, lw=1)
    ax[2].set_ylabel("motor %"); ax[2].set_xlabel("zaman (s)"); ax[2].grid(alpha=0.3)
    fig.suptitle(baslik)
    fig.tight_layout()
    fig.savefig(png, dpi=130)
    plt.close(fig)


def main(yollar):
    veriler = []
    for yol in map(Path, yollar):
        d = oku(yol)
        veriler.append((yol, d))
        print(f"\n== {yol.name}  ({len(d['t'])} örnek, {d['t'][-1]:.1f} s, I2C hata {int(d['ie'][-1])})")
        b = basamaklar(d) + [len(d["t"])]
        for k in range(len(b) - 1):
            o = olcut(d, b[k], b[k + 1])
            if o:
                print(f"  {o['baslangic']:6.1f} -> {o['ref']:6.1f}°: yükselme {o['yukselme']*1000:5.0f} ms, "
                      f"aşım %{o['asim']:4.1f}, yerleşme(%5) {o['yerlesme']*1000:5.0f} ms, "
                      f"son {o['son']:6.2f}°, kalıcı hata {o['kalici_hata']:+.2f}°")
        # Bozucu testi ölçütleri: kontrol çalışırken (durum 2) platformun hedeften sapması ve taban hareketi
        cal = d["durum"] == 2
        if cal.sum() > 50 and len(basamaklar(d)) == 0:
            hata = d["aci"][cal] - d["ref"][cal]
            print(f"  BOZUCU: taban(pot) aralığı {d['pot'][cal].min():+.1f} … {d['pot'][cal].max():+.1f}° "
                  f"(genişlik {np.ptp(d['pot'][cal]):.1f}°), taban hızı en çok {np.abs(np.gradient(d['pot'][cal], d['t'][cal])).max():.0f} °/s")
            print(f"          platform sapması: RMS {np.sqrt(np.mean(hata**2)):.2f}°, en büyük {np.abs(hata).max():.2f}°, "
                  f"zamanın %{100*np.mean(np.abs(hata) < 1.0):.0f}'inde ±1° içinde")
        hatalar = d["hata"][d["hata"] != 0]
        if len(hatalar):
            print(f"  !! HATA kodu görüldü: {sorted(set(int(h) for h in hatalar))}")
        ciz(d, yol.stem, yol.with_suffix(".png"))
        print(f"  grafik: {yol.with_suffix('.png').name}")

    if len(veriler) > 1:
        fig, ax = plt.subplots(figsize=(9, 4))
        for yol, d in veriler:
            ax.plot(d["t"], d["aci"], lw=1.5, label=yol.stem)
        ax.plot(veriler[0][1]["t"], veriler[0][1]["ref"], "k--", lw=1, label="ref")
        ax.set_xlabel("zaman (s)"); ax.set_ylabel("açı (°)"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
        fig.tight_layout()
        out = veriler[-1][0].parent / ("karsilastirma_" + "_vs_".join(y.stem.split("_", 2)[-1] for y, _ in veriler) + ".png")
        fig.savefig(out, dpi=130)
        print(f"\nKarşılaştırma grafiği: {out.name}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1:])
