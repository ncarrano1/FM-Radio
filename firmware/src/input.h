#ifndef INPUT_H
#define INPUT_H
#include <stdint.h>
enum { ENC_TUNE = 0, ENC_VOL = 1 };
enum { BTN_NONE = 0, BTN_SHORT, BTN_LONG };
void input_tick_1ms(void);          /* called from SysTick */
int  input_enc_steps(int which);    /* detents turned since the last call (+ = clockwise) */
int  input_button(int which);       /* BTN_SHORT on release, BTN_LONG once after 600 ms held */
#endif
