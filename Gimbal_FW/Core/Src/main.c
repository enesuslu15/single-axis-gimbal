/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Main program body
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2026 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"
#include "adc.h"
#include "dma.h"
#include "i2c.h"
#include "iwdg.h"
#include "tim.h"
#include "usart.h"
#include "gpio.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <stdlib.h>
#include "mpu6050.h"
#include "motor.h"
#include "control.h"
#include "params.h"
/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */

/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/

/* USER CODE BEGIN PV */
/* Pot: ADC1 sürekli dönüşüm, DMA dairesel moda bu tampona yazar */
#define POT_BUF_LEN 32
static volatile uint16_t pot_buf[POT_BUF_LEN];

/* UART komut alıcısı: DMA1 Kanal 5 dairesel modda rx_halka'ya yazar (halka tampon).
   İşlemci ne kadar meşgul olursa olsun bayt kaybolmaz; ana döngü DMA'nın yazma konumunu
   takip ederek yeni baytları okur. IDLE kesmesi "satır bitti, bak" işareti verir. */
#define RX_HALKA 256
static uint8_t  rx_halka[RX_HALKA];
static uint16_t rx_oku;               /* ana döngünün okuduğu konum */
static volatile uint8_t rx_idle;      /* IDLE / yarı / tam olayı geldi */
static char     rx_satir[32];
static uint8_t  rx_satir_n;
static uint32_t rx_tasma;             /* UART hata (overrun vb.) sayısı */

/* UART gönderme: printf baytları tx_halka'ya yazar, DMA1 Kanal 4 arka planda gönderir.
   Ana döngü yazarken beklemez (eskiden her cevapta ~20 ms bloklanıyordu, bkz. günlük madde 32). */
#define TX_HALKA 1024
static uint8_t  tx_halka[TX_HALKA];
static volatile uint16_t tx_yaz;      /* yalnız ana döngü değiştirir */
static volatile uint16_t tx_oku;      /* yalnız DMA bitti kesmesi değiştirir */
static volatile uint16_t tx_giden;    /* şu an DMA'daki bayt sayısı */
static volatile uint8_t  tx_mesgul;
static uint32_t tx_kayip;             /* tampon dolu olduğu için atılan bayt */

#define MANUEL_MAX_BINDE  600     /* f/r komutu en fazla %60 */
#define MANUEL_SURE_MS    2000

/* Telemetri: 0 kapalı, 1 okunur (20 Hz), 2 kısa CSV (100 Hz, PC kaydedici için) */
static int telemetri = 1;
/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
/* USER CODE BEGIN PFP */

/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
/* Tampondaki bir sonraki bitişik parçayı DMA ile gönder (kesmeler kapalıyken ya da kesmeden çağır) */
static void tx_baslat(void)
{
  if (tx_mesgul || tx_oku == tx_yaz) return;
  uint16_t n = (tx_yaz > tx_oku) ? (tx_yaz - tx_oku) : (TX_HALKA - tx_oku);
  tx_giden = n;
  tx_mesgul = 1;
  if (HAL_UART_Transmit_DMA(&huart1, &tx_halka[tx_oku], n) != HAL_OK) tx_mesgul = 0;
}

void HAL_UART_TxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart != &huart1) return;
  tx_oku = (tx_oku + tx_giden) % TX_HALKA;
  tx_mesgul = 0;
  tx_baslat();
}

/* printf -> tx_halka (newlib syscalls.c içindeki _write'ı ezer). Tampon doluysa bayt atılır, beklenmez. */
int _write(int file, char *ptr, int len)
{
  (void)file;
  for (int k = 0; k < len; k++) {
    uint16_t sonraki = (tx_yaz + 1) % TX_HALKA;
    if (sonraki == tx_oku) { tx_kayip += (uint32_t)(len - k); break; }
    tx_halka[tx_yaz] = (uint8_t)ptr[k];
    tx_yaz = sonraki;
  }
  __disable_irq();
  tx_baslat();
  __enable_irq();
  return len;
}

static void rx_baslat(void)
{
  rx_oku = 0;
  HAL_UARTEx_ReceiveToIdle_DMA(&huart1, rx_halka, RX_HALKA);
}

