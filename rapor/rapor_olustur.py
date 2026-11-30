"""Tez formatında proje raporunu üretir -> rapor/Gimbal_Proje_Raporu.docx

Çalıştırma:  python rapor/rapor_olustur.py
Ardından içindekiler / şekil / tablo listelerini güncellemek için Word'de: Ctrl+A, F9
(rapor_word_guncelle.ps1 bunu Word'ü kullanarak otomatik yapar ve PDF de üretir).

Biçim (standart tez biçimi; bölümün şablonu gelince buradan uyarlanacak):
  A4, kenar boşlukları sol 3 cm / diğerleri 2,5 cm, Times New Roman 12 pt, 1,5 satır aralığı,
  ana bölümler yeni sayfada, şekil başlıkları şeklin altında, tablo başlıkları tablonun üstünde,
  ön sayfalar Roma rakamıyla, metin Arap rakamıyla numaralı.
"""
import os
from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

KOK = Path(__file__).resolve().parent.parent
RS = KOK / "rapor" / "sekiller"
MS = KOK / "matlab" / "sekiller"
VS = KOK / "veri"
CIKTI = KOK / "rapor" / "Gimbal_Proje_Raporu.docx"
FONT = "Times New Roman"

doc = Document()

# ------------------------------------------------------------------ stiller
def stil_font(stil, boyut, kalin=False, italik=False, renk=None):
    stil.font.name = FONT
    rf = stil.element.rPr.rFonts
    for ozellik in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(ozellik)) is not None:
            del rf.attrib[qn(ozellik)]          # tema yazı tipi (Calibri Light) baskın gelmesin
    for ozellik in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(ozellik), FONT)
    stil.font.size = Pt(boyut)
    stil.font.bold = kalin
    stil.font.italic = italik
    stil.font.color.rgb = RGBColor(0, 0, 0) if renk is None else renk

n = doc.styles["Normal"]
stil_font(n, 12)
n.paragraph_format.line_spacing = 1.5
n.paragraph_format.space_after = Pt(6)
n.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for ad, boyut, kalin, italik, once, sonra in [("Heading 1", 14, True, False, 0, 18),
                                              ("Heading 2", 12, True, False, 12, 6),
                                              ("Heading 3", 12, True, True, 10, 4)]:
    s = doc.styles[ad]
    stil_font(s, boyut, kalin, italik)
    s.paragraph_format.space_before = Pt(once)
    s.paragraph_format.space_after = Pt(sonra)
    s.paragraph_format.keep_with_next = True
    s.paragraph_format.line_spacing = 1.5
    s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

def yeni_stil(ad, boyut, hiza, kalin=False, once=0, sonra=6):
    s = doc.styles.add_style(ad, 1)
    s.base_style = doc.styles["Normal"]
    stil_font(s, boyut, kalin)
    s.paragraph_format.alignment = hiza
    s.paragraph_format.space_before = Pt(once)
    s.paragraph_format.space_after = Pt(sonra)
    s.paragraph_format.line_spacing = 1.0
    return s

yeni_stil("Sekil Basligi", 11, WD_ALIGN_PARAGRAPH.CENTER, sonra=12)
yeni_stil("Tablo Basligi", 11, WD_ALIGN_PARAGRAPH.CENTER, once=6, sonra=4).paragraph_format.keep_with_next = True
yeni_stil("Tablo Metni", 10, WD_ALIGN_PARAGRAPH.LEFT, sonra=0)
yeni_stil("Denklem", 12, WD_ALIGN_PARAGRAPH.CENTER, once=4, sonra=4)
yeni_stil("Kaynak", 11, WD_ALIGN_PARAGRAPH.LEFT, sonra=6).paragraph_format.left_indent = Cm(0.8)
doc.styles["Kaynak"].paragraph_format.first_line_indent = Cm(-0.8)

# ------------------------------------------------------------------ yardımcılar
def alan(paragraf, kod):
    """Word alanı (TOC, PAGE ...) ekler; değer Word'de F9 ile güncellenir."""
    r = paragraf.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = kod
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "(Güncellemek için sağ tık → Alanı Güncelleştir)"
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    r._r.append(b); r._r.append(i); r._r.append(s); r._r.append(t); r._r.append(e)

def p(metin="", stil=None, hiza=None, kalin=False, italik=False, boyut=None):
    par = doc.add_paragraph(style=stil)
    if metin:
        _zengin(par, metin, kalin, italik, boyut)
    if hiza is not None:
        par.alignment = hiza
    return par

def _zengin(par, metin, kalin=False, italik=False, boyut=None):
    """**kalın** işaretli metni parçalara ayırıp ekler."""
    parcalar = metin.split("**")
    for k, parca in enumerate(parcalar):
        if not parca:
            continue
        r = par.add_run(parca)
        r.bold = kalin or (k % 2 == 1)
        r.italic = italik
        if boyut:
            r.font.size = Pt(boyut)

def madde(metin, numarali=False):
    par = doc.add_paragraph(style="List Number" if numarali else "List Bullet")
    _zengin(par, metin)
    par.paragraph_format.space_after = Pt(3)
    return par

bolum_no = 0
sekil_no = 0
tablo_no = 0
denklem_no = 0

def bolum(baslik):
    global bolum_no, sekil_no, tablo_no, denklem_no
    bolum_no += 1; sekil_no = tablo_no = denklem_no = 0
    h = doc.add_heading(f"{bolum_no}. {baslik.upper()}", level=1)
    h.paragraph_format.page_break_before = True
    return h

def alt(numara, baslik, seviye=2):
    return doc.add_heading(f"{numara} {baslik}", level=seviye)

def liste_girdisi(paragraf, metin, kimlik):
    """Şekil/tablo listesi için gizli TC alanı. TOC \\f <kimlik> bunları toplar;
    stil adına ve Word'ün dil ayarına (liste ayırıcı , / ;) bağlı değildir."""
    r = paragraf.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve")
    i.text = f' TC "{metin}" \\f {kimlik} \\l 1 '
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    r._r.append(b); r._r.append(i); r._r.append(e)

def sekil(yol, baslik, genislik=15.5):
    global sekil_no
    sekil_no += 1
    par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.keep_with_next = True
    par.add_run().add_picture(str(yol), width=Cm(genislik))
    c = doc.add_paragraph(style="Sekil Basligi")
    r = c.add_run(f"Şekil {bolum_no}.{sekil_no} "); r.bold = True
    c.add_run(baslik)
    liste_girdisi(c, f"Şekil {bolum_no}.{sekil_no} {baslik}", "s")
    return f"Şekil {bolum_no}.{sekil_no}"

def sonraki_sekil():
    return f"Şekil {bolum_no}.{sekil_no + 1}"

def sonraki_tablo():
    return f"Tablo {bolum_no}.{tablo_no + 1}"

def hucre_golge(hucre, renk="D9D9D9"):
    tcPr = hucre._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), renk)
    tcPr.append(shd)

def tablo(baslik, basliklar, satirlar, genislik=None):
    global tablo_no
    tablo_no += 1
    c = doc.add_paragraph(style="Tablo Basligi")
    r = c.add_run(f"Tablo {bolum_no}.{tablo_no} "); r.bold = True
    c.add_run(baslik)
    liste_girdisi(c, f"Tablo {bolum_no}.{tablo_no} {baslik}", "t")
    t = doc.add_table(rows=1, cols=len(basliklar))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k, b in enumerate(basliklar):
        hc = t.rows[0].cells[k]
        hc.text = ""
        pr = hc.paragraphs[0]; pr.style = doc.styles["Tablo Metni"]
        rr = pr.add_run(b); rr.bold = True
        hucre_golge(hc)
    # başlık satırı her sayfada tekrar etsin
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for satir in satirlar:
        hucreler = t.add_row().cells
        for k, deger in enumerate(satir):
            hucreler[k].text = ""
            pr = hucreler[k].paragraphs[0]; pr.style = doc.styles["Tablo Metni"]
            _zengin(pr, str(deger))
    if genislik:
        for satir in t.rows:
            for k, g in enumerate(genislik):
                satir.cells[k].width = Cm(g)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def denklem(metin):
    global denklem_no
    denklem_no += 1
    par = doc.add_paragraph(style="Denklem")
    par.paragraph_format.tab_stops.add_tab_stop(Cm(8), WD_TAB_ALIGNMENT.CENTER)
    par.paragraph_format.tab_stops.add_tab_stop(Cm(15.5), WD_TAB_ALIGNMENT.RIGHT)
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = par.add_run("\t" + metin); r.italic = True
    par.add_run(f"\t({bolum_no}.{denklem_no})")
    return f"({bolum_no}.{denklem_no})"

