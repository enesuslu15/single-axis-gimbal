# Test Sonuçları

Tek Eksenli Gimbal / Denge Platformu — İleri Mikrodenetleyiciler Final Projesi

Bu belge, donanım ve kontrol testlerinin ölçülen sonuçlarını toplar. Tez raporunun
"Deneysel Sonuçlar" bölümü buradan yazılacak. Ham kayıtlar ve grafikler `veri/` klasöründe.
Karşılaşılan sorunlar ayrıca `Zorluklar_ve_Hatalar.md` dosyasında.

**Ortak koşullar:**
- STM32F103C8T6, 72 MHz. Kontrol döngüsü 1 kHz (TIM2 kesmesi).
- MPU6500 uyumlu IMU (WHO_AM_I = 0x70), ±2 g / ±500 °/s, DLPF ~44 Hz.
- 12 V, 130 rpm redüktörlü DC motor, TB6612FNG, 20 kHz PWM.
- Açı işareti: kullanıcıya yakın kenar aşağı = artı.

---

## 1. Sensör ve eyleyici testleri (Adım 3)

### 1.1 Potansiyometre (ADC1 + DMA, 32 örnek ortalaması)

| Konum | Ham ADC | MPU açısı |
|---|---|---|
| Yakın switch basılı | 2636 | +34,2° |
| Uzak switch basılı | 1448 | −39,3° |

- Ölçek **16,16 sayım/°**, uçlar arasında doğrusal. Pot elektriksel açısı ≈ 253°.
- Gürültü ±2 sayım (≈ ±0,13°).
- Switch'ler tahtaya göre simetrik: **±36,8°**.
- MPU'ya göre asimetri, ölçüm sırasında tahtanın yumuşak zeminde ~2,5° eğik durmasından kaynaklanıyor.

### 1.2 Limit switch'ler
- Dahili pull-up, NO kontak, basılınca 0. İkisi de hem elle hem platformla tetiklendi.
- Yakın kenar: ARKA_SW (PB1), pot ≈ 2635. Uzak kenar: ON_SW (PB0), pot ≈ 1465.

### 1.3 IMU
- Platform açısı = atan2(aₓ, a_z); açısal hız = −g_y.
- Duruştaki gyro kayması: gₓ ≈ −3,2, g_y ≈ +1,5, g_z ≈ +1,5 °/s. Açılışta 1 s'lik kalibrasyonla çıkarılıyor.
- Tahta bütünüyle sallandığında pot sabit kalırken MPU ±20° gördü. İki sensörün farklı referanslara
  göre ölçtüğünün doğrudan gösterimi.

### 1.4 Motor kalkış eşiği (deadband)

| Koşul | `+` yön (açı azalır) | `−` yön (açı artar) |
|---|---|---|
| Yüksüz, gözle (platform milden çıkarılmış) | %6 | %9 |
| Yüklü, otomatik (pot ile 0,5° hareket algısı) | %10,0 | %11,1 |

- Kompanzasyon olarak eşiğin biraz altı kullanılıyor: `+` %8,5, `−` %9,5.
- Redüktörde dişli boşluğu var: yön değişiminde ~0,1–0,15 s'lik ölü zaman.
- Motor dururken redüktör platformu tutuyor; yer çekimi geri süremiyor.

---

## 2. Kontrol testleri (Adım 5–6)

### 2.1 Tekli PID ayar süreci (10° basamak, 20 Hz telemetri ile gözlem)

| Kp | Ki | Kd | Integral ayırma | Aşım | Sonuç |
|---|---|---|---|---|---|
| 6 | 0 | 0 | — | 0,4° | 9,5°'de kaldı (0,5° kalıcı hata, deadband) |
| 6 | 30 | 0 | — | 6,9° (%69) | salınım |
| 6 | 10 | 0,5 | — | 1,7° (%17) | ~1,5 s'de oturdu |
| 6 | 10 | 0,5 | 2° | 0,5° (%5) | ~0,4 s'de oturdu |

Birimler: Kp binde/°, Ki binde/(°·s), Kd binde/(°/s). Türev ölçüm üzerinden (gyro), ölü bant 0,3°.

### 2.2 Tekli PID ve kaskad PID: 10° basamak (100 Hz kayıt)

Kaskad yapısı:
- Dış çevrim P: açı hatası → hız referansı, kpo = 8 1/s, sınır 80 °/s.
- İç çevrim PI: hız hatası (gyro) → motor.

