"""Proje sunumunu üretir -> rapor/Gimbal_Sunum.pptx  (11 slayt, ~8-9 dk, konuşmacı notlarıyla)

Çalıştırma: python rapor/sunum_olustur.py
Tasarım: koyu antrasit + amber vurgu; başlık Cambria, metin Calibri; tekrar eden motif: amber daire içinde numara.
Grafikler PowerPoint'in kendi (düzenlenebilir) grafikleridir.
"""
from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

KOK = Path(__file__).resolve().parent.parent
RS, MS, VS = KOK / "rapor" / "sekiller", KOK / "matlab" / "sekiller", KOK / "veri"
CIKTI = KOK / "rapor" / "Gimbal_Sunum.pptx"

KOYU = RGBColor(0x1F, 0x2A, 0x30)    # antrasit (baskın)
KOYU2 = RGBColor(0x2E, 0x3D, 0x45)
AMBER = RGBColor(0xF2, 0xA9, 0x00)   # vurgu
ACIK = RGBColor(0xF3, 0xF5, 0xF6)    # kart zemini
BEYAZ = RGBColor(0xFF, 0xFF, 0xFF)
GRI = RGBColor(0x5F, 0x6B, 0x72)
MAVI = RGBColor(0x3A, 0x7C, 0xA5)    # grafiklerde "önce"
BASLIK_F, METIN_F = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BOS = prs.slide_layouts[6]
W, H = 13.333, 7.5


def zemin(s, renk):
    f = s.background.fill; f.solid(); f.fore_color.rgb = renk


def metin(s, x, y, w, h, parcalar, boyut=16, renk=KOYU, font=METIN_F, kalin=False, hiza=PP_ALIGN.LEFT,
          dikey=MSO_ANCHOR.TOP, ad=None):
    """parcalar: str ya da [(metin, {boyut,renk,kalin,italik}), ...]; '\n' yeni paragraf."""
    kt = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if ad: kt.name = ad
    tf = kt.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = dikey
    if isinstance(parcalar, str):
        parcalar = [(parcalar, {})]
    par = tf.paragraphs[0]; par.alignment = hiza
    ilk = True
    for t, o in parcalar:
        t = t.rstrip("\n")          # sondaki satır sonu boş paragraf üretmesin (yeni paragraf 'yeni' ile)
        for k, satir in enumerate(t.split("\n")):
            if k > 0 or (not ilk and o.get("yeni")):
                par = tf.add_paragraph(); par.alignment = hiza
                par.space_before = Pt(o.get("bosluk", 6))
            if not satir:
                continue
            r = par.add_run(); r.text = satir
            r.font.name = o.get("font", font); r.font.size = Pt(o.get("boyut", boyut))
            r.font.bold = o.get("kalin", kalin); r.font.italic = o.get("italik", False)
            r.font.color.rgb = o.get("renk", renk)
        ilk = False
    return kt


def baslik(s, t, alt=None, koyu=False):
    metin(s, 0.6, 0.45, 12.1, 0.8, t, boyut=36, font=BASLIK_F, kalin=True, renk=BEYAZ if koyu else KOYU, ad="Başlık")
    if alt:
        metin(s, 0.6, 1.2, 12.1, 0.5, alt, boyut=16, renk=AMBER if koyu else GRI, ad="Alt başlık")


def kart(s, x, y, w, h, renk=ACIK, ad=None):
    k = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    k.adjustments[0] = 0.06
    k.fill.solid(); k.fill.fore_color.rgb = renk
    k.line.fill.background(); k.shadow.inherit = False
    if ad: k.name = ad
    return k


def rozet(s, x, y, no, cap=0.55, zemin_=AMBER, yazi=KOYU):
    d = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(cap), Inches(cap))
    d.fill.solid(); d.fill.fore_color.rgb = zemin_; d.line.fill.background(); d.shadow.inherit = False
    tf = d.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(no); r.font.size = Pt(16); r.font.bold = True
    r.font.name = METIN_F; r.font.color.rgb = yazi
    d.name = f"Rozet {no}"


def resim(s, yol, x, y, w=None, h=None, ad=None):
    r = s.shapes.add_picture(str(yol), Inches(x), Inches(y),
                             width=Inches(w) if w else None, height=Inches(h) if h else None)
    if ad: r.name = ad
    return r