def ortali_baslik(metin):
    par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = par.add_run(metin); r.bold = True; r.font.size = Pt(14)
    par.paragraph_format.space_after = Pt(18)
    return par

def sayfa_numarasi(bolum_, bicim, basla=1):
    sectPr = bolum_._sectPr
    pg = OxmlElement("w:pgNumType"); pg.set(qn("w:fmt"), bicim); pg.set(qn("w:start"), str(basla))
    sectPr.append(pg)
    ayak = bolum_.footer; ayak.is_linked_to_previous = False
    par = ayak.paragraphs[0]; par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    alan(par, "PAGE")

def kenarlar(bolum_):
    bolum_.page_height, bolum_.page_width = Cm(29.7), Cm(21.0)
    bolum_.left_margin = Cm(3.0); bolum_.right_margin = Cm(2.5)
    bolum_.top_margin = Cm(2.5); bolum_.bottom_margin = Cm(2.5)

# ================================================================== KAPAK
kenarlar(doc.sections[0])
def kapak(metin="", kalin=True, boyut=12, once=0):
    par = p(metin, hiza=WD_ALIGN_PARAGRAPH.CENTER, kalin=kalin, boyut=boyut)
    par.paragraph_format.space_before = Pt(once)
    par.paragraph_format.space_after = Pt(0)
    par.paragraph_format.line_spacing = 1.15
    return par

for satir in ["T.C.", "PAMUKKALE ÜNİVERSİTESİ", "MÜHENDİSLİK FAKÜLTESİ", "MEKATRONİK MÜHENDİSLİĞİ BÖLÜMÜ"]:
    kapak(satir, boyut=13)
kapak("İLERİ MİKRODENETLEYİCİLER DERSİ", once=90)
kapak("FİNAL PROJESİ RAPORU")
kapak("STM32 TABANLI TEK EKSENLİ GİMBAL / DENGE PLATFORMU:", boyut=15, once=36)
kapak("KASKAD PID KONTROLÜ, SENSÖR FÜZYONU VE", boyut=15, once=4)
kapak("MATLAB/SIMULINK MODELLEMESİ", boyut=15, once=4)
kapak("Hazırlayanlar", once=110)
kapak("[Ad SOYAD] — [Öğrenci No]", kalin=False, once=4)
kapak("[Ad SOYAD] — [Öğrenci No]", kalin=False, once=4)
kapak("Dersin Sorumlusu", once=30)
kapak(os.environ.get("GIMBAL_DANISMAN", "[Unvan] [Danışman Adı SOYADI]"), kalin=False, once=4)
kapak("DENİZLİ, [Ay] 2026", once=110)

# ================================================================== ÖN SAYFALAR (Roma rakamı)
on = doc.add_section(WD_SECTION.NEW_PAGE); kenarlar(on)
sayfa_numarasi(on, "lowerRoman")
doc.sections[0].footer.is_linked_to_previous = False

ortali_baslik("ÖZET")
p("Bu çalışmada, STM32F103C8T6 mikrodenetleyicisi ile tek eksende çalışan bir gimbal (denge platformu) "
  "tasarlanmış, gerçeklenmiş ve matematiksel olarak modellenmiştir. Platformun yer çekimine göre açısı, "
  "platform üzerindeki IMU'nun (MPU6500 uyumlu GY-521) ivmeölçer ve jiroskop verilerinin 1 kHz'lik tamamlayıcı "
  "filtreyle birleştirilmesiyle kestirilmiş; platformun tabana göre açısı ise mile bağlı bir potansiyometreyle "
  "ölçülerek çapraz doğrulama ve güvenlik denetimlerinde kullanılmıştır. Eyleyici olarak 12 V redüktörlü bir "
  "DC motor TB6612FNG sürücüsüyle 20 kHz PWM ile sürülmüştür.")
p("Kontrol yazılımında önce tekli PID, ardından açı ve açısal hız çevrimlerinden oluşan kaskad PID "
  "gerçeklenmiştir. Her iki yapıda anti-windup (integral ayırma ve koşullu integrasyon), ölçüm üzerinden türev "
  "ve motorun yöne bağlı kalkış eşiği için ölü bant kompanzasyonu kullanılmıştır. Yazılım; hata kodlu durum "
  "makinesi, bağımsız bekçi zamanlayıcısı (IWDG), gerekçeli kesme öncelikleri, DMA ve IDLE kesmesine dayalı "
  "halka tamponlu UART haberleşmesi ve parametrelerin dahili Flash belleğe CRC korumalı kaydı ile "
  "sağlamlaştırılmıştır. Sistem, Python ile yazılan canlı grafikli bir arayüzle izlenip ayarlanabilmektedir.")
p("Motor, redüktör ve platform; açık çevrim darbe deneylerinden tanılanan birinci dereceden motor modeli, "
  "yapışma-kayma sürtünmesi ve yaklaşık 9,8°'lik dişli boşluğu ile MATLAB/Simulink'te modellenmiştir. "
  "Model, deneyde ölçülen taban hareketi girdi olarak verildiğinde kaskad kontrolde platform sapmasını "
  "0,64° RMS (deney: 0,67°) olarak öngörmüştür. 10° basamak cevabında kaskad yapı yerleşme süresini 510 ms'den "
  "260 ms'ye indirmiş, elle uygulanan taban bozucusunda platform sapmasını 1,00°'den 0,67° RMS'ye düşürmüştür. "
  "Simülasyonda ±10°, 1 Hz taban bozucusu altında kaskad yapı P, PD ve PID'e göre 2,7–3,8 kat daha az sapma "
  "göstermiş; dişli boşluğunun giderilmesinin sapmayı yaklaşık üç kat daha azaltabileceği bulunmuştur.")
p("**Anahtar kelimeler:** gimbal, STM32, kaskad PID, tamamlayıcı filtre, DMA, dişli boşluğu, sistem tanılama, "
  "MATLAB/Simulink")

doc.add_page_break()
ortali_baslik("ABSTRACT")
p("In this work, a single-axis gimbal (balancing platform) based on the STM32F103C8T6 microcontroller was "
  "designed, built and mathematically modelled. The platform angle with respect to gravity is estimated by fusing "
  "accelerometer and gyroscope data of an MPU6500-compatible IMU with a 1 kHz complementary filter, while a "
  "potentiometer on the shaft measures the angle relative to the base for cross-validation and safety checks. "
  "A 12 V geared DC motor is driven by a TB6612FNG driver at 20 kHz PWM.")
p("A single-loop PID controller and then a cascade controller with an outer angle loop and an inner angular-rate "
  "loop were implemented, including anti-windup (integral separation and conditional integration), derivative on "
  "measurement and direction-dependent dead-band compensation. The firmware is hardened with an error-coded state "
  "machine, an independent watchdog, justified interrupt priorities, DMA/IDLE-based ring-buffered UART "
  "communication and CRC-protected parameter storage in internal Flash. A Python GUI provides live plots and "
  "tuning.")
p("The motor, gearbox and platform were modelled in MATLAB/Simulink using a first-order motor model, stick-slip "
  "friction and about 9.8° of backlash identified from open-loop pulse experiments. Driven by the measured base "
  "motion, the model predicted 0.64° RMS platform deviation for the cascade controller (experiment: 0.67°). "
  "The cascade structure reduced the 10° step settling time from 510 ms to 260 ms and the platform deviation under "
  "manual base disturbance from 1.00° to 0.67° RMS. In simulation it showed 2.7–3.8 times less deviation than P, PD "
  "and PID under a ±10°, 1 Hz base disturbance, and eliminating the backlash was found to reduce the deviation "
  "by roughly another factor of three.")
