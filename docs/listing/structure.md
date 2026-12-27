# Headers, redraw tables and integrity fields

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x0000` through `0x2C9F`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[package/src/main.blood](../../package/src/main.blood) · [roundtiles/src/main.blood](../../source/firmware/roundtiles/src/main.blood) · [native/src/main.blood](../../native/src/main.blood)

```text

package/src/main.blood  ·  L17   out.push_u32_le(0x5f0202e9)
0000  E9           ESP image signature         The ROM checks for 0xE9 at the start of a bootable image.
0001  02           Segment count               The loader copies two blocks into RAM. The first holds data and the second holds code.
0002  02           Flash read mode             Mode 2 selects dual I/O. The ROM reads flash over two data lines.
0003  5F           Flash size and speed        The upper nibble 5 specifies 32 MiB of flash. The lower nibble F selects 80 MHz.

package/src/main.blood  ·  L18   out.push_u32_le(p.entry.to_u32())
0004  F8 01 38 40  Startup address             The ROM jumps to blood_entry at 0x403801f8, after the 504 bytes of constants in instruction RAM.

package/src/main.blood  ·  L21   out.push_u32_le(0xee)
0008  EE           Write-protect pin           0xEE disables the custom write-protect pin setting for the flash interface.
0009  00 00 00     Flash pin drive strengths   Six four-bit settings are zero. The image requests no custom drive strengths for the flash pins.

package/src/main.blood  ·  L22   out.push_u32_le(9)
000C  09 00        Target chip                 Chip ID 9 identifies the ESP32-S3. The loader uses it to check compatibility.
000E  00           Legacy minimum revision     Zero leaves the older chip-revision check at its minimum.
000F  00 00        Minimum chip revision       Revision 0 is the lower limit for this image.

package/src/main.blood  ·  L23   out.push_u32_le(0x00ffff00)
0011  FF FF        Maximum chip revision       0xFFFF leaves the upper chip-revision limit open.

package/src/main.blood  ·  L20   // 0..65535, reserved fields zero and appended SHA-256 enabled.
0013  00 00 00 00  Reserved header bytes       The packer writes four zeros into these unused header positions.

package/src/main.blood  ·  L24   out.push_u32_le(0x01000000)
0017  01           Digest flag                 A value of 1 indicates a 32-byte SHA-256 digest after the checksum.

package/src/main.blood  ·  L4   dest.push_u32_le(s.addr.to_u32())
0018  00 80 C9 3F  Data RAM address            The ROM copies this segment to 0x3fc98000.

package/src/main.blood  ·  L5   dest.push_u32_le(s.size.to_u32())
001C  4C 03 00 00  Data RAM length             The next 844 bytes hold the rounded typeface, display strip codes and one alignment byte.

roundtiles/src/main.blood  ·  L67   let codes:[u8]=if n==11 { "DF I, OQ TV" } else { "dg kn ru" }
0358  44           With hours · Tens of hours  A change here redraws 3 strips, numbered 4 through 6. They cover screen columns 64 to 111.
0359  46           With hours · Hours          A change here redraws 3 strips, numbered 6 through 8. They cover screen columns 96 to 143.
035A  20           With hours · Hour colon     This separator stays fixed between ticks. The space holds its place in the lookup table.
035B  49           With hours · Tens of minutes  A change here redraws 3 strips, numbered 9 through 11. They cover screen columns 144 to 191.
035C  2C           With hours · Minutes        A change here redraws 2 strips, numbered 12 through 13. They cover screen columns 192 to 223.
035D  20           With hours · Minute colon   This separator stays fixed between ticks. The space holds its place in the lookup table.
035E  4F           With hours · Tens of seconds  A change here redraws 3 strips, numbered 15 through 17. They cover screen columns 240 to 287.
035F  51           With hours · Seconds        A change here redraws 3 strips, numbered 17 through 19. They cover screen columns 272 to 319.
0360  20           With hours · Decimal point  This separator stays fixed between ticks. The space holds its place in the lookup table.
0361  54           With hours · Tenths         A change here redraws 3 strips, numbered 20 through 22. They cover screen columns 320 to 367.
0362  56           With hours · Hundredths     A change here redraws 3 strips, numbered 22 through 24. They cover screen columns 352 to 399.
0363  64           Without hours · Tens of minutes  A change here redraws 4 strips, numbered 4 through 7. They cover screen columns 64 to 127.
0364  67           Without hours · Minutes     A change here redraws 4 strips, numbered 7 through 10. They cover screen columns 112 to 175.
0365  20           Without hours · Minute colon  This separator stays fixed between ticks. The space holds its place in the lookup table.
0366  6B           Without hours · Tens of seconds  A change here redraws 4 strips, numbered 11 through 14. They cover screen columns 176 to 239.
0367  6E           Without hours · Seconds     A change here redraws 4 strips, numbered 14 through 17. They cover screen columns 224 to 287.
0368  20           Without hours · Decimal point  This separator stays fixed between ticks. The space holds its place in the lookup table.
0369  72           Without hours · Tenths      A change here redraws 4 strips, numbered 18 through 21. They cover screen columns 288 to 351.
036A  75           Without hours · Hundredths  A change here redraws 4 strips, numbered 21 through 24. They cover screen columns 336 to 399.

native/src/main.blood  ·  L14   while dram.len()%4!=0 {dram.push_byte(0)}
036B  00           Data alignment              One zero byte rounds the data block up to a multiple of four bytes.

package/src/main.blood  ·  L4   dest.push_u32_le(s.addr.to_u32())
036C  00 00 38 40  Instruction RAM address     The ROM copies this segment to 0x40380000.

package/src/main.blood  ·  L5   dest.push_u32_le(s.size.to_u32())
0370  00 29 00 00  Instruction RAM length      The next 10,496 bytes hold the 504-byte constant pool and the compiled watch routines.

package/src/main.blood  ·  L27   while out.len()%16!=15 { out.push_byte(0) }
2C74  00 00 00 00 00 00 00 00 00 00 00  Checksum alignment          11 zero bytes place the checksum at the end of a 16-byte block.

package/src/main.blood  ·  L28   out.push_byte(check)
2C7F  67           Segment checksum            Starting with 0xEF, the packer combines every payload byte with XOR. The result is 0x67.

package/src/main.blood  ·  L30   out.push_bytes(digest)
2C80  5F A7 B2 64 50 52 7D A0 D9 53 E2 47 8A E7 6B 63 46 EF 26 E6 02 73 7D 13 DF 78 0A 85 4B E6 F4 61  Embedded SHA-256 digest     The digest covers all 11,392 preceding bytes, including the headers, padding and checksum. The loader can use it to detect corruption.
```

[Back to the firmware map](../bytes.md)
