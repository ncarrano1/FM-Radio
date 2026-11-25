#ifndef SETTINGS_H
#define SETTINGS_H
#include <stdint.h>
typedef struct { uint16_t freq; uint8_t volume; } settings_t;
void settings_load(settings_t *s);            /* falls back to defaults if nothing valid is stored */
void settings_save(const settings_t *s);      /* no-op if unchanged */
#endif
