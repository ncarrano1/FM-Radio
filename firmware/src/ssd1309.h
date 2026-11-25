/* SSD1309 128x64 OLED over I2C with a shadow buffer: oled_flush() sends only the bytes that changed. */
#ifndef SSD1309_H
#define SSD1309_H
#include <stdint.h>
int  oled_init(void);                                   /* 0 = ok, <0 = not found */
void oled_clear(void);
void oled_pixel(int x, int y, int on);
void oled_fill(int x, int y, int w, int h, int on);
void oled_frame(int x, int y, int w, int h);
int  oled_text(int x, int y, const char *s, int scale); /* 5x7 font, returns x after the text */
int  oled_text_width(const char *s, int scale);
int  oled_flush(void);                                  /* returns number of bytes sent (0 if unchanged) */
#endif
