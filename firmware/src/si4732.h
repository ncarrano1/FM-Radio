/* Si4732-A10 FM receiver driver (I2C). Command set per Skyworks AN332; the tune, seek,
   signal-quality and RDS group handling follow the logic of the PU2CLR SI4735 Arduino library. */
#ifndef SI4732_H
#define SI4732_H
#include <stdint.h>

typedef struct { uint16_t freq;      /* 10 kHz units: 10150 = 101.5 MHz */
                 uint8_t rssi, snr;  /* dBuV, dB */
                 uint8_t stereo;     /* pilot detected and blend above 0 */
                 uint8_t valid; } si_status_t;

int  si_init(void);                         /* 0 = ok, <0 = chip not found */
void si_set_volume(uint8_t vol);            /* 0..63 */
void si_mute(int on);
void si_tune(uint16_t freq);
void si_seek_start(int up);
int  si_tune_done(si_status_t *st);         /* 1 when a tune/seek has completed */
void si_signal(si_status_t *st);            /* RSSI, SNR, stereo */
int  si_rds_poll(void);                     /* returns 1 if PS or RadioText changed */
void si_rds_reset(void);
const char *si_rds_ps(void);                /* 8 chars, station name */
const char *si_rds_text(void);              /* up to 64 chars, RadioText */

#define FM_MIN   8790   /* US band: 87.9 .. 107.9 MHz, 200 kHz steps */
#define FM_MAX  10790
#define FM_STEP    20
#endif