p("**Keywords:** gimbal, STM32, cascade PID, complementary filter, DMA, backlash, system identification, "
  "MATLAB/Simulink")

doc.add_page_break()
ortali_baslik("İÇİNDEKİLER")
alan(doc.add_paragraph(), 'TOC \\o "1-3" \\h \\z \\u')
doc.add_page_break()
ortali_baslik("ŞEKİLLER LİSTESİ")
alan(doc.add_paragraph(), 'TOC \\h \\z \\f s')
doc.add_page_break()
ortali_baslik("TABLOLAR LİSTESİ")
alan(doc.add_paragraph(), 'TOC \\h \\z \\f t')
doc.add_page_break()
ortali_baslik("KISALTMALAR")
for k, v in [("ADC", "Analog-sayısal dönüştürücü"), ("CRC", "Döngüsel artıklık denetimi"),
             ("DMA", "Doğrudan bellek erişimi"), ("DLPF", "Sayısal alçak geçiren filtre"),
             ("GUI", "Grafik kullanıcı arayüzü"), ("HAL", "STM32 donanım soyutlama katmanı"),
             ("I2C", "Tümleşik devreler arası seri veriyolu"), ("IMU", "Ataletsel ölçüm birimi"),
             ("IWDG", "Bağımsız bekçi zamanlayıcısı"), ("NVIC", "İç içe vektörlü kesme denetleyicisi"),
             ("PID", "Oransal-integral-türev denetleyici"), ("PWM", "Darbe genişlik modülasyonu"),
             ("RMS", "Karesel ortalamanın karekökü"), ("UART", "Evrensel asenkron alıcı-verici")]:
    par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(0)
    par.paragraph_format.tab_stops.add_tab_stop(Cm(2.5))
    r = par.add_run(k); r.bold = True
    par.add_run("\t" + v)

# ================================================================== METİN (Arap rakamı)
govde = doc.add_section(WD_SECTION.NEW_PAGE); kenarlar(govde)
sayfa_numarasi(govde, "decimal", 1)

# ------------------------------------------------------------------ 1 GİRİŞ
h = bolum("Giriş"); h.paragraph_format.page_break_before = False
p("Gimbal, bir yükü (kamera, sensör, anten) taşıyıcı gövde hareket etse bile istenen yönelimde tutan aktif bir "
  "denge mekanizmasıdır. El tipi kamera sabitleyicilerinden insansız hava araçlarına ve gemi üstü anten "
  "platformlarına kadar geniş bir kullanım alanı vardır. Bir gimbalin temel problemi, gövdenin (tabanın) "
  "hareketini ölçmek ya da hissetmek ve eyleyici ile bu hareketin tersini yeterince hızlı uygulayarak yükün "
  "mutlak yönelimini sabit tutmaktır.")
p("Bu projede tek eksende çalışan, düşük maliyetli bileşenlerle kurulmuş bir gimbal/denge platformu "
  "geliştirilmiştir. Proje, İleri Mikrodenetleyiciler dersinin final projesi olarak, dersin sorumlusu tarafından "
  "bir mekatronik sistem olması ve MATLAB/Simulink matematiksel modeli ile simülasyonunun yapılması şartıyla "
  "onaylanmıştır. Projenin kapsamı ve hedefleri aşağıda özetlenmiştir:")
for m in ["**Sensörler:** IMU (I2C + DMA) ile tamamlayıcı filtre; potansiyometre (ADC + DMA) ile çapraz doğrulama.",
          "**Eyleyici:** redüktörlü DC motor ve TB6612FNG sürücü.",
          "**Kontrol:** hata kodlu durum makinesi; önce tekli PID, sonra kaskad PID; anti-windup, türev filtresi, "
          "ölü bant kompanzasyonu.",
          "**Haberleşme ve kayıt:** UART + DMA + IDLE kesmesi ile halka tampon, IWDG, NVIC öncelikleri, "
          "parametrelerin dahili Flash'a kaydı.",
          "**PC arayüzü:** canlı grafikli kontrol arayüzü (Python).",
          "**Modelleme:** motor + dişli + platform modeli; basamak cevabı, bozucu bastırma, P / PD / PID karşılaştırması."]:
    madde(m)
p("Raporun 2. bölümünde mekanik ve elektronik tasarım, 3. bölümde gömülü yazılım mimarisi, 4. bölümde sensör "
  "füzyonu ve kontrol algoritmaları, 5. bölümde matematiksel model ve simülasyonlar, 6. bölümde deneysel "
  "sonuçlar, 7. bölümde proje boyunca karşılaşılan problemler ve çözümleri, 8. bölümde ise sonuç ve öneriler "
  "sunulmaktadır.")

# ------------------------------------------------------------------ 2 SİSTEM TASARIMI
bolum("Sistem Tasarımı")
alt("2.1", "Mekanik Yapı")
p("Platform, LW-PLA (önceden köpürtülmüş hafif PLA) malzemeden üç boyutlu yazıcıyla basılmış 126 × 50 mm'lik bir "
  "plakadır. Yatay dönme ekseni MDF tabanın 70 mm üzerindedir. Platformun sol kulağı redüktörlü motorun Ø4 mm "
  "D-profilli miline, sağ kulağı ise potansiyometre miline geçmektedir. Platformun iki uzun kenarının altında, "
  "aşırı eğilmede basılan iki mikro switch bulunur. Ölçümlerle switch'lerin tabana göre ±36,8°'de "
  "basıldığı belirlenmiştir. Motor kapalıyken redüktör, platformu hafif yer çekimi momentine karşı tutmakta; "
  "ancak elle zorlandığında geri döndürülebilmektedir.")
alt("2.2", "Elektronik Donanım")
p(f"Sistemin blok şeması {sonraki_sekil()}'de, kullanılan bileşenler Tablo 2.1'de verilmiştir.")
sekil(RS / "sistem_blok.png", "Sistem blok şeması")
tablo("Donanım bileşenleri", ["Bileşen", "Model / değer", "Görev"], [
    ["Mikrodenetleyici", "STM32F103C8T6 (Cortex-M3), 72 MHz, 8 MHz HSE", "Kontrol, sensör okuma, haberleşme"],
    ["IMU", "GY-521 kart (WHO_AM_I = 0x70, MPU6500 uyumlu)", "Yer çekimine göre açı ve açısal hız"],
    ["Potansiyometre", "10 kΩ, WH148 tipi", "Tabana göre açı, çapraz doğrulama"],
    ["Motor", "12 V, 25 mm, 130 rpm redüktörlü DC, enkodersiz", "Eyleyici"],
    ["Motor sürücü", "TB6612FNG (A kanalı)", "PWM ile yön ve güç kontrolü"],
    ["Limit switch", "2 × KW12 mikro switch", "Mekanik uç güvenliği"],
    ["Güç", "12 V 2 A adaptör, 470 µF, LM2596 (5 V)", "Motor ve lojik besleme"],
    ["Programlama/haberleşme", "USB-TTL adaptör (PL2303), UART bootloader", "Yükleme, PC bağlantısı"],
], [3.5, 6.5, 5.5])
alt("2.3", "Pin Ataması ve Çevre Birimleri")
tablo("Mikrodenetleyici pin ataması", ["İşlev", "Pin", "Çevre birimi / ayar"], [
    ["Motor PWM", "PA8", "TIM1_CH1, 20 kHz (PSC = 0, ARR = 3599)"],
    ["Motor yön 1 / yön 2 / sürücü açma", "PB12 / PB13 / PB14", "GPIO çıkış, açılışta 0 (sürücü kapalı)"],
    ["IMU SCL / SDA", "PB6 / PB7", "I2C1 400 kHz, DMA1 Kanal 7 (RX) / 6 (TX)"],
    ["Potansiyometre", "PA0", "ADC1 IN0, DMA1 Kanal 1 dairesel, 32 örnek ortalama"],
    ["Ön / arka switch", "PB0 / PB1", "GPIO giriş, iç pull-up, basılınca 0"],
    ["UART TX / RX", "PA9 / PA10", "USART1 115200 8N1, DMA1 Kanal 4 (TX) / 5 (RX)"],
    ["Kontrol zamanlayıcısı", "—", "TIM2, 1 kHz güncelleme kesmesi"],
    ["Bekçi", "—", "IWDG, ~1 s"],
], [5.0, 3.5, 7.0])
alt("2.4", "Güç Dağıtımı")
p("12 V adaptör çıkışı 470 µF kondansatörden geçerek motor sürücünün güç girişine (VM) verilir. LM2596 düşürücü "
  "regülatör 5 V üretir; bu gerilim mikrodenetleyici kartını ve IMU kartını besler. Motor sürücünün lojik "
  "beslemesi (VCC) kartın 3,3 V çıkışından alınır. USB-TTL adaptörden yalnız TX, RX ve GND bağlanmış; kartın iki "
  "farklı kaynaktan beslenmesinin önüne geçilmiştir.")
