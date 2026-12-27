# Headers, typeface and constants

[All ranges](README.md) · [Key](README.md#reading-a-row) · [Startup and sleep](02-startup.md) →

**`0000–056B`** · The [zero](../../README.md#what-fits-into-824-bytes) starts with a point count at `00E7` and its first coordinate pair at `00E8`. For the GPIO base, expand **126 shared constants** → **Words 17–32** and look for `03EC`.

<details>
<summary><code>0000–001F</code> &nbsp; <strong>Image header and first segment descriptor</strong> &nbsp; · &nbsp; 32 B</summary>

```
0000  E9           ESP image signature · The ROM checks for 0xE9 at the start of a bootable image.
0001  02           Segment count · The loader copies two blocks into RAM. The first holds data and the second holds code.
0002  02           Flash read mode · Mode 2 selects dual I/O. The ROM reads flash over two data lines.
0003  5F           Flash size and speed · The upper nibble 5 specifies 32 MiB of flash. The lower nibble F selects 80 MHz.
0004  F8 01 38 40  Startup address · The ROM jumps to blood_entry at 0x403801f8, after the 504 bytes of constants in instruction RAM.
0008  EE           Write-protect pin · 0xEE disables the custom write-protect pin setting for the flash interface.
0009  00 00 00     Flash pin drive strengths · Six four-bit settings are zero. The image requests no custom drive strengths for the flash pins.
000C  09 00        Target chip · Chip ID 9 identifies the ESP32-S3. The loader uses it to check compatibility.
000E  00           Legacy minimum revision · Zero leaves the older chip-revision check at its minimum.
000F  00 00        Minimum chip revision · Revision 0 is the lower limit for this image.
0011  FF FF        Maximum chip revision · 0xFFFF leaves the upper chip-revision limit open.
0013  00 00 00 00  Reserved header bytes · The packer writes four zeros into these unused header positions.
0017  01           Digest flag · A value of 1 indicates a 32-byte SHA-256 digest after the checksum.
0018  00 80 C9 3F  Data RAM address · The ROM copies this segment to 0x3fc98000.
001C  4C 03 00 00  Data RAM length · The next 844 bytes hold the rounded typeface, display strip codes and one alignment byte.
```

</details>


<details>
<summary><code>0020–0357</code> &nbsp; <strong>Rounded typeface</strong> &nbsp; · &nbsp; 824 B</summary>

<details>
<summary><code>0020–00E6</code> &nbsp; <strong>Glyph metrics</strong> &nbsp; · &nbsp; 199 B</summary>

The [font packer](../../font/src/main.blood) encodes five text sizes. L numbers refer to that file.


<details>
<summary><code>0020–0036</code> &nbsp; <strong>Battery</strong> &nbsp; · &nbsp; 23 B</summary>

```
0020  00 00        L83  Font offset  Start this size at byte 0 in the 47,259-byte expanded font buffer.
0022  0B           L84  Character slots  Reserve 11 seven-byte character records before the pixel masks.
0023  0B           L85  Characters drawn  The rasterizer builds 11 masks for this size at startup.
0024  13           L86  Digit width  Each digit occupies a mask 19 pixels wide.
0025  13           L87  Digit spacing  Advance 19 pixels horizontally before drawing the next digit.
0026  10           L88  Digit stroke radius  The line radius is 16/16 of a pixel (1 px).
0027  58           L105 Digit 0  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
0028  57           L105 Digit 1  The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
0029  17           L105 Digit 2  The low six bits give a height of 23 px. The top two put the bottom edge 0 px below the baseline.
002A  58           L105 Digit 3  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
002B  57           L105 Digit 4  The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002C  57           L105 Digit 5  The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002D  58           L105 Digit 6  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
002E  57           L105 Digit 7  The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002F  58           L105 Digit 8  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
0030  58           L105 Digit 9  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
0031  25           L107 Percent sign character  ASCII 37 identifies the percent sign in this size.
0032  1D           L107 Percent sign width  The mask spans 29 pixels horizontally.
0033  19           L107 Percent sign height  The mask spans 25 pixel rows.
0034  1E           L107 Percent sign spacing  Move 30 pixels to the right for the next character.
0035  E9           L107 Percent sign vertical position  The top of this mask sits 23 px above the baseline.
0036  0F           L108 Percent sign radius  The stroke radius is 0.9375 px, stored as 15 sixteenths of a pixel.
```

</details>


<details>
<summary><code>0037–0053</code> &nbsp; <strong>Hours</strong> &nbsp; · &nbsp; 29 B</summary>

```
0037  74 0A        L83  Font offset  Start this size at byte 2,676 in the 47,259-byte expanded font buffer.
0039  16           L84  Character slots  Reserve 22 seven-byte character records before the pixel masks.
003A  0C           L85  Characters drawn  The rasterizer builds 12 masks for this size at startup.
003B  20           L86  Digit width  Each digit occupies a mask 32 pixels wide.
003C  21           L87  Digit spacing  Advance 33 pixels horizontally before drawing the next digit.
003D  1A           L88  Digit stroke radius  The line radius is 26/16 of a pixel (1.625 px).
003E  69           L105 Digit 0  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
003F  28           L105 Digit 1  The low six bits give a height of 40 px. The top two put the bottom edge 0 px below the baseline.
0040  69           L105 Digit 2  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0041  69           L105 Digit 3  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0042  28           L105 Digit 4  The low six bits give a height of 40 px. The top two put the bottom edge 0 px below the baseline.
0043  68           L105 Digit 5  The low six bits give a height of 40 px. The top two put the bottom edge 1 px below the baseline.
0044  69           L105 Digit 6  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0045  68           L105 Digit 7  The low six bits give a height of 40 px. The top two put the bottom edge 1 px below the baseline.
0046  69           L105 Digit 8  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0047  69           L105 Digit 9  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0048  3A           L107 Colon character  ASCII 58 identifies the colon in this size.
0049  10           L107 Colon width  The mask spans 16 pixels horizontally.
004A  1D           L107 Colon height  The mask spans 29 pixel rows.
004B  11           L107 Colon spacing  Move 17 pixels to the right for the next character.
004C  E4           L107 Colon vertical position  The top of this mask sits 28 px above the baseline.
004D  25           L108 Colon radius  The stroke radius is 2.3125 px, stored as 37 sixteenths of a pixel.
004E  2E           L107 Decimal point character  ASCII 46 identifies the decimal point in this size.
004F  10           L107 Decimal point width  The mask spans 16 pixels horizontally.
0050  06           L107 Decimal point height  The mask spans 6 pixel rows.
0051  11           L107 Decimal point spacing  Move 17 pixels to the right for the next character.
0052  FA           L107 Decimal point vertical position  The top of this mask sits 6 px above the baseline.
0053  25           L108 Decimal point radius  The stroke radius is 2.3125 px, stored as 37 sixteenths of a pixel.
```

</details>


<details>
<summary><code>0054–00AC</code> &nbsp; <strong>Labels</strong> &nbsp; · &nbsp; 89 B</summary>

```
0054  4A 40        L83  Font offset  Start this size at byte 16,458 in the 47,259-byte expanded font buffer.
0056  16           L84  Character slots  Reserve 22 seven-byte character records before the pixel masks.
0057  16           L85  Characters drawn  The rasterizer builds 22 masks for this size at startup.
0058  09           L86  Digit width  Each digit occupies a mask 9 pixels wide.
0059  0A           L87  Digit spacing  Advance 10 pixels horizontally before drawing the next digit.
005A  06           L88  Digit stroke radius  The line radius is 6/16 of a pixel (0.375 px).
005B  4C           L105 Digit 0  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005C  4C           L105 Digit 1  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005D  4C           L105 Digit 2  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005E  4C           L105 Digit 3  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005F  4C           L105 Digit 4  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0060  4C           L105 Digit 5  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0061  4C           L105 Digit 6  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0062  0B           L105 Digit 7  The low six bits give a height of 11 px. The top two put the bottom edge 0 px below the baseline.
0063  4C           L105 Digit 8  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0064  4C           L105 Digit 9  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0065  3A           L107 Colon character  ASCII 58 identifies the colon in this size.
0066  05           L107 Colon width  The mask spans 5 pixels horizontally.
0067  08           L107 Colon height  The mask spans 8 pixel rows.
0068  06           L107 Colon spacing  Move 6 pixels to the right for the next character.
0069  F8           L107 Colon vertical position  The top of this mask sits 8 px above the baseline.
006A  08           L108 Colon radius  The stroke radius is 0.5 px, stored as 8 sixteenths of a pixel.
006B  2E           L107 Decimal point character  ASCII 46 identifies the decimal point in this size.
006C  05           L107 Decimal point width  The mask spans 5 pixels horizontally.
006D  02           L107 Decimal point height  The mask spans 2 pixel rows.
006E  06           L107 Decimal point spacing  Move 6 pixels to the right for the next character.
006F  FE           L107 Decimal point vertical position  The top of this mask sits 2 px above the baseline.
0070  08           L108 Decimal point radius  The stroke radius is 0.5 px, stored as 8 sixteenths of a pixel.
0071  20           L107 Space character  ASCII 32 identifies the space in this size.
0072  05           L107 Space width  The mask spans 5 pixels horizontally.
0073  01           L107 Space height  The mask spans 1 pixel row.
0074  06           L107 Space spacing  Move 6 pixels to the right for the next character.
0075  00           L107 Space vertical position  The blank mask begins at the baseline.
0076  08           L108 Space radius  This unused radius fills the standard record. A space has no strokes.
0077  4C           L107 L character  ASCII 76 identifies the letter L in this size.
0078  09           L107 L width  The mask spans 9 pixels horizontally.
0079  0C           L107 L height  The mask spans 12 pixel rows.
007A  0A           L107 L spacing  Move 10 pixels to the right for the next character.
007B  F5           L107 L vertical position  The top of this mask sits 11 px above the baseline.
007C  07           L108 L radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
007D  41           L107 A character  ASCII 65 identifies the letter A in this size.
007E  0B           L107 A width  The mask spans 11 pixels horizontally.
007F  0C           L107 A height  The mask spans 12 pixel rows.
0080  0C           L107 A spacing  Move 12 pixels to the right for the next character.
0081  F5           L107 A vertical position  The top of this mask sits 11 px above the baseline.
0082  07           L108 A radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
0083  50           L107 P character  ASCII 80 identifies the letter P in this size.
0084  0A           L107 P width  The mask spans 10 pixels horizontally.
0085  0C           L107 P height  The mask spans 12 pixel rows.
0086  0B           L107 P spacing  Move 11 pixels to the right for the next character.
0087  F5           L107 P vertical position  The top of this mask sits 11 px above the baseline.
0088  07           L108 P radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
0089  52           L107 R character  ASCII 82 identifies the letter R in this size.
008A  0B           L107 R width  The mask spans 11 pixels horizontally.
008B  0C           L107 R height  The mask spans 12 pixel rows.
008C  0C           L107 R spacing  Move 12 pixels to the right for the next character.
008D  F5           L107 R vertical position  The top of this mask sits 11 px above the baseline.
008E  07           L108 R radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
008F  45           L107 E character  ASCII 69 identifies the letter E in this size.
0090  0A           L107 E width  The mask spans 10 pixels horizontally.
0091  0C           L107 E height  The mask spans 12 pixel rows.
0092  0B           L107 E spacing  Move 11 pixels to the right for the next character.
0093  F5           L107 E vertical position  The top of this mask sits 11 px above the baseline.
0094  07           L108 E radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
0095  53           L107 S character  ASCII 83 identifies the letter S in this size.
0096  0A           L107 S width  The mask spans 10 pixels horizontally.
0097  0C           L107 S height  The mask spans 12 pixel rows.
0098  0B           L107 S spacing  Move 11 pixels to the right for the next character.
0099  F4           L107 S vertical position  The top of this mask sits 12 px above the baseline.
009A  07           L108 S radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
009B  54           L107 T character  ASCII 84 identifies the letter T in this size.
009C  0A           L107 T width  The mask spans 10 pixels horizontally.
009D  0C           L107 T height  The mask spans 12 pixel rows.
009E  0B           L107 T spacing  Move 11 pixels to the right for the next character.
009F  F5           L107 T vertical position  The top of this mask sits 11 px above the baseline.
00A0  07           L108 T radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
00A1  55           L107 U character  ASCII 85 identifies the letter U in this size.
00A2  0B           L107 U width  The mask spans 11 pixels horizontally.
00A3  0C           L107 U height  The mask spans 12 pixel rows.
00A4  0C           L107 U spacing  Move 12 pixels to the right for the next character.
00A5  F5           L107 U vertical position  The top of this mask sits 11 px above the baseline.
00A6  07           L108 U radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
00A7  4D           L107 M character  ASCII 77 identifies the letter M in this size.
00A8  0D           L107 M width  The mask spans 13 pixels horizontally.
00A9  0C           L107 M height  The mask spans 12 pixel rows.
00AA  0E           L107 M spacing  Move 14 pixels to the right for the next character.
00AB  F5           L107 M vertical position  The top of this mask sits 11 px above the baseline.
00AC  07           L108 M radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
```

</details>


<details>
<summary><code>00AD–00C9</code> &nbsp; <strong>Main timer</strong> &nbsp; · &nbsp; 29 B</summary>

```
00AD  53 45        L83  Font offset  Start this size at byte 17,747 in the 47,259-byte expanded font buffer.
00AF  16           L84  Character slots  Reserve 22 seven-byte character records before the pixel masks.
00B0  0C           L85  Characters drawn  The rasterizer builds 12 masks for this size at startup.
00B1  2D           L86  Digit width  Each digit occupies a mask 45 pixels wide.
00B2  2D           L87  Digit spacing  Advance 45 pixels horizontally before drawing the next digit.
00B3  25           L88  Digit stroke radius  The line radius is 37/16 of a pixel (2.3125 px).
00B4  7A           L105 Digit 0  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00B5  38           L105 Digit 1  The low six bits give a height of 56 px. The top two put the bottom edge 0 px below the baseline.
00B6  39           L105 Digit 2  The low six bits give a height of 57 px. The top two put the bottom edge 0 px below the baseline.
00B7  7A           L105 Digit 3  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00B8  38           L105 Digit 4  The low six bits give a height of 56 px. The top two put the bottom edge 0 px below the baseline.
00B9  B9           L105 Digit 5  The low six bits give a height of 57 px. The top two put the bottom edge 2 px below the baseline.
00BA  7A           L105 Digit 6  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00BB  78           L105 Digit 7  The low six bits give a height of 56 px. The top two put the bottom edge 1 px below the baseline.
00BC  7A           L105 Digit 8  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00BD  7A           L105 Digit 9  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00BE  3A           L107 Colon character  ASCII 58 identifies the colon in this size.
00BF  17           L107 Colon width  The mask spans 23 pixels horizontally.
00C0  28           L107 Colon height  The mask spans 40 pixel rows.
00C1  18           L107 Colon spacing  Move 24 pixels to the right for the next character.
00C2  D8           L107 Colon vertical position  The top of this mask sits 40 px above the baseline.
00C3  38           L108 Colon radius  The stroke radius is 3.5 px, stored as 56 sixteenths of a pixel.
00C4  2E           L107 Decimal point character  ASCII 46 identifies the decimal point in this size.
00C5  17           L107 Decimal point width  The mask spans 23 pixels horizontally.
00C6  09           L107 Decimal point height  The mask spans 9 pixel rows.
00C7  18           L107 Decimal point spacing  Move 24 pixels to the right for the next character.
00C8  F8           L107 Decimal point vertical position  The top of this mask sits 8 px above the baseline.
00C9  38           L108 Decimal point radius  The stroke radius is 3.5 px, stored as 56 sixteenths of a pixel.
```

</details>


<details>
<summary><code>00CA–00E6</code> &nbsp; <strong>Lap time</strong> &nbsp; · &nbsp; 29 B</summary>

```
00CA  F7 AE        L83  Font offset  Start this size at byte 44,791 in the 47,259-byte expanded font buffer.
00CC  16           L84  Character slots  Reserve 22 seven-byte character records before the pixel masks.
00CD  0C           L85  Characters drawn  The rasterizer builds 12 masks for this size at startup.
00CE  0D           L86  Digit width  Each digit occupies a mask 13 pixels wide.
00CF  0E           L87  Digit spacing  Advance 14 pixels horizontally before drawing the next digit.
00D0  09           L88  Digit stroke radius  The line radius is 9/16 of a pixel (0.5625 px).
00D1  51           L105 Digit 0  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D2  10           L105 Digit 1  The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D3  51           L105 Digit 2  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D4  51           L105 Digit 3  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D5  10           L105 Digit 4  The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D6  51           L105 Digit 5  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D7  51           L105 Digit 6  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D8  10           L105 Digit 7  The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D9  51           L105 Digit 8  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00DA  51           L105 Digit 9  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00DB  3A           L107 Colon character  ASCII 58 identifies the colon in this size.
00DC  07           L107 Colon width  The mask spans 7 pixels horizontally.
00DD  0C           L107 Colon height  The mask spans 12 pixel rows.
00DE  08           L107 Colon spacing  Move 8 pixels to the right for the next character.
00DF  F5           L107 Colon vertical position  The top of this mask sits 11 px above the baseline.
00E0  10           L108 Colon radius  The stroke radius is 1 px, stored as 16 sixteenths of a pixel.
00E1  2E           L107 Decimal point character  ASCII 46 identifies the decimal point in this size.
00E2  07           L107 Decimal point width  The mask spans 7 pixels horizontally.
00E3  03           L107 Decimal point height  The mask spans 3 pixel rows.
00E4  08           L107 Decimal point spacing  Move 8 pixels to the right for the next character.
00E5  FE           L107 Decimal point vertical position  The top of this mask sits 2 px above the baseline.
00E6  10           L108 Decimal point radius  The stroke radius is 1 px, stored as 16 sixteenths of a pixel.
```

</details>

</details>


<details>
<summary><code>00E7–0357</code> &nbsp; <strong>23 character paths</strong> &nbsp; · &nbsp; 625 B</summary>

Each character starts with a point count. Each pair after that stores X and Y. The top bit of Y lifts the pen. Coordinates below refer to the original [stroke definitions](../../font/src/paths.blood).


<details>
<summary><code>00E7–0119</code> &nbsp; <strong>Character 0</strong> &nbsp; · &nbsp; 51 B</summary>

```
00E7  19           25 points form 1 stroke. Each point occupies two bytes.
00E8  7D 86        L7   Move to (22, 2.6)
00EA  9A 07        L7   Draw to (27, 3.3)
00EC  B0 0C        L7   Draw to (31, 5.3)
00EE  C5 15        L7   Draw to (34.6, 9.3)
00F0  D2 21        L7   Draw to (37, 14.8)
00F2  DC 31        L7   Draw to (38.6, 22)
00F4  DE 40        L7   Draw to (39, 29)
00F6  DC 4F        L7   Draw to (38.6, 36)
00F8  D2 60        L7   Draw to (37, 43.4)
00FA  C5 6B        L7   Draw to (34.6, 48.7)
00FC  B0 74        L7   Draw to (31, 52.5)
00FE  9A 78        L7   Draw to (27, 54.6)
0100  7D 7A        L7   Draw to (22, 55.5)
0102  61 78        L7   Draw to (17, 54.6)
0104  4A 74        L7   Draw to (13, 52.5)
0106  36 6B        L7   Draw to (9.5, 48.7)
0108  28 60        L7   Draw to (7, 43.4)
010A  20 4F        L7   Draw to (5.6, 36)
010C  1E 40        L7   Draw to (5.2, 29)
010E  20 31        L7   Draw to (5.6, 22)
0110  28 21        L7   Draw to (7, 14.8)
0112  36 15        L7   Draw to (9.5, 9.3)
0114  4A 0C        L7   Draw to (13, 5.3)
0116  61 07        L7   Draw to (17, 3.3)
0118  7D 06        L7   Draw to (22, 2.6)
```

</details>


<details>
<summary><code>011A–0126</code> &nbsp; <strong>Character 1</strong> &nbsp; · &nbsp; 13 B</summary>

```
011A  06           6 points form 1 stroke. Each point occupies two bytes.
011B  33 9B        L8   Move to (9, 12)
011D  5B 1B        L8   Draw to (16, 11.6)
011F  77 17        L8   Draw to (21, 9.9)
0121  89 0E        L8   Draw to (24, 6)
0123  8F 02        L8   Draw to (25.2, 1)
0125  8F 7F        L8   Draw to (25.2, 56)
```

</details>


<details>
<summary><code>0127–014B</code> &nbsp; <strong>Character 2</strong> &nbsp; · &nbsp; 37 B</summary>

```
0127  12           18 points form 1 stroke. Each point occupies two bytes.
0128  28 A7        L9   Move to (7, 17.4)
012A  2C 1B        L9   Draw to (7.8, 12)
012C  3B 10        L9   Draw to (10.3, 7.1)
012E  52 09        L9   Draw to (14.4, 4.2)
0130  70 06        L9   Draw to (19.6, 2.8)
0132  8E 07        L9   Draw to (25, 2.9)
0134  AF 0B        L9   Draw to (30.7, 4.8)
0136  C4 12        L9   Draw to (34.4, 8)
0138  D0 1C        L9   Draw to (36.6, 12.5)
013A  D2 26        L9   Draw to (37, 17)
013C  CC 31        L9   Draw to (35.8, 22)
013E  BC 3A        L9   Draw to (33, 26)
0140  9F 45        L9   Draw to (28, 30.8)
0142  50 5B        L9   Draw to (14, 40.4)
0144  37 65        L9   Draw to (9.7, 45)
0146  2A 6F        L9   Draw to (7.4, 49.5)
0148  22 7B        L9   Draw to (6, 54.6)
014A  DB 7B        L9   Draw to (38.5, 54.6)
```

</details>


<details>
<summary><code>014C–0184</code> &nbsp; <strong>Character 3</strong> &nbsp; · &nbsp; 57 B</summary>

```
014C  1C           28 points form 1 stroke. Each point occupies two bytes.
014D  27 A2        L10  Move to (6.8, 15.6)
014F  30 17        L10  Draw to (8.4, 10.2)
0151  40 0D        L10  Draw to (11.3, 6)
0153  5C 08        L10  Draw to (16.1, 3.4)
0155  7F 06        L10  Draw to (22.4, 2.5)
0157  9F 07        L10  Draw to (28, 3.3)
0159  B9 0D        L10  Draw to (32.6, 5.7)
015B  C9 15        L10  Draw to (35.4, 9.7)
015D  CE 1F        L10  Draw to (36.2, 14)
015F  C9 29        L10  Draw to (35.4, 18.5)
0161  BC 31        L10  Draw to (33, 22.3)
0163  A7 37        L10  Draw to (29.4, 24.8)
0165  89 3B        L10  Draw to (24, 26.6)
0167  70 3B        L10  Draw to (19.6, 26.6)
0169  92 3B        L10  Draw to (25.7, 26.8)
016B  AF 3F        L10  Draw to (30.7, 28.4)
016D  C7 45        L10  Draw to (35, 31.4)
016F  D6 4E        L10  Draw to (37.6, 35.5)
0171  DA 59        L10  Draw to (38.4, 40.4)
0173  D6 64        L10  Draw to (37.6, 45.5)
0175  C6 6F        L10  Draw to (34.8, 50.2)
0177  AB 76        L10  Draw to (30.1, 53.6)
0179  8E 7A        L10  Draw to (25, 55.2)
017B  6C 7A        L10  Draw to (19, 55.2)
017D  4B 77        L10  Draw to (13.1, 53.7)
017F  33 6F        L10  Draw to (9, 50.5)
0181  23 63        L10  Draw to (6.1, 45)
0183  1F 5A        L10  Draw to (5.4, 40.7)
```

</details>


<details>
<summary><code>0185–018D</code> &nbsp; <strong>Character 4</strong> &nbsp; · &nbsp; 9 B</summary>

```
0185  04           4 points form 1 stroke. Each point occupies two bytes.
0186  AE FF        L11  Move to (30.6, 56)
0188  AE 04        L11  Draw to (30.6, 1.8)
018A  1A 59        L11  Draw to (4.5, 39.1)
018C  E4 59        L11  Draw to (40.1, 39.1)
```

</details>


<details>
<summary><code>018E–01B4</code> &nbsp; <strong>Character 5</strong> &nbsp; · &nbsp; 39 B</summary>

```
018E  13           19 points form 1 stroke. Each point occupies two bytes.
018F  CF 85        L12  Move to (36.3, 2.3)
0191  42 05        L12  Draw to (11.6, 2.3)
0193  28 3C        L12  Draw to (7, 26.5)
0195  40 34        L12  Draw to (11.3, 23)
0197  5D 2F        L12  Draw to (16.3, 20.8)
0199  81 2D        L12  Draw to (22.7, 20.1)
019B  A3 30        L12  Draw to (28.6, 21.3)
019D  BE 37        L12  Draw to (33.4, 24.3)
019F  D1 41        L12  Draw to (36.7, 29)
01A1  D8 4C        L12  Draw to (38, 34)
01A3  D8 5A        L12  Draw to (38, 40.3)
01A5  CF 67        L12  Draw to (36.3, 46)
01A7  B9 71        L12  Draw to (32.5, 50.5)
01A9  A2 77        L12  Draw to (28.4, 53.1)
01AB  7E 7A        L12  Draw to (22.1, 54.5)
01AD  5E 79        L12  Draw to (16.6, 54)
01AF  40 75        L12  Draw to (11.2, 51.9)
01B1  2A 6B        L12  Draw to (7.4, 47.7)
01B3  1F 5D        L12  Draw to (5.4, 41.2)
```

</details>


<details>
<summary><code>01B5–01F1</code> &nbsp; <strong>Character 6</strong> &nbsp; · &nbsp; 61 B</summary>

```
01B5  1E           30 points form 1 stroke. Each point occupies two bytes.
01B6  D4 9C        L13  Move to (37.2, 12.5)
01B8  C8 12        L13  Draw to (35.1, 8.1)
01BA  B5 0B        L13  Draw to (31.8, 4.9)
01BC  9A 07        L13  Draw to (27, 3)
01BE  77 06        L13  Draw to (21, 2.7)
01C0  59 09        L13  Draw to (15.6, 4.1)
01C2  40 10        L13  Draw to (11.3, 7.2)
01C4  30 1A        L13  Draw to (8.5, 12)
01C6  23 2B        L13  Draw to (6.2, 19.7)
01C8  20 3F        L13  Draw to (5.6, 28.7)
01CA  22 53        L13  Draw to (6, 37.8)
01CC  2B 64        L13  Draw to (7.6, 45.2)
01CE  3B 6E        L13  Draw to (10.4, 50)
01D0  50 75        L13  Draw to (14, 53)
01D2  6A 79        L13  Draw to (18.7, 54.9)
01D4  8B 7A        L13  Draw to (24.4, 55.3)
01D6  AB 77        L13  Draw to (30, 53.8)
01D8  C3 70        L13  Draw to (34.2, 50.9)
01DA  D5 66        L13  Draw to (37.5, 46.4)
01DC  DE 5B        L13  Draw to (39, 41.3)
01DE  DD 4E        L13  Draw to (38.8, 35.5)
01E0  D3 43        L13  Draw to (37.1, 30.2)
01E2  BC 39        L13  Draw to (33, 25.9)
01E4  A3 34        L13  Draw to (28.7, 23.6)
01E6  83 32        L13  Draw to (23.1, 22.8)
01E8  68 34        L13  Draw to (18.3, 23.4)
01EA  4C 38        L13  Draw to (13.4, 25.4)
01EC  36 41        L13  Draw to (9.5, 29.4)
01EE  28 4D        L13  Draw to (7, 34.9)
01F0  26 58        L13  Draw to (6.7, 40)
```

</details>


<details>
<summary><code>01F2–0200</code> &nbsp; <strong>Character 7</strong> &nbsp; · &nbsp; 15 B</summary>

```
01F2  07           7 points form 1 stroke. Each point occupies two bytes.
01F3  20 85        L14  Move to (5.6, 2.3)
01F5  D2 05        L14  Draw to (37, 2.3)
01F7  A5 20        L14  Draw to (29, 14.1)
01F9  86 37        L14  Draw to (23.5, 24.2)
01FB  6D 4F        L14  Draw to (19.2, 34.6)
01FD  5E 67        L14  Draw to (16.5, 45)
01FF  53 7F        L14  Draw to (14.6, 56)
```

</details>


<details>
<summary><code>0201–024B</code> &nbsp; <strong>Character 8</strong> &nbsp; · &nbsp; 75 B</summary>

```
0201  25           37 points form 1 stroke. Each point occupies two bytes.
0202  7D BB        L15  Move to (22, 26.6)
0204  5D 39        L15  Draw to (16.3, 25.7)
0206  42 33        L15  Draw to (11.6, 23.3)
0208  30 2B        L15  Draw to (8.5, 19.6)
020A  2A 22        L15  Draw to (7.4, 15.2)
020C  2E 17        L15  Draw to (8, 10.5)
020E  3B 0F        L15  Draw to (10.3, 6.9)
0210  50 09        L15  Draw to (14, 4.3)
0212  66 07        L15  Draw to (18, 3)
0214  7D 06        L15  Draw to (22, 2.5)
0216  94 07        L15  Draw to (26, 3)
0218  AB 09        L15  Draw to (30, 4.3)
021A  C0 0F        L15  Draw to (33.7, 6.9)
021C  CD 17        L15  Draw to (36, 10.5)
021E  D0 22        L15  Draw to (36.6, 15.2)
0220  CA 2B        L15  Draw to (35.5, 19.6)
0222  B8 33        L15  Draw to (32.4, 23.3)
0224  9E 39        L15  Draw to (27.7, 25.7)
0226  7D 3B        L15  Draw to (22, 26.6)
0228  5B 3C        L15  Draw to (16, 27.4)
022A  3F 42        L15  Draw to (11, 29.7)
022C  2A 4A        L15  Draw to (7.4, 33.5)
022E  21 54        L15  Draw to (5.8, 38.1)
0230  21 60        L15  Draw to (5.8, 43.5)
0232  2A 6B        L15  Draw to (7.4, 48.3)
0234  3D 73        L15  Draw to (10.7, 52)
0236  58 78        L15  Draw to (15.4, 54.4)
0238  7D 7A        L15  Draw to (22, 55.5)
023A  A3 78        L15  Draw to (28.6, 54.4)
023C  BD 73        L15  Draw to (33.3, 52)
023E  D0 6B        L15  Draw to (36.6, 48.3)
0240  D9 60        L15  Draw to (38.2, 43.5)
0242  D9 54        L15  Draw to (38.2, 38.1)
0244  D0 4A        L15  Draw to (36.6, 33.5)
0246  BC 42        L15  Draw to (33, 29.7)
0248  9F 3C        L15  Draw to (28, 27.4)
024A  7D 3B        L15  Draw to (22, 26.6)
```

</details>


<details>
<summary><code>024C–0288</code> &nbsp; <strong>Character 9</strong> &nbsp; · &nbsp; 61 B</summary>

```
024C  1E           30 points form 1 stroke. Each point occupies two bytes. The packer rotates the 6 by 180 degrees.
024D  27 E4        L13  Move to (6.9, 45.5)
024F  33 6E        L13  Draw to (9.0, 49.9)
0251  46 75        L13  Draw to (12.3, 53.1)
0253  61 79        L13  Draw to (17.1, 55)
0255  83 7A        L13  Draw to (23.1, 55.3)
0257  A2 77        L13  Draw to (28.5, 53.9)
0259  BB 70        L13  Draw to (32.8, 50.8)
025B  CB 66        L13  Draw to (35.6, 46)
025D  D8 55        L13  Draw to (37.9, 38.3)
025F  DB 41        L13  Draw to (38.5, 29.3)
0261  D9 2D        L13  Draw to (38.1, 20.2)
0263  D0 1C        L13  Draw to (36.5, 12.8)
0265  C0 12        L13  Draw to (33.7, 8)
0267  AB 0B        L13  Draw to (30.1, 5)
0269  90 07        L13  Draw to (25.4, 3.1)
026B  70 06        L13  Draw to (19.7, 2.7)
026D  50 09        L13  Draw to (14.1, 4.2)
026F  38 10        L13  Draw to (9.9, 7.1)
0271  26 1A        L13  Draw to (6.6, 11.6)
0273  1D 25        L13  Draw to (5.1, 16.7)
0275  1E 32        L13  Draw to (5.3, 22.5)
0277  28 3D        L13  Draw to (7.0, 27.8)
0279  3F 47        L13  Draw to (11.1, 32.1)
027B  58 4C        L13  Draw to (15.4, 34.4)
027D  77 4E        L13  Draw to (21.0, 35.2)
027F  93 4C        L13  Draw to (25.8, 34.6)
0281  AF 48        L13  Draw to (30.7, 32.6)
0283  C5 3F        L13  Draw to (34.6, 28.6)
0285  D3 33        L13  Draw to (37.1, 23.1)
0287  D5 28        L13  Draw to (37.4, 18)
```

</details>


<details>
<summary><code>0289–02B9</code> &nbsp; <strong>Character Percent sign</strong> &nbsp; · &nbsp; 49 B</summary>

```
0289  18           24 points form 3 strokes. Each point occupies two bytes.
028A  B9 81        L16  Move to (21, 0.2)
028C  3E 7C        L16  Draw to (7, 24.2)
028E  42 87        L16  Move to (7.5, 1.4)
0290  59 0C        L16  Draw to (10.1, 2.4)
0292  66 19        L16  Draw to (11.5, 4.8)
0294  66 2C        L16  Draw to (11.5, 8.5)
0296  59 38        L16  Draw to (10.1, 10.9)
0298  42 3C        L16  Draw to (7.5, 11.8)
029A  29 38        L16  Draw to (4.7, 10.9)
029C  1D 2B        L16  Draw to (3.3, 8.4)
029E  1D 19        L16  Draw to (3.3, 4.8)
02A0  29 0C        L16  Draw to (4.7, 2.4)
02A2  42 07        L16  Draw to (7.5, 1.4)
02A4  BD C2        L16  Move to (21.4, 12.8)
02A6  D4 46        L16  Draw to (24, 13.7)
02A8  E2 53        L16  Draw to (25.6, 16.2)
02AA  E2 66        L16  Draw to (25.6, 20)
02AC  D4 73        L16  Draw to (24, 22.4)
02AE  BD 77        L16  Draw to (21.4, 23.3)
02B0  A6 73        L16  Draw to (18.8, 22.4)
02B2  98 66        L16  Draw to (17.2, 20)
02B4  98 53        L16  Draw to (17.2, 16.2)
02B6  A6 46        L16  Draw to (18.8, 13.7)
02B8  BD 42        L16  Draw to (21.4, 12.8)
```

</details>


<details>
<summary><code>02BA–02C2</code> &nbsp; <strong>Character Colon</strong> &nbsp; · &nbsp; 9 B</summary>

```
02BA  04           4 points form 2 strokes. Each point occupies two bytes.
02BB  79 81        L17  Move to (10.9, 0.4)
02BD  79 12        L17  Draw to (10.9, 5.5)
02BF  79 EE        L17  Move to (10.9, 34.4)
02C1  79 7E        L17  Draw to (10.9, 39.5)
```

</details>


<details>
<summary><code>02C3–02C7</code> &nbsp; <strong>Character Decimal point</strong> &nbsp; · &nbsp; 5 B</summary>

```
02C3  02           2 points form 1 stroke. Each point occupies two bytes.
02C4  79 86        L18  Move to (10.9, 0.4)
02C6  79 7A        L18  Draw to (10.9, 8.6)
```

</details>


<details>
<summary><code>02C8–02C8</code> &nbsp; <strong>Character Space</strong> &nbsp; · &nbsp; 1 B</summary>

```
02C8  00           A space advances the text without drawing any strokes.
```

</details>


<details>
<summary><code>02C9–02CF</code> &nbsp; <strong>Character L</strong> &nbsp; · &nbsp; 7 B</summary>

```
02C9  03           3 points form 1 stroke. Each point occupies two bytes.
02CA  30 83        L20  Move to (1.7, 0.3)
02CC  30 74        L20  Draw to (1.7, 10.9)
02CE  EC 74        L20  Draw to (8.3, 10.9)
```

</details>


<details>
<summary><code>02D0–02DA</code> &nbsp; <strong>Character A</strong> &nbsp; · &nbsp; 11 B</summary>

```
02D0  05           5 points form 2 strokes. Each point occupies two bytes.
02D1  10 F5        L21  Move to (0.7, 11)
02D3  7B 05        L21  Draw to (5.3, 0.5)
02D5  E2 75        L21  Draw to (9.7, 11)
02D7  36 CD        L21  Move to (2.3, 7.2)
02D9  BD 4D        L21  Draw to (8.1, 7.2)
```

</details>


<details>
<summary><code>02DB–02EB</code> &nbsp; <strong>Character P</strong> &nbsp; · &nbsp; 17 B</summary>

```
02DB  08           8 points form 1 stroke. Each point occupies two bytes.
02DC  2C F5        L22  Move to (1.7, 11)
02DE  2C 05        L22  Draw to (1.7, 0.5)
02E0  A9 05        L22  Draw to (6.6, 0.5)
02E2  DF 11        L22  Draw to (8.7, 1.6)
02E4  E4 23        L22  Draw to (8.9, 3.3)
02E6  D2 36        L22  Draw to (8.2, 5.1)
02E8  A9 3F        L22  Draw to (6.6, 5.9)
02EA  2C 3F        L22  Draw to (1.7, 5.9)
```

</details>


<details>
<summary><code>02EC–0302</code> &nbsp; <strong>Character R</strong> &nbsp; · &nbsp; 23 B</summary>

```
02EC  0B           11 points form 2 strokes. Each point occupies two bytes.
02ED  28 F5        L23  Move to (1.7, 11)
02EF  28 05        L23  Draw to (1.7, 0.5)
02F1  A1 05        L23  Draw to (6.9, 0.5)
02F3  CF 0F        L23  Draw to (8.9, 1.4)
02F5  D6 23        L23  Draw to (9.2, 3.3)
02F7  C6 34        L23  Draw to (8.5, 4.9)
02F9  A1 3E        L23  Draw to (6.9, 5.8)
02FB  28 3E        L23  Draw to (1.7, 5.8)
02FD  9E BF        L23  Move to (6.8, 5.9)
02FF  C8 4A        L23  Draw to (8.6, 6.9)
0301  D8 75        L23  Draw to (9.3, 11)
```

</details>


<details>
<summary><code>0303–030F</code> &nbsp; <strong>Character E</strong> &nbsp; · &nbsp; 13 B</summary>

```
0303  06           6 points form 2 strokes. Each point occupies two bytes.
0304  DA 85        L24  Move to (8.5, 0.5)
0306  2C 05        L24  Draw to (1.7, 0.5)
0308  2C 74        L24  Draw to (1.7, 10.9)
030A  DF 74        L24  Draw to (8.7, 10.9)
030C  2C BB        L24  Move to (1.7, 5.5)
030E  CF 3B        L24  Draw to (8.1, 5.5)
```

</details>


<details>
<summary><code>0310–0330</code> &nbsp; <strong>Character S</strong> &nbsp; · &nbsp; 33 B</summary>

```
0310  10           16 points form 1 stroke. Each point occupies two bytes.
0311  E1 A3        L25  Move to (8.8, 3.3)
0313  CD 10        L25  Draw to (8, 1.5)
0315  A4 07        L25  Draw to (6.4, 0.7)
0317  61 07        L25  Draw to (3.8, 0.7)
0319  33 0F        L25  Draw to (2, 1.4)
031B  1F 21        L25  Draw to (1.2, 3.1)
031D  31 32        L25  Draw to (1.9, 4.7)
031F  66 3B        L25  Draw to (4, 5.5)
0321  C3 46        L25  Draw to (7.6, 6.6)
0323  E1 52        L25  Draw to (8.8, 7.7)
0325  E1 65        L25  Draw to (8.8, 9.5)
0327  C5 74        L25  Draw to (7.7, 10.9)
0329  8D 7C        L25  Draw to (5.5, 11.6)
032B  54 79        L25  Draw to (3.3, 11.3)
032D  26 6D        L25  Draw to (1.5, 10.2)
032F  1A 5A        L25  Draw to (1, 8.4)
```

</details>


<details>
<summary><code>0331–0339</code> &nbsp; <strong>Character T</strong> &nbsp; · &nbsp; 9 B</summary>

```
0331  04           4 points form 2 strokes. Each point occupies two bytes.
0332  0D 85        L26  Move to (0.5, 0.5)
0334  E6 05        L26  Draw to (9, 0.5)
0336  78 85        L26  Move to (4.7, 0.5)
0338  78 75        L26  Draw to (4.7, 11)
```

</details>


<details>
<summary><code>033A–0348</code> &nbsp; <strong>Character U</strong> &nbsp; · &nbsp; 15 B</summary>

```
033A  07           7 points form 1 stroke. Each point occupies two bytes.
033B  1C 83        L27  Move to (1.2, 0.3)
033D  1C 53        L27  Draw to (1.2, 7.8)
033F  38 6F        L27  Draw to (2.4, 10.4)
0341  7B 7B        L27  Draw to (5.3, 11.5)
0343  BF 6F        L27  Draw to (8.2, 10.4)
0345  DB 53        L27  Draw to (9.4, 7.8)
0347  DB 03        L27  Draw to (9.4, 0.3)
```

</details>


<details>
<summary><code>0349–0357</code> &nbsp; <strong>Character M</strong> &nbsp; · &nbsp; 15 B</summary>

```
0349  07           7 points form 1 stroke. Each point occupies two bytes.
034A  20 F5        L28  Move to (1.6, 11)
034C  20 06        L28  Draw to (1.6, 0.6)
034E  27 06        L28  Draw to (2, 0.6)
0350  80 72        L28  Draw to (6.5, 10.7)
0352  D7 06        L28  Draw to (10.9, 0.6)
0354  DF 06        L28  Draw to (11.3, 0.6)
0356  DF 75        L28  Draw to (11.3, 11)
```

</details>

</details>

</details>


<details>
<summary><code>0358–036B</code> &nbsp; <strong>Redraw tables</strong> &nbsp; · &nbsp; 20 B</summary>

```
0358  44           With hours · Tens of hours · A change here redraws 3 strips, numbered 4 through 6. They cover screen columns 64 to 111.
0359  46           With hours · Hours · A change here redraws 3 strips, numbered 6 through 8. They cover screen columns 96 to 143.
035A  20           With hours · Hour colon · This separator stays fixed between ticks. The space holds its place in the lookup table.
035B  49           With hours · Tens of minutes · A change here redraws 3 strips, numbered 9 through 11. They cover screen columns 144 to 191.
035C  2C           With hours · Minutes · A change here redraws 2 strips, numbered 12 through 13. They cover screen columns 192 to 223.
035D  20           With hours · Minute colon · This separator stays fixed between ticks. The space holds its place in the lookup table.
035E  4F           With hours · Tens of seconds · A change here redraws 3 strips, numbered 15 through 17. They cover screen columns 240 to 287.
035F  51           With hours · Seconds · A change here redraws 3 strips, numbered 17 through 19. They cover screen columns 272 to 319.
0360  20           With hours · Decimal point · This separator stays fixed between ticks. The space holds its place in the lookup table.
0361  54           With hours · Tenths · A change here redraws 3 strips, numbered 20 through 22. They cover screen columns 320 to 367.
0362  56           With hours · Hundredths · A change here redraws 3 strips, numbered 22 through 24. They cover screen columns 352 to 399.
0363  64           Without hours · Tens of minutes · A change here redraws 4 strips, numbered 4 through 7. They cover screen columns 64 to 127.
0364  67           Without hours · Minutes · A change here redraws 4 strips, numbered 7 through 10. They cover screen columns 112 to 175.
0365  20           Without hours · Minute colon · This separator stays fixed between ticks. The space holds its place in the lookup table.
0366  6B           Without hours · Tens of seconds · A change here redraws 4 strips, numbered 11 through 14. They cover screen columns 176 to 239.
0367  6E           Without hours · Seconds · A change here redraws 4 strips, numbered 14 through 17. They cover screen columns 224 to 287.
0368  20           Without hours · Decimal point · This separator stays fixed between ticks. The space holds its place in the lookup table.
0369  72           Without hours · Tenths · A change here redraws 4 strips, numbered 18 through 21. They cover screen columns 288 to 351.
036A  75           Without hours · Hundredths · A change here redraws 4 strips, numbered 21 through 24. They cover screen columns 336 to 399.
036B  00           Data alignment · One zero byte rounds the data block up to a multiple of four bytes.
```

</details>


<details>
<summary><code>036C–0373</code> &nbsp; <strong>Instruction RAM segment header</strong> &nbsp; · &nbsp; 8 B</summary>

```
036C  00 00 38 40  Instruction RAM address · The ROM copies this segment to 0x40380000.
0370  00 29 00 00  Instruction RAM length · The next 10,496 bytes hold the 504-byte constant pool and the compiled watch routines.
```

</details>


<details>
<summary><code>0374–056B</code> &nbsp; <strong>126 shared constants</strong> &nbsp; · &nbsp; 504 B</summary>

Each four-byte word is stored least significant byte first. The detailed [constant table](../listing/constants.md) lists every instruction that loads it.


<details>
<summary><code>0374–03B3</code> &nbsp; <strong>Words 1–16</strong> &nbsp; · &nbsp; 64 B</summary>

```
0374  20 4E 00 00  Screen refresh interval · While running, the watch redraws the time after 20,000 microseconds. The startup failure loop uses the same delay.
0378  00 00 CB 3F  Stopwatch state · RAM address for button history, timing, laps and screen state.
037C  00 00 CA 3F  Expanded font buffer · RAM address where the watch builds the glyph masks used for drawing.
0380  9B B8 00 00  Expanded font size · The five font faces occupy 47,259 bytes after expansion.
0384  00 80 C9 3F  Packed font address · Start of the 824-byte font table in data RAM.
0388  A0 86 01 00  Font error delay · Waits 100 milliseconds per loop if the font expansion returns the wrong length.
038C  A1 3A D8 50  Watchdog write key · Temporarily unlocks RTC and timer watchdog settings during startup.
0390  00 30 02 60  System timer base · Starting address of the registers used to latch and read the system timer.
0394  00 00 00 40  Timer snapshot request · Sets bit 30 to capture the current timer count.
0398  00 00 00 20  Timer snapshot ready · Bit 29 indicates that the captured count is ready to read.
039C  FF FF FF 7F  Timer count mask · Keeps the low 31 bits of the startup timer sample.
03A0  00 80 00 60  Real-time clock base · Starting address for clock, sleep, alarm and watchdog registers.
03A4  2A 31 1D 8F  Super watchdog write key · Unlocks the separate super watchdog before startup enables automatic feeding.
03A8  00 00 00 80  High bit · Enables automatic super watchdog feeding. The same bit also triggers RTC requests.
03AC  98 80 00 60  RTC watchdog settings · Address of the RTC watchdog configuration register.
03B0  B0 80 00 60  RTC watchdog protection · Address used to unlock and relock RTC watchdog settings.
```

</details>


<details>
<summary><code>03B4–03F3</code> &nbsp; <strong>Words 17–32</strong> &nbsp; · &nbsp; 64 B</summary>

```
03B4  FF EF FF 7F  RTC watchdog mask · Clears the boot and regular enable bits while preserving the remaining settings.
03B8  00 00 0C 60  Peripheral control base · Shared register page for peripheral clocks and resets. The first clock register is 24 bytes in.
03BC  00 A0 00 20  Timer clock gates · Enables clocks for both timer groups and the system timer.
03C0  FF 5F FF DF  Timer reset mask · Clears the reset bits for the three timer blocks.
03C4  48 F0 01 60  Timer 0 watchdog settings · Configuration address for the watchdog in timer group 0.
03C8  64 F0 01 60  Timer 0 watchdog protection · Address used to unlock and relock the timer group 0 watchdog.
03CC  FF BF FF 7F  Timer watchdog mask · Clears the boot and regular watchdog enable bits in both timer groups.
03D0  48 00 02 60  Timer 1 watchdog settings · Configuration address for the watchdog in timer group 1.
03D4  64 00 02 60  Timer 1 watchdog protection · Address used to unlock and relock the timer group 1 watchdog.
03D8  FF FF FF DF  Timer reset release · Clears the system timer reset bit on a second startup attempt.
03DC  FF FF FF E7  Timer stall mask · Clears the bits that would pause the timer when a CPU stalls.
03E0  01 00 00 40  System timer enable · Turns on timer unit 0 and its clock.
03E4  00 0E 00 00  Minimum startup ticks · The timer must advance at least 3,584 ticks during the 256-microsecond startup check.
03E8  00 13 00 00  Maximum startup ticks · The startup check accepts at most 4,864 ticks over 256 microseconds.
03EC  00 40 00 60  GPIO register base · Starting address for pin input, output and wake settings.
03F0  00 90 00 60  Pin routing page · Shared register page for pin functions. The GPIO0 register is four bytes in.
```

</details>


<details>
<summary><code>03F4–0433</code> &nbsp; <strong>Words 33–48</strong> &nbsp; · &nbsp; 64 B</summary>

```
03F4  00 1B 00 00  GPIO0 input settings · Configures the GPIO0 button input with a pull-up. The battery bus uses the same pin settings.
03F8  00 1A 00 00  GPIO3 input settings · Configures the GPIO3 button input with the board supplying its bias.
03FC  00 40 00 00  Battery clock pin · Selects GPIO14 for the battery bus clock. The same bit selects GPIO46 in the upper pin bank.
0400  74 40 00 60  Pin configuration table · Each GPIO pin has a four-byte settings register starting at this address.
0404  54 45 00 60  Output signal table · Base address of the registers that select each pin's output signal.
0408  04 90 00 60  Pin function table · Base address for the pin function registers, indexed by pin number.
040C  00 18 00 00  Display pin settings · Selects GPIO routing and drive strength for display output pins.
0410  00 01 CB 3F  Live sample · RAM address for the latest time, lap, count and control flags.
0414  00 C0 CA 3F  Display tile buffer · RAM address of one 466-by-16 strip of pixels.
0418  20 1D 00 00  Pixels per strip · One full strip contains 7,456 pixels, each stored in a 16-bit word.
041C  40 01 CB 3F  Screen rectangle · RAM address of the x position, y position, width and height sent to the panel.
0420  FF FF FF 3F  Full redraw mask · Selects all 30 strips when the watch starts or changes screens.
0424  F0 FF FF 01  Time and labels mask · Selects strips 4 through 24 to refresh the time, action labels and lap details.
0428  20 01 CB 3F  Displayed sample · RAM address of the sample used for the current frame and compared with the next live sample.
042C  00 18 CB 3F  Current strip index · The renderer reads the selected strip number 2,048 bytes into the rows buffer.
0430  00 10 CB 3F  Rows buffer · RAM address passed to the renderer with the current strip selection.
```

</details>


<details>
<summary><code>0434–0473</code> &nbsp; <strong>Words 49–64</strong> &nbsp; · &nbsp; 64 B</summary>

```
0434  00 80 03 60  USB status page · The sleep check reads the USB register four bytes into this page.
0438  00 00 00 38  RTC selection mask · Preserves three selection bits while requesting a fresh RTC reading.
043C  00 00 01 00  RTC alarm enable · Sets bit 16 above the high part of the 48-bit alarm target.
0440  00 00 40 00  RTC bridge setting · Preserves the bridge bit when requesting sleep.
0444  00 80 00 00  Sleep request limit · Limits polling to 32,768 iterations if the CPU keeps running after a sleep request.
0448  00 40 01 00  Battery sleep interval · Requests 81,920 slow-clock ticks, nominally about 0.6 seconds.
044C  40 15 00 00  RTC power guard · Declines sleep if conflicting power options are active.
0450  00 00 00 CA  Sleep clock guard · Checks for clock settings incompatible with the planned light sleep.
0454  08 20 28 00  Digital power guard · Detects conflicting digital power settings before sleep.
0458  00 00 04 00  Peripheral power guard · Declines sleep if this peripheral power bit is already set.
045C  00 E4 03 00  Button interrupt guard · Checks both button pins for conflicting interrupt or wake settings.
0460  80 2A 00 00  RTC power options · Sets the power options used to keep clock circuitry running during light sleep.
0464  00 80 00 14  Sleep clock options · Sets the RTC clock bits used to retain clock support during light sleep.
0468  FF FF DF FF  SDIO sleep mask · Temporarily clears bit 21 in the SDIO settings during light sleep.
046C  FF FF EF FF  Peripheral sleep mask · Temporarily clears bit 20 in the peripheral power settings.
0470  FF FF FF 07  Digital sleep mask · Clears the five high power-down bits before entering light sleep.
```

</details>


<details>
<summary><code>0474–04B3</code> &nbsp; <strong>Words 65–80</strong> &nbsp; · &nbsp; 64 B</summary>

```
0474  00 00 06 00  Wake sources · Selects the GPIO buttons and RTC timer as wake sources.
0478  FF 0F 00 80  Sleep rejection mask · Preserves unrelated bits before replacing the sleep rejection settings.
047C  00 C0 00 40  Sleep rejection sources · Allows a button or timer event to cancel a pending light sleep request.
0480  00 26 00 00  GPIO0 wake level · Sets the GPIO0 button to wake the watch on a low level.
0484  80 26 00 00  GPIO3 wake level · Sets the GPIO3 button to wake the watch on a high level.
0488  10 00 00 F8  Digital power readback · Selects the six digital power bits checked before requesting sleep.
048C  00 F0 FF 7F  Sleep rejection readback · Selects the rejection settings that must match before sleep.
0490  E0 2E 00 00  Button debounce interval · A changed button must stay stable for 12 milliseconds. The screen-off idle check uses the same interval.
0494  90 D0 03 00  Sleep retry delay · Delays the next power check by 250 milliseconds after a failed attempt.
0498  00 20 0C 60  Interrupt routing table · Start of the primary CPU's peripheral interrupt routes, one word per source.
049C  F0 E8 AB D1  Stopwatch limit · Low 32 bits of the 359,999,990,000-microsecond cap, or 99 hours, 59 minutes and 59.99 seconds.
04A0  C0 27 09 00  Long press threshold · At zero, holding the small button for 600 milliseconds starts the screen-off sequence.
04A4  7F B0 ED FF  Deadline overflow guard · Low 32 bits of the latest safe starting time for adding a 1.2-second delay.
04A8  80 4F 12 00  Battery screen deadline · The battery screen becomes available after a 1.2-second hold.
04AC  10 27 00 00  Centisecond divisor · Divides microseconds by 10,000 to obtain hundredths of a second.
04B0  40 7E 05 00  One-hour threshold · At 360,000 hundredths, the watch adds hours and switches to compact digits.
```

</details>


<details>
<summary><code>04B4–04F3</code> &nbsp; <strong>Words 81–96</strong> &nbsp; · &nbsp; 64 B</summary>

```
04B4  38 83 C9 3F  Long time strip table · Address of the 11 strip codes used to redraw changed digits when hours are shown.
04B8  43 83 C9 3F  Short time strip table · Address of the eight strip codes used when the time is under one hour.
04BC  90 0E 00 00  Tile clearing count · Clears 3,728 pairs of pixels before drawing a fresh strip.
04C0  00 08 00 00  Strip index offset · The current strip number follows 2,048 reserved bytes in the rows buffer.
04C4  E9 D0 D3 01  Battery text layout · Packs center x 233, baseline y 244 and shade 58 for the battery percentage.
04C8  74 0A 00 00  Compact digits · Byte offset 2,676 selects the compact time font in the expanded buffer.
04CC  53 45 00 00  Large digits · Byte offset 17,747 selects the large time font in the expanded buffer.
04D0  00 00 90 07  Main time shade · Places shade 242 in the high bits of the time layout word.
04D4  00 F4 03 00  Compact time baseline · Packs a baseline of 253 pixels into the layout for the time with hours.
04D8  00 18 04 00  Large time baseline · Packs a baseline of 262 pixels into the layout for the time without hours.
04DC  CF 51 19 01  PAUSE label · Five packed glyph indices spell PAUSE while the stopwatch runs.
04E0  72 3A 38 01  START label · Five packed glyph indices spell START when the stopwatch is at zero.
04E4  30 4A 5A 23  RESUME label · Six packed glyph indices spell RESUME when the stopwatch is paused.
04E8  4A 40 00 00  Label font · Byte offset 16,458 selects the action and lap label font.
04EC  9B D8 61 03  Primary action layout · Packs center x 155, baseline y 118 and shade 108 for the primary button label.
04F0  CD 3D 00 00  LAP label · Three packed glyph indices spell LAP while the stopwatch runs.
```

</details>


<details>
<summary><code>04F4–0533</code> &nbsp; <strong>Words 97–112</strong> &nbsp; · &nbsp; 64 B</summary>

```
04F4  30 CA 38 01  RESET label · Five packed glyph indices spell RESET while the stopwatch is stopped.
04F8  00 D8 01 00  Secondary action baseline · Packs a baseline of 118 pixels for the LAP or RESET label.
04FC  E9 14 C5 02  Lap count layout · Packs center x 233, baseline y 325 and shade 88 for the lap count.
0500  F7 AE 00 00  Lap time font · Byte offset 44,791 selects the small font for the last lap time.
0504  E9 90 F5 04  Lap time layout · Packs center x 233, baseline y 356 and shade 158 for the last lap time.
0508  08 40 00 60  GPIO set register · Writing a one drives the selected output high without changing other outputs.
050C  0C 40 00 60  GPIO clear register · Writing a one drives the selected output low without changing other outputs.
0510  00 10 00 00  Display chip select · Selects GPIO12 for display commands. The SPI idle loop also uses 4,096 as its limit.
0514  02 10 00 00  Display idle levels · Drives chip select and reset high before enabling the display outputs.
0518  F2 10 00 00  Display output mask · Enables the display's chip select, reset and four data pins.
051C  40 0D 03 00  Panel reset delay · Waits 200 milliseconds on each side of the display reset release.
0520  C0 D4 01 00  Panel wake delay · Waits 120 milliseconds after sending the display's sleep exit command.
0524  00 40 02 60  SPI2 register base · Starting address of the display transfer controller's registers.
0528  00 80 20 00  SPI2 control settings · Selects most-significant-bit first and configures the quad and write-protect polarity bits.
052C  01 10 00 00  SPI2 clock divider · Divides the 80 MHz source to generate a 40 MHz display clock.
0530  00 00 00 B8  SPI address length · Sets the display transfer address field to 24 bits.
```

</details>


<details>
<summary><code>0534–056B</code> &nbsp; <strong>Words 113–126</strong> &nbsp; · &nbsp; 56 B</summary>

```
0534  32 00 00 70  SPI display command · Packs command 0x32 with an eight-bit command length.
0538  00 00 3C 00  SPI display address · Left-aligns the display's 24-bit address 0x003C00 in a 32-bit register.
053C  00 44 00 60  SPI pin routing page · Shared register page for connecting the display clock and data pins to SPI2.
0540  00 00 80 01  SPI busy mask · Tests whether the SPI controller is still updating or transferring data.
0544  C0 20 00 C8  First SPI burst · Sends the command and address before the first group of quad-lane pixels.
0548  C0 20 00 08  Following SPI bursts · Continues sending pixels across four data lines without repeating the command or address.
054C  00 00 80 00  SPI update command · Tells SPI2 to apply the current transfer settings.
0550  00 00 00 01  SPI transfer command · Starts the configured SPI2 transfer.
0554  98 40 02 60  SPI pixel buffer · Address of the first transfer word. Each word carries two 16-bit pixels.
0558  00 C0 00 00  Battery bus pins · Selects both the clock and data pins to check that the battery bus has returned high.
055C  28 40 00 60  Release battery bus · Disables the selected output drivers so the battery bus lines can rise.
0560  24 40 00 60  Pull battery bus low · Enables the selected low output drivers to pull battery bus lines down.
0564  FF FF FF 00  Glyph distance mask · Keeps the low 24 bits of the squared distance used to shade a stroke.
0568  2C A5 10 C3  Packed font check · Expected result of the rolling check over all 824 packed font bytes before drawing.
```

</details>

</details>

[All ranges](README.md) · [Key](README.md#reading-a-row) · [Startup and sleep](02-startup.md) →

[Back to the explorer](../../README.md#firmware-explorer) · [Back to the watch](../../README.md#stopwatch-in-blood)
