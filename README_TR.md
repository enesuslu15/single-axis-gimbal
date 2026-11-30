# Tek Eksenli Gimbal / Denge Platformu

Pamukkale Üniversitesi — İleri Mikrodenetleyiciler final projesi.
STM32F103 ile, redüktörlü DC motor kullanarak platformu yere göre düz tutan tek eksenli gimbal.

## Klasör düzeni

| Klasör / dosya | İçindekiler |
|---|---|
| `Gimbal_FW/` | STM32 yazılımı (STM32CubeMX `.ioc` + STM32CubeIDE projesi). Kendi kodumuz `Core/Src` ve `Core/Inc` içinde. |
| `araclar/` | Bilgisayardan kullanılan yardımcı script'ler (derleme, yükleme, seri port, test kaydı, analiz) |
| `rapor/` | **`Gimbal_Proje_Raporu.docx` / `.pdf`** (tez formatı), **`Gimbal_Sunum.pptx`** (11 slayt, konuşmacı notlu), `Test_Sonuclari.md`, `Zorluklar_ve_Hatalar.md`, `sekiller/` |
| `veri/` | Test kayıtları (`.csv`) ve bunlardan çizilen grafikler (`.png`) |
| `CLAUDE.md` | Proje devir notları: donanım, pin haritası, ölçülen tüm değerler, kararlar |

| `gui/` | Python canlı grafik ve kontrol arayüzü. **`Arayuzu_Ac.bat`'a çift tıklayın.** |

| `docs/images/` | Düzeneğin fotoğrafları ve denge animasyonu (`balance.gif`, `araclar/denge_gif.py` ile üretilir) |
| `matlab/` | MATLAB/Simulink modeli: motor tanılama, `gimbal_model.slx`, simülasyonlar, `sekiller/`, `sonuclar.md` |

## Rapor ve sunumu yeniden üretmek

```powershell
python rapor\sekil_uret.py          # şema şekilleri
python rapor\rapor_olustur.py       # Word raporu
.\rapor\rapor_word_guncelle.ps1     # Word ile içindekiler/listeler/sayfa no güncelle + PDF
python rapor\sunum_olustur.py       # PowerPoint sunumu
```

Elle düzenleme yapıldıysa betiği yeniden çalıştırmak o düzenlemeleri siler; son halde Word/PowerPoint'te düzenleyin.

## MATLAB / Simulink (`matlab/`, R2025b)

MATLAB'da `matlab` klasörüne geçip sırayla:

| Betik | Ne yapar |
|---|---|
| `motor_tanilama.m` | `veri/*tanilama_*.csv` açık çevrim darbe kayıtlarından motor modelini çıkarır (K, τ, sürtünme, gecikme, dişli boşluğu) → `motor_parametreleri.mat` |
| `gimbal_parametreler.m` | Model ve kontrolcü parametrelerini çalışma alanına yükler (kartın varsayılanlarıyla aynı) |
| `gimbal_model_olustur.m` | `gimbal_model.slx` Simulink modelini kurar |
| `simulasyonlar.m` | Deneyle doğrulama + P / PD / PID / kaskad karşılaştırması + boşluk etkisi → `sekiller/*.png`, `sonuclar.md` |

`kontrolcu_blok.m` ve `surtunme_blok.m`, Simulink'teki MATLAB Function bloklarının kodudur.
Kontrolcü bloğu kartın `control.c` algoritmasının birebir karşılığıdır.

## Arayüz (`gui/gimbal_gui.py`)

Gerekenler: Python 3, `python -m pip install -r gui\requirements.txt` (pyserial, matplotlib, numpy).

- **Bağlan:** USB-TTL portunu kendisi seçer, kartı 100 Hz veri moduna (`t2`) alır, parametreleri okur.
- **Grafikler (son 10 s):** açı (hedef / yere göre MPU / tabana göre pot), açısal hız (ve kaskad hız hedefi), motor %.
- **Kontrol:** Başlat / Durdur / Hatayı sil, Tekli–Kaskad seçimi, hedef açı kaydırıcı ve düğmeler.
- **Parametreler:** kutuya yazıp Enter ya da Uygula. Karttan oku / Flash'a kaydet / Varsayılan.
- **Veri kaydı:** `veri/` klasörüne `araclar/analiz.py` ile uyumlu CSV.
- **ACİL DUR:** kırmızı düğme ya da **boşluk** tuşu.
- Arayüz açıkken seri port onundur; `araclar/` script'leri o sırada porta erişemez.

## Bilgisayarsız kullanım