alt("2.5", "Geliştirme Ortamı")
p("Proje STM32CubeMX ile yapılandırılmış ve STM32CubeIDE 2.1.1'in komut satırı derleyicisiyle (GNU Arm, -Os "
  "optimizasyonu) derlenmiştir. ST-Link programlayıcı bulunmadığından program, mikrodenetleyicinin ROM'daki UART "
  "önyükleyicisi ile STM32_Programmer_CLI kullanılarak yüklenmiştir. Kod üretimi, derleme, yükleme ve test "
  "kaydı PowerShell betikleriyle otomatikleştirilmiştir. Son yazılım 35 KB Flash kullanmaktadır.")

# ------------------------------------------------------------------ 3 YAZILIM
bolum("Gömülü Yazılım Mimarisi")
alt("3.1", "Genel Yapı")
p("Yazılım, CubeMX'in ürettiği çevre birimi başlatma kodu ile dört kullanıcı modülünden oluşur: "
  "kontrol (control.c), IMU sürücüsü (mpu6050.c), motor sürücüsü (motor.c) ve parametre kaydı (params.c). "
  "Zaman kritik işler TIM2'nin 1 kHz kesmesinde, haberleşme ve telemetri ise ana döngüde yürütülür. "
  "Ana döngü hiçbir yerde beklememek üzere tasarlanmıştır.")
alt("3.2", "Sensör Okuma ve DMA")
p("Potansiyometre ADC1 ile sürekli dönüştürülür. Sonuçlar DMA ile 32 elemanlı dairesel bir tampona yazılır ve "
  "kontrol döngüsü bu tamponun ortalamasını kullanır. İşlemci ADC'yi hiç beklemez. 239,5 çevrimlik örnekleme "
  "süresiyle gürültü ±2 sayıma (±0,13°) inmiştir.")
p("IMU'nun 14 baytlık ivme-sıcaklık-jiroskop verisi her kontrol adımında I2C DMA okuması olarak başlatılır; "
  "okuma tamamlandığında bir sonraki adım bu veriyi kullanır. Açılışta ve hata durumunda STM32F1 I2C "
  "çevre biriminin bilinen BUSY kilitlenmesine karşı veriyolu kurtarma (SCL'nin elle 9 kez tıklatılması ve "
  "STOP üretimi) uygulanır. Sensörün WHO_AM_I yazmacı 0x70 döndürdüğünden, MPU6500 uyumlu olduğu anlaşılmış ve "
  "ivmeölçer filtresi bu çipe özgü ACCEL_CONFIG2 yazmacından ayarlanmıştır.")
alt("3.3", "Kesme Öncelikleri (NVIC)")
p(f"Öncelikler, her kaynağın ne kadar gecikmeye dayanabileceğine göre seçilmiştir ({sonraki_tablo()}). Geliştirme "
  "sırasında UART alma kesmesinin kontrol kesmesinden düşük öncelikte olması karakter kaybına yol açmış "
  "(Bölüm 7); bu sorun alma işleminin DMA'ya taşınmasıyla kalıcı olarak çözülmüştür.")
tablo("Kesme öncelikleri", ["Öncelik", "Kaynak", "Gerekçe"], [
    ["0 (en yüksek)", "SysTick", "Zaman aşımı sayaçları, kesme içindeki I2C işlemlerinde de ilerlemeli"],
    ["1", "I2C1 EV/ER, DMA1 Kanal 6/7", "Kısa; IMU verisi kontrol adımından önce hazır olmalı"],
    ["2", "TIM2 (1 kHz kontrol)", "Ana zaman kritik iş"],
    ["3", "USART1, DMA1 Kanal 1/4/5", "DMA sayesinde gecikmeye dayanıklı"],
], [2.5, 5.0, 8.0])
alt("3.4", "Durum Makinesi ve Hata Kodları")
p(f"Kontrol modülü {sonraki_sekil()}'deki durum makinesine göre çalışır. Açılışta platform hareketsizken 1 s "
  "boyunca jiroskop sıfır kayması ölçülür (KALİB). Motor yalnız ÇALIŞ, EŞİK ve MANUEL durumlarında sürülür. "
  "Herhangi bir güvenlik koşulu bozulduğunda motor anında durdurulur ve HATA durumuna geçilir (Tablo 3.2). "
  "Hatadan çıkış yalnız komutla ve yeniden kalibrasyonla mümkündür.")
sekil(RS / "durum_makinesi.png", "Kontrol durum makinesi")
tablo("Hata kodları", ["Kod", "Hata", "Koşul"], [
    ["1 / 2", "Ön / arka switch", "Test modlarında switch basılı ve motor o uca itiyor. Kontrol açıkken switch hata değil uç durağıdır"],
    ["3", "Açı sınırı (yedek)", "Pot açısı ±40° dışında ve motor dışarı doğru itiyor (switch arızasına karşı)"],
    ["4", "IMU veri yok", "20 ms üst üste veri gelmedi; ana döngü veriyolunu otomatik kurtarır"],
    ["5", "İvme anlamsız", "|a| 50 ms boyunca 0,5–1,6 g dışında"],
    ["6", "Çapraz doğrulama", "Motor çalışırken taban eğimi kestirimi 25°'den fazla değişti"],
    ["7", "Kalibrasyonda hareket", "Kalibrasyonda jiroskop standart sapması > 1 °/s"],
    ["8", "Pot kopuk / sıkışma", "Pot ±50° dışı, ya da motor %15 üstünde 200 ms sürüldüğü halde pot < 1° değişti"],
], [1.5, 4.0, 10.0])
alt("3.5", "UART Haberleşmesi")
p("Komut alımı DMA1 Kanal 5 ile 256 baytlık dairesel bir tampona yapılır; IDLE kesmesi yeni bir satırın "
  "geldiğini bildirir ve ana döngü DMA sayacını izleyerek baytları işler. Gönderme tarafında printf çıktıları "
  "1 KB'lık bir halka tampona yazılır ve DMA1 Kanal 4 ile arka planda gönderilir; tampon dolarsa veri atılır ve "
  "sayılır, ana döngü asla beklemez. Kontrol çalışırken tek seferde gönderilen 21 komutun tamamının kayıpsız "
  "işlendiği doğrulanmıştır. Kart, 100 Hz'de virgülle ayrılmış telemetri satırları gönderebilir; bu veri hem "
  "Python arayüzü hem de test kaydedici tarafından kullanılır.")
alt("3.6", "Bekçi Zamanlayıcısı ve Parametre Kaydı")
p("IWDG yaklaşık 1 s'lik zaman aşımıyla çalışır ve yalnız hem ana döngü hem de 1 kHz kontrol kesmesi ilerliyorsa "
  "beslenir. Böylece ikisinden herhangi birinin takılması yakalanır. Açılışta yeniden başlama nedeni okunur ve "
  "bildirilir. Kasıtlı kilitleme testinde kart ~1 s içinde yeniden başlamıştır.")
p("Kontrol parametreleri, Flash'ın son 1 KB'lık sayfasına (0x0800FC00) sihirli sayı, sürüm, boyut ve CRC32 ile "
  "birlikte kaydedilir. Bağlayıcı betiği program alanını 63 KB ile sınırlayarak bu sayfayı korur. Silme ve yazma "
  "sırasında işlemci Flash'tan kod okuyamadığından kayıt yalnız motor dururken yapılır. Elektrik kesintisi "
  "testinde parametrelerin korunduğu doğrulanmıştır.")

# ------------------------------------------------------------------ 4 KONTROL
bolum("Sensör Füzyonu ve Kontrol")
alt("4.1", "Tamamlayıcı Filtre")
p("İvmeölçer yer çekimi yönünü uzun vadede doğru, ancak titreşim ve ivmelenme altında gürültülü verir. "
  "Jiroskop kısa vadede doğru açısal hız verir, ancak integrali zamanla kayar. Tamamlayıcı filtre ikisini "
  "birleştirir:")
denklem("θ_acc = atan2(a_x, a_z),        ω = −(g_y − g_y,0) / 65,5")
denklem("θ̂[k] = α · (θ̂[k−1] + ω[k] · Δt) + (1 − α) · θ_acc[k]")
p("Burada Δt = 1 ms, α = 0,995'tir (zaman sabiti ≈ 0,2 s). g_y,0 açılışta ölçülen jiroskop sıfır kaymasıdır. "
  "Eksen ve işaretler, platform elle eğdirilerek deneysel olarak belirlenmiştir. Sarsıntı anlarında "
  "(|a| 0,85–1,15 g dışında) ivme açısı güvenilmez olduğundan o örnekte yalnız jiroskop kullanılır.")
alt("4.2", "Potansiyometre ile Çapraz Doğrulama")
p("Potansiyometre platformun tabana göre açısını (16,16 sayım/°, doğrusal), IMU ise yer çekimine göre açısını "
  "ölçer. Aradaki fark tabanın eğimini verir:")
denklem("θ_taban = θ̂ − θ_pot")
p("Bu fark alçak geçiren filtreden geçirilerek izlenir; motor çalışırken kısa sürede 25°'den fazla değişmesi, "
  "iki sensörden birinin hatalı olduğuna işaret eder. Potansiyometre ayrıca kopukluk/sıkışma denetimi ve "
  "switch'lere yedek yazılım açı sınırı için kullanılır.")
p("Uç koruması üç katmanlıdır: önce limit switch'ler (tabana göre ±36,8°), switch arızasına karşı yedek olarak "
  "yazılım açı sınırı (±40°), en son da mekanik olarak imkânsız açıları yakalayan potansiyometre arıza denetimi "
  "(±50°, 20 ms süreklilik). Kontrol açıkken switch bir arıza değil **uç durağı** olarak ele alınır: switch "
  "basılıyken motorun o uca doğru komutu ve integral sıfırlanır, kontrol sürer; taban eğimi azalıp kontrolcü ters "
  "yöne gitmek istediğinde platform kendiliğinden döner. Kart üzerinde ±45° hedeflerle iki switch'e de dayanılmış, "
  "hata oluşmadan beklenmiş ve hedef 0° olunca dönülmüştür. Yazılım açı sınırı yalnız switch arızası halinde "
  "devreye girer ve hata verir.")
p("Sistem bilgisayar olmadan da çalışır: açılışta 1 s kalibrasyondan sonra kontrol kendiliğinden başlar; "
  "kalibrasyon sırasında taban oynatılırsa kalibrasyon 2 s sonra kendiliğinden yinelenir. Gerçek arızalarda "
  "(sensör, potansiyometre, açı sınırı) kart motoru kapatıp bekler.")
alt("4.3", "Tekli PID")
p(f"Tekli PID yapısı {sonraki_sekil()}(a)'da gösterilmiştir. Kontrolcü çıkışı:")
denklem("u = K_p · e + K_i · Σ e · Δt − K_d · ω,        e = θ_ref − θ̂")
p("Türev, hatadan değil doğrudan ölçülen açısal hızdan alınır (ölçüm üzerinden türev). Böylece referans "
  "sıçramalarında türev tekmesi oluşmaz ve türev filtresi olarak jiroskobun 42 Hz'lik sayısal alçak geçiren "
  "filtresi kullanılmış olur. Anti-windup için iki yöntem birlikte uygulanmıştır:")
madde("**İntegral ayırma:** |e| > 2° iken integral birikmez. Hedefe uzaktayken biriken integralin aşıma yol "
      "açması önlenir.")
madde("**Koşullu integrasyon:** çıkış doymuşken hata doyumu artırıyorsa integral durur.")
p("Hata 0,3°'lik bir ölü bandın içindeyse hem oransal terim hem integral durdurulur. Bu, redüktördeki dişli "
  "boşluğunun hedef etrafında sürekli salınım üretmesini engeller.")
alt("4.4", "Ölü Bant Kompanzasyonu")
p("Motor, yük altında ancak belirli bir PWM oranının üzerinde dönmeye başlar. Bu kalkış eşiği, kart üzerindeki "
  "otomatik bir rampa testiyle (PWM %10/s artırılıp potansiyometrede 0,5°'lik hareket görüldüğü an) ölçülmüştür: "
  "açıyı azaltan yönde %10,0, artıran yönde %11,1. Kontrolcü çıkışına, sıfırdan farklıysa, yöne göre bu eşiğin "
  "biraz altında bir destek (%8,5 / %9,5) eklenir. Eşiğin tam değeri kullanılmamıştır; çünkü hareket başladıktan "
  "sonra sürtünme düşer ve tam eşik salınıma yol açar.")
alt("4.5", "Kaskad PID")
p(f"Kaskad yapıda ({sonraki_sekil()}(b)) dış çevrim açı hatasını bir açısal hız referansına çevirir, iç çevrim ise "
  "jiroskoptan ölçülen hızı bu referansa getirir:")
denklem("ω_ref = sat_±80°/s( K_po · e ),        u = K_pi · (ω_ref − ω) + K_ii · Σ (ω_ref − ω) · Δt")
p("Kaskad yapının üstünlüğü, iç çevrimin taban hareketini jiroskop üzerinden, açı hatası büyümeden algılayıp "
  "karşılamasıdır. Hedefe ulaşıldığında (|e| < 0,3°) motor durdurulur ve iç integral sıfırlanır. Son "
  "parametreler K_po = 8 s⁻¹, K_pi = 2 ‰/(°/s), K_ii = 10 ‰/° olarak belirlenmiştir.")
sekil(RS / "kontrol_yapisi.png", "Kontrol yapıları: (a) tekli PID, (b) kaskad PID")

# ------------------------------------------------------------------ 5 MODEL
bolum("Matematiksel Model ve Simülasyon")
alt("5.1", "Model Yapısı")
p("Motor ve redüktör, redüktör çıkışındaki açısal hız ω_m için birinci dereceden bir model ile; sürtünme ise "
  "yapışma-kayma (stick-slip) modeli ile gösterilmiştir:")
denklem("τ · dω_m/dt + ω_m = K · u_eff(t − L)")
denklem("u_eff = 0  (|ω_m| < 1 °/s ve |u| < u_s);    u_eff = u − sgn(u) · u_c  (aksi halde)")
p("Motor çıkış açısı θ_m = ∫ω_m dt, b genişliğinde bir dişli boşluğu (backlash) üzerinden platforma aktarılır. "
  "Platformun yer çekimine göre açısı, tabana göre açısı ile taban eğiminin toplamıdır. Taban eğimi modele "
  "bozucu girişi olarak verilir. IMU açısı ve jiroskop, 42 Hz'lik filtreyi temsilen 1/(T_f s + 1) ve "
  "s/(T_f s + 1) ile modellenmiştir (T_f = 3,8 ms).")
alt("5.2", "Sistem Tanılama")
p("Motorda enkoder bulunmadığından parametreler, platform takılıyken yapılan açık çevrim darbe deneylerinden "
  "çıkarılmıştır. Platform önce kontrolcüyle ±15°'ye götürülmüş, ardından ters yönde %15, %20, %25 ve %30 "
  "PWM ile kısa darbeler uygulanmış, jiroskop hızı 100 Hz'de kaydedilmiştir. Parametreler, her darbe ayrı "
  f"simüle edilerek en küçük kareler uyumuyla (Nelder-Mead) bulunmuştur ({sonraki_tablo()}, {sonraki_sekil()}). "
  "Boşluksuz modelle uyum R² = 0,64–0,77'de kalmış; dişli boşluğu eklenince açı artan yönde R² = 0,945'e "
  "yükselmiştir. İki yönde birbirinden bağımsız bulunan boşluk değerleri (9,4° ve 10,1°) tutarlıdır. "
  "Açı azalan yönde uyum daha düşüktür (R² = 0,79), çünkü yer çekimi platformu boşluk içinde öne "
  "düşürmektedir ve bu etki modelde yoktur.")
