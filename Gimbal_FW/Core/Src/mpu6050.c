/* MPU6050 sürücüsü — I2C1 + DMA */
#include "mpu6050.h"
#include "i2c.h"

#define REG_SMPLRT_DIV    0x19
#define REG_CONFIG        0x1A
#define REG_GYRO_CONFIG   0x1B
#define REG_ACCEL_CONFIG  0x1C
#define REG_ACCEL_CONFIG2 0x1D   /* yalnız MPU6500 */
#define REG_ACCEL_XOUT_H  0x3B
#define REG_PWR_MGMT_1    0x6B
#define REG_WHO_AM_I      0x75

static I2C_HandleTypeDef *s_hi2c;
static uint8_t s_buf[14];
static volatile uint8_t s_ready;
static volatile uint8_t s_err;

/* STM32F1 errata: bir slave SDA'yı 0'da tutarsa I2C çevre birimi BUSY'de kalır.
 * Çözüm: SCL'yi elle 9 kez tıklatıp STOP üretmek, sonra I2C'yi yeniden başlatmak. */
static void bus_recover(void)
{
  GPIO_InitTypeDef g = {0};
  HAL_I2C_DeInit(s_hi2c);

  __HAL_RCC_GPIOB_CLK_ENABLE();
  g.Pin = GPIO_PIN_6 | GPIO_PIN_7;           /* SCL | SDA */
  g.Mode = GPIO_MODE_OUTPUT_OD;
  g.Pull = GPIO_NOPULL;
  g.Speed = GPIO_SPEED_FREQ_HIGH;
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);
  HAL_GPIO_Init(GPIOB, &g);

  for (int i = 0; i < 9; i++) {
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_6, GPIO_PIN_RESET); HAL_Delay(1);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_6, GPIO_PIN_SET);   HAL_Delay(1);
  }
  /* STOP: SCL=1 iken SDA 0 -> 1 */
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_7, GPIO_PIN_RESET); HAL_Delay(1);
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_7, GPIO_PIN_SET);   HAL_Delay(1);

  /* Çevre birimini yazılımla sıfırla ve yeniden kur */
  __HAL_RCC_I2C1_FORCE_RESET();
  __HAL_RCC_I2C1_RELEASE_RESET();
  HAL_I2C_Init(s_hi2c);                      /* MSP init pinleri tekrar AF_OD yapar */
}

static HAL_StatusTypeDef wr(uint8_t reg, uint8_t val)
{
  return HAL_I2C_Mem_Write(s_hi2c, MPU_ADDR, reg, I2C_MEMADD_SIZE_8BIT, &val, 1, 10);
}

HAL_StatusTypeDef MPU_Init(I2C_HandleTypeDef *hi2c, uint8_t *who)
{
  s_hi2c = hi2c;
  *who = 0;

  if (HAL_I2C_IsDeviceReady(s_hi2c, MPU_ADDR, 3, 10) != HAL_OK) {
    bus_recover();
    if (HAL_I2C_IsDeviceReady(s_hi2c, MPU_ADDR, 3, 10) != HAL_OK) return HAL_ERROR;
  }

  if (HAL_I2C_Mem_Read(s_hi2c, MPU_ADDR, REG_WHO_AM_I, I2C_MEMADD_SIZE_8BIT, who, 1, 10) != HAL_OK)
    return HAL_ERROR;

  if (wr(REG_PWR_MGMT_1, 0x80) != HAL_OK) return HAL_ERROR;  /* cihaz reset */
  HAL_Delay(100);
  if (wr(REG_PWR_MGMT_1, 0x01) != HAL_OK) return HAL_ERROR;  /* uyan, saat = X gyro PLL */
  HAL_Delay(10);
  if (wr(REG_CONFIG,       0x03) != HAL_OK) return HAL_ERROR;  /* DLPF ~44 Hz */
  if (wr(REG_SMPLRT_DIV,   0x00) != HAL_OK) return HAL_ERROR;  /* 1 kHz örnekleme */
  if (wr(REG_GYRO_CONFIG,  0x08) != HAL_OK) return HAL_ERROR;  /* ±500 °/s */
  if (wr(REG_ACCEL_CONFIG, 0x00) != HAL_OK) return HAL_ERROR;  /* ±2 g */
  /* Bu kartta WHO_AM_I = 0x70 (MPU6500 uyumlu). MPU6500'de ivme filtresi CONFIG'ten değil
     ACCEL_CONFIG2'den (0x1D) ayarlanır; ayarlanmazsa ~460 Hz bant genişliği kalır. */
  if (*who == 0x70) {
    if (wr(REG_ACCEL_CONFIG2, 0x03) != HAL_OK) return HAL_ERROR; /* ivme DLPF ~44,8 Hz */
  }
  return HAL_OK;
}

HAL_StatusTypeDef MPU_Recover(void)
{
  uint8_t who;
  bus_recover();                     /* DMA dahil I2C'yi sıfırlar, SCL tıklatıp STOP üretir */
  s_ready = 0;
  s_err = 0;
  return MPU_Init(s_hi2c, &who);
}

HAL_StatusTypeDef MPU_StartReadDMA(void)
{
  s_ready = 0;
  s_err = 0;
  return HAL_I2C_Mem_Read_DMA(s_hi2c, MPU_ADDR, REG_ACCEL_XOUT_H, I2C_MEMADD_SIZE_8BIT, s_buf, sizeof s_buf);
}

int MPU_DataReady(void) { return s_ready; }
int MPU_Error(void)     { return s_err; }

void MPU_GetRaw(Mpu6050Raw *o)
{
  o->ax   = (int16_t)((s_buf[0]  << 8) | s_buf[1]);
  o->ay   = (int16_t)((s_buf[2]  << 8) | s_buf[3]);
  o->az   = (int16_t)((s_buf[4]  << 8) | s_buf[5]);
  o->temp = (int16_t)((s_buf[6]  << 8) | s_buf[7]);
  o->gx   = (int16_t)((s_buf[8]  << 8) | s_buf[9]);
  o->gy   = (int16_t)((s_buf[10] << 8) | s_buf[11]);
  o->gz   = (int16_t)((s_buf[12] << 8) | s_buf[13]);
}

void HAL_I2C_MemRxCpltCallback(I2C_HandleTypeDef *hi2c)
{
  if (hi2c == s_hi2c) s_ready = 1;
}

void HAL_I2C_ErrorCallback(I2C_HandleTypeDef *hi2c)
{
  if (hi2c == s_hi2c) s_err = 1;
}