| Ölçüt | Tekli PID | Kaskad (kpi 1, kii 20) | **Kaskad (kpi 2, kii 10)** |
|---|---|---|---|
| Yükselme %10–90 (0→10°) | 260 ms | 80 ms | 140 ms |
| Aşım (0→10°) | %1,0 | %10,2 | **%3,1** |
| Yerleşme %5 (0→10°) | 510 ms | 280 ms | **260 ms** |
| Yükselme (10→0°) | 290 ms | 70 ms | 150 ms |
| Aşım (10→0°) | %0 | %10,2 | **%0** |
| Yerleşme %5 (10→0°) | 580 ms | 290 ms | **270 ms** |
| Kalıcı hata | 0–0,2° | 0,2° | 0,2–0,26° (ölü bant 0,3° içinde) |

Kayıtlar:
- `veri/20261129_214121_tekli_basamak10.csv`
- `veri/20261129_214137_kaskad1_basamak10.csv`
- `veri/20261129_214201_kaskad2_kpi2_kii10.csv`
- Karşılaştırma grafiği: `veri/karsilastirma_tekli_basamak10_vs_kaskad2_kpi2_kii10.png`

İlk kaskad ayarında aşımın nedeni (grafikte görülüyor): basamak başında dişli boşluğu kapanırken
(~0,1 s, platform hareketsiz) iç çevrim integrali birikiyor. Platform kalkınca hız referansını aşıyor
(78 °/s istenirken 130 °/s). İç çevrimde P artırılıp I azaltılınca aşım %3'e indi.

### 2.3 Bozucu bastırma: taban elle sallanırken (ref = 0°, 10 s, 100 Hz kayıt)

| Ölçüt | Tekli PID | **Kaskad** |
|---|---|---|
| Taban hareket aralığı (pot) | 19,9° | 26,5° |
| Taban en yüksek hızı | 55 °/s | 50 °/s |
| Platform sapması RMS | 1,00° | **0,67°** |
| En büyük sapma | 5,7° | **4,2°** |
| ±1° içinde kalma oranı | %83 | **%94** |
| I2C hata sayısı | 0 | 0 |

- Kaskad, tabanın daha geniş hareket ettiği teste rağmen daha küçük sapma gösterdi.
- Sapmalar daha dar ve daha çabuk sönüyor: iç hız çevrimi taban hareketini gyro üzerinden
  açı hatası büyümeden algılıyor.
- Not: sallama elle yapıldığı için iki test birebir aynı değil. Kıyaslama nitel olarak güçlü,
  nicel olarak yaklaşık.

Kayıtlar:
- `veri/20261129_214541_tekli_bozucu.csv`
- `veri/20261129_214404_kaskad_bozucu.csv`
- Grafik: `veri/karsilastirma_tekli_bozucu_vs_kaskad_bozucu.png`

---

## 3. Sağlamlık testleri (Adım 7)

| Test | Yöntem | Sonuç |
|---|---|---|
| Komut yağmuru | Kontrol çalışırken tek seferde 21 ayar komutu (`kpo 8` / `kpo 8.5` sırayla) + `h` | 21/21 cevap, sıra doğru, sayaç 22, atılan bayt 0, UART hatası 0 |
| Flash kaydı, motor çalışırken | `kaydet` | Reddedildi ("önce durdur") |
| Flash kaydı | `kpo 7.5`, `kaydet`, `yukle` | Yazıldı, geri okumayla doğrulandı |
| Elektrik kesintisi | 12 V adaptör 5 s çekildi, program yeniden yüklenmeden başlatıldı | Kpo = 7,5 ile açıldı |
| Bekçi (IWDG) | BOOT0 = 0, `bekci_test` (kesmeler kapalı sonsuz döngü) | ~1 s içinde reset; açılışta "BEKCI (IWDG) RESETI" ve kayıtlı parametreler |
| Program boyutu | -O0 → -Os | 54 KB → 35 KB (sınır 63 KB) |
| Pot kopukluğu (hata 8) | Pot sinyal kablosu çıkarıldı (motor kapalı) | Giriş 0 V'a düştü, hata 8 hemen |
| Motor sıkışması (hata 8) | Platform elle tutulup %15 açık çevrim | Motor 0,39 s'de durdu, hata 8 |
| Hata 8 yanlış alarm | Normal ±10° basamaklar, yön değişimi dahil | Yanlış alarm yok |

**Kesme öncelikleri (NVIC, 4 bit preemption):**