/* IDLE, DMA yarı ve tam olaylarında çağrılır (kesme içinde: sadece işaret koy) */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
  (void)Size;
  if (huart == &huart1) rx_idle = 1;
}

void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart)
{
  if (huart == &huart1) { rx_tasma++; HAL_UART_AbortReceive(&huart1); rx_baslat(); }
}

static void komut_isle(char *cmd);

/* Halka tamponda DMA'nın yazdığı yeni baytları satırlara ayır */
static void rx_isle(void)
{
  uint16_t yaz = RX_HALKA - (uint16_t)__HAL_DMA_GET_COUNTER(huart1.hdmarx);
  if (yaz >= RX_HALKA) yaz = 0;
  rx_idle = 0;
  while (rx_oku != yaz) {
    char c = (char)rx_halka[rx_oku];
    rx_oku = (rx_oku + 1) % RX_HALKA;
    if (c == '\r' || c == '\n') {
      if (rx_satir_n > 0) { rx_satir[rx_satir_n] = 0; rx_satir_n = 0; komut_isle(rx_satir); }
    } else if (rx_satir_n < sizeof(rx_satir) - 1) {
      rx_satir[rx_satir_n++] = c;
    }
  }
}

/* TIM2: 1 kHz kontrol döngüsü */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
  if (htim == &htim2) Control_Tick();
}

/* float'ı printf'siz yazmak için: x * olcek -> en yakın tamsayı */
static int fx(float x, float olcek) { float y = x * olcek; return (int)(y >= 0 ? y + 0.5f : y - 0.5f); }

/* Küçük ondalık sayı okuyucu ("-12.5" gibi). strtof ~15 KB yer kaplıyor, bu birkaç yüz bayt. */
static float sayi_oku(const char *s)
{
  float isaret = 1.0f, deger = 0.0f, bolen = 1.0f;
  int ondalik = 0;
  while (*s == ' ') s++;
  if (*s == '-') { isaret = -1.0f; s++; } else if (*s == '+') { s++; }
  for (; *s; s++) {
    if (*s >= '0' && *s <= '9') {
      deger = deger * 10.0f + (float)(*s - '0');
      if (ondalik) bolen *= 10.0f;
    } else if ((*s == '.' || *s == ',') && !ondalik) {
      ondalik = 1;
    } else {
      break;
    }
  }
  return isaret * deger / bolen;
}

static void parametreleri_yaz(void)
{
  printf(">> kp=%d ki=%d kd=%d (x100)  ref=%d db=%d is=%d (x100 der)  alpha=%d (x1000)  dp=%d dn=%d um=%d (binde)  sinir=%d der\r\n",
         fx(prm.kp, 100), fx(prm.ki, 100), fx(prm.kd, 100),
         fx(prm.ref, 100), fx(prm.db, 100), fx(prm.i_sep, 100), fx(prm.alpha, 1000),
         prm.dead_pos, prm.dead_neg, prm.u_max, fx(prm.aci_sinir, 1));
  printf(">> mod=%d (0 tekli, 1 kaskad)  kpo=%d wm=%d kpi=%d kii=%d (x100)  oto=%d\r\n",
         prm.mod, fx(prm.kpo, 100), fx(prm.wmax, 100), fx(prm.kpi, 100), fx(prm.kii, 100), prm.oto);
}

/* Ayar komutlarının kısa yankısı: ">> kpo=850" (değer x100). Tam liste için 'p'. */
static void ayar_yaz(const char *cmd, float v)
{
  char ad[8];
  int n = 0;
  while (cmd[n] && cmd[n] != ' ' && n < (int)sizeof(ad) - 1) { ad[n] = cmd[n]; n++; }
  ad[n] = 0;
  printf(">> %s=%d\r\n", ad, fx(v, 100));
}

static uint32_t komut_sayisi;   /* işlenen komut satırı sayısı ('h' ile görülür) */

