"""Açık çevrim motor darbe kayıtlarının özeti (MANUEL bölümler).

Kullanım: python araclar/tanilama_ozet.py veri/<dosya>.csv [...]
Her MANUEL darbe için: motor komutu, süre, ölü zaman (komuttan ilk harekete), en yüksek hız, toplam açı değişimi.
"""
import sys
import numpy as np

for yol in sys.argv[1:]:
    d = np.genfromtxt(yol, delimiter=",", names=True)
    t = (d["ms"] - d["ms"][0]) / 1000.0
    man = d["durum"] == 4
    kenar = np.flatnonzero(np.diff(man.astype(int)))
    print(f"\n== {yol}  ({len(t)} örnek, hata kodları: {sorted(set(d['hata'].astype(int)))})")
    print("  u(%)   süre(ms)  ölü_zaman(ms)  hız_maks(°/s)  Δaçı(°)  başlangıç(°)")
    for a, b in zip(kenar[::2] + 1, kenar[1::2] + 1):
        u = d["u"][a] / 10
        hiz = d["hiz"][a:b + 40] / 10
        aci = d["aci"] / 10
        isaret = np.sign(-u)                      # motor - açıyı artırır
        hareket = np.flatnonzero(isaret * hiz > 5)
        olu = (t[a + hareket[0]] - t[a]) * 1000 if len(hareket) else float("nan")
        print(f"  {u:+5.1f}  {1000*(t[b]-t[a]):7.0f}  {olu:12.0f}  {np.max(isaret*hiz):12.1f}"
              f"  {aci[min(b+40,len(aci)-1)]-aci[a]:+7.1f}  {aci[a]:+8.1f}")
