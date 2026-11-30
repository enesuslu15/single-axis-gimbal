# Simülasyon Sonuçları

Oluşturulma: 29.11.2026 23:04  (simulasyonlar.m)

Motor modeli: K = 6.12 (°/s)/%, τ = 39 ms, u_c = 3.2 %, L = 6 ms, boşluk b = 9.8°, kalkış eşiği +11.1 / −10.0 %

## 1. Model doğrulama — 10° basamak (deney ve simülasyon)

| Kontrolcü | | Yükselme (ms) | Aşım (%) | Yerleşme %5 (ms) | Son değer (°) |
|---|---|---|---|---|---|
| Tekli PID | deney +0→+10° | 260 | 1.0 | 510 | 10.00 |
| | simülasyon | 228 | 0.0 | 394 | 9.55 |
| Tekli PID | deney +10→+0° | 290 | 0.0 | 580 | 0.20 |
| | simülasyon | NaN | 0.0 | NaN | 2.91 |
| Kaskad PID | deney +0→+10° | 140 | 3.1 | 260 | 9.80 |
| | simülasyon | 170 | 0.3 | 264 | 10.03 |
| Kaskad PID | deney +10→+0° | 150 | 0.0 | 270 | 0.26 |
| | simülasyon | 135 | 2.7 | 261 | -0.27 |

## 2. Model doğrulama — taban elle sallanırken (ölçülen taban hareketi simülasyona verildi)

| Kontrolcü | | Platform sapması RMS (°) | En büyük sapma (°) | ±1° içinde (%) |
|---|---|---|---|---|
| Tekli PID | deney | 1.00 | 5.70 | 83 |
| | simülasyon | 1.30 | 5.56 | 71 |
| Kaskad PID | deney | 0.67 | 4.20 | 94 |
| | simülasyon | 0.64 | 4.66 | 94 |

## 3. Kontrolcü karşılaştırması (simülasyon) — 10° basamak

| Yapı | Yükselme (ms) | Aşım (%) | Yerleşme %5 (ms) | Kalıcı hata (°) |
|---|---|---|---|---|
| P | 125 | 9.6 | NaN | -0.96 |
| PD | 230 | 0.0 | NaN | +0.78 |
| PID | 227 | 12.8 | NaN | -1.28 |
| Kaskad | 166 | 1.2 | 274 | -0.12 |

## 4. Kontrolcü karşılaştırması (simülasyon) — taban ±10° sinüs, ref = 0

| Yapı | Frekans (Hz) | Platform RMS (°) | En büyük (°) | Bastırma oranı (taban RMS / platform RMS) |
|---|---|---|---|---|
| P | 0.5 | 3.97 | 9.57 | 1.8 |
| PD | 0.5 | 2.97 | 6.94 | 2.4 |
| PID | 0.5 | 3.08 | 7.19 | 2.3 |
| Kaskad | 0.5 | 1.01 | 3.44 | 7.0 |
| P | 1.0 | 8.97 | 14.76 | 0.8 |
| PD | 1.0 | 6.37 | 10.84 | 1.1 |
| PID | 1.0 | 6.39 | 10.85 | 1.1 |
| Kaskad | 1.0 | 2.34 | 5.80 | 3.0 |

## 5. Dişli boşluğunun etkisi (kaskad, simülasyon)

| Boşluk (°) | 10° basamak aşım (%) | Yerleşme (ms) | 1 Hz ±10° taban: platform RMS (°) | En büyük (°) |
|---|---|---|---|---|
| 9.8 | 1.2 | 274 | 2.34 | 5.80 |
| 4.9 | 0.4 | 287 | 1.61 | 3.74 |
| 0.0 | 0.0 | 330 | 0.85 | 1.42 |

Şekiller: `matlab/sekiller/`
