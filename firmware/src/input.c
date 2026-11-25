/* EC11 encoders and push switches, sampled at 1 kHz from SysTick.
   The EC11E15244B2 gives 15 pulses and 30 detents per turn, so one detent is 2 quadrature edges. */
#include "board.h"
#include "input.h"

typedef struct { uint8_t state; int8_t edges; volatile int16_t steps;
                 uint8_t sw_cnt, sw_down; uint16_t held; uint8_t long_sent; volatile uint8_t event; } enc_t;
static enc_t enc[2];
static const int8_t qdec[16] = { 0,-1,1,0, 1,0,0,-1, -1,0,0,1, 0,1,-1,0 };

static void enc_update(enc_t *e, int a, int b, int sw)
{
    uint8_t s = (uint8_t)((a << 1) | b);
    e->edges += qdec[(e->state << 2) | s];
    e->state = s;
    if (e->edges >= 2)  { e->edges -= 2; e->steps++; }
    if (e->edges <= -2) { e->edges += 2; e->steps--; }
    if (a && b) e->edges = 0;                 /* resynchronise at rest position */

    /* 20 ms debounce */
    if (sw != e->sw_down) { if (++e->sw_cnt >= 20) { e->sw_down = (uint8_t)sw; e->sw_cnt = 0;
                                if (!sw) { if (!e->long_sent) e->event = BTN_SHORT; e->held = 0; e->long_sent = 0; } } }
    else e->sw_cnt = 0;
    if (e->sw_down && !e->long_sent && ++e->held >= 600) { e->long_sent = 1; e->event = BTN_LONG; }
}

void input_tick_1ms(void)
{
    uint32_t a = GPIOA->IDR, b = GPIOB->IDR;
    enc_update(&enc[ENC_TUNE], !!(a & ENC_TUNE_A_PIN), !!(a & ENC_TUNE_B_PIN), !(a & ENC_TUNE_SW_PIN));
    enc_update(&enc[ENC_VOL],  !!(b & ENC_VOL_A_PIN),  !!(b & ENC_VOL_B_PIN),  !(b & ENC_VOL_SW_PIN));
}

int input_enc_steps(int which)
{
    int n;
    __disable_irq(); n = enc[which].steps; enc[which].steps = 0; __enable_irq();
    return n;
}

int input_button(int which)
{
    int e;
    __disable_irq(); e = enc[which].event; enc[which].event = BTN_NONE; __enable_irq();
    return e;
}