tablo("Tanılanan motor ve redüktör parametreleri", ["Parametre", "Açı artan yön", "Açı azalan yön", "Model (ortalama)"], [
    ["Kazanç K ((°/s)/%)", "5,52", "6,73", "6,12"],
    ["Zaman sabiti τ", "33 ms", "46 ms", "39 ms"],
    ["Kinetik sürtünme u_c", "%1,2", "%5,3", "%3,2"],
    ["Statik kalkış eşiği u_s (ölçülen)", "%11,1", "%10,0", "yöne göre"],
    ["Gecikme L", "4 ms", "7 ms", "6 ms"],
    ["Dişli boşluğu b", "9,4°", "10,1°", "9,8°"],
    ["Uyum R²", "0,945", "0,788", "—"],
], [5.0, 3.5, 3.5, 3.5])
sekil(MS / "motor_tanilama.png", "Açık çevrim darbelerde ölçülen platform hızı ve tanılanan model")
alt("5.3", "Simulink Modeli")
p(f"Model, programla kurulan bir Simulink diyagramıdır ({sonraki_sekil()}). Kontrolcü, kartın C kodunun birebir "
  "MATLAB karşılığı olan ayrık bir MATLAB Function bloğudur (T_s = 1 ms). Böylece simülasyon ile gerçek "
  "sistem aynı algoritmayı çalıştırır. Mekanik kısım 0,1 ms adımlı ode4 çözücüyle hesaplanır.")
sekil(MS / "simulink_model.png", "Simulink modeli (gimbal_model.slx)")
alt("5.4", "Model Doğrulama")
p("Doğrulamada, kartta yapılan deneylerin referans sinyalleri ve deney sırasında ölçülen taban hareketi "
  f"(θ_taban = θ̂ − θ_pot) modele girdi olarak verilmiş, simülasyon ile ölçüm karşılaştırılmıştır ({sonraki_tablo()}). "
  "Kaskad yapıda model, elle sallama deneyindeki platform sapmasını 0,64° RMS ile (deney 0,67°) ve sapma "
  f"tepelerinin zamanlamasını büyük ölçüde doğru öngörmüştür ({sonraki_sekil()}).")
tablo("Model doğrulama: deney ve simülasyon", ["Senaryo", "Ölçüt", "Deney", "Simülasyon"], [
    ["Kaskad, 10° basamak", "Yerleşme (%5)", "260 ms", "264 ms"],
    ["Kaskad, taban sallama", "Platform sapması RMS", "0,67°", "0,64°"],
    ["Kaskad, taban sallama", "En büyük sapma", "4,20°", "4,66°"],
    ["Tekli PID, taban sallama", "Platform sapması RMS", "1,00°", "1,30°"],
    ["Tekli PID, 0→10° basamak", "Yerleşme (%5)", "510 ms", "394 ms"],
], [5.0, 4.0, 3.0, 3.0])
sekil(MS / "dogrulama_bozucu.png", "Taban elle sallanırken platform açısı: deney ve simülasyon")
p("Modelin bilinen sınırı: statik sürtünme sert bir eşik olarak modellendiğinden tekli PID'in 10° → 0° "
  "basamağında simülasyon 2,9°'de takılmış, deneyde ise 0,2°'ye ulaşılmıştır.")
alt("5.5", "P, PD, PID ve Kaskad Karşılaştırması")
p(f"Aynı tanılanmış model üzerinde P (K_p = 6), PD (+K_d = 0,5), PID (+K_i = 10) ve kaskad yapılar 10° basamak "
  f"({sonraki_tablo()}) ve ±10° sinüs taban bozucusu (Tablo 5.4) altında karşılaştırılmıştır.")
tablo("10° basamak cevabı (simülasyon)", ["Yapı", "Yükselme", "Aşım", "Yerleşme (%5)", "Kalıcı hata"], [
    ["P", "125 ms", "%9,6", "yerleşmedi", "−0,96°"],
    ["PD", "230 ms", "%0", "yerleşmedi", "+0,78°"],
    ["PID", "227 ms", "%12,8", "yerleşmedi (yavaş sürünme)", "−1,28°"],
    ["**Kaskad**", "166 ms", "%1,2", "**274 ms**", "−0,12°"],
], [2.5, 2.5, 2.0, 5.0, 3.0])
sekil(MS / "karsilastirma_basamak.png", "10° basamak: P, PD, PID ve kaskad (simülasyon)")
tablo("Sinüs taban bozucusu altında platform sapması (simülasyon, ref = 0)",
      ["Yapı", "0,5 Hz RMS", "1 Hz RMS", "1 Hz en büyük"], [
    ["P", "3,97°", "8,97°", "14,8°"],
    ["PD", "2,97°", "6,37°", "10,8°"],
    ["PID", "3,08°", "6,39°", "10,9°"],
    ["**Kaskad**", "**1,01°**", "**2,34°**", "**5,8°**"],
], [3.0, 3.5, 3.5, 3.5])
sekil(MS / "karsilastirma_bozucu.png", "±10° sinüs taban bozucusu altında platform açısı (simülasyon)")
p("Tekli yapılarda dişli boşluğu ve statik sürtünme, hedef çevresinde kalıcı hata ya da yavaş sürünmeye yol "
  "açmaktadır. Türev terimi bozucu bastırmayı iyileştirmiş, integral terimi ise bu yapıda belirgin bir katkı "
  "sağlamamıştır. Kaskad yapı, hız çevrimi sayesinde her iki senaryoda açık ara en iyi sonucu vermiştir.")
alt("5.6", "Dişli Boşluğunun Etkisi")
p(f"Aynı kaskad kontrolcüyle boşluk değeri değiştirilerek boşluğun etkisi incelenmiştir ({sonraki_tablo()}).")
tablo("Dişli boşluğunun bozucu bastırmaya etkisi (kaskad, ±10° / 1 Hz taban)",
      ["Boşluk", "Platform sapması RMS", "En büyük sapma"], [
    ["9,8° (ölçülen)", "2,34°", "5,80°"], ["4,9°", "1,61°", "3,74°"], ["0°", "0,85°", "1,42°"]], [4.0, 5.0, 5.0])
sekil(MS / "bosluk_etkisi.png", "Dişli boşluğunun basamak cevabına ve bozucu bastırmaya etkisi (simülasyon)")
p("Sonuç, mevcut sistemde performansı sınırlayan baskın etkenin kontrol algoritması değil mekanik boşluk "
  "olduğunu göstermektedir: boşluğun giderilmesi sapmayı yaklaşık üç kat azaltabilir.")

# ------------------------------------------------------------------ 6 DENEYSEL
bolum("Deneysel Sonuçlar")
alt("6.1", "Sensör ve Eyleyici Testleri")
tablo("Bileşen testleri özeti", ["Bileşen", "Sonuç"], [
    ["Potansiyometre", "16,16 sayım/°, uçlar arasında doğrusal; gürültü ±2 sayım (±0,13°)"],
    ["Limit switch'ler", "Basılınca 0; tabana göre ±36,8°'de tetikleniyor"],
    ["IMU", "WHO_AM_I 0x70; açı = atan2(a_x, a_z), hız = −g_y; duruşta g_y kayması ≈ +1,5 °/s"],
    ["Motor (yüksüz)", "Kalkış: + yön %6, − yön %9; + komut mili saat yönünde döndürür"],
    ["Motor (yüklü)", "Kalkış eşiği: açı azaltan yön %10,0, artıran yön %11,1"],
    ["Bekçi / Flash / UART", "~1 s reset; kayıt elektrik kesintisinde korundu; 21/21 komut kayıpsız"],
], [4.0, 11.5])
alt("6.2", "Tekli PID Ayar Süreci")
p(f"{sonraki_tablo()}, 10° basamakta tekli PID'in adım adım ayarlanmasını göstermektedir. Yalnız P terimi, "
  "kalkış eşiği yüzünden 0,5°'lik kalıcı hata bırakmıştır. Güçlü integral, platform yoldayken biriktiği için "
  "%69 aşıma yol açmıştır. Türev ve özellikle integral ayırmanın eklenmesiyle aşım %5'e inmiştir.")
