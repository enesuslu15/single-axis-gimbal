/* Gimbal kontrol modülü — 1 kHz */
#include "control.h"
#include "mpu6050.h"
#include "motor.h"
#include <math.h>

#define DT              0.001f
#define RAD2DEG         57.2957795f
#define POT_SAYIM_DERECE 16.16f
#define POT_SIFIR       2042.0f     /* tahtaya göre switch'lerin ortası */
#define KALIB_ORNEK     1000        /* 1 s */
#define IMU_KAYIP_MAX   20          /* üst üste 20 ms veri yoksa hata */
#define CAPRAZ_SINIR    25.0f       /* derece, taban eğimi değişimi bundan büyükse sensörlerden biri yanlış */
#define ESIK_POT_SAYIM  8           /* ≈0,5° hareket = kalktı */
#define ESIK_MAX        350         /* binde */
#define POT_FIZIKSEL_SINIR  50.0f   /* derece: bunun dışı mekanik olarak imkânsız -> pot arızası */
#define POT_HAREKET_U       150     /* binde: motor bu komutun üstündeyken ... */
#define POT_HAREKET_SURE    200     /* ms boyunca ...                                 */
#define POT_HAREKET_MIN     1.0f    /* derece: pot en az bu kadar değişmeli (yoksa kopuk / sıkışma) */

/* Derleme anındaki varsayılanlar. Çalışma değerleri 'prm'de; açılışta Flash kaydı varsa onunla ezilir. */
const CtrlParams prm_varsayilan = {
  /* 29.11.2026 ilk ayar: 10° basamakta kp=6 tek başına 0,5° kalıcı hata bıraktı;
     ki=30 %69 aşım yaptı; ki=10 + kd=0,5 %17 aşım -> integral ayırma eklendi. */
  .kp = 6.0f, .ki = 10.0f, .kd = 0.5f,
  .ref = 0.0f, .db = 0.3f, .i_sep = 2.0f, .alpha = 0.995f,
  /* Yük altında kalkış eşiği (29.11.2026, 'e+'/'e-'): + 100, - 111 binde.
     Destek, eşiğin biraz altında: dönmeye başlayınca sürtünme düşer, tam eşik titreşim yapar. */
  .dead_pos = 85, .dead_neg = 95,
  .u_max = 400, .aci_sinir = 40.0f,   /* switch'lerin (±36,8°) ötesi: yedek koruma */
  /* Kaskad başlangıç kazançları (tahmini, test ile ayarlanacak):
     motor ≈ 1,1 °/s / binde (eşik üstü) -> kpi = 1 ile iç çevrim ~5 Hz;
     dış çevrim kpo = 8 1/s, iç çevrimden ~4 kat yavaş. */
  /* 29.11.2026 test: kpi=1/kii=20 -> %10 aşım; kpi=2/kii=10 -> %3 aşım, 260 ms yerleşme.
     Bozucu testinde kaskad RMS 0,67° (tekli 1,00°) -> varsayılan kaskad. */
  .mod = 1, .kpo = 8.0f, .wmax = 80.0f, .kpi = 2.0f, .kii = 10.0f,
  .oto = 1,   /* PC'siz kullanım: prize takınca kendiliğinden dengelemeye başlar (30.11.2026) */
};

volatile CtrlParams prm;

/* Uç durağı (ÇALIŞ durumunda): switch basılıyken motorun o uca doğru itmesini keser ve integrali sıfırlar
   (dayanırken birikip geri dönüşte sıçrama yapmasın). Ters yöndeki komut olduğu gibi geçer.
   Motor (+) -> ON_SW tarafı, motor (-) -> ARKA_SW tarafı. st.uc: 0 yok, 1 ON_SW'de, 2 ARKA_SW'de. */
static int uc_duragi(int m, int sw_on, int sw_arka)
{
  if (sw_on && m > 0)   { st.uc = 1; st.i = 0; return 0; }
  if (sw_arka && m < 0) { st.uc = 2; st.i = 0; return 0; }
  st.uc = 0;
  return m;
}

