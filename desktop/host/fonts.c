// Blood's link-time equivalent of Rust's include_bytes!.
// The archive member is extracted only when the program requests sw_fonts.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
__asm__(".pushsection .rodata\n"
        "packed_fonts:\n"
        ".incbin \"original/assets/battery.bin\"\n"
        ".incbin \"original/assets/compact.bin\"\n"
        ".incbin \"original/assets/label.bin\"\n"
        ".incbin \"original/assets/large.bin\"\n"
        ".incbin \"original/assets/small.bin\"\n"
        ".popsection\n");
extern const uint8_t packed_fonts[47259];
void sw_fonts(uint8_t *p,size_t n) {
    if (n!=sizeof packed_fonts) abort();
    memcpy(p,packed_fonts,n);
}