def sayi_kart(s, x, y, w, buyuk, kucuk, renk=KOYU, zemin_=ACIK, buyuk_renk=AMBER, h=1.6):
    kart(s, x, y, w, h, zemin_)
    metin(s, x + 0.25, y + 0.15, w - 0.5, 0.85, buyuk, boyut=40, font=BASLIK_F, kalin=True, renk=buyuk_renk)
    metin(s, x + 0.25, y + 0.98, w - 0.5, h - 1.05, kucuk, boyut=14, renk=renk)


def notlar(s, t):
    s.notes_slide.notes_text_frame.text = t


def cubuk(s, x, y, w, h, kategoriler, seriler, baslik_, birim, renkler, ad, bicim="0"):
    cd = CategoryChartData(); cd.categories = kategoriler
    for isim, degerler in seriler:
        cd.add_series(isim, degerler)
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    gf.name = ad
    ch = gf.chart
    ch.has_title = True
    ch.chart_title.text_frame.text = baslik_
    tp = ch.chart_title.text_frame.paragraphs[0].runs[0].font
    tp.size = Pt(16); tp.bold = True; tp.name = METIN_F; tp.color.rgb = KOYU
    ch.has_legend = len(seriler) > 1
    if ch.has_legend:
        ch.legend.include_in_layout = False; ch.legend.font.size = Pt(12); ch.legend.font.name = METIN_F
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xDD, 0xDD, 0xDD)
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(11); va.tick_labels.font.color.rgb = GRI; va.tick_labels.font.name = METIN_F
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(13); ca.tick_labels.font.color.rgb = KOYU; ca.tick_labels.font.name = METIN_F
    ca.format.line.color.rgb = RGBColor(0xBB, 0xBB, 0xBB)
    pl = ch.plots[0]; pl.gap_width = 70; pl.overlap = -10
    pl.has_data_labels = True
    dl = pl.data_labels; dl.number_format = bicim + '" ' + birim + '"'; dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(12); dl.font.name = METIN_F; dl.font.color.rgb = KOYU
    for k, ser in enumerate(pl.series):
        ser.format.fill.solid(); ser.format.fill.fore_color.rgb = renkler[k % len(renkler)]
    return ch


# =============================================================== 1 KAPAK
s = prs.slides.add_slide(BOS); zemin(s, KOYU)
metin(s, 0.8, 0.7, 11.7, 0.5, "İLERİ MİKRODENETLEYİCİLER  ·  FİNAL PROJESİ", boyut=14, renk=AMBER, kalin=True)
metin(s, 0.8, 1.6, 11.7, 1.9, "Tek Eksenli Gimbal\nDenge Platformu", boyut=54, font=BASLIK_F, kalin=True, renk=BEYAZ)
metin(s, 0.8, 3.75, 11.0, 0.9, "STM32 ile kaskad PID kontrolü, sensör füzyonu ve MATLAB/Simulink modellemesi",
      boyut=20, renk=RGBColor(0xC9, 0xD2, 0xD6))
for k, (b, a) in enumerate([("1 kHz", "kontrol döngüsü"), ("0,67°", "sallamada RMS sapma"), ("±0,64°", "model: deneye uyum")]):
    x = 0.8 + k * 3.0
    metin(s, x, 5.0, 2.8, 0.6, b if k != 2 else "0,64° / 0,67°", boyut=26, font=BASLIK_F, kalin=True, renk=AMBER)
    metin(s, x, 5.6, 2.8, 0.4, a if k != 2 else "model / deney", boyut=13, renk=RGBColor(0xC9, 0xD2, 0xD6))
metin(s, 0.8, 6.55, 11.7, 0.5, "[Ad SOYAD] · [Ad SOYAD]   —   Pamukkale Üniversitesi, Mekatronik Mühendisliği   —   [Ay] 2026",
      boyut=13, renk=RGBColor(0x9A, 0xA7, 0xAD))
notlar(s, "(~30 sn) Merhaba. Projemiz tek eksenli bir gimbal: taban sallansa da platformu yere göre düz tutan bir "
          "denge platformu. STM32 üzerinde 1 kHz'de çalışan kaskad PID ile platformu yaklaşık 0,7 derece RMS içinde "
          "tutuyoruz; MATLAB modelimiz deneyi 0,64'e 0,67 derece ile öngörüyor. Sunumda donanım, yazılım, kontrol, "
          "deney ve model sonuçlarını göstereceğiz.")