/* Motor komutuna deadband kompanzasyonu ve doyum uygular. out: + açıyı artırır. */
static int motor_komutu(float out)
{
  int m = (int)(-out);                /* motor + açıyı azaltır */
  if (m > 2)       m += prm.dead_pos;
  else if (m < -2) m -= prm.dead_neg;
  else             m = 0;
  if (m >  prm.u_max) m =  prm.u_max;
  if (m < -prm.u_max) m = -prm.u_max;
  return m;
}

volatile CtrlStatus st;

static volatile uint16_t *s_pot;
static int s_pot_len;
static float s_gyro_bias;
static float s_bias_toplam, s_bias_kare;
static int   s_kalib_n;
static float s_taban0;
static int   s_esik_yon, s_esik_duty, s_esik_pot0;
static uint32_t s_manuel_bitis;
static int   s_mpu_hazir_once;

static void hata(CtrlError h)
{
  Motor_Stop();
  st.u = 0;
  st.hata = h;
  st.state = ST_HATA;
  if (h < H_SAYISI && st.hata_sayac[h] < 0xFFFF) st.hata_sayac[h]++;
  st.son_hata_tick = st.tick;
}

static float pot_oku(void)
{
  uint32_t t = 0;
  for (int k = 0; k < s_pot_len; k++) t += s_pot[k];
  return (float)t / (float)s_pot_len;
}

void Control_Init(volatile uint16_t *pot_buf, int pot_len, int imu_ok)
{
  s_pot = pot_buf;
  s_pot_len = pot_len;
  st.state = ST_KALIB;
  st.hata = H_YOK;
  s_kalib_n = 0;
  s_bias_toplam = s_bias_kare = 0;
  s_mpu_hazir_once = 0;
  if (!imu_ok) hata(H_IMU);
  else MPU_StartReadDMA();
}

const char *Control_StateName(CtrlState s)
{
  switch (s) {
    case ST_KALIB:  return "KALIB";
    case ST_HAZIR:  return "HAZIR";
    case ST_CALIS:  return "CALIS";
    case ST_ESIK:   return "ESIK";
    case ST_MANUEL: return "MANUEL";
    default:        return "HATA";
  }
}

