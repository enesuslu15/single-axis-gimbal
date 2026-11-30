/* MPU6050 sürücüsü — I2C1 + DMA
 * Adres 0x68 (AD0 = GND). Ham değerler büyük-endian 14 bayt (0x3B..0x48).
 */
#ifndef MPU6050_H
#define MPU6050_H

#include "main.h"

#define MPU_ADDR          (0x68 << 1)   /* HAL 8-bit adres ister */

/* Ölçek: ACCEL ±2 g -> 16384 LSB/g,  GYRO ±500 °/s -> 65.5 LSB/(°/s) */
#define MPU_ACC_LSB_PER_G     16384.0f
#define MPU_GYRO_LSB_PER_DPS  65.5f

typedef struct {
  int16_t ax, ay, az;
  int16_t temp;
  int16_t gx, gy, gz;
} Mpu6050Raw;

/* Veriyolunu kurtarır (STM32F1 I2C BUSY takılması için), MPU'yu uyandırıp ayarlar.
 * who: WHO_AM_I değeri (gerçek MPU6050 = 0x68). */
HAL_StatusTypeDef MPU_Init(I2C_HandleTypeDef *hi2c, uint8_t *who);

/* Kilitlenen veriyolunu kurtarır ve MPU'yu yeniden ayarlar (kesme dışından çağır). */
HAL_StatusTypeDef MPU_Recover(void);

/* 14 baytlık okumayı DMA ile başlatır; bitince MPU_DataReady() 1 döner. */
HAL_StatusTypeDef MPU_StartReadDMA(void);
int  MPU_DataReady(void);
int  MPU_Error(void);
void MPU_GetRaw(Mpu6050Raw *out);

#endif
