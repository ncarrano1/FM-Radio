#include "board.h"
#include "input.h"

I2C_HandleTypeDef hi2c1, hi2c2;
ADC_HandleTypeDef hadc1;

void SysTick_Handler(void) { HAL_IncTick(); input_tick_1ms(); }
void NMI_Handler(void) {}
void HardFault_Handler(void) { NVIC_SystemReset(); }
void SVC_Handler(void) {}
void PendSV_Handler(void) {}

static void i2c_init(I2C_HandleTypeDef *h, I2C_TypeDef *inst, uint32_t timing)
{
    h->Instance = inst;
    h->Init.Timing = timing;
    h->Init.AddressingMode = I2C_ADDRESSINGMODE_7BIT;
    h->Init.DualAddressMode = I2C_DUALADDRESS_DISABLE;
    h->Init.GeneralCallMode = I2C_GENERALCALL_DISABLE;
    h->Init.NoStretchMode = I2C_NOSTRETCH_DISABLE;
    HAL_I2C_Init(h);
    HAL_I2CEx_ConfigAnalogFilter(h, I2C_ANALOGFILTER_ENABLE);
}

void board_init(void)
{
    GPIO_InitTypeDef g = {0};

    HAL_Init();                         /* HSI 16 MHz, no PLL, no MCU crystal */
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_I2C1_CLK_ENABLE();
    __HAL_RCC_I2C2_CLK_ENABLE();
    __HAL_RCC_ADC_CLK_ENABLE();

    /* outputs: amp off, Si4732 held in reset */
    HAL_GPIO_WritePin(GPIOA, AMP_SD_PIN, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOB, SI_RST_PIN, GPIO_PIN_RESET);
    g.Mode = GPIO_MODE_OUTPUT_PP; g.Pull = GPIO_NOPULL; g.Speed = GPIO_SPEED_FREQ_LOW;
    g.Pin = AMP_SD_PIN; HAL_GPIO_Init(GPIOA, &g);
    g.Pin = SI_RST_PIN; HAL_GPIO_Init(GPIOB, &g);

    /* inputs */
    g.Mode = GPIO_MODE_INPUT; g.Pull = GPIO_NOPULL;
    g.Pin = HP_DET_PIN | ENC_TUNE_A_PIN | ENC_TUNE_B_PIN; HAL_GPIO_Init(GPIOA, &g);
    g.Pin = ENC_VOL_A_PIN | ENC_VOL_B_PIN;                HAL_GPIO_Init(GPIOB, &g);
    g.Pull = GPIO_PULLUP;
    g.Pin = ENC_TUNE_SW_PIN; HAL_GPIO_Init(GPIOA, &g);
    g.Pin = ENC_VOL_SW_PIN;  HAL_GPIO_Init(GPIOB, &g);

    /* battery sense */
    g.Mode = GPIO_MODE_ANALOG; g.Pull = GPIO_NOPULL; g.Pin = VBAT_SENSE_PIN; HAL_GPIO_Init(GPIOA, &g);

    /* I2C pins, open drain (external pull-ups) */
    g.Mode = GPIO_MODE_AF_OD; g.Pull = GPIO_NOPULL; g.Speed = GPIO_SPEED_FREQ_LOW; g.Alternate = GPIO_AF6_I2C1;
    g.Pin = GPIO_PIN_6 | GPIO_PIN_7; HAL_GPIO_Init(GPIOB, &g);
    g.Alternate = GPIO_AF6_I2C2;
    g.Pin = GPIO_PIN_10 | GPIO_PIN_11; HAL_GPIO_Init(GPIOB, &g);

    i2c_init(&hi2c1, I2C1, 0x00303D5B);   /* 100 kHz at 16 MHz: Si4732 (slow edges, away from FM) */
    i2c_init(&hi2c2, I2C2, 0x0010061A);   /* 400 kHz at 16 MHz: OLED */

    hadc1.Instance = ADC1;
    hadc1.Init.ClockPrescaler = ADC_CLOCK_SYNC_PCLK_DIV4;
    hadc1.Init.Resolution = ADC_RESOLUTION_12B;
    hadc1.Init.DataAlign = ADC_DATAALIGN_RIGHT;
    hadc1.Init.ScanConvMode = ADC_SCAN_DISABLE;
    hadc1.Init.EOCSelection = ADC_EOC_SINGLE_CONV;
    hadc1.Init.ContinuousConvMode = DISABLE;
    hadc1.Init.NbrOfConversion = 1;
    hadc1.Init.ExternalTrigConv = ADC_SOFTWARE_START;
    hadc1.Init.ExternalTrigConvEdge = ADC_EXTERNALTRIGCONVEDGE_NONE;
    hadc1.Init.Overrun = ADC_OVR_DATA_OVERWRITTEN;
    hadc1.Init.SamplingTimeCommon1 = ADC_SAMPLETIME_160CYCLES_5;
    hadc1.Init.SamplingTimeCommon2 = ADC_SAMPLETIME_160CYCLES_5;
    hadc1.Init.TriggerFrequencyMode = ADC_TRIGGER_FREQ_LOW;
    HAL_ADC_Init(&hadc1);
    HAL_ADCEx_Calibration_Start(&hadc1);
}

static uint32_t adc_read(uint32_t channel)
{
    ADC_ChannelConfTypeDef c = {0};
    uint32_t v = 0;
    c.Channel = channel; c.Rank = ADC_REGULAR_RANK_1; c.SamplingTime = ADC_SAMPLINGTIME_COMMON_1;
    HAL_ADC_ConfigChannel(&hadc1, &c);
    HAL_ADC_Start(&hadc1);
    if (HAL_ADC_PollForConversion(&hadc1, 10) == HAL_OK) v = HAL_ADC_GetValue(&hadc1);
    HAL_ADC_Stop(&hadc1);
    return v;
}

/* Battery voltage in mV. VDDA is measured from the internal reference first, because the
   3.3 V rail follows the battery down once the LDO drops out. Divider R2/R3 is 1:2. */
uint16_t board_battery_mv(void)
{
    uint32_t vref = adc_read(ADC_CHANNEL_VREFINT);
    uint32_t raw  = adc_read(ADC_CHANNEL_0);
    uint32_t vdda;
    if (vref == 0) return 0;
    vdda = __HAL_ADC_CALC_VREFANALOG_VOLTAGE(vref, ADC_RESOLUTION_12B);
    return (uint16_t)(2u * raw * vdda / 4095u);
}
