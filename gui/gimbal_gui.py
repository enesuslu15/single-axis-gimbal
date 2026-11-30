"""Gimbal canlı grafik ve kontrol arayüzü

Çalıştırma:   python gui/gimbal_gui.py
Gerekenler:   pyserial (pip install pyserial), matplotlib, numpy, tkinter (Python ile gelir)

Kart 115200 8N1. Bağlanınca 't2' gönderilir: kart 100 Hz CSV satırı yollar
    D,ms,durum,hata,ref,aci,ivme,pot,hiz,wref,u,ie     (açı/hız x10, u binde)
'>>' ile başlayan satırlar kartın mesajlarıdır, günlük kutusuna yazılır.
Boşluk tuşu = ACİL DUR ('s').
"""
import collections
import csv
import datetime
import queue
import re
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

try:
    import serial
    import serial.tools.list_ports
except ImportError:  # arayüz yine açılsın, bağlanırken uyarsın
    serial = None

VERI_KLASORU = Path(__file__).resolve().parent.parent / "veri"
PENCERE_S = 10.0            # grafikte gösterilen süre
MAKS_ORNEK = 100 * 60       # bellekte tutulan en fazla örnek (60 s)

DURUM_ADI = {0: "KALİBRASYON — platformu oynatma", 1: "HAZIR — motor kapalı",
             2: "ÇALIŞIYOR — platform kontrol ediliyor", 3: "EŞİK ÖLÇÜMÜ", 4: "MANUEL", 5: "HATA — motor kapalı"}
DURUM_RENK = {0: "#b58900", 1: "#268bd2", 2: "#2e9e44", 3: "#b58900", 4: "#b58900", 5: "#dc322f"}
HATA_ADI = {0: "", 1: "ön switch (uzak kenar)", 2: "arka switch (yakın kenar)", 3: "açı sınırı ±40° (switch çalışmadı?)",
            4: "IMU veri yok", 5: "ivme anlamsız", 6: "pot/IMU uyuşmuyor", 7: "kalibrasyonda hareket",
            8: "pot kopuk / motor sıkıştı"}

# Kartın parametre adları -> (ekranda gösterilen ad, ölçek). Kart değerleri x100 gönderir.
PARAMLAR = [
    ("kp",  "Tekli Kp",          100), ("ki",  "Tekli Ki",          100), ("kd",  "Tekli Kd",        100),
    ("kpo", "Kaskad dış Kp",     100), ("wm",  "Hız sınırı (°/s)",  100),
    ("kpi", "Kaskad iç Kp",      100), ("kii", "Kaskad iç Ki",      100),
    ("db",  "Ölü bant (°)",      100), ("is",  "İntegral ayırma (°)", 100),
]
OLCEK = {k: s for k, _, s in PARAMLAR}
OLCEK.update({"ref": 100, "alpha": 1000, "dp": 1, "dn": 1, "um": 1, "mod": 1})
CSV_ALANLAR = ["ms", "durum", "hata", "ref", "aci", "ivme", "pot", "hiz", "wref", "u", "ie"]


class SeriBaglanti:
    """Arka planda satır okuyan seri port. Satırlar kuyruğa düşer."""

    def __init__(self):
        self.port = None
        self.kuyruk = queue.Queue()
        self._dur = threading.Event()
        self._is = None

    def ac(self, ad):
        self.port = serial.Serial(ad, 115200, timeout=0.05)
        self._dur.clear()
        self._is = threading.Thread(target=self._oku, daemon=True)
        self._is.start()

    def kapat(self):
        self._dur.set()
        if self._is:
            self._is.join(timeout=0.5)
        if self.port:
            try:
                self.port.close()
            except Exception:
                pass
        self.port = None

    @property
    def acik(self):
        return self.port is not None and self.port.is_open

    def gonder(self, komut):
        if self.acik:
            # Önce satır sonu: kart tamponunda yarım satır kalmışsa kapanır (bkz. günlük madde 30)
            self.port.write(("\r\n" + komut + "\r\n").encode("ascii", "ignore"))

    def _oku(self):
        tampon = b""
        while not self._dur.is_set():
            try:
                parca = self.port.read(512)
            except Exception as e:
                self.kuyruk.put((">>", f">> SERİ PORT HATASI: {e}"))
                break
            if not parca:
                continue
            tampon += parca
            *satirlar, tampon = tampon.split(b"\n")
            for s in satirlar:
                s = s.decode("ascii", "ignore").strip()
                if s.startswith("D,"):
                    alan = s[2:].split(",")
                    if len(alan) == 11:
                        try:
                            self.kuyruk.put(("D", [int(x) for x in alan]))
                        except ValueError:
                            pass  # bozuk satır (gönderme tamponu taşmış olabilir)
                elif s:
                    self.kuyruk.put((">>", s))