static void komut_isle(char *cmd)
{
  komut_sayisi++;
  char *arg = strchr(cmd, ' ');
  float v = arg ? sayi_oku(arg + 1) : 0.0f;

  if (!strcmp(cmd, "s")) {
    Control_Stop(); printf(">> DUR\r\n");
  } else if (!strcmp(cmd, "go")) {
    printf(Control_Start() ? ">> CALIS (PID basladi)\r\n" : ">> RED: once HAZIR olmali (durum=%s)\r\n",
           Control_StateName(st.state));
  } else if (!strcmp(cmd, "clr")) {
    Control_ClearError(); printf(">> hata silindi, yeniden kalibrasyon (platformu oynatma)\r\n");
  } else if (!strcmp(cmd, "e+") || !strcmp(cmd, "e-")) {
    int yon = (cmd[1] == '+') ? 1 : -1;
    printf(Control_Threshold(yon) ? ">> ESIK olcumu basladi (%c)\r\n" : ">> RED: once HAZIR olmali\r\n", cmd[1]);
  } else if ((cmd[0] == 'f' || cmd[0] == 'r') && cmd[1] >= '0' && cmd[1] <= '9') {
    int binde = atoi(&cmd[1]) * 10;
    if (binde > MANUEL_MAX_BINDE) printf(">> RED: en fazla %%%d\r\n", MANUEL_MAX_BINDE / 10);
    else printf(Control_Manual(cmd[0] == 'f' ? binde : -binde, MANUEL_SURE_MS) ? ">> MANUEL %s\r\n" : ">> RED: once HAZIR olmali\r\n", cmd);
  } else if (!strncmp(cmd, "kp ", 3)) { prm.kp = v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "ki ", 3)) { prm.ki = v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "kd ", 3)) { prm.kd = v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "ref ", 4)) {
    /* Ref yere göre; platform switch'e ulaşırsa uç durağında bekler (hata değil), bu yüzden ±35° güvenli */
    /* ±45: tahta/sensör ofseti (~7°) yüzünden uzak switch yere göre ~44°'de; ikisine de ulaşılabilsin */
    if (fabsf(v) > 45.0f) printf(">> RED: |ref| <= 45\r\n"); else { prm.ref = v; ayar_yaz(cmd, v); }
  } else if (!strncmp(cmd, "db ", 3)) { prm.db = v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "is ", 3)) { prm.i_sep = v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "al ", 3)) {
    if (v < 0.9f || v >= 1.0f) printf(">> RED: 0.9 <= alpha < 1\r\n"); else { prm.alpha = v; ayar_yaz(cmd, v); }
  } else if (!strncmp(cmd, "dp ", 3)) { prm.dead_pos = (int)v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "dn ", 3)) { prm.dead_neg = (int)v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "um ", 3)) {
    if (v < 0 || v > 800) printf(">> RED: 0..800\r\n"); else { prm.u_max = (int)v; ayar_yaz(cmd, v); }
  } else if (!strncmp(cmd, "oto ", 4)) {
    if (v != 0.0f && v != 1.0f) printf(">> RED: oto 0 ya da 1\r\n");
    else { prm.oto = (int)v; ayar_yaz(cmd, v); }
  } else if (!strncmp(cmd, "as ", 3)) {
    /* Yazılım açı sınırı: switch'lerin (±36,8°) ötesinde, pot arıza sınırının (±50°) içinde olmalı */
    if (v < 37.0f || v > 48.0f) printf(">> RED: 37..48 derece (switch 36,8 ile pot ariza siniri 50 arasi)\r\n");
    else { prm.aci_sinir = v; ayar_yaz(cmd, v); }
  } else if (!strncmp(cmd, "mod ", 4)) {
    /* Çalışırken yapı değiştirilmez: önce durdur */
    if (st.state == ST_CALIS) printf(">> RED: once 's' ile durdur\r\n");
    else if (v != 0.0f && v != 1.0f) printf(">> RED: mod 0 ya da 1\r\n");
    else { prm.mod = (int)v; ayar_yaz(cmd, v); }
  } else if (!strncmp(cmd, "kpo ", 4)) { prm.kpo = v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "kpi ", 4)) { prm.kpi = v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "kii ", 4)) { prm.kii = v; ayar_yaz(cmd, v);
  } else if (!strncmp(cmd, "wm ", 3)) {
    if (v <= 0 || v > 300) printf(">> RED: 0 < wm <= 300\r\n"); else { prm.wmax = v; ayar_yaz(cmd, v); }
  } else if (!strcmp(cmd, "kaydet")) {
    printf(">> Flash'a kayit: %s\r\n", Params_Sonuc(Params_Save()));
  } else if (!strcmp(cmd, "yukle")) {
    if (st.state == ST_CALIS) printf(">> RED: once 's' ile durdur\r\n");
    else { printf(">> Flash'tan yukleme: %s\r\n", Params_Sonuc(Params_Load())); parametreleri_yaz(); }
  } else if (!strcmp(cmd, "fabrika")) {
    /* RAM'deki değerleri varsayılana döndürür; Flash'taki kayıt durur ('sil' ile silinir) */
    if (st.state == ST_CALIS) printf(">> RED: once 's' ile durdur\r\n");
    else { Params_Defaults(); printf(">> varsayilan degerler yuklendi (Flash'a yazilmadi)\r\n"); parametreleri_yaz(); }
  } else if (!strcmp(cmd, "sil")) {
    printf(">> Flash kaydi silme: %s\r\n", Params_Sonuc(Params_Erase()));
  } else if (!strcmp(cmd, "h")) {
    printf(">> durum=%s son hata=%d (%lu ms once)  sayaclar:", Control_StateName(st.state), st.hata,
           (unsigned long)(st.tick - st.son_hata_tick));
    for (int k = 1; k < H_SAYISI; k++) printf(" %d:%u", k, st.hata_sayac[k]);
    printf("  I2C hata=%lu kurtarma=%lu UART hata=%lu TX atilan=%lu komut=%lu\r\n",
           (unsigned long)st.imu_hata_sayisi, (unsigned long)st.imu_kurtarma, (unsigned long)rx_tasma,
           (unsigned long)tx_kayip, (unsigned long)komut_sayisi);
    if (st.pot_hata_tur)
      printf(">> son hata 8 nedeni: %s, deger=%d (x10 der)\r\n",
             st.pot_hata_tur == 1 ? "pot aralik disi (+-50)" : "motor donerken pot degismedi",
             fx(st.pot_hata_deger, 10));
  } else if (!strcmp(cmd, "bekci_test")) {
    /* Demo: programı kasıtlı kilitler; IWDG ~1 s içinde kartı yeniden başlatmalı */
    if (st.state == ST_CALIS) printf(">> RED: once 's' ile durdur\r\n");
    else {
      Motor_Stop();
      printf(">> program kilitleniyor, bekci 1 s icinde reset atmali...\r\n");
      HAL_Delay(20);
      __disable_irq();
      while (1) { }
    }
  } else if (!strcmp(cmd, "p")) { parametreleri_yaz();
  } else if (!strcmp(cmd, "t0")) { telemetri = 0;
  } else if (!strcmp(cmd, "t1")) { telemetri = 1;
  } else if (!strcmp(cmd, "t2")) {
    telemetri = 2;
    printf(">> CSV: ms,durum,hata,ref,aci,ivme,pot,hiz,wref,u,ie  (aci/hiz x10)\r\n");
  } else {
    printf(">> bilinmeyen komut: %s\r\n", cmd);
  }
}
/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */
  /* Vektör tablosunu Flash'a sabitle. BOOT0=1 iken bootloader "Go" ile başlatınca
     0x00000000 sistem belleğini gösterir ve SysTick kesmesi bizim koda gelmez. */
  SCB->VTOR = FLASH_BASE;
  __DSB();

  /* Neden yeniden başladık? (RCC_CSR bayrakları reset sonrası korunur, okuyup temizliyoruz) */
  int bekci_reset = (RCC->CSR & RCC_CSR_IWDGRSTF) != 0;
  int guc_reset   = (RCC->CSR & RCC_CSR_PORRSTF) != 0;
  RCC->CSR |= RCC_CSR_RMVF;

  /* USER CODE END 1 */

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_DMA_Init();
  MX_USART1_UART_Init();
  MX_ADC1_Init();
  MX_I2C1_Init();
  MX_TIM1_Init();
  MX_TIM2_Init();
  MX_IWDG_Init();
  /* USER CODE BEGIN 2 */
  printf("\r\nGimbal - Adim 7: kaskad PID, IWDG, UART DMA, Flash parametre\r\n");
  if (bekci_reset) printf(">> UYARI: BEKCI (IWDG) RESETI - program takilmisti!\r\n");
  else printf(">> baslangic: %s\r\n", guc_reset ? "guc acildi" : "reset tusu / yazilim");

  /* Parametreler: önce derleme varsayılanları, sonra Flash'ta geçerli kayıt varsa o */
  Params_Defaults();
  printf(">> Flash parametre: %s\r\n", Params_Sonuc(Params_Load()));

  /* ADC kendi kendini kalibre etsin, sonra DMA ile sürekli okuma başlasın */
  if (HAL_ADCEx_Calibration_Start(&hadc1) != HAL_OK) { printf("ADC kalibrasyon HATA\r\n"); }
  if (HAL_ADC_Start_DMA(&hadc1, (uint32_t *)pot_buf, POT_BUF_LEN) != HAL_OK) { printf("ADC DMA HATA\r\n"); }

  /* MPU: veriyolu kurtarma + WHO_AM_I + ayar */
  uint8_t who = 0;
  HAL_StatusTypeDef mpu_ok = MPU_Init(&hi2c1, &who);
  printf("MPU init %s, WHO_AM_I=0x%02X\r\n", mpu_ok == HAL_OK ? "OK" : "HATA", who);

  /* Motor: PWM başlar ama sürücü kapalı (STBY = 0) */
  Motor_Init(&htim1);
  HAL_Delay(50);                         /* pot tamponu dolsun */

  Control_Init(pot_buf, POT_BUF_LEN, mpu_ok == HAL_OK);
  HAL_TIM_Base_Start_IT(&htim2);         /* 1 kHz kontrol döngüsü başlar */
  rx_baslat();

  printf("Komutlar: go | s | clr | e+ e- | f<n> r<n> | kp ki kd ref db is al dp dn um <deger> | mod kpo wm kpi kii <deger>"
         " | kaydet yukle fabrika sil | h | p | t0 t1 t2\r\n");
  parametreleri_yaz();

  uint32_t son_yazi = 0, son_led = 0;
  uint32_t son_tick = st.tick;
  CtrlState onceki = ST_KALIB;
  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
    /* Bekçi: yalnız ana döngü VE 1 kHz kontrol kesmesi ikisi de çalışıyorsa besle.
       Kesme durursa (ör. TIM2 takıldı) ana döngü dönse bile 1 s sonra reset gelir. */
    if (st.tick != son_tick) {
      son_tick = st.tick;
      HAL_IWDG_Refresh(&hiwdg);
    }

    rx_isle();   /* DMA halka tamponundaki yeni komut baytları */

    /* IMU hatası: 200 ms'de bir veriyolunu kurtarmayı dene. Başarılıysa KALIB -> HAZIR'a döner;
       motor yeniden 'go' komutu gelene kadar çalışmaz. */
    static uint32_t son_kurtarma = 0;
    if (st.state == ST_HATA && st.hata == H_IMU && HAL_GetTick() - son_kurtarma >= 200) {
      son_kurtarma = HAL_GetTick();
      if (MPU_Recover() == HAL_OK) {
        st.imu_kurtarma++;
        printf(">> IMU veriyolu kurtarildi (%lu. kez), yeniden kalibrasyon\r\n", (unsigned long)st.imu_kurtarma);
        Control_ClearError();
      }
    }

    /* Uç durağı değişimini bildir (ÇALIŞ'ta switch artık hata değil) */
    static uint8_t onceki_uc = 0;
    uint8_t uc = (st.state == ST_CALIS) ? st.uc : 0;
    if (uc != onceki_uc) {
      if (uc) printf(">> UC DURAGI: %s switch'e dayandi, motor o yone itmiyor\r\n", uc == 1 ? "ON (uzak kenar)" : "ARKA (yakin kenar)");
      else    printf(">> UC DURAGI bitti: platform uctan ayrildi\r\n");
      onceki_uc = uc;
    }

    /* PC'siz çalışma (prm.oto):
       - kalibrasyon bitip HAZIR'a geçilince kontrol kendiliğinden başlar
         (yalnız KALIB -> HAZIR geçişinde; kullanıcı 's' ile durdurursa yeniden başlamaz)
       - kalibrasyonda hareket (hata 7) 2 s sonra kendiliğinden yeniden denenir */
    CtrlState simdi = st.state;
    if (prm.oto && onceki == ST_KALIB && simdi == ST_HAZIR) {
      if (Control_Start()) { printf(">> OTO: kontrol kendiliginden basladi\r\n"); simdi = st.state; }
    }
    static uint32_t kalib_hata_t = 0;
    if (prm.oto && simdi == ST_HATA && st.hata == H_KALIB) {
      if (kalib_hata_t == 0) kalib_hata_t = HAL_GetTick();
      else if (HAL_GetTick() - kalib_hata_t >= 2000) {
        kalib_hata_t = 0;
        printf(">> OTO: kalibrasyon yeniden deneniyor (platformu oynatmayin)\r\n");
        Control_ClearError();
        simdi = st.state;
      }
    } else {
      kalib_hata_t = 0;
    }

    /* Durum değişimlerini hemen bildir */
    if (simdi != onceki) {
      printf(">> DURUM %s -> %s", Control_StateName(onceki), Control_StateName(simdi));
      if (simdi == ST_HATA) printf("  HATA KODU=%d", st.hata);
      if (onceki == ST_ESIK) printf("  ESIK=%d binde", st.esik_sonuc);
      printf("\r\n");
      onceki = simdi;
    }

    /* Kısa CSV telemetri 100 Hz (≈60 bayt x 100 = 6 KB/s, 115200 baud'un yarısı) */
    if (telemetri == 2 && HAL_GetTick() - son_yazi >= 10) {
      son_yazi = HAL_GetTick();
      printf("D,%lu,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lu\r\n",
             (unsigned long)son_yazi, (int)st.state, (int)st.hata,
             fx(prm.ref, 10), fx(st.aci, 10), fx(st.aci_ivme, 10), fx(st.aci_pot, 10),
             fx(st.hiz, 10), fx(st.wref, 10), st.u, (unsigned long)st.imu_hata_sayisi);
    }

    /* Okunur telemetri 20 Hz: açılar 0,1 derece, hız 0,1 °/s, u binde */
    if (telemetri == 1 && HAL_GetTick() - son_yazi >= 50) {
      son_yazi = HAL_GetTick();
      printf("T %s h=%d ref=%d aci=%d ivme=%d pot=%d taban=%d hiz=%d wr=%d u=%d P=%d I=%d D=%d ie=%lu\r\n",
             Control_StateName(st.state), st.hata,
             fx(prm.ref, 10), fx(st.aci, 10), fx(st.aci_ivme, 10), fx(st.aci_pot, 10),
             fx(st.taban, 10), fx(st.hiz, 10), fx(st.wref, 10), st.u, fx(st.p, 1), fx(st.i, 1), fx(st.d, 1),
             (unsigned long)st.imu_hata_sayisi);
    }

    /* LED: HAZIR yavaş, CALIS hızlı, HATA sabit yanık */
    uint32_t per = (st.state == ST_CALIS) ? 100 : 500;
    if (st.state == ST_HATA) {
      HAL_GPIO_WritePin(LED_GPIO_Port, LED_Pin, GPIO_PIN_RESET);   /* aktif-düşük: yanık */
    } else if (HAL_GetTick() - son_led >= per) {
      son_led = HAL_GetTick();
      HAL_GPIO_TogglePin(LED_GPIO_Port, LED_Pin);
    }
  }
  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};
  RCC_PeriphCLKInitTypeDef PeriphClkInit = {0};

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_LSI|RCC_OSCILLATORTYPE_HSE;
  RCC_OscInitStruct.HSEState = RCC_HSE_ON;
  RCC_OscInitStruct.HSEPredivValue = RCC_HSE_PREDIV_DIV1;
  RCC_OscInitStruct.HSIState = RCC_HSI_ON;
  RCC_OscInitStruct.LSIState = RCC_LSI_ON;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  RCC_OscInitStruct.PLL.PLLMUL = RCC_PLL_MUL9;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_2) != HAL_OK)
  {
    Error_Handler();
  }
  PeriphClkInit.PeriphClockSelection = RCC_PERIPHCLK_ADC;
  PeriphClkInit.AdcClockSelection = RCC_ADCPCLK2_DIV6;
  if (HAL_RCCEx_PeriphCLKConfig(&PeriphClkInit) != HAL_OK)
  {
    Error_Handler();
  }
}

/* USER CODE BEGIN 4 */

/* USER CODE END 4 */

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}
#ifdef USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */
