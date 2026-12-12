/* FM radio: STM32G030C8T6 + Si4732-A10 + 2.42" SSD1309 OLED.
   TUNING knob: 200 kHz steps, push = seek up, long push = seek down.
   VOLUME knob: 0..63, push = mute. Headphones plugged in: speaker amp off. */
#include <stdio.h>
#include <string.h>
#include "board.h"
#include "input.h"
#include "si4732.h"
#include "ssd1309.h"
#include "settings.h"

#define BATT_EMPTY_MV 3000      /* 1.0 V per cell */
#define BATT_FULL_MV  4500
#define BATT_LOW_MV   3300

static settings_t cfg;
static si_status_t st;
static uint8_t muted, seeking, hp, batt_pct, batt_low, radio_ok;
static uint32_t t_vol_overlay, t_dirty, t_seek;
static uint8_t dirty;

static void draw(void)
{
    char s[24];
    uint32_t now = HAL_GetTick();
    int w, x, f = st.freq ? st.freq : cfg.freq;

    oled_clear();

    /* top row: stereo / mono, headphones, battery */
    oled_text(0, 0, seeking ? "SEEK" : (st.stereo ? "STEREO" : "MONO"), 1);
    if (hp)    oled_text(46, 0, "HP", 1);
    if (muted) oled_text(64, 0, "MUTE", 1);
    oled_frame(108, 0, 18, 8); oled_fill(126, 2, 2, 4, 1);
    if (!batt_low || (now / 500) % 2) oled_fill(110, 2, (14 * batt_pct + 50) / 100, 4, 1);

    /* large frequency */
    snprintf(s, sizeof s, "%d.%d", f / 100, (f % 100) / 10);
    w = oled_text_width(s, 3);
    x = (128 - w - 22) / 2;
    oled_text(x, 12, s, 3);
    oled_text(x + w + 4, 26, "MHz", 1);

    if (!radio_ok) {
        oled_text(0, 38, "Si4732 not found", 1);
    } else if (now - t_vol_overlay < 1500) {              /* volume bar while the knob is in use */
        oled_text(0, 38, "VOL", 1);
        oled_frame(24, 38, 104, 7); oled_fill(26, 40, (100 * cfg.volume) / 63, 3, 1);
    } else {
        memcpy(s, si_rds_ps(), 8); s[8] = 0;              /* RDS station name */
        oled_text((128 - oled_text_width(s, 1)) / 2, 38, s, 1);
    }

    /* RadioText, first 21 characters (what fits on one line) */
    strncpy(s, si_rds_text(), 21); s[21] = 0;
    oled_text(0, 47, s, 1);

    /* bottom row, 128 px: "RSSI" + bar (0..60 dBuV over 46 px), then "SNR nndB" */
    oled_text(0, 57, "RSSI", 1);
    oled_frame(26, 57, 50, 7);
    oled_fill(28, 59, (st.rssi > 60 ? 60 : st.rssi) * 46 / 60, 3, 1);
    snprintf(s, sizeof s, "SNR %2ddB", st.snr > 99 ? 99 : st.snr);
    oled_text(80, 57, s, 1);
    if (batt_low) oled_text(86, 47, "LOW BAT", 1);

    oled_flush();                                         /* sends nothing if the image is unchanged */
}

static void audio_route(void)
{
    hp = (uint8_t)board_headphones();
    board_amp(radio_ok && !hp && !muted && !seeking);
}

static void tune_to(uint16_t f)
{
    board_amp(0);                                         /* amp off across the retune: no pop */
    cfg.freq = f; st.freq = f; st.stereo = 0;
    si_tune(f);
    seeking = 0; t_seek = HAL_GetTick();
    dirty = 1; t_dirty = HAL_GetTick();
}

int main(void)
{
    uint32_t t_sig = 0, t_rds = 0, t_batt = 0, t_ui = 0;
    uint8_t tuning = 0;

    board_init();
    settings_load(&cfg);
    oled_init();
    st.freq = cfg.freq;
    draw();

    radio_ok = (si_init() == 0);
    if (radio_ok) {
        si_set_volume(cfg.volume);
        si_tune(cfg.freq); tuning = 1; t_seek = HAL_GetTick();
    }

    for (;;) {
        uint32_t now = HAL_GetTick();
        int d, b;

        /* tuning knob */
        d = input_enc_steps(ENC_TUNE);
        if (d && radio_ok) {
            int f = (int)cfg.freq + d * FM_STEP;
            while (f > FM_MAX) f -= (FM_MAX - FM_MIN + FM_STEP);
            while (f < FM_MIN) f += (FM_MAX - FM_MIN + FM_STEP);
            tune_to((uint16_t)f); tuning = 1;
        }
        b = input_button(ENC_TUNE);
        if (b && radio_ok && !seeking) {
            board_amp(0);
            si_seek_start(b == BTN_SHORT);
            seeking = 1; tuning = 1; t_seek = now;
        }

        /* volume knob */
        d = input_enc_steps(ENC_VOL);
        if (d && radio_ok) {
            int v = (int)cfg.volume + d;
            cfg.volume = (uint8_t)(v < 0 ? 0 : v > 63 ? 63 : v);
            si_set_volume(cfg.volume);
            if (muted) { muted = 0; si_mute(0); }
            t_vol_overlay = now; dirty = 1; t_dirty = now;
        }
        if (input_button(ENC_VOL) && radio_ok) { muted = !muted; if (muted) board_amp(0); si_mute(muted); }

        /* tune / seek completion */
        if (tuning && radio_ok) {
            si_status_t r = st;
            if (si_tune_done(&r)) {
                st = r; tuning = 0; seeking = 0;
                if (st.freq >= FM_MIN && st.freq <= FM_MAX) cfg.freq = st.freq;
                if (!muted) si_mute(0);
                dirty = 1; t_dirty = now;
            } else if (now - t_seek > 15000) { tuning = 0; seeking = 0; }
        }

        if (radio_ok && !tuning) {
            if (now - t_sig >= 300) { t_sig = now; si_signal(&st); st.freq = cfg.freq; }
            if (now - t_rds >= 40)  { t_rds = now; si_rds_poll(); }
        }

        if (now - t_batt >= 2000 || t_batt == 0) {
            int mv = board_battery_mv();
            int pct = (mv - BATT_EMPTY_MV) * 100 / (BATT_FULL_MV - BATT_EMPTY_MV);
            t_batt = now ? now : 1;
            batt_pct = (uint8_t)(pct < 0 ? 0 : pct > 100 ? 100 : pct);
            batt_low = mv < BATT_LOW_MV;
        }

        if (!tuning) audio_route();

        /* store frequency and volume 3 s after the last change (limits flash wear) */
        if (dirty && now - t_dirty >= 3000 && !tuning) { dirty = 0; settings_save(&cfg); }

        if (now - t_ui >= 50) { t_ui = now; draw(); }
    }
}
