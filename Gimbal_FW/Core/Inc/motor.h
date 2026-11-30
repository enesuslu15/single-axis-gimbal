/* TB6612FNG A kanalı sürücüsü
 * PWMA = PA8 (TIM1_CH1, 20 kHz, ARR = 3599), AIN1 = PB12, AIN2 = PB13, STBY = PB14
 */
#ifndef MOTOR_H
#define MOTOR_H

#include "main.h"

#define MOTOR_PWM_MAX  3599u   /* TIM1 ARR */

void Motor_Init(TIM_HandleTypeDef *htim);

/* duty_permil: -1000..+1000 (binde). İşaret yönü belirler:
 *  + : AIN1 = 1, AIN2 = 0
 *  - : AIN1 = 0, AIN2 = 1
 * Hangi işaretin platformu hangi yöne çevirdiği testte belirlenecek. */
void Motor_Set(int duty_permil);

/* Sürücüyü kapatır: PWM = 0, AIN1 = AIN2 = 0, STBY = 0 (motor serbest) */
void Motor_Stop(void);

int Motor_GetDuty(void);

#endif
