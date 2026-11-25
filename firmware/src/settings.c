/* Last frequency and volume in the final 2 KB flash page (page 31, 0x0800F800).
   Records are appended as 64-bit words, so the page is erased only once every 256 saves.
   Word layout: low 32 bits = freq | volume << 16 | 0xA5 << 24, high 32 bits = ~low. */
#include "board.h"
#include "settings.h"
#include "si4732.h"

#define PAGE_ADDR  0x0800F800u
#define PAGE_NUM   31u
#define SLOTS      256u

static uint32_t pack(const settings_t *s) { return (uint32_t)s->freq | ((uint32_t)s->volume << 16) | 0xA5000000u; }

static int find_last(uint32_t *low)
{
    const uint32_t *p = (const uint32_t *)PAGE_ADDR;
    int i, last = -1;
    for (i = 0; i < (int)SLOTS; i++) {
        uint32_t lo = p[2 * i], hi = p[2 * i + 1];
        if (lo == 0xFFFFFFFFu && hi == 0xFFFFFFFFu) break;
        if (hi == ~lo && (lo >> 24) == 0xA5u) { last = i; *low = lo; }
    }
    return last;
}

static int first_free(void)
{
    const uint32_t *p = (const uint32_t *)PAGE_ADDR;
    int i;
    for (i = 0; i < (int)SLOTS; i++) if (p[2 * i] == 0xFFFFFFFFu && p[2 * i + 1] == 0xFFFFFFFFu) return i;
    return -1;
}

void settings_load(settings_t *s)
{
    uint32_t lo = 0;
    s->freq = 10150; s->volume = 30;                 /* defaults: 101.5 MHz, about half volume */
    if (find_last(&lo) >= 0) {
        uint16_t f = (uint16_t)lo; uint8_t v = (uint8_t)(lo >> 16);
        if (f >= FM_MIN && f <= FM_MAX && ((f - FM_MIN) % FM_STEP) == 0 && v <= 63) { s->freq = f; s->volume = v; }
    }
}

void settings_save(const settings_t *s)
{
    uint32_t lo = 0, want = pack(s), err;
    int slot;
    FLASH_EraseInitTypeDef e = {0};
    if (find_last(&lo) >= 0 && lo == want) return;
    slot = first_free();
    HAL_FLASH_Unlock();
    if (slot < 0) {
        e.TypeErase = FLASH_TYPEERASE_PAGES; e.Page = PAGE_NUM; e.NbPages = 1;
        HAL_FLASHEx_Erase(&e, &err);
        slot = 0;
    }
    HAL_FLASH_Program(FLASH_TYPEPROGRAM_DOUBLEWORD, PAGE_ADDR + 8u * (uint32_t)slot, ((uint64_t)(~want) << 32) | want);
    HAL_FLASH_Lock();
}