class GimbalArayuz(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gimbal Kontrol Arayüzü")
        self.geometry("1280x800")
        self.minsize(1000, 650)

        self.seri = SeriBaglanti()
        self.veri = {k: collections.deque(maxlen=MAKS_ORNEK) for k in ("t", "ref", "aci", "ivme", "pot", "hiz", "wref", "u")}
        self.son = None                 # son CSV satırı
        self.t0_ms = None
        self.kayit_dosya = None
        self.kayit_yazici = None
        self.kayit_sayisi = 0
        self.ornek_sayaci = collections.deque(maxlen=200)   # örnek hızı ölçümü

        self._arayuz_kur()
        self._portlari_yenile()
        self.bind("<space>", lambda e: self.acil_dur())
        self.protocol("WM_DELETE_WINDOW", self._kapanis)
        self.after(30, self._kuyruk_isle)
        self.after(66, self._grafik_guncelle)

    # ------------------------------------------------------------------ arayüz
    def _arayuz_kur(self):
        stil = ttk.Style(self)
        stil.configure("Buyuk.TButton", font=("Segoe UI", 11, "bold"), padding=6)

        ust = ttk.Frame(self, padding=6)
        ust.pack(side=tk.TOP, fill=tk.X)
        ttk.Label(ust, text="Port:").pack(side=tk.LEFT)
        self.port_sec = ttk.Combobox(ust, width=34, state="readonly")
        self.port_sec.pack(side=tk.LEFT, padx=4)
        ttk.Button(ust, text="↻", width=3, command=self._portlari_yenile).pack(side=tk.LEFT)
        self.bagla_dugme = ttk.Button(ust, text="Bağlan", command=self._bagla_kes)
        self.bagla_dugme.pack(side=tk.LEFT, padx=6)

        self.durum_lbl = tk.Label(ust, text="BAĞLI DEĞİL", font=("Segoe UI", 14, "bold"),
                                  fg="white", bg="#777", padx=12)
        self.durum_lbl.pack(side=tk.LEFT, padx=10)
        self.bilgi_lbl = ttk.Label(ust, text="", font=("Consolas", 10))
        self.bilgi_lbl.pack(side=tk.LEFT, padx=6)

        acil = tk.Button(ust, text="ACİL DUR  (boşluk)", font=("Segoe UI", 12, "bold"),
                         bg="#dc322f", fg="white", activebackground="#a00", command=self.acil_dur)
        acil.pack(side=tk.RIGHT, padx=4)

        govde = ttk.Frame(self)
        govde.pack(fill=tk.BOTH, expand=True)

        # --- sağ panel: kontroller
        sag = ttk.Frame(govde, padding=6, width=330)
        sag.pack(side=tk.RIGHT, fill=tk.Y)
        sag.pack_propagate(False)

        k = ttk.LabelFrame(sag, text="Kontrol", padding=6)
        k.pack(fill=tk.X)
        ttk.Button(k, text="▶ Başlat", style="Buyuk.TButton", command=lambda: self._gonder("go")).grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        ttk.Button(k, text="■ Durdur", style="Buyuk.TButton", command=lambda: self._gonder("s")).grid(row=0, column=1, sticky="ew", padx=2, pady=2)
        ttk.Button(k, text="Hatayı sil (yeniden kalibre)", command=lambda: self._gonder("clr")).grid(row=1, column=0, columnspan=2, sticky="ew", padx=2, pady=2)
        k.columnconfigure((0, 1), weight=1)

        self.mod_var = tk.IntVar(value=1)
        m = ttk.Frame(k)
        m.grid(row=2, column=0, columnspan=2, sticky="w", pady=(6, 0))
        ttk.Label(m, text="Yapı:").pack(side=tk.LEFT)
        ttk.Radiobutton(m, text="Tekli PID", value=0, variable=self.mod_var, command=self._mod_degisti).pack(side=tk.LEFT)
        ttk.Radiobutton(m, text="Kaskad PID", value=1, variable=self.mod_var, command=self._mod_degisti).pack(side=tk.LEFT)

        r = ttk.LabelFrame(sag, text="Hedef açı (yer çekimine göre)", padding=6)
        r.pack(fill=tk.X, pady=6)
        self.ref_var = tk.DoubleVar(value=0.0)
        self.ref_olcek = ttk.Scale(r, from_=-20, to=20, variable=self.ref_var, orient=tk.HORIZONTAL)
        self.ref_olcek.pack(fill=tk.X)
        self.ref_olcek.bind("<ButtonRelease-1>", lambda e: self._ref_gonder())
        self.ref_lbl = ttk.Label(r, text="0.0°")
        self.ref_lbl.pack()
        self.ref_var.trace_add("write", lambda *a: self.ref_lbl.config(text=f"{self.ref_var.get():+.1f}°"))
        b = ttk.Frame(r)
        b.pack(fill=tk.X)
        for d in (-10, -5, 0, 5, 10):
            ttk.Button(b, text=f"{d:+d}°" if d else "0°", width=5,
                       command=lambda d=d: (self.ref_var.set(d), self._ref_gonder())).pack(side=tk.LEFT, expand=True, fill=tk.X)

        p = ttk.LabelFrame(sag, text="Parametreler", padding=6)
        p.pack(fill=tk.X)
        self.param_var = {}
        for i, (ad, etiket, _) in enumerate(PARAMLAR):
            ttk.Label(p, text=etiket).grid(row=i, column=0, sticky="w")
            v = tk.StringVar()
            e = ttk.Entry(p, textvariable=v, width=9, justify="right")
            e.grid(row=i, column=1, padx=3, pady=1)
            e.bind("<Return>", lambda ev, ad=ad: self._param_gonder(ad))
            ttk.Button(p, text="Uygula", width=7, command=lambda ad=ad: self._param_gonder(ad)).grid(row=i, column=2)
            self.param_var[ad] = v
        pd = ttk.Frame(p)
        pd.grid(row=len(PARAMLAR), column=0, columnspan=3, sticky="ew", pady=(6, 0))
        ttk.Button(pd, text="Karttan oku", command=lambda: self._gonder("p")).pack(side=tk.LEFT, expand=True, fill=tk.X)
        ttk.Button(pd, text="Flash'a kaydet", command=self._kaydet).pack(side=tk.LEFT, expand=True, fill=tk.X)
        ttk.Button(pd, text="Varsayılan", command=lambda: self._gonder("fabrika")).pack(side=tk.LEFT, expand=True, fill=tk.X)

        kf = ttk.LabelFrame(sag, text="Veri kaydı (CSV → veri/)", padding=6)
        kf.pack(fill=tk.X, pady=6)
        self.kayit_ad = tk.StringVar(value="gui_kayit")
        ttk.Entry(kf, textvariable=self.kayit_ad).pack(fill=tk.X)
        self.kayit_dugme = ttk.Button(kf, text="● Kaydı başlat", command=self._kayit_ac_kapa)
        self.kayit_dugme.pack(fill=tk.X, pady=(4, 0))
        self.kayit_lbl = ttk.Label(kf, text="")
        self.kayit_lbl.pack()

        g = ttk.LabelFrame(sag, text="Kart mesajları", padding=4)
        g.pack(fill=tk.BOTH, expand=True)
        self.gunluk = tk.Text(g, height=8, font=("Consolas", 8), wrap="word")
        self.gunluk.pack(fill=tk.BOTH, expand=True)
        kom = ttk.Frame(g)
        kom.pack(fill=tk.X)
        self.komut_var = tk.StringVar()
        ke = ttk.Entry(kom, textvariable=self.komut_var)
        ke.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ke.bind("<Return>", lambda e: self._serbest_komut())
        ttk.Button(kom, text="Gönder", command=self._serbest_komut).pack(side=tk.LEFT)

        # --- sol: grafikler
        sol = ttk.Frame(govde)
        sol.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.ax_aci = self.fig.add_subplot(311)
        self.ax_hiz = self.fig.add_subplot(312, sharex=self.ax_aci)
        self.ax_u = self.fig.add_subplot(313, sharex=self.ax_aci)
        self.cizgi = {
            "ref":  self.ax_aci.plot([], [], "k--", lw=1, label="hedef")[0],
            "aci":  self.ax_aci.plot([], [], lw=1.6, label="açı (yere göre, MPU)")[0],
            "pot":  self.ax_aci.plot([], [], lw=1, alpha=0.6, label="pot (tabana göre)")[0],
            "hiz":  self.ax_hiz.plot([], [], lw=1, label="açısal hız")[0],
            "wref": self.ax_hiz.plot([], [], lw=1, label="hız hedefi (kaskad)")[0],
            "u":    self.ax_u.plot([], [], lw=1, color="tab:red")[0],
        }
        self.ax_aci.set_ylabel("açı (°)"); self.ax_aci.legend(loc="upper left", fontsize=8)
        self.ax_hiz.set_ylabel("hız (°/s)"); self.ax_hiz.legend(loc="upper left", fontsize=8)
        self.ax_u.set_ylabel("motor (%)"); self.ax_u.set_xlabel("zaman (s)")
        self.ax_aci.set_ylim(-25, 25); self.ax_hiz.set_ylim(-150, 150); self.ax_u.set_ylim(-45, 45)
        for a in (self.ax_aci, self.ax_hiz, self.ax_u):
            a.grid(alpha=0.3)
        self.fig.tight_layout()
        self.canvas = FigureCanvasTkAgg(self.fig, master=sol)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------ bağlantı
    def _portlari_yenile(self):
        if serial is None:
            self.port_sec["values"] = ["pyserial kurulu değil"]
            self.port_sec.current(0)
            return
        portlar = list(serial.tools.list_ports.comports())
        degerler = [f"{p.device} — {p.description}" for p in portlar]
        self.port_sec["values"] = degerler
        # USB-TTL adaptörünü (Prolific / CP210x / CH340 / FTDI) öne seç, Bluetooth portlarını değil
        tercih = [i for i, p in enumerate(portlar) if re.search(r"Prolific|CP210|Silicon|CH340|FTDI|USB", p.description, re.I)]
        if degerler:
            self.port_sec.current(tercih[0] if tercih else 0)

    def _bagla_kes(self):
        if self.seri.acik:
            self.seri.gonder("t1")
            time.sleep(0.05)
            self.seri.kapat()
            self.bagla_dugme.config(text="Bağlan")
            self.durum_lbl.config(text="BAĞLI DEĞİL", bg="#777")
            return
        if serial is None:
            messagebox.showerror("pyserial yok", "Seri port için pyserial gerekli:\n\npython -m pip install pyserial")
            return
        secim = self.port_sec.get()
        if not secim.startswith("COM"):
            messagebox.showwarning("Port", "Bir COM portu seçin.")
            return
        try:
            self.seri.ac(secim.split(" ")[0])
        except Exception as e:
            messagebox.showerror("Bağlanılamadı", f"{e}\n\nPort başka bir programda açık olabilir.")
            return
        self.bagla_dugme.config(text="Bağlantıyı kes")
        for k in self.veri:
            self.veri[k].clear()
        self.t0_ms = None
        self.son = None
        self.seri.gonder("t2")
        self.after(150, lambda: self.seri.gonder("p"))
        self.after(2500, self._veri_geldi_mi)

    def _veri_geldi_mi(self):
        """Bağlandıktan sonra veri gelmiyorsa en olası nedeni söyle (30.11.2026'da yaşandı, günlük madde 42)."""
        if self.seri.acik and self.son is None:
            self.durum_lbl.config(text="KARTTAN VERİ GELMİYOR", bg="#b58900")
            messagebox.showwarning(
                "Karttan veri gelmiyor",
                "Bağlantı açıldı ama kart hiç veri göndermiyor.\n\n"
                "En olası neden: sarı kapak \"1\" konumunda. Bu konumda kart açılınca programı değil "
                "yükleme modunu başlatır.\n\n"
                "Çözüm:\n"
                "1) Sarı kapağı \"0\" yazan uca alın.\n"
                "2) Kartın üstündeki küçük tuşa bir kez basın.\n"
                "3) Burada 'Bağlantıyı kes' sonra 'Bağlan'.\n\n"
                "Hâlâ gelmezse: 12 V adaptörü ve USB adaptörün TXD/RXD/GND kablolarını kontrol edin.")

    def _kapanis(self):
        self._kayit_kapat()
        if self.seri.acik:
            self.seri.gonder("t1")
            time.sleep(0.05)
            self.seri.kapat()
        self.destroy()

    # ------------------------------------------------------------------ komutlar
    def _gonder(self, komut):
        if not self.seri.acik:
            self._gunluge("(bağlı değil) " + komut)
            return
        self.seri.gonder(komut)
        self._gunluge("→ " + komut)

    def acil_dur(self):
        if self.seri.acik:
            self.seri.gonder("s")
            self._gunluge("→ s  (ACİL DUR)")

    def _serbest_komut(self):
        k = self.komut_var.get().strip()
        if k:
            self._gonder(k)
            self.komut_var.set("")

    def _mod_degisti(self):
        if self.son and self.son["durum"] == 2:
            messagebox.showinfo("Mod", "Yapı değiştirmek için önce kontrolü durdurun.")
            self._gonder("p")  # kartın gerçek modunu geri oku
            return
        self._gonder(f"mod {self.mod_var.get()}")

    def _ref_gonder(self):
        self._gonder(f"ref {self.ref_var.get():.1f}")

    def _param_gonder(self, ad):
        metin = self.param_var[ad].get().replace(",", ".").strip()
        try:
            float(metin)
        except ValueError:
            messagebox.showwarning("Değer", f"{ad}: sayı girin")
            return
        self._gonder(f"{ad} {metin}")

    def _kaydet(self):
        if self.son and self.son["durum"] == 2:
            messagebox.showinfo("Kaydet", "Flash'a kayıt motor dururken yapılır. Önce Durdur'a basın.")
            return
        self._gonder("kaydet")

    # ------------------------------------------------------------------ CSV kaydı
    def _kayit_ac_kapa(self):
        if self.kayit_dosya:
            self._kayit_kapat()
            return
        VERI_KLASORU.mkdir(exist_ok=True)
        ad = re.sub(r"[^\w\-]+", "_", self.kayit_ad.get().strip()) or "gui_kayit"
        yol = VERI_KLASORU / f"{datetime.datetime.now():%Y%m%d_%H%M%S}_{ad}.csv"
        self.kayit_dosya = open(yol, "w", newline="")
        self.kayit_yazici = csv.writer(self.kayit_dosya)
        self.kayit_yazici.writerow(CSV_ALANLAR)   # analiz.py ile aynı biçim
        self.kayit_sayisi = 0
        self.kayit_yolu = yol
        self.kayit_dugme.config(text="■ Kaydı durdur")
        self._gunluge(f"kayıt: {yol.name}")

    def _kayit_kapat(self):
        if self.kayit_dosya:
            self.kayit_dosya.close()
            self._gunluge(f"kayıt bitti: {self.kayit_sayisi} satır → {self.kayit_yolu.name}")
            self._gunluge(f"analiz: python araclar\\analiz.py veri\\{self.kayit_yolu.name}")
        self.kayit_dosya = None
        self.kayit_yazici = None
        self.kayit_dugme.config(text="● Kaydı başlat")
        self.kayit_lbl.config(text="")

    # ------------------------------------------------------------------ veri işleme
    def _kuyruk_isle(self):
        try:
            for _ in range(2000):
                tur, icerik = self.seri.kuyruk.get_nowait()
                if tur == "D":
                    self._ornek(icerik)
                else:
                    self._mesaj(icerik)
        except queue.Empty:
            pass
        self.after(30, self._kuyruk_isle)

    def _ornek(self, a):
        d = dict(zip(CSV_ALANLAR, a))
        self.son = d
        if self.t0_ms is None or d["ms"] < self.t0_ms:
            self.t0_ms = d["ms"]
        self.veri["t"].append((d["ms"] - self.t0_ms) / 1000.0)
        for k in ("ref", "aci", "ivme", "pot", "hiz", "wref"):
            self.veri[k].append(d[k] / 10.0)
        self.veri["u"].append(d["u"] / 10.0)
        self.ornek_sayaci.append(time.monotonic())
        if self.kayit_yazici:
            self.kayit_yazici.writerow(a)
            self.kayit_sayisi += 1

    def _mesaj(self, s):
        self._gunluge(s)
        # Parametre yankılarını giriş kutularına yansıt: ">> kpo=850" ya da 'p' satırları
        for ad, deger in re.findall(r"\b(kpo|kpi|kii|wm|kp|ki|kd|db|is|mod|ref|dp|dn|um)=(-?\d+)", s):
            v = int(deger) / OLCEK.get(ad, 100)
            if ad in self.param_var:
                self.param_var[ad].set(f"{v:g}")
            elif ad == "mod":
                self.mod_var.set(int(v))
            elif ad == "ref":
                self.ref_var.set(v)

    def _gunluge(self, s):
        self.gunluk.insert(tk.END, s + "\n")
        if int(self.gunluk.index("end-1c").split(".")[0]) > 400:
            self.gunluk.delete("1.0", "100.0")
        self.gunluk.see(tk.END)

    # ------------------------------------------------------------------ grafik
    def _grafik_guncelle(self):
        if self.veri["t"]:
            t = np.fromiter(self.veri["t"], float)
            son_t = t[-1]
            i0 = np.searchsorted(t, son_t - PENCERE_S)
            tt = t[i0:]
            for k, c in self.cizgi.items():
                y = np.fromiter(self.veri[k], float)[i0:]
                c.set_data(tt, y)
            self.ax_aci.set_xlim(max(0.0, son_t - PENCERE_S), max(PENCERE_S, son_t))
            # Açı ekseni: veri sığmazsa genişlet
            aci_max = max(25.0, float(np.abs(np.fromiter(self.veri["pot"], float)[i0:]).max(initial=0)) + 3)
            self.ax_aci.set_ylim(-aci_max, aci_max)
            self.canvas.draw_idle()

        if self.son:
            d = self.son
            durum = d["durum"]
            yazi = DURUM_ADI.get(durum, "?")
            if durum == 5:
                yazi += f" {d['hata']}: {HATA_ADI.get(d['hata'], '')}"
            self.durum_lbl.config(text=yazi, bg=DURUM_RENK.get(durum, "#777"))
            # Kontrol kapalıyken motor grafiğinin arka planı gri: durdurma gözle görülsün
            renk = "white" if durum in (2, 3, 4) else "#e6e6e6"
            if self.ax_u.get_facecolor() != matplotlib.colors.to_rgba(renk):
                self.ax_u.set_facecolor(renk)
                self.ax_u.set_title("" if durum in (2, 3, 4) else "kontrol kapalı — motor durduruldu",
                                    fontsize=9, color="#555", loc="right")
            hz = 0.0
            if len(self.ornek_sayaci) > 10:
                hz = (len(self.ornek_sayaci) - 1) / (self.ornek_sayaci[-1] - self.ornek_sayaci[0] + 1e-9)
            self.bilgi_lbl.config(text=f"açı {d['aci']/10:+6.1f}°  pot {d['pot']/10:+6.1f}°  motor {d['u']/10:+5.1f}%  "
                                       f"I2C hata {d['ie']}  veri {hz:4.0f} Hz")
        if self.kayit_dosya:
            self.kayit_lbl.config(text=f"{self.kayit_sayisi} satır")
        self.after(66, self._grafik_guncelle)   # ~15 kare/s


if __name__ == "__main__":
    GimbalArayuz().mainloop()