Sarı kapak (BOOT0) **"0"** konumundayken 12 V adaptörü prize takmak yeterli: kart 1 s kalibrasyon yapar
(bu sırada tahtaya dokunmayın) ve platformu kendiliğinden yere göre düz tutmaya başlar.
Kart üstündeki ışık: hızlı yanıp sönme = kontrol çalışıyor, yavaş = hazır (motor kapalı), sabit = hata.
Platform switch'e dayanırsa o yönde itmeyi bırakır ve açı düzelince kendiliğinden döner.
Program yüklemek için kapak "1"e alınır; iş bitince yine "0"a.

## Yazılım modülleri (`Gimbal_FW/Core/Src`)

| Dosya | Görevi |
|---|---|
| `main.c` | Başlatma, UART komutları, telemetri |
| `control.c` | 1 kHz kontrol döngüsü: tamamlayıcı filtre, tekli PID / kaskad PID, güvenlik, durum makinesi |
| `mpu6050.c` | IMU sürücüsü (I2C + DMA, veriyolu kurtarma) |
| `motor.c` | TB6612FNG motor sürücüsü (TIM1 PWM 20 kHz) |
| `params.c` | Parametrelerin dahili Flash'a kaydı (0x0800FC00, CRC32 korumalı) |

Diğer dosyaları CubeMX üretti (`adc.c`, `i2c.c`, `tim.c`, `usart.c`, `gpio.c`, `dma.c` …).

## Araçlar (`araclar/`)

| Script | Ne yapar |
|---|---|
| `derle.ps1` | Projeyi derler. `-Temiz` baştan derler, `-KodUret` önce `.ioc`'tan kod üretir. |
| `flash_uart.ps1` | UART bootloader ile karta yükler (BOOT0 = 1, yüklemeden önce kartın reset tuşuna basılır). |
| `serial_read.ps1` | Seri porttan okur. |
| `serial_send.ps1` | Karta bir komut gönderir ve cevabı okur. |
| `kayit.ps1` | Zamanlanmış komutlarla test yapar, 100 Hz veriyi `veri/` klasörüne CSV olarak kaydeder. |
| `denge_gif.py` | Bozucu kaydından denge animasyonu (GIF) üretir → `docs/images/balance.gif` |
| `analiz.py` | CSV kaydından basamak cevabı ölçütlerini (yükselme, aşım, yerleşme) hesaplar ve grafik çizer. |

Örnek:

```powershell
.\araclar\derle.ps1
.\araclar\flash_uart.ps1
.\araclar\kayit.ps1 -Ad "kaskad_basamak10" -Plan "0.5:ref 10","3.5:ref 0" -Sure 6
python araclar\analiz.py veri\<dosya>.csv
```

## Kart komutları (115200 8N1)

| Komut | Anlamı |
|---|---|
| `go` / `s` | Kontrolü başlat / durdur |
| `clr` | Hatayı sil ve yeniden kalibre et |
| `ref <derece>` | Hedef açı (yer çekimine göre) |
| `mod 0` / `mod 1` | Tekli PID / kaskad PID |
| `kp ki kd is db` | Tekli PID kazançları, integral ayırma, ölü bant |
| `kpo wm kpi kii` | Kaskad: dış çevrim kazancı, hız sınırı, iç çevrim PI kazançları |
| `dp dn um` | Motor kalkış desteği (+ / −) ve komut sınırı (binde) |
| `as <°>` | Yazılım açı sınırı (varsayılan 40°, 37–48 arası; switch'ler ±36,8°'de önce devreye girer) |
| `oto 0` / `oto 1` | Açılışta kontrolün kendiliğinden başlaması kapalı / açık (varsayılan açık: PC'siz çalışma) |
| `e+` / `e-` | Motor kalkış eşiğini otomatik ölç |
| `f<n>` / `r<n>` | Motoru %n ile 2 s ileri / geri çalıştır |
| `kaydet` / `yukle` | Parametreleri Flash'a kaydet / Flash'tan oku (kart açılışta kendisi okur) |
| `fabrika` / `sil` | RAM'deki parametreleri varsayılana döndür / Flash kaydını sil |
| `h` | Hata sayaçları, haberleşme istatistikleri |
| `bekci_test` | Programı kasıtlı kilitler; bekçi (IWDG) ~1 s'de reset atar (BOOT0 = 0 iken) |
| `p` | Parametreleri yaz |
| `t0` / `t1` / `t2` | Telemetri kapalı / okunur 20 Hz / CSV 100 Hz |

Hata kodları: 1 ön switch, 2 arka switch, 3 açı sınırı, 4 IMU veri yok, 5 ivme anlamsız, 6 çapraz doğrulama,
7 kalibrasyonda hareket, 8 pot kopuk / motor sıkıştı.