void Control_Tick(void)
{
  st.tick++;

  /* ---- 1) Sensörler ---- */
  float pot = pot_oku();
  st.aci_pot = (pot - POT_SIFIR) / POT_SAYIM_DERECE;

  Mpu6050Raw r;
  int yeni = 0;
  if (MPU_DataReady()) {
    MPU_GetRaw(&r);
    yeni = 1;
    st.imu_kayip = 0;
  } else {
    if (MPU_Error()) st.imu_hata_sayisi++;
    st.imu_kayip++;
  }
  /* IMU hatasındayken ana döngü veriyolunu kurtarıyor: araya okuma sokma */
  if (st.state == ST_HATA && st.hata == H_IMU) return;
  /* Bir sonraki okumayı başlat (önceki bittiyse) */
  MPU_StartReadDMA();

  /* HATA durumunda da (IMU hatası hariç) açılar hesaplanmaya devam eder: arayüzde donmuş görünmesin.
     Yeni hata kodu yazılmaz, motor zaten kapalı; ilk hatanın kodu korunur. */
  int hatada = (st.state == ST_HATA);

  /* Pot fiziksel aralık denetimi (her durumda): switch'ler ±36,8°'de, ±50° dışı mekanik olarak imkânsız.
     Ör. 3,3 V kablosu çıkarsa pot 0 V (-126°) okur (29.11.2026, günlük madde 37). */
  /* 20 ms süreklilik: tek örneklik sıçrama (silecek teması, titreşim) yanlış alarm vermesin (30.11.2026). */
  static uint8_t pot_disari;
  if (!hatada && fabsf(st.aci_pot) > POT_FIZIKSEL_SINIR) {
    if (++pot_disari >= 20) {
      pot_disari = 0; st.pot_hata_tur = 1; st.pot_hata_deger = st.aci_pot;
      hata(H_POT); return;
    }
  } else {
    pot_disari = 0;
  }
  if (hatada && st.hata == H_IMU) return;
  if (!hatada && st.imu_kayip > IMU_KAYIP_MAX) { hata(H_IMU); return; }
  if (!yeni) return;          /* bu tikte veri yok: bir önceki değerle devam (nadiren) */

  float ax = r.ax, az = r.az;
  /* İvme büyüklüğü ~1 g olmalı. Elle sallarken anlık 1,6 g'yi aşan darbeler olabiliyor
     (29.11.2026'da yanlış alarm verdi), bu yüzden ancak 50 ms üst üste anlamsızsa hata. */
  static uint16_t ivme_kotu;
  float ivme_g = sqrtf(ax * ax + (float)r.ay * r.ay + az * az) / MPU_ACC_LSB_PER_G;
  if (ivme_g < 0.5f || ivme_g > 1.6f) {
    if (++ivme_kotu >= 50 && !hatada) { ivme_kotu = 0; hata(H_IMU_IVME); return; }
  } else {
    ivme_kotu = 0;
  }

  st.aci_ivme = atan2f(ax, az) * RAD2DEG;
  float gy = (float)r.gy;

  /* ---- 2) Kalibrasyon: gyro sıfır kayması ---- */
  if (st.state == ST_KALIB) {
    s_bias_toplam += gy;
    s_bias_kare   += gy * gy;
    s_kalib_n++;
    if (s_kalib_n >= KALIB_ORNEK) {
      float ort = s_bias_toplam / KALIB_ORNEK;
      float var = s_bias_kare / KALIB_ORNEK - ort * ort;
      /* std > ~1 °/s (65 LSB) ise platform/taban hareket etmiş demektir */
      if (var > 65.5f * 65.5f) { hata(H_KALIB); return; }
      s_gyro_bias = ort;
      st.aci = st.aci_ivme;
      s_taban0 = st.aci - st.aci_pot;
      st.taban = s_taban0;
      st.state = ST_HAZIR;
    }
    return;
  }

  /* ---- 3) Tamamlayıcı filtre ---- */
  st.hiz = -(gy - s_gyro_bias) / MPU_GYRO_LSB_PER_DPS;
  /* İvme büyüklüğü 1 g'den çok farklıysa (sarsıntı) ivme açısı güvenilmez: o örnekte yalnız gyro */
  if (ivme_g > 0.85f && ivme_g < 1.15f)
    st.aci = prm.alpha * (st.aci + st.hiz * DT) + (1.0f - prm.alpha) * st.aci_ivme;
  else
    st.aci = st.aci + st.hiz * DT;

  /* ---- 4) Çapraz doğrulama: taban eğimi = MPU açısı - pot açısı ---- */
  st.taban += 0.002f * ((st.aci - st.aci_pot) - st.taban);   /* ~0,5 s alçak geçiren */
  if (st.state == ST_CALIS || st.state == ST_ESIK || st.state == ST_MANUEL) {
    /* Motor çalışırken taban eğimi kısa sürede 25°'den fazla değişemez (pot sınırı ±30°);
       değişiyorsa pot ya da IMU yanlış ölçüyordur. */
    if (fabsf(st.taban - s_taban0) > CAPRAZ_SINIR) { hata(H_CAPRAZ); return; }
  } else {
    /* Motor dururken tahta serbestçe taşınabilir: referansı güncel tut (29.11.2026 yanlış alarm) */
    s_taban0 = st.taban;
  }
  if (hatada) return;          /* hatadayken güvenlik/motor bölümüne girme */

  /* ---- 5) Güvenlik: switch ve açı sınırı (motor çalışırken) ---- */
  int sw_on   = (HAL_GPIO_ReadPin(SW_ON_GPIO_Port,   SW_ON_Pin)   == GPIO_PIN_RESET);
  int sw_arka = (HAL_GPIO_ReadPin(SW_ARKA_GPIO_Port, SW_ARKA_Pin) == GPIO_PIN_RESET);
  if (st.state == ST_CALIS || st.state == ST_ESIK || st.state == ST_MANUEL) {
    /* Koruma sırası (30.11.2026, kullanıcı önerisi):
         1) switch'ler (tahtaya göre ±36,8°)  -> normal mekanik uç
         2) yazılım açı sınırı (varsayılan ±40°) -> switch arızasına karşı yedek
         3) pot fiziksel sınırı ±50° (hata 8)   -> pot arızası
       Yön duyarlı: yalnız motor platformu O UCA DOĞRU itiyorsa.
       - ÇALIŞ'ta switch HATA DEĞİL, uç durağıdır: motorun o yöne itmesi kesilir (uc_duragi()), kontrol sürer;
         açı düzelince platform kendiliğinden geri döner (30.11.2026, kullanıcı geri bildirimi).
       - EŞİK / MANUEL (test modları) switch'te hata verir.
       Motor (+) açıyı azaltır -> ON_SW (uzak kenar, açı -) tarafına; motor (-) ARKA_SW (açı +) tarafına.
       st.u bir önceki adımın komutu (1 ms önce). */
    int uca_dogru_eksi = (st.u > 0);   /* açı azalıyor: ON_SW / -sınır tarafı */
    int uca_dogru_arti = (st.u < 0);   /* açı artıyor:  ARKA_SW / +sınır tarafı */
    if (st.state != ST_CALIS) {
      if (sw_on   && uca_dogru_eksi) { hata(H_SWITCH_ON);   return; }
      if (sw_arka && uca_dogru_arti) { hata(H_SWITCH_ARKA); return; }
    }
    if ((st.aci_pot >  prm.aci_sinir && uca_dogru_arti) ||
        (st.aci_pot < -prm.aci_sinir && uca_dogru_eksi)) { hata(H_ACI_SINIR); return; }

    /* Pot hareket denetimi: motor POT_HAREKET_SURE boyunca güçlü sürüldüyse platform tabana göre
       dönmüş olmalı (dişli boşluğu ~10° bile 15% güçte ~130 ms'de kapanır). Pot değişmiyorsa
       kablo kopuk ve giriş boşta "orta" bir değer gösteriyordur, ya da motor sıkışmıştır. */
    static uint16_t pk_sure;
    static float    pk_pot0;
    static uint32_t pk_son;
    if (st.tick - pk_son > 1) pk_sure = 0;     /* araya başka durum girdiyse eski sayımı unut */
    pk_son = st.tick;
    if (st.u >= POT_HAREKET_U || st.u <= -POT_HAREKET_U) {
      if (pk_sure == 0) pk_pot0 = st.aci_pot;
      if (++pk_sure >= POT_HAREKET_SURE) {
        if (fabsf(st.aci_pot - pk_pot0) < POT_HAREKET_MIN) {
          pk_sure = 0; st.pot_hata_tur = 2; st.pot_hata_deger = st.aci_pot - pk_pot0;
          hata(H_POT); return;
        }
        pk_sure = 0;
      }
    } else {
      pk_sure = 0;
    }
  }

  /* ---- 6) Duruma göre motor komutu ---- */
  switch (st.state) {
    case ST_CALIS: {
      if (prm.mod == 1) {
        /* ===== KASKAD =====
           Dış çevrim (P): açı hatası -> istenen açısal hız
           İç çevrim (PI): hız hatası (gyro ile) -> motor
           İç çevrim taban hareketini doğrudan gyro'dan görür, bozucuyu açı hatası büyümeden bastırır. */
        float e = prm.ref - st.aci;
        if (fabsf(e) < prm.db) {
          /* Hedefte: motor dursun, dişli kutusu platformu tutar; iç integrali sıfırla */
          st.wref = 0; st.p = 0; st.i = 0; st.d = 0;
          st.u = 0; st.uc = 0; Motor_Stop();
          break;
        }
        float wref = prm.kpo * e;
        if (wref >  prm.wmax) wref =  prm.wmax;
        if (wref < -prm.wmax) wref = -prm.wmax;
        st.wref = wref;

        float ew = wref - st.hiz;
        st.p = prm.kpi * ew;
        st.d = 0;
        float out_onceki = st.p + st.i;
        int doymus_pos = out_onceki >  prm.u_max;
        int doymus_neg = out_onceki < -prm.u_max;
        if (!((doymus_pos && ew > 0) || (doymus_neg && ew < 0))) {   /* koşullu integrasyon */
          st.i += prm.kii * ew * DT;
        }
        if (st.i >  prm.u_max) st.i =  prm.u_max;
        if (st.i < -prm.u_max) st.i = -prm.u_max;

        int m = uc_duragi(motor_komutu(st.p + st.i), sw_on, sw_arka);
        st.u = m;
        Motor_Set(m);
        break;
      }

      /* ===== TEKLİ PID ===== */
      st.wref = 0;
      float e = prm.ref - st.aci;
      int olu = (fabsf(e) < prm.db);
      if (olu) e = 0.0f;

      st.p = prm.kp * e;
      st.d = -prm.kd * st.hiz;          /* ölçüm üzerinden türev: referans sıçramasında tekme yok */

      float out_onceki = st.p + st.i + st.d;
      int doymus_pos = out_onceki >  prm.u_max;
      int doymus_neg = out_onceki < -prm.u_max;
      /* Anti-windup:
         1) integral ayırma: hedefe uzaktayken (|e| > i_sep) integral birikmez
         2) koşullu integrasyon: çıkış doymuşsa ve hata doyumu artırıyorsa integral durur */
      int uzak = (fabsf(e) > prm.i_sep);
      if (!olu && !uzak && !((doymus_pos && e > 0) || (doymus_neg && e < 0))) {
        st.i += prm.ki * e * DT;
      }
      if (st.i >  prm.u_max) st.i =  prm.u_max;
      if (st.i < -prm.u_max) st.i = -prm.u_max;

      int m = uc_duragi(motor_komutu(st.p + st.i + st.d), sw_on, sw_arka);   /* + : açıyı artır */
      st.u = m;
      Motor_Set(m);
      break;
    }

    case ST_ESIK: {
      /* Her 10 ms'de binde 1 artır (= %10/s); pot 0,5° oynayınca kalktı say */
      if ((st.tick % 10) == 0) s_esik_duty++;
      int m = s_esik_yon * s_esik_duty;
      Motor_Set(m);
      st.u = m;
      if (fabsf(pot - (float)s_esik_pot0) > ESIK_POT_SAYIM) {
        st.esik_sonuc = m;
        Motor_Stop(); st.u = 0; st.state = ST_HAZIR;
      } else if (s_esik_duty > ESIK_MAX) {
        st.esik_sonuc = 0;
        Motor_Stop(); st.u = 0; st.state = ST_HAZIR;
      }
      break;
    }

    case ST_MANUEL:
      if ((int32_t)(st.tick - s_manuel_bitis) >= 0) { Motor_Stop(); st.u = 0; st.state = ST_HAZIR; }
      break;

    default:
      break;
  }
}