tablo("Tekli PID ayar süreci (10° basamak)", ["K_p", "K_i", "K_d", "İntegral ayırma", "Aşım", "Sonuç"], [
    ["6", "0", "0", "—", "0,4°", "9,5°'de kaldı (kalıcı hata)"],
    ["6", "30", "0", "—", "6,9° (%69)", "Salınım"],
    ["6", "10", "0,5", "—", "1,7° (%17)", "~1,5 s'de oturdu"],
    ["6", "10", "0,5", "2°", "0,5° (%5)", "~0,4 s'de oturdu"],
], [1.5, 1.5, 1.5, 3.0, 2.5, 5.5])
alt("6.3", "Tekli ve Kaskad PID: Basamak Cevabı")
tablo("10° basamak cevabı (deney, 100 Hz kayıt)", ["Ölçüt", "Tekli PID", "Kaskad (ilk ayar)", "Kaskad (son ayar)"], [
    ["Yükselme (0→10°)", "260 ms", "80 ms", "140 ms"],
    ["Aşım (0→10°)", "%1,0", "%10,2", "%3,1"],
    ["Yerleşme %5 (0→10°)", "510 ms", "280 ms", "**260 ms**"],
    ["Yerleşme %5 (10→0°)", "580 ms", "290 ms", "**270 ms**"],
], [4.5, 3.5, 3.5, 3.5])
sekil(VS / "karsilastirma_tekli_basamak10_vs_kaskad2_kpi2_kii10.png", "10° basamak: tekli PID ve kaskad PID (deney)")
p("İlk kaskad ayarındaki %10 aşımın nedeni, basamak başında dişli boşluğu kapanırken (~0,1 s) iç çevrim "
  "integralinin birikmesidir; iç çevrimde oransal kazanç artırılıp integral azaltılınca aşım %3'e inmiştir.")
alt("6.4", "Bozucu Bastırma")
p("Taban (tahta) elle iki yöne eğilirken platform 0°'de tutulmuştur. Elle yapılan sallama iki testte "
  f"birebir aynı olamadığından karşılaştırma yaklaşık değerlendirilmelidir ({sonraki_tablo()}).")
tablo("Elle taban bozucusu (deney, 10 s)", ["Ölçüt", "Tekli PID", "Kaskad PID"], [
    ["Taban hareket aralığı", "19,9°", "26,5°"],
    ["Platform sapması RMS", "1,00°", "**0,67°**"],
    ["En büyük sapma", "5,7°", "**4,2°**"],
    ["±1° içinde kalma oranı", "%83", "**%94**"],
], [6.0, 4.0, 4.0])
sekil(VS / "karsilastirma_tekli_bozucu_vs_kaskad_bozucu.png", "Taban sallanırken platform açısı: tekli ve kaskad PID (deney)")
alt("6.5", "Kullanıcı Arayüzü")
p(f"Python (tkinter, matplotlib, pyserial) ile yazılan arayüz ({sonraki_sekil()}) kartı 100 Hz telemetri moduna alır. "
  "Açı, açısal hız ve motor komutunu canlı çizer; kontrolün başlatılması/durdurulması, yapı seçimi, hedef açı, "
  "parametre ayarı, Flash'a kayıt ve CSV veri kaydı yapılabilir. Boşluk tuşu acil durdurma işlevi görür.")
sekil(RS / "gui_ekran.png", "Kontrol arayüzü: kaskad kontrolde 8°'lik basamak")
alt("6.6", "Sağlamlık Testleri")
tablo("Sağlamlık testleri", ["Test", "Yöntem", "Sonuç"], [
    ["Komut yağmuru", "Kontrol çalışırken 21 komut tek seferde", "21/21 işlendi, kayıp yok"],
    ["Flash kaydı", "Kayıt, elektrik kesintisi, yeniden açılış", "Parametreler korundu"],
    ["Bekçi", "Kasıtlı kilitleme (kesmeler kapalı)", "~1 s'de reset, açılışta bildirildi"],
    ["Pot kopukluğu", "Sinyal kablosu çıkarıldı", "Anında hata 8"],
    ["Motor sıkışması", "Platform elle tutuldu, %15 açık çevrim", "0,39 s'de hata 8, motor durdu"],
    ["Uç durağı", "Hedef ±45° (switch'lerin ötesi), sonra 0°", "İki switch'e dayandı, hata yok, kendiliğinden döndü"],
    ["PC'siz çalışma", "Adaptör çekilip takıldı, PC bağlantısı yok", "Kalibrasyon sonrası kontrol kendiliğinden başladı"],
    ["IMU hattı kilitlenmesi", "Bağlantı kopması sonrası", "Otomatik veriyolu kurtarma"],
], [3.5, 6.0, 6.0])

# ------------------------------------------------------------------ 7 PROBLEMLER
bolum("Karşılaşılan Problemler ve Çözümleri")
p("Proje boyunca karşılaşılan 45 sorun belirti, kök neden, çözüm ve çıkarılan dersle birlikte kayıt altına "
  f"alınmıştır (Ek B). {sonraki_tablo()} öğretici olanlarını özetlemektedir.")
tablo("Öne çıkan problemler", ["Problem", "Kök neden", "Çözüm"], [
    ["Yüklenen program BOOT0 = 1 iken çalışmadı", "Vektör tablosu sistem belleğini gösteriyordu",
     "Açılışta SCB->VTOR = FLASH_BASE"],
    ["Komutlarda karakter kaybı (\"dp 85\" → \"dp5\")", "UART kesmesi kontrol kesmesinden düşük öncelikli",
     "Önce öncelik düzeltmesi, sonra DMA + IDLE halka tampon"],
    ["DMA'ya rağmen art arda komut kaybı", "printf'in bloklayarak gönderimi, küçük tampon",
     "Gönderme de DMA + halka tampon; kısa yankı"],
    ["Sensör WHO_AM_I 0x68 yerine 0x70", "Kart üzerinde MPU6500 uyumlu çip", "Çipe özgü filtre yazmacı"],
    ["Sallamada IMU I2C hattı kilitlendi", "Gevşek temas; F1 I2C BUSY kilitlenmesi",
     "Kablo düzeltme + otomatik veriyolu kurtarma"],
    ["Sert sarsıntıda yanlış \"ivme\" alarmı", "Tek örneklik eşik denetimi", "50 ms süreklilik şartı"],
    ["Pot kablosu çıktı, fark edilmedi", "Kopukluk denetimi yoktu", "Hata 8: aralık ve hareket denetimi"],
    ["Flash'ın %84'ü doldu", "Optimizasyonsuz derleme, strtof", "-Os ve kendi sayı okuyucu: 35 KB"],
    ["Motor modeli uyumu zayıf (R² 0,64)", "Modelde dişli boşluğu yoktu", "Boşluk eklendi: R² 0,945"],
    ["Test zamanlaması bozuldu", "Türkçe ondalık virgül (\"0,20\" → 20)", "Kültürden bağımsız sayı okuma"],
], [5.0, 5.0, 5.5])
p("Bu süreçten çıkarılan başlıca dersler şunlardır:")
for m in ["Hareketli bir düzenekte breadboard ve dişi jumper bağlantıları güvenilmez. Üç ayrı arıza (switch, IMU, "
          "pot) gevşek temastan kaynaklanmıştır.",
          "Kesme öncelikleri, \"ne önemli\" sorusuna değil, \"ne kadar gecikmeye dayanabilir\" sorusuna göre seçilmelidir.",
          "Tampon büyütmek yetmez; alıcının veriyi gönderici hızında işleyebilmesi gerekir. Bu tür hatalar ancak "
          "yük testiyle ortaya çıkar.",
          "Güvenlik denetimlerinin eşikleri normal çalışmanın en kötü koşuluna göre seçilmeli ve durum makinesine "
          "bağlanmalıdır; aksi halde yanlış alarmlar sistemi kullanılamaz kılar.",
          "Model uyumu kötüyse önce modelin fiziği sorgulanmalıdır; dişli boşluğu yalnız modelleme sayesinde "
          "fark edilmiştir."]:
    madde(m)

