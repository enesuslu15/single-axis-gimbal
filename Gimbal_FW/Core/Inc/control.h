/* Gimbal kontrol modülü — 1 kHz (TIM2 kesmesi)
 *
 * İşaret kuralları (29.11.2026 ölçümleri):
 *  - Açı (+): kullanıcıya YAKIN kenar aşağı.  açı = atan2(ax, az)
 *  - Gyro: d(açı)/dt = -gy
 *  - Motor (+) komutu açıyı AZALTIR -> motor = -(PID çıkışı)
 *  - Pot: açı arttıkça pot artar, 16,16 sayım/derece
 */
#ifndef CONTROL_H
#define CONTROL_H

#include "main.h"

typedef enum {
  ST_KALIB = 0,   /* gyro sıfır kayması ölçülüyor, platform hareketsiz olmalı */
  ST_HAZIR,       /* motor kapalı, komut bekliyor */
  ST_CALIS,       /* kapalı çevrim PID */
  ST_ESIK,        /* kalkış eşiği ölçümü (rampa) */
  ST_MANUEL,      /* f/r komutu ile süreli açık çevrim */
  ST_HATA         /* motor kapalı, 'clr' ile çıkılır */
} CtrlState;

typedef enum {
  H_YOK = 0,
  H_SWITCH_ON,    /* 1: ON_SW (uzak kenar) basıldı */
  H_SWITCH_ARKA,  /* 2: ARKA_SW (yakın kenar) basıldı */
  H_ACI_SINIR,    /* 3: pot açısı yazılım sınırını aştı */
  H_IMU,          /* 4: MPU verisi gelmiyor / I2C hatası */
  H_IMU_IVME,     /* 5: ivme büyüklüğü anlamsız (sensör arızası?) */
  H_CAPRAZ,       /* 6: pot ile MPU birbirini tutmuyor */
  H_KALIB,        /* 7: kalibrasyonda platform hareket etti */
  H_POT,          /* 8: pot kopuk (aralık dışı ya da motor dönerken değişmiyor) / motor sıkıştı */
  H_SAYISI
} CtrlError;

typedef struct {
  float kp;        /* binde / derece */
  float ki;        /* binde / (derece*s) */
  float kd;        /* binde / (derece/s) */
  float ref;       /* derece, hedef açı (yer çekimine göre) */
  float db;        /* derece, hata ölü bandı */
  float i_sep;     /* derece, integral ayırma: |hata| bundan büyükse integral birikmez */
  float alpha;     /* tamamlayıcı filtre katsayısı */
  int   dead_pos;  /* binde, motor (+) yönü kalkış desteği */
  int   dead_neg;  /* binde, motor (-) yönü kalkış desteği */
  int   u_max;     /* binde, motor komut sınırı */
  float aci_sinir; /* derece, pot açısı yazılım sınırı */

  /* Kontrol yapısı: 0 = tekli PID (açı -> motor), 1 = kaskad (açı -> hız referansı -> motor) */
  int   mod;
  float kpo;       /* dış çevrim: (derece/s) / derece */
  float wmax;      /* dış çevrim çıkış sınırı, derece/s */
  float kpi;       /* iç çevrim: binde / (derece/s) */
  float kii;       /* iç çevrim: binde / derece  (= binde/(derece/s) * s) */

  int   oto;       /* 1: açılışta (ve kalibrasyon sonrası) kontrol kendiliğinden başlar - PC'siz çalışma */
} CtrlParams;

typedef struct {
  CtrlState state;
  CtrlError hata;
  float aci;        /* filtrelenmiş açı, derece */
  float aci_ivme;   /* yalnız ivmeölçerden açı */
  float hiz;        /* gyro açısal hız, derece/s */
  float aci_pot;    /* pot açısı (tahtaya göre) */
  float taban;      /* tahmini taban eğimi = aci - aci_pot */
  float p, i, d;    /* PID terimleri, binde (kaskadda p, i iç çevrimin) */
  float wref;       /* kaskad: dış çevrimin istediği açısal hız, derece/s */
  int   u;          /* motora giden komut, binde */
  int   esik_sonuc; /* son eşik ölçümü, binde (0 = yok) */
  uint8_t uc;       /* ÇALIŞ'ta uç durağı: 0 yok, 1 ON_SW'ye dayalı, 2 ARKA_SW'ye dayalı */
  uint8_t pot_hata_tur;    /* son hata 8'in nedeni: 1 aralık dışı (±50°), 2 motor dönerken pot değişmedi */
  float   pot_hata_deger;  /* tur 1: o anki pot açısı; tur 2: pencere boyunca pot değişimi (derece) */
  uint32_t imu_kayip;
  uint32_t imu_hata_sayisi; /* I2C hata geri çağrısı sayısı (açılıştan beri) */
  uint32_t imu_kurtarma;    /* başarılı veriyolu kurtarma sayısı */
  uint16_t hata_sayac[H_SAYISI]; /* her hata kodunun açılıştan beri kaç kez oluştuğu */
  uint32_t son_hata_tick;   /* son hatanın zamanı (ms, açılıştan beri) */
  uint32_t tick;
} CtrlStatus;

extern volatile CtrlParams prm;
extern const CtrlParams prm_varsayilan;
extern volatile CtrlStatus st;

void Control_Init(volatile uint16_t *pot_buf, int pot_len, int imu_ok);
void Control_Tick(void);              /* TIM2 kesmesinden, 1 kHz */

/* Ana döngüden çağrılan komutlar */
int  Control_Start(void);             /* HAZIR -> CALIS */
void Control_Stop(void);              /* -> HAZIR */
int  Control_Threshold(int yon);      /* +1 / -1, HAZIR -> ESIK */
int  Control_Manual(int duty, uint32_t ms);
void Control_ClearError(void);        /* HATA -> KALIB */

const char *Control_StateName(CtrlState s);

#endif