# =============================================================== 2 HEDEF
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Problem: taban hareket ederken yükü düz tutmak", "Gimbal = gövde (taban) ne yaparsa yapsın yükün mutlak yönelimini koruyan aktif mekanizma")
resim(s, RS / "sistem_blok.png", 6.55, 1.95, w=6.2, ad="Sistem blok şeması")
for k, (bas, acik) in enumerate([
        ("Ölç", "Platformun yere göre açısı: IMU (ivme + gyro)\nTabana göre açısı: potansiyometre"),
        ("Karar ver", "1 kHz kontrol döngüsü: tekli ve kaskad PID,\nhata kodlu durum makinesi"),
        ("Uygula", "Redüktörlü DC motor, TB6612FNG, 20 kHz PWM"),
        ("Göster ve modelle", "Python canlı arayüz, MATLAB/Simulink modeli")]):
    y = 2.0 + k * 1.2
    rozet(s, 0.6, y + 0.05, k + 1)
    metin(s, 1.35, y, 4.9, 0.4, bas, boyut=18, kalin=True)
    metin(s, 1.35, y + 0.4, 4.9, 0.75, acik, boyut=14, renk=GRI)
notlar(s, "(~45 sn) Problem şu: taban, yani tahta, eğildiğinde platform yere göre düz kalmalı. Bunun için dört iş "
          "yapıyoruz: ölçüyoruz, karar veriyoruz, motoru sürüyoruz, sonuçları gösterip modelliyoruz. Sağdaki şema "
          "donanımı özetliyor: merkezde STM32, solda sensörler, sağda motor zinciri, altta bilgisayar bağlantısı.")

# =============================================================== 3 DONANIM
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Donanım: düşük maliyetli, DMA tabanlı", "Bütün sensör okumaları DMA ile; işlemci hiçbir veriyi beklemiyor")
satirlar = [("STM32F103C8T6", "72 MHz Cortex-M3, ST-Link yok: UART önyükleyici ile yükleme"),
            ("IMU (GY-521)", "I2C1 400 kHz + DMA · WHO_AM_I = 0x70 → MPU6500 uyumlu çıktı"),
            ("Potansiyometre", "ADC1 + DMA dairesel · 16,16 sayım/° · gürültü ±0,13°"),
            ("Motor + sürücü", "12 V 130 rpm redüktörlü DC · TB6612FNG · TIM1 PWM 20 kHz"),
            ("Güvenlik", "Önce switch (±36,8°), yedek yazılım sınırı ±40°, pot arızası ±50°"),
            ("Platform", "LW-PLA 3B baskı, 126 × 50 mm · motor ve pot miline geçme")]