int Control_Start(void)
{
  if (st.state != ST_HAZIR) return 0;
  st.i = 0;
  st.wref = 0;
  st.uc = 0;
  st.state = ST_CALIS;
  return 1;
}

void Control_Stop(void)
{
  Motor_Stop();
  st.u = 0;
  if (st.state != ST_HATA && st.state != ST_KALIB) st.state = ST_HAZIR;
}

int Control_Threshold(int yon)
{
  if (st.state != ST_HAZIR) return 0;
  s_esik_yon = (yon >= 0) ? 1 : -1;
  s_esik_duty = 0;
  s_esik_pot0 = (int)pot_oku();
  st.esik_sonuc = 0;
  st.state = ST_ESIK;
  return 1;
}

int Control_Manual(int duty, uint32_t ms)
{
  if (st.state != ST_HAZIR) return 0;
  s_manuel_bitis = st.tick + ms;
  st.u = duty;
  Motor_Set(duty);
  st.state = ST_MANUEL;
  return 1;
}

void Control_ClearError(void)
{
  if (st.state != ST_HATA) return;
  Motor_Stop();
  st.u = 0;
  st.hata = H_YOK;
  st.imu_kayip = 0;
  s_kalib_n = 0;
  s_bias_toplam = s_bias_kare = 0;
  st.state = ST_KALIB;
}
