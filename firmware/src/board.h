/* Pin map: matches fm_radio.kicad_sch REV A */
#ifndef BOARD_H
#define BOARD_H
#include "stm32g0xx_hal.h"

#define VBAT_SENSE_PIN   GPIO_PIN_0   /* PA0  ADC_IN0, VBAT/2            */
#define HP_DET_PIN       GPIO_PIN_3   /* PA3  high = headphones plugged  */
#define AMP_SD_PIN       GPIO_PIN_4   /* PA4  high = speaker amp enabled */
#define ENC_TUNE_SW_PIN  GPIO_PIN_5   /* PA5  active low                 */
#define ENC_TUNE_A_PIN   GPIO_PIN_6   /* PA6                             */
#define ENC_TUNE_B_PIN   GPIO_PIN_7   /* PA7                             */
#define SI_RST_PIN       GPIO_PIN_0   /* PB0  Si4732 reset, active low   */
#define SI_INT_PIN       GPIO_PIN_1   /* PB1  Si4732 GPO2/INT            */
#define ENC_VOL_A_PIN    GPIO_PIN_3   /* PB3                             */
#define ENC_VOL_B_PIN    GPIO_PIN_4   /* PB4                             */
#define ENC_VOL_SW_PIN   GPIO_PIN_5   /* PB5  active low                 */
/* I2C1: PB6 SCL, PB7 SDA -> Si4732.   I2C2: PB10 SCL, PB11 SDA -> OLED. */

extern I2C_HandleTypeDef hi2c1, hi2c2;
extern ADC_HandleTypeDef hadc1;

void board_init(void);
uint16_t board_battery_mv(void);
static inline int  board_headphones(void) { return HAL_GPIO_ReadPin(GPIOA, HP_DET_PIN) == GPIO_PIN_SET; }
static inline void board_amp(int on)      { HAL_GPIO_WritePin(GPIOA, AMP_SD_PIN, on ? GPIO_PIN_SET : GPIO_PIN_RESET); }
#endif
