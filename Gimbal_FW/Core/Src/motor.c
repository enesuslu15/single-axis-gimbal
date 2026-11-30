/* TB6612FNG A kanalı sürücüsü */
#include "motor.h"

static TIM_HandleTypeDef *s_htim;
static int s_duty;

void Motor_Init(TIM_HandleTypeDef *htim)
{
  s_htim = htim;
  Motor_Stop();
  __HAL_TIM_SET_COMPARE(s_htim, TIM_CHANNEL_1, 0);
  HAL_TIM_PWM_Start(s_htim, TIM_CHANNEL_1);   /* TIM1 için MOE'yi de açar */
}

void Motor_Stop(void)
{
  if (s_htim) __HAL_TIM_SET_COMPARE(s_htim, TIM_CHANNEL_1, 0);
  HAL_GPIO_WritePin(MOT_AIN1_GPIO_Port, MOT_AIN1_Pin, GPIO_PIN_RESET);
  HAL_GPIO_WritePin(MOT_AIN2_GPIO_Port, MOT_AIN2_Pin, GPIO_PIN_RESET);
  HAL_GPIO_WritePin(MOT_STBY_GPIO_Port, MOT_STBY_Pin, GPIO_PIN_RESET);
  s_duty = 0;
}

void Motor_Set(int duty_permil)
{
  if (duty_permil >  1000) duty_permil =  1000;
  if (duty_permil < -1000) duty_permil = -1000;
  if (duty_permil == 0) { Motor_Stop(); return; }

  uint32_t mag = (uint32_t)(duty_permil > 0 ? duty_permil : -duty_permil);
  uint32_t ccr = mag * (MOTOR_PWM_MAX + 1u) / 1000u;

  /* Önce yön, sonra sürücüyü aç, en son PWM */
  HAL_GPIO_WritePin(MOT_AIN1_GPIO_Port, MOT_AIN1_Pin, duty_permil > 0 ? GPIO_PIN_SET : GPIO_PIN_RESET);
  HAL_GPIO_WritePin(MOT_AIN2_GPIO_Port, MOT_AIN2_Pin, duty_permil > 0 ? GPIO_PIN_RESET : GPIO_PIN_SET);
  HAL_GPIO_WritePin(MOT_STBY_GPIO_Port, MOT_STBY_Pin, GPIO_PIN_SET);
  __HAL_TIM_SET_COMPARE(s_htim, TIM_CHANNEL_1, ccr);
  s_duty = duty_permil;
}

int Motor_GetDuty(void) { return s_duty; }
