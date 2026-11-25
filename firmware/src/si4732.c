#include <string.h>
#include "board.h"
#include "si4732.h"

#define CMD_POWER_UP        0x01
#define CMD_SET_PROPERTY    0x12
#define CMD_GET_INT_STATUS  0x14
#define CMD_FM_TUNE_FREQ    0x20
#define CMD_FM_SEEK_START   0x21
#define CMD_FM_TUNE_STATUS  0x22
#define CMD_FM_RSQ_STATUS   0x23
#define CMD_FM_RDS_STATUS   0x24

#define PROP_FM_DEEMPHASIS          0x1100
#define PROP_FM_SEEK_BAND_BOTTOM    0x1400
#define PROP_FM_SEEK_BAND_TOP       0x1401
#define PROP_FM_SEEK_FREQ_SPACING   0x1402
#define PROP_FM_SEEK_SNR_THRESHOLD  0x1403
#define PROP_FM_SEEK_RSSI_THRESHOLD 0x1404
#define PROP_FM_RDS_INT_SOURCE      0x1500
#define PROP_FM_RDS_INT_FIFO_COUNT  0x1501
#define PROP_FM_RDS_CONFIG          0x1502
#define PROP_RX_VOLUME              0x4000
#define PROP_RX_HARD_MUTE           0x4001

#define ST_CTS 0x80
#define ST_RDSINT 0x04
#define ST_STCINT 0x01

static uint8_t addr;                     /* 8-bit I2C address */
static char ps[9], ps_new[9], rt[65], rt_new[65];
static uint8_t rt_ab = 0xFF;

static int rd(uint8_t *buf, uint8_t n) { return HAL_I2C_Master_Receive(&hi2c1, addr, buf, n, 20) == HAL_OK ? 0 : -1; }

static int wait_cts(void)
{
    uint8_t s = 0;
    uint32_t t0 = HAL_GetTick();
    do { if (rd(&s, 1) == 0 && (s & ST_CTS)) return 0; } while (HAL_GetTick() - t0 < 300);
    return -1;
}

static int cmd(const uint8_t *c, uint8_t n)
{
    if (HAL_I2C_Master_Transmit(&hi2c1, addr, (uint8_t *)c, n, 20) != HAL_OK) return -1;
    return wait_cts();
}

static void set_prop(uint16_t prop, uint16_t val)
{
    uint8_t c[6] = { CMD_SET_PROPERTY, 0, (uint8_t)(prop >> 8), (uint8_t)prop, (uint8_t)(val >> 8), (uint8_t)val };
    cmd(c, 6);
    HAL_Delay(10);                        /* AN332: SET_PROPERTY completes 10 ms after CTS */
}

int si_init(void)
{
    static const uint8_t addrs[2] = { 0x11 << 1, 0x63 << 1 };   /* SEN low, SEN high */
    static const uint8_t power_up[3] = { CMD_POWER_UP, 0x10 /* XOSCEN, FM receive */, 0x05 /* analog audio out */ };
    GPIO_InitTypeDef g = {0};
    int i;

    /* GPO2/INT must be low at the rising edge of RST to select 2-wire mode (GPO1 floats high) */
    HAL_GPIO_WritePin(GPIOB, SI_INT_PIN, GPIO_PIN_RESET);
    g.Pin = SI_INT_PIN; g.Mode = GPIO_MODE_OUTPUT_PP; g.Pull = GPIO_NOPULL; g.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOB, &g);
    HAL_GPIO_WritePin(GPIOB, SI_RST_PIN, GPIO_PIN_RESET);
    HAL_Delay(10);
    HAL_GPIO_WritePin(GPIOB, SI_RST_PIN, GPIO_PIN_SET);
    HAL_Delay(10);
    g.Mode = GPIO_MODE_INPUT; HAL_GPIO_Init(GPIOB, &g);

    addr = 0;
    for (i = 0; i < 2 && !addr; i++)
        if (HAL_I2C_IsDeviceReady(&hi2c1, addrs[i], 2, 10) == HAL_OK) addr = addrs[i];
    if (!addr) return -1;

    if (cmd(power_up, 3) < 0) return -2;
    HAL_Delay(500);                       /* 32.768 kHz crystal oscillator start-up */

    set_prop(PROP_RX_HARD_MUTE, 0x0003);
    set_prop(PROP_FM_DEEMPHASIS, 0x0002);            /* 75 us (USA) */
    set_prop(PROP_FM_SEEK_BAND_BOTTOM, FM_MIN);
    set_prop(PROP_FM_SEEK_BAND_TOP, FM_MAX);
    set_prop(PROP_FM_SEEK_FREQ_SPACING, FM_STEP);
    set_prop(PROP_FM_SEEK_SNR_THRESHOLD, 3);
    set_prop(PROP_FM_SEEK_RSSI_THRESHOLD, 20);
    set_prop(PROP_FM_RDS_INT_SOURCE, 0x0001);        /* interrupt bit when FIFO has data */
    set_prop(PROP_FM_RDS_INT_FIFO_COUNT, 4);
    set_prop(PROP_FM_RDS_CONFIG, 0xAA01);            /* RDS on; accept blocks with up to 2 corrected bit errors */
    si_rds_reset();
    return 0;
}

void si_set_volume(uint8_t vol) { set_prop(PROP_RX_VOLUME, vol > 63 ? 63 : vol); }
void si_mute(int on)            { set_prop(PROP_RX_HARD_MUTE, on ? 0x0003 : 0x0000); }

void si_tune(uint16_t f)
{
    uint8_t c[5] = { CMD_FM_TUNE_FREQ, 0, (uint8_t)(f >> 8), (uint8_t)f, 0 };
    cmd(c, 5);
    si_rds_reset();
}

void si_seek_start(int up)
{
    uint8_t c[2] = { CMD_FM_SEEK_START, (uint8_t)((up ? 0x08 : 0x00) | 0x04) };   /* SEEKUP, WRAP */
    cmd(c, 2);
    si_rds_reset();
}

int si_tune_done(si_status_t *st)
{
    uint8_t c = CMD_GET_INT_STATUS, r[8];
    uint8_t q[2] = { CMD_FM_TUNE_STATUS, 0x01 };     /* INTACK */
    if (cmd(&c, 1) < 0 || rd(r, 1) < 0 || !(r[0] & ST_STCINT)) return 0;
    if (cmd(q, 2) < 0 || rd(r, 8) < 0) return 0;
    st->valid = r[1] & 0x01;
    st->freq  = (uint16_t)((r[2] << 8) | r[3]);
    st->rssi  = r[4];
    st->snr   = r[5];
    return 1;
}

void si_signal(si_status_t *st)
{
    uint8_t q[2] = { CMD_FM_RSQ_STATUS, 0x00 }, r[8];
    if (cmd(q, 2) < 0 || rd(r, 8) < 0) return;
    st->valid  = r[2] & 0x01;
    st->stereo = (r[3] & 0x80) && (r[3] & 0x7F) > 0;
    st->rssi   = r[4];
    st->snr    = r[5];
}

/* ---------------- RDS (RBDS) ---------------- */
void si_rds_reset(void)
{
    memset(ps, ' ', 8); ps[8] = 0; memset(ps_new, 0, sizeof ps_new);
    rt[0] = 0; memset(rt_new, 0, sizeof rt_new); rt_ab = 0xFF;
}

const char *si_rds_ps(void)   { return ps; }
const char *si_rds_text(void) { return rt; }

static char clean(uint8_t c) { return (c >= 0x20 && c < 0x7F) ? (char)c : ' '; }

static int rds_group(uint16_t b, uint16_t c, uint16_t d, uint8_t ble)
{
    uint8_t type = (uint8_t)(b >> 12), ver_b = (b >> 11) & 1;
    int changed = 0, i, n;

    if (((ble >> 4) & 3) > 1) return 0;                       /* block B must be clean: it holds the address */

    if (type == 0 && (ble & 3) <= 1) {                        /* 0A/0B: programme service name, 2 chars */
        uint8_t idx = (uint8_t)((b & 3) * 2);
        ps_new[idx] = clean((uint8_t)(d >> 8)); ps_new[idx + 1] = clean((uint8_t)d);
        if (idx == 6) {                                       /* last segment: publish if complete */
            for (i = 0; i < 8 && ps_new[i]; i++) {}
            if (i == 8 && memcmp(ps, ps_new, 8) != 0) { memcpy(ps, ps_new, 8); changed = 1; }
        }
    } else if (type == 2 && !ver_b) {                         /* 2A: RadioText, 4 chars */
        uint8_t idx = (uint8_t)((b & 0x0F) * 4), ab = (b >> 4) & 1;
        if (ab != rt_ab) { rt_ab = ab; memset(rt_new, 0, sizeof rt_new); }
        if (((ble >> 2) & 3) <= 1) { rt_new[idx] = clean((uint8_t)(c >> 8)); rt_new[idx + 1] = clean((uint8_t)c); }
        if ((ble & 3) <= 1)        { rt_new[idx + 2] = clean((uint8_t)(d >> 8)); rt_new[idx + 3] = clean((uint8_t)d); }
        /* publish the contiguous part received so far; 0x0D in the stream ends the text */
        for (n = 0; n < 64 && rt_new[n]; n++) {}
        while (n > 0 && rt_new[n - 1] == ' ') n--;
        if (n >= 8 && (strlen(rt) != (size_t)n || memcmp(rt, rt_new, (size_t)n) != 0)) {
            memcpy(rt, rt_new, (size_t)n); rt[n] = 0; changed = 1;
        }
    }
    return changed;
}

int si_rds_poll(void)
{
    uint8_t c = CMD_GET_INT_STATUS, s, r[13];
    uint8_t q[2] = { CMD_FM_RDS_STATUS, 0x01 };               /* INTACK */
    int changed = 0, guard = 16;

    if (cmd(&c, 1) < 0 || rd(&s, 1) < 0 || !(s & ST_RDSINT)) return 0;
    do {
        if (cmd(q, 2) < 0 || rd(r, 13) < 0) break;
        if (!(r[2] & 0x01)) break;                            /* RDS not synchronised */
        if (r[3] == 0) break;                                 /* FIFO empty */
        changed |= rds_group((uint16_t)((r[6] << 8) | r[7]), (uint16_t)((r[8] << 8) | r[9]),
                             (uint16_t)((r[10] << 8) | r[11]), r[12]);
    } while (r[3] > 1 && --guard);
    return changed;
}