for k, (a, b) in enumerate(satirlar):
    x = 0.6 + (k % 2) * 6.15; y = 1.95 + (k // 2) * 1.6
    kart(s, x, y, 5.95, 1.35)
    rozet(s, x + 0.25, y + 0.38, k + 1)
    metin(s, x + 1.0, y + 0.2, 4.75, 0.45, a, boyut=18, kalin=True)
    metin(s, x + 1.0, y + 0.65, 4.75, 0.65, b, boyut=14, renk=GRI)
notlar(s, "(~45 sn) Donanım ucuz bileşenlerden: STM32 Blue Pill, GY-521 IMU, potansiyometre, redüktörlü DC motor ve "
          "TB6612 sürücü. ST-Link olmadığı için programı UART önyükleyiciyle yüklüyoruz. Önemli bir nokta: bütün sensör "
          "okumaları DMA ile yapılıyor, işlemci hiçbir veriyi beklemiyor. IMU'nun kimlik yazmacı 0x70 döndü; yani kart "
          "üzerinde MPU6050 değil MPU6500 uyumlu bir çip var, sürücüyü buna göre uyarladık.")

# =============================================================== 4 YAZILIM
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Yazılım: hata kodlu durum makinesi ve sağlamlık", "Motor yalnız çalışma durumlarında sürülür; her güvenlik ihlali motoru anında durdurur")
resim(s, RS / "durum_makinesi.png", 0.45, 1.9, w=7.3, ad="Durum makinesi")
for k, (b, a) in enumerate([("8", "hata kodu: switch, açı, IMU,\nçapraz doğrulama, pot kopuk"),
                            ("~1 s", "bekçi (IWDG): kilitlenmede\notomatik yeniden başlatma"),
                            ("21/21", "komut kayıpsız:\nUART DMA + IDLE halka tampon"),
                            ("CRC32", "parametreler Flash'ta;\nelektrik kesintisinde korundu")]):
    x = 8.1 + (k % 2) * 2.55; y = 1.95 + (k // 2) * 2.35
    sayi_kart(s, x, y, 2.4, b, a, h=2.1)
notlar(s, "(~50 sn) Yazılım bir durum makinesi etrafında kurulu: açılışta 1 saniye kalibrasyon, sonra hazır; motor "
          "yalnız çalışma, eşik ölçümü ve manuel durumlarında sürülüyor. Sekiz hata kodumuz var; örneğin pot kablosu "
          "çıkarsa ya da motor sıkışırsa 0,4 saniye içinde duruyor. Bekçi zamanlayıcısı programın takılmasını yakalıyor. "
          "Haberleşme DMA ve IDLE kesmesiyle halka tampondan yapılıyor; kontrol çalışırken 21 komutun hepsi kayıpsız "
          "işlendi. Parametreler CRC korumalı olarak Flash'a kaydediliyor.")

# =============================================================== 5 FÜZYON + KONTROL
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Sensör füzyonu ve kaskad kontrol", "İç hız çevrimi tabanın dönmesini açı hatası büyümeden görür")
kart(s, 0.6, 1.95, 4.6, 4.9)
metin(s, 0.9, 2.15, 4.1, 0.4, "Tamamlayıcı filtre (1 kHz)", boyut=18, kalin=True)
metin(s, 0.9, 2.65, 4.1, 1.0, [("θ̂ = α (θ̂ + ω Δt) + (1 − α) θ_ivme", {"boyut": 17, "italik": True, "font": BASLIK_F})])
metin(s, 0.9, 3.35, 4.1, 3.4,
      [("α = 0,995 → gyro kısa vadede, ivmeölçer uzun vadede\n", {"boyut": 14, "renk": GRI}),
       ("Sarsıntıda (|a| ≠ 1 g) yalnız gyro\n", {"boyut": 14, "renk": GRI, "yeni": True}),
       ("Pot ile çapraz doğrulama: θ_taban = θ̂ − θ_pot\n", {"boyut": 14, "renk": GRI, "yeni": True}),
       ("Anti-windup: integral ayırma + koşullu integrasyon\n", {"boyut": 14, "renk": GRI, "yeni": True}),
       ("Türev ölçümden (gyro), yöne göre ölü bant kompanzasyonu", {"boyut": 14, "renk": GRI, "yeni": True})])
resim(s, RS / "kontrol_yapisi.png", 5.55, 1.95, w=7.2, ad="Kontrol yapıları")
notlar(s, "(~50 sn) Platformun yere göre açısını tamamlayıcı filtreyle buluyoruz: jiroskop kısa vadede, ivmeölçer "
          "uzun vadede doğru. Potansiyometre tabana göre açıyı veriyor; ikisinin farkı tabanın eğimi, bunu çapraz "
          "doğrulamada kullanıyoruz. Sağda iki kontrol yapısı var. Tekli PID'de açı hatası doğrudan motora gidiyor. "
          "Kaskadda dış çevrim bir hız istiyor, iç çevrim jiroskopla bu hızı sağlıyor. Böylece taban dönmeye başlar "
          "başlamaz iç çevrim tepki veriyor. Her iki yapıda anti-windup ve motorun kalkış eşiği için kompanzasyon var.")

# =============================================================== 6 BASAMAK DENEY
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Deney: kaskad PID iki kat hızlı yerleşiyor", "10° basamak cevabı, kart üzerinde 100 Hz kayıt")
cubuk(s, 0.5, 1.85, 5.6, 4.9, ["0 → 10°", "10 → 0°"], [("Tekli PID", (510, 580)), ("Kaskad PID", (260, 270))],
      "Yerleşme süresi (%5 bandı)", "ms", [MAVI, AMBER], "Yerleşme grafiği")
resim(s, VS / "karsilastirma_tekli_basamak10_vs_kaskad2_kpi2_kii10.png", 6.35, 2.0, w=6.5, ad="Basamak deney grafiği")
metin(s, 6.4, 5.1, 6.4, 1.6,
      [("Aşım: tekli %1 · kaskad %3\n", {"boyut": 14, "renk": GRI}),
       ("Tekli PID ayarında güçlü integral %69 aşım yaptı → integral ayırma ile %5'e indi", {"boyut": 14, "renk": GRI, "yeni": True})])
notlar(s, "(~45 sn) İlk karşılaştırma 10 derecelik basamak. Kaskad yapı her iki yönde yerleşme süresini yaklaşık "
          "yarıya indirdi: 510 milisaniyeden 260'a. Tekli PID'i ayarlarken önemli bir ders aldık: güçlü integral, "
          "platform hedefe giderken biriktiği için yüzde 69 aşım yaptı; integrali yalnız hedefe yakınken çalıştırınca "
          "aşım yüzde 5'e indi.")

# =============================================================== 7 BOZUCU DENEY
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Deney: taban sallanırken platform düz kalıyor", "Tahta elle iki yöne eğildi (pot: 20–26° aralık), hedef 0°")
resim(s, VS / "karsilastirma_tekli_bozucu_vs_kaskad_bozucu.png", 0.45, 1.9, w=7.4, ad="Bozucu deney grafiği")
for k, (once, sonra, a) in enumerate([("1,00°", "0,67°", "RMS sapma"), ("5,7°", "4,2°", "en büyük sapma"),
                                      ("%83", "%94", "±1° içinde")]):
    y = 1.95 + k * 1.65
    kart(s, 8.2, y, 4.6, 1.45)
    metin(s, 8.45, y + 0.15, 4.1, 0.75, [(once + "  →  ", {"boyut": 26, "renk": MAVI, "font": BASLIK_F, "kalin": True}),
                                          (sonra, {"boyut": 34, "renk": AMBER, "font": BASLIK_F, "kalin": True})])
    metin(s, 8.45, y + 0.95, 4.1, 0.4, a + "   (tekli → kaskad)", boyut=14, renk=GRI)
notlar(s, "(~45 sn) Asıl gimbal testi: platform sıfır dereceyi tutarken tahtayı elle iki yöne salladık. Kaskad yapıda "
          "ortalama sapma 1 dereceden 0,67'ye, en büyük sapma 5,7'den 4,2 dereceye indi; platform zamanın yüzde 94'ünde "
          "artı eksi 1 derece içinde kaldı. Üstelik kaskad testinde tahta daha geniş sallanmıştı. Grafikte kaskadın "
          "sapmalarının hem daha küçük hem daha kısa sürdüğü görülüyor.")

# =============================================================== 8 MODEL + DOĞRULAMA
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Model: tanılama, Simulink ve deneyle doğrulama", "Kontrolcü bloğu kartın C kodunun birebir MATLAB karşılığı")
resim(s, MS / "dogrulama_bozucu.png", 0.45, 1.85, w=6.6, ad="Model doğrulama grafiği")
kart(s, 7.4, 1.95, 5.4, 2.55)
metin(s, 7.7, 2.1, 4.9, 0.4, "Açık çevrim darbelerden tanılanan model", boyut=17, kalin=True)
metin(s, 7.7, 2.6, 4.9, 1.9,
      [("τ ω̇ + ω = K u_etkin(t − L)\n", {"boyut": 16, "italik": True, "font": BASLIK_F}),
       ("K = 6,1 (°/s)/% · τ = 39 ms · L = 6 ms\n", {"boyut": 14, "renk": GRI, "yeni": True}),
       ("Yapışma-kayma sürtünmesi + dişli boşluğu\n", {"boyut": 14, "renk": GRI, "yeni": True}),
       ("Uyum R² = 0,95 (boşluksuz modelde 0,64)", {"boyut": 14, "renk": GRI, "yeni": True})])
sayi_kart(s, 7.4, 4.75, 2.6, "0,64°", "simülasyon RMS", h=1.9)
sayi_kart(s, 10.2, 4.75, 2.6, "0,67°", "deney RMS", h=1.9, buyuk_renk=MAVI)
notlar(s, "(~50 sn) Hocamızın şartı olan modeli gerçek ölçümden çıkardık. Motoru açık çevrimde farklı güçlerle "
          "darbeleyip jiroskopla hızını kaydettik ve birinci dereceden bir motor modeli, sürtünme ve dişli boşluğu "
          "uydurduk. Simulink'teki kontrolcü bloğu kartın C kodunun birebir aynısı. Doğrulama için deneyde ölçülen gerçek "
          "taban hareketini modele verdik: model platform sapmasını 0,64 derece, deney 0,67 derece buldu; grafikte "
          "kırmızı simülasyon mavi deneyi neredeyse her sıçramasında takip ediyor.")

# =============================================================== 9 P/PD/PID/KASKAD + BOŞLUK
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Simülasyon: P, PD, PID, kaskad ve dişli boşluğu", "Taban ±10°, 1 Hz sinüs bozucusu altında platform sapması")
cubuk(s, 0.5, 1.85, 6.4, 4.95, ["P", "PD", "PID", "Kaskad"], [("RMS sapma", (8.97, 6.37, 6.39, 2.34))],
      "Platform sapması RMS (°)", "°", [GRI, GRI, GRI, AMBER], "Kontrolcü karşılaştırma grafiği", bicim="0.00")
ch = s.shapes[-1].chart
for k, nokta in enumerate(ch.plots[0].series[0].points):
    nokta.format.fill.solid(); nokta.format.fill.fore_color.rgb = AMBER if k == 3 else RGBColor(0x9A, 0xA7, 0xAD)
kart(s, 7.3, 1.95, 5.5, 4.85)
metin(s, 7.6, 2.1, 5.0, 0.5, "Bulgu: asıl sınır mekanik", boyut=20, kalin=True)
metin(s, 7.6, 2.65, 5.0, 1.2, [("~10°", {"boyut": 44, "renk": AMBER, "font": BASLIK_F, "kalin": True}),
                                ("  dişli boşluğu", {"boyut": 18, "renk": KOYU})])
metin(s, 7.6, 3.75, 5.0, 3.0,
      [("Aynı kaskad kontrolcüyle, 1 Hz bozucuda:\n", {"boyut": 14, "renk": GRI}),
       ("boşluk 9,8° → 2,34° RMS\n", {"boyut": 16, "kalin": True, "yeni": True}),
       ("boşluk 4,9° → 1,61° RMS\n", {"boyut": 16, "kalin": True, "yeni": True}),
       ("boşluk 0° → 0,85° RMS\n", {"boyut": 16, "kalin": True, "yeni": True}),
       ("D deliği sabitlenirse ≈ 3 kat iyileşme", {"boyut": 15, "renk": AMBER, "kalin": True, "yeni": True, "bosluk": 12})])
notlar(s, "(~50 sn) Doğrulanmış model üzerinde hocamızın istediği P, PD ve PID karşılaştırmasını yaptık. Bir hertzlik "
          "artı eksi 10 derece taban sallanmasında P 9, PD ve PID 6,4, kaskad ise 2,3 derece RMS sapma verdi. Modelin "
          "bize kattığı en önemli bulgu şu oldu: performansı sınırlayan şey kontrol algoritması değil, yaklaşık 10 "
          "derecelik dişli boşluğu. Boşluk sıfırlanırsa sapma yaklaşık üç kat azalıyor; bunun büyük kısmı platformun "
          "yumuşak plastikteki D deliğinden geliyor ve bir vidayla düzeltilebilir.")

# =============================================================== 10 ARAYÜZ + DERSLER
s = prs.slides.add_slide(BOS); zemin(s, BEYAZ)
baslik(s, "Arayüz ve proje boyunca öğrendiklerimiz", "45 sorun belirti, kök neden, çözüm ve dersle kayıt altında")
resim(s, RS / "gui_ekran.png", 0.45, 1.9, w=6.6, ad="Arayüz ekran görüntüsü")
metin(s, 0.5, 6.25, 6.5, 0.5, "Python arayüz: canlı grafik, ayar, Flash kaydı, CSV kaydı, acil durdurma", boyut=13, renk=GRI)
for k, (b, a) in enumerate([
        ("Kesme öncelikleri", "\"Ne önemli\" değil, \"ne kadar bekleyebilir\" — UART kesmesi düşük öncelikteyken karakter kaybı"),
        ("Tampon büyütmek yetmez", "Bloklayan printf 21 komuttan 16'sını kaybettirdi; çözüm DMA ile gönderme"),
        ("Gevşek temas", "Switch, IMU ve pot arızalarının üçü de jumper temasından; hepsi yazılımla algılanıyor"),
        ("Modelin fiziği", "Uyum R² 0,64'te kaldı → boşluk eklenince 0,95; boşluğu model buldu")]):
    y = 1.95 + k * 1.15
    rozet(s, 7.4, y + 0.05, k + 1)
    metin(s, 8.15, y, 4.7, 0.4, b, boyut=17, kalin=True)
    metin(s, 8.15, y + 0.4, 4.7, 0.7, a, boyut=13, renk=GRI)
notlar(s, "(~45 sn) Sistemi bu Python arayüzüyle izleyip ayarlıyoruz. Proje boyunca 45 sorunla karşılaştık ve hepsini "
          "kök nedeni ve dersiyle kaydettik. En öğreticileri: kesme önceliklerini ne kadar gecikmeye dayanabileceğine "
          "göre seçmek; tampon büyütmenin yetmediği, alıcının veriyi işleyebilmesi gerektiği; üç ayrı arızanın gevşek "
          "kablodan çıkması; ve modelin fiziğini sorgulamanın dişli boşluğunu ortaya çıkarması.")

# =============================================================== 11 SONUÇ
s = prs.slides.add_slide(BOS); zemin(s, KOYU)
baslik(s, "Sonuç", "Hedeflenen bütün özellikler gerçeklendi ve kart üzerinde test edildi", koyu=True)
for k, (b, a) in enumerate([("2×", "kaskad ile daha hızlı yerleşme\n(510 → 260 ms)"),
                            ("0,67°", "taban sallanırken\nRMS platform sapması"),
                            ("0,64° / 0,67°", "simülasyon / deney:\nmodel doğrulandı")]):
    x = 0.6 + k * 4.1
    sayi_kart(s, x, 1.95, 3.85, b, a, renk=RGBColor(0xC9, 0xD2, 0xD6), zemin_=KOYU2, h=1.9)
metin(s, 0.6, 4.2, 6.0, 0.45, "Sıradaki adımlar", boyut=20, kalin=True, renk=AMBER)
metin(s, 0.6, 4.75, 6.2, 2.0,
      [("Platformu mile sabitleyip boşluğu gidermek (≈ 3× iyileşme)\n", {"boyut": 15, "renk": BEYAZ}),
       ("Boşluk kompanzasyonu ve röle ile otomatik ayar\n", {"boyut": 15, "renk": BEYAZ, "yeni": True}),
       ("Kablolamayı lehimli / kilitli konnektörlü yapmak", {"boyut": 15, "renk": BEYAZ, "yeni": True})])
kart(s, 7.3, 4.2, 5.4, 2.5, KOYU2)
metin(s, 7.6, 4.4, 4.9, 2.2, [("Canlı demo\n", {"boyut": 22, "kalin": True, "renk": AMBER, "font": BASLIK_F}),
                               ("Tahta eğilirken platformun düz kalması, basamak cevabı ve pot kablosu çıkarılınca hata 8",
                                {"boyut": 15, "renk": BEYAZ, "yeni": True})])
metin(s, 0.6, 6.85, 12.0, 0.4, "Teşekkürler — sorular?", boyut=16, renk=RGBColor(0x9A, 0xA7, 0xAD))
notlar(s, "(~40 sn) Özetle: hedeflediğimiz bütün özellikleri gerçekledik ve kart üzerinde test ettik. Kaskad yapı iki "
          "kat hızlı yerleşiyor, taban sallanırken platformu 0,67 derece RMS içinde tutuyor, modelimiz deneyi doğru "
          "öngörüyor. Sıradaki adım mekanik: platformu mile sabitleyip dişli boşluğunu gidermek. Şimdi canlı demoyu "
          "gösterelim. Teşekkürler.")

prs.save(CIKTI)
print("Sunum:", CIKTI, "—", len(prs.slides), "slayt")