| Öncelik | Kaynak | Gerekçe |
|---|---|---|
| 0 | SysTick | `HAL_GetTick` zaman aşımları, kesme içindeki I2C adres fazında bile ilerlemeli |
| 1 | I2C1 EV/ER, DMA1 Ch6/7 (IMU) | Kısa; IMU verisi kontrol döngüsünden önce hazır olmalı |
| 2 | TIM2 (1 kHz kontrol) | Ana iş |
| 3 | USART1, DMA1 Ch4/5 (UART), DMA1 Ch1 (ADC) | DMA sayesinde gecikmeye dayanıklı |

---

## 4. Matematiksel model ve simülasyon (Adım 9, MATLAB R2025b)

Ayrıntılı tablolar `matlab/sonuclar.md`'de, şekiller `matlab/sekiller/`'de.

### 4.1 Motor tanılama (açık çevrim darbe, platform takılı)

| Parametre | Açı artan yön | Açı azalan yön | Model (ortalama) |
|---|---|---|---|
| Kazanç K ((°/s)/%) | 5,52 | 6,73 | 6,12 |
| Zaman sabiti τ | 33 ms | 46 ms | 39 ms |
| Kinetik sürtünme u_c | %1,2 | %5,3 | %3,2 |
| Statik kalkış eşiği u_s | %11,1 | %10,0 | yöne göre |
| Gecikme L | 4 ms | 7 ms | 6 ms |
| **Dişli boşluğu b** | **9,4°** | **10,1°** | **9,8°** |
| Uyum R² | 0,945 | 0,788 | — |

Şekil: `matlab/sekiller/motor_tanilama.png`.

### 4.2 Model doğrulama (deney ↔ simülasyon)

| Senaryo | Ölçüt | Deney | Simülasyon |
|---|---|---|---|
| Kaskad, 10° basamak | yerleşme %5 | 260 ms | 264 ms |
| Kaskad, taban elle sallanırken* | platform RMS | 0,67° | 0,64° |
| Kaskad, taban elle sallanırken* | en büyük sapma | 4,20° | 4,66° |
| Tekli PID, taban elle sallanırken* | platform RMS | 1,00° | 1,30° |
| Tekli PID, 0→10° | yerleşme %5 | 510 ms | 394 ms |

\* Deneyde ölçülen taban hareketi (MPU − pot) simülasyona bozucu olarak verildi.
Şekiller: `dogrulama_basamak.png`, `dogrulama_bozucu.png`.
Bilinen sınır: modelde statik sürtünme sert eşik olarak var. Tekli PID'in 10→0° basamağında simülasyon 2,9°'de takıldı,
deney 0,2°'ye ulaştı.

### 4.3 Kontrolcü karşılaştırması (simülasyon)

10° basamak (`karsilastirma_basamak.png`):

| Yapı | Yükselme | Aşım | Yerleşme %5 | Kalıcı hata |
|---|---|---|---|---|
| P (Kp 6) | 125 ms | %9,6 | yerleşmedi | −0,96° |
| PD (+Kd 0,5) | 230 ms | %0 | yerleşmedi | +0,78° |
| PID (+Ki 10) | 227 ms | %12,8 | yerleşmedi (yavaş sürünme) | −1,28° |
| **Kaskad** | 166 ms | %1,2 | **274 ms** | −0,12° |

Taban ±10° sinüs bozucusu, ref = 0 (`karsilastirma_bozucu.png`):

| Yapı | 0,5 Hz RMS | 1 Hz RMS | 1 Hz en büyük |
|---|---|---|---|
| P | 3,97° | 8,97° | 14,8° |
| PD | 2,97° | 6,37° | 10,8° |
| PID | 3,08° | 6,39° | 10,9° |
| **Kaskad** | **1,01°** | **2,34°** | **5,8°** |

### 4.4 Dişli boşluğunun etkisi (kaskad, simülasyon, `bosluk_etkisi.png`)

| Boşluk | 1 Hz ±10° taban: RMS | En büyük |
|---|---|---|
| 9,8° (ölçülen) | 2,34° | 5,80° |
| 4,9° | 1,61° | 3,74° |
| 0° | 0,85° | 1,42° |

Sonuç: boşluğun mekanik olarak giderilmesi bozucu bastırmayı yaklaşık 3 kat iyileştirebilir.

---

## 5. Henüz yapılmayanlar
- Tekrarlanabilir bozucu testi (ör. tabanı motorlu ya da şablonla aynı açıda eğmek).
- Farklı basamak büyüklükleri (5°, 20°) ve rampa referansı.
- Relay auto-tune (isteğe bağlı).