# ------------------------------------------------------------------ 8 SONUÇ
bolum("Sonuç ve Öneriler")
p("Bu projede düşük maliyetli bileşenlerle, hedeflenen tüm işlevleri yerine getiren tek eksenli bir gimbal "
  "gerçeklenmiştir. Tamamlayıcı filtre ile kestirilen platform açısı, potansiyometre ile çapraz doğrulanmış; "
  "tekli ve kaskad PID aynı donanım üzerinde karşılaştırılmıştır. Kaskad yapı, 10° basamakta yerleşme süresini "
  "yaklaşık yarıya (510 → 260 ms) indirmiş ve elle uygulanan taban bozucusunda platform sapmasını 0,67° RMS'ye "
  "düşürmüştür. Gömülü yazılım; hata kodlu durum makinesi, bekçi zamanlayıcısı, DMA tabanlı kayıpsız "
  "haberleşme ve Flash parametre kaydıyla sağlam bir yapıya kavuşturulmuş, her özellik kart üzerinde test "
  "edilmiştir.")
p("Açık çevrim deneylerinden tanılanan MATLAB/Simulink modeli deneysel sonuçları iyi öngörmüş (kaskad bozucu "
  "testinde 0,64° / 0,67° RMS) ve sistemin performansını sınırlayan baskın etkenin yaklaşık 10°'lik dişli boşluğu "
  "olduğunu ortaya koymuştur. Bu bulgu, modellemenin yalnız bir doğrulama aracı değil, aynı zamanda tasarım "
  "kararlarına yön veren bir araç olduğunu göstermektedir.")
p("Gelecek çalışmalar için öneriler:")
for m in ["**Mekanik:** platformun motor miline vida, epoksi ya da metal göbekle sabitlenmesi; simülasyona göre "
          "bozucu altında sapma yaklaşık üç kat azalabilir.",
          "**Kablolama:** kritik sensör bağlantılarının lehimlenmesi ya da kilitli konnektörlerle yapılması.",
          "**Kontrol:** dişli boşluğu kompanzasyonu; röle deneyi ile otomatik ayar (relay auto-tune); taban hızı "
          "için ileri besleme.",
          "**Model:** yer çekimi momenti ve boşluk içi platform dinamiğinin eklenmesi.",
          "**Test:** motorlu bir taban ile tekrarlanabilir bozucu deneyleri."]:
    madde(m)

# ------------------------------------------------------------------ KAYNAKLAR
h = doc.add_heading("KAYNAKLAR", level=1); h.paragraph_format.page_break_before = True
for k in [
    "STMicroelectronics, RM0008 Reference Manual: STM32F101xx, STM32F102xx, STM32F103xx, STM32F105xx and "
    "STM32F107xx advanced Arm-based 32-bit MCUs.",
    "STMicroelectronics, STM32F103x8/STM32F103xB Datasheet: Medium-density performance line Arm-based 32-bit MCU.",
    "STMicroelectronics, UM1850 User Manual: Description of STM32F1 HAL and low-layer drivers.",
    "STMicroelectronics, STM32F10xx8/B medium-density device errata sheet (I2C sınırlamaları).",
    "InvenSense (TDK), MPU-6500 Product Specification.",
    "InvenSense (TDK), MPU-6000 and MPU-6050 Register Map and Descriptions.",
    "Toshiba, TB6612FNG Driver IC for Dual DC Motor, Datasheet.",
    "K. Ogata, Modern Control Engineering, 5th ed., Prentice Hall, 2010.",
    "K. J. Åström and T. Hägglund, Advanced PID Control, ISA – The Instrumentation, Systems, and Automation "
    "Society, 2006.",
    "M. Euston, P. Coote, R. Mahony, J. Kim and T. Hamel, \"A complementary filter for attitude estimation of a "
    "fixed-wing UAV\", IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), 2008.",
    "L. Ljung, System Identification: Theory for the User, 2nd ed., Prentice Hall, 1999.",
    "The MathWorks, Simulink ve System Identification Toolbox belgeleri, R2025b.",
]:
    p(k, stil="Kaynak")

# ------------------------------------------------------------------ EKLER
h = doc.add_heading("EK A. KART KOMUTLARI", level=1); h.paragraph_format.page_break_before = True
bolum_no = "A"; tablo_no = 0
tablo("UART komutları (115200 8N1)", ["Komut", "Anlamı"], [
    ["go / s", "Kontrolü başlat / durdur"], ["clr", "Hatayı sil ve yeniden kalibre et"],
    ["ref <°>", "Hedef açı (yer çekimine göre)"], ["mod 0 / mod 1", "Tekli PID / kaskad PID"],
    ["kp, ki, kd, is, db <değer>", "Tekli PID kazançları, integral ayırma, ölü bant"],
    ["kpo, wm, kpi, kii <değer>", "Kaskad: dış kazanç, hız sınırı, iç PI kazançları"],
    ["dp, dn, um <‰>", "Kalkış desteği (+ / −), motor komut sınırı"],
    ["e+ / e−", "Motor kalkış eşiğini otomatik ölç"], ["f<n> / r<n>", "Motoru %n ile 2 s ileri / geri sür"],
    ["kaydet / yukle / fabrika / sil", "Flash parametre kaydı işlemleri"],
    ["h", "Hata sayaçları ve haberleşme istatistikleri"], ["bekci_test", "Bekçi zamanlayıcısını dene (kasıtlı kilitleme)"],
    ["p", "Parametreleri yaz"], ["t0 / t1 / t2", "Telemetri kapalı / okunur 20 Hz / CSV 100 Hz"],
], [6.0, 9.5])

h = doc.add_heading("EK B. ZORLUK VE HATA GÜNLÜĞÜ (ÖZET)", level=1); h.paragraph_format.page_break_before = True
bolum_no = "B"; tablo_no = 0
p("Ayrıntılı kayıtlar proje klasöründe rapor/Zorluklar_ve_Hatalar.md dosyasındadır.")
gunluk = (KOK / "rapor" / "Zorluklar_ve_Hatalar.md").read_text(encoding="utf-8").splitlines()
satirlar = []
for s in gunluk:
    if s.startswith("| ") and s[2:3].isdigit():
        h_ = [x.strip() for x in s.strip("|").split("|")]
        if len(h_) >= 6:
            tur = {"🔴": "Hata", "🟡": "Zorluk", "🔵": "Gözlem"}.get(h_[3], h_[3])
            satirlar.append([h_[0], h_[2], tur, h_[4], h_[5]])
tablo("Zorluk ve hata günlüğü", ["#", "Adım", "Tür", "Konu", "Durum"], satirlar, [0.9, 1.2, 1.7, 7.7, 4.0])

h = doc.add_heading("EK C. PROJE DOSYALARI", level=1); h.paragraph_format.page_break_before = True
bolum_no = "C"; tablo_no = 0
tablo("Proje klasörü düzeni", ["Klasör / dosya", "İçerik"], [
    ["Gimbal_FW/", "STM32 yazılımı (CubeMX .ioc + CubeIDE projesi); kullanıcı kodu Core/Src, Core/Inc"],
    ["araclar/", "Derleme, yükleme, seri port, test kaydı ve analiz betikleri"],
    ["gui/", "Python kontrol arayüzü (Arayuzu_Ac.bat)"],
    ["matlab/", "Tanılama, Simulink modeli, simülasyonlar, şekiller"],
    ["veri/", "Test kayıtları (CSV) ve grafikleri"],
    ["rapor/", "Bu rapor, test sonuçları, zorluk günlüğü, rapor şekilleri"],
], [4.0, 11.5])

doc.save(CIKTI)
print("Rapor:", CIKTI)
