# Font metrics and stroke paths

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x0020` through `0x0357`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[font/src/main.blood](../../font/src/main.blood) · [font/src/paths.blood](../../font/src/paths.blood)

```text

font/src/main.blood  ·  L83   dst.push_u16_le(m.base.to_u16())
0020  00 00        Battery · Font offset       Start this size at byte 0 in the 47,259-byte expanded font buffer.

font/src/main.blood  ·  L84   dst.push_byte(raw[0])
0022  0B           Battery · Character slots   Reserve 11 seven-byte character records before the pixel masks.

font/src/main.blood  ·  L85   dst.push_byte(used[idx])
0023  0B           Battery · Characters drawn  The rasterizer builds 11 masks for this size at startup.

font/src/main.blood  ·  L86   dst.push_byte(raw[2])
0024  13           Battery · Digit width       Each digit occupies a mask 19 pixels wide.

font/src/main.blood  ·  L87   dst.push_byte(raw[4])
0025  13           Battery · Digit spacing     Advance 19 pixels horizontally before drawing the next digit.

font/src/main.blood  ·  L88   dst.push_byte(digits[idx])
0026  10           Battery · Digit stroke radius  The line radius is 16/16 of a pixel (1 px).

font/src/main.blood  ·  L105   dst.push_byte(h|((baseline-256)<<6).to_u8())
0027  58           Battery · Digit 0           The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
0028  57           Battery · Digit 1           The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
0029  17           Battery · Digit 2           The low six bits give a height of 23 px. The top two put the bottom edge 0 px below the baseline.
002A  58           Battery · Digit 3           The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
002B  57           Battery · Digit 4           The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002C  57           Battery · Digit 5           The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002D  58           Battery · Digit 6           The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
002E  57           Battery · Digit 7           The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002F  58           Battery · Digit 8           The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
0030  58           Battery · Digit 9           The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
0031  25           Battery · Percent sign character  ASCII 37 identifies the percent sign in this size.
0032  1D           Battery · Percent sign width  The mask spans 29 pixels horizontally.
0033  19           Battery · Percent sign height  The mask spans 25 pixel rows.
0034  1E           Battery · Percent sign spacing  Move 30 pixels to the right for the next character.
0035  E9           Battery · Percent sign vertical position  The top of this mask sits 23 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
0036  0F           Battery · Percent sign radius  The stroke radius is 0.9375 px, stored as 15 sixteenths of a pixel.

font/src/main.blood  ·  L83   dst.push_u16_le(m.base.to_u16())
0037  74 0A        Hours · Font offset         Start this size at byte 2,676 in the 47,259-byte expanded font buffer.

font/src/main.blood  ·  L84   dst.push_byte(raw[0])
0039  16           Hours · Character slots     Reserve 22 seven-byte character records before the pixel masks.

font/src/main.blood  ·  L85   dst.push_byte(used[idx])
003A  0C           Hours · Characters drawn    The rasterizer builds 12 masks for this size at startup.

font/src/main.blood  ·  L86   dst.push_byte(raw[2])
003B  20           Hours · Digit width         Each digit occupies a mask 32 pixels wide.

font/src/main.blood  ·  L87   dst.push_byte(raw[4])
003C  21           Hours · Digit spacing       Advance 33 pixels horizontally before drawing the next digit.

font/src/main.blood  ·  L88   dst.push_byte(digits[idx])
003D  1A           Hours · Digit stroke radius  The line radius is 26/16 of a pixel (1.625 px).

font/src/main.blood  ·  L105   dst.push_byte(h|((baseline-256)<<6).to_u8())
003E  69           Hours · Digit 0             The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
003F  28           Hours · Digit 1             The low six bits give a height of 40 px. The top two put the bottom edge 0 px below the baseline.
0040  69           Hours · Digit 2             The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0041  69           Hours · Digit 3             The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0042  28           Hours · Digit 4             The low six bits give a height of 40 px. The top two put the bottom edge 0 px below the baseline.
0043  68           Hours · Digit 5             The low six bits give a height of 40 px. The top two put the bottom edge 1 px below the baseline.
0044  69           Hours · Digit 6             The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0045  68           Hours · Digit 7             The low six bits give a height of 40 px. The top two put the bottom edge 1 px below the baseline.
0046  69           Hours · Digit 8             The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0047  69           Hours · Digit 9             The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
0048  3A           Hours · Colon character     ASCII 58 identifies the colon in this size.
0049  10           Hours · Colon width         The mask spans 16 pixels horizontally.
004A  1D           Hours · Colon height        The mask spans 29 pixel rows.
004B  11           Hours · Colon spacing       Move 17 pixels to the right for the next character.
004C  E4           Hours · Colon vertical position  The top of this mask sits 28 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
004D  25           Hours · Colon radius        The stroke radius is 2.3125 px, stored as 37 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
004E  2E           Hours · Decimal point character  ASCII 46 identifies the decimal point in this size.
004F  10           Hours · Decimal point width  The mask spans 16 pixels horizontally.
0050  06           Hours · Decimal point height  The mask spans 6 pixel rows.
0051  11           Hours · Decimal point spacing  Move 17 pixels to the right for the next character.
0052  FA           Hours · Decimal point vertical position  The top of this mask sits 6 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
0053  25           Hours · Decimal point radius  The stroke radius is 2.3125 px, stored as 37 sixteenths of a pixel.

font/src/main.blood  ·  L83   dst.push_u16_le(m.base.to_u16())
0054  4A 40        Labels · Font offset        Start this size at byte 16,458 in the 47,259-byte expanded font buffer.

font/src/main.blood  ·  L84   dst.push_byte(raw[0])
0056  16           Labels · Character slots    Reserve 22 seven-byte character records before the pixel masks.

font/src/main.blood  ·  L85   dst.push_byte(used[idx])
0057  16           Labels · Characters drawn   The rasterizer builds 22 masks for this size at startup.

font/src/main.blood  ·  L86   dst.push_byte(raw[2])
0058  09           Labels · Digit width        Each digit occupies a mask 9 pixels wide.

font/src/main.blood  ·  L87   dst.push_byte(raw[4])
0059  0A           Labels · Digit spacing      Advance 10 pixels horizontally before drawing the next digit.

font/src/main.blood  ·  L88   dst.push_byte(digits[idx])
005A  06           Labels · Digit stroke radius  The line radius is 6/16 of a pixel (0.375 px).

font/src/main.blood  ·  L105   dst.push_byte(h|((baseline-256)<<6).to_u8())
005B  4C           Labels · Digit 0            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005C  4C           Labels · Digit 1            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005D  4C           Labels · Digit 2            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005E  4C           Labels · Digit 3            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005F  4C           Labels · Digit 4            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0060  4C           Labels · Digit 5            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0061  4C           Labels · Digit 6            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0062  0B           Labels · Digit 7            The low six bits give a height of 11 px. The top two put the bottom edge 0 px below the baseline.
0063  4C           Labels · Digit 8            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0064  4C           Labels · Digit 9            The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
0065  3A           Labels · Colon character    ASCII 58 identifies the colon in this size.
0066  05           Labels · Colon width        The mask spans 5 pixels horizontally.
0067  08           Labels · Colon height       The mask spans 8 pixel rows.
0068  06           Labels · Colon spacing      Move 6 pixels to the right for the next character.
0069  F8           Labels · Colon vertical position  The top of this mask sits 8 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
006A  08           Labels · Colon radius       The stroke radius is 0.5 px, stored as 8 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
006B  2E           Labels · Decimal point character  ASCII 46 identifies the decimal point in this size.
006C  05           Labels · Decimal point width  The mask spans 5 pixels horizontally.
006D  02           Labels · Decimal point height  The mask spans 2 pixel rows.
006E  06           Labels · Decimal point spacing  Move 6 pixels to the right for the next character.
006F  FE           Labels · Decimal point vertical position  The top of this mask sits 2 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
0070  08           Labels · Decimal point radius  The stroke radius is 0.5 px, stored as 8 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
0071  20           Labels · Space character    ASCII 32 identifies the space in this size.
0072  05           Labels · Space width        The mask spans 5 pixels horizontally.
0073  01           Labels · Space height       The mask spans 1 pixel row.
0074  06           Labels · Space spacing      Move 6 pixels to the right for the next character.
0075  00           Labels · Space vertical position  The blank mask begins at the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
0076  08           Labels · Space radius       This unused radius fills the standard record. A space has no strokes.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
0077  4C           Labels · L character        ASCII 76 identifies the letter L in this size.
0078  09           Labels · L width            The mask spans 9 pixels horizontally.
0079  0C           Labels · L height           The mask spans 12 pixel rows.
007A  0A           Labels · L spacing          Move 10 pixels to the right for the next character.
007B  F5           Labels · L vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
007C  07           Labels · L radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
007D  41           Labels · A character        ASCII 65 identifies the letter A in this size.
007E  0B           Labels · A width            The mask spans 11 pixels horizontally.
007F  0C           Labels · A height           The mask spans 12 pixel rows.
0080  0C           Labels · A spacing          Move 12 pixels to the right for the next character.
0081  F5           Labels · A vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
0082  07           Labels · A radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
0083  50           Labels · P character        ASCII 80 identifies the letter P in this size.
0084  0A           Labels · P width            The mask spans 10 pixels horizontally.
0085  0C           Labels · P height           The mask spans 12 pixel rows.
0086  0B           Labels · P spacing          Move 11 pixels to the right for the next character.
0087  F5           Labels · P vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
0088  07           Labels · P radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
0089  52           Labels · R character        ASCII 82 identifies the letter R in this size.
008A  0B           Labels · R width            The mask spans 11 pixels horizontally.
008B  0C           Labels · R height           The mask spans 12 pixel rows.
008C  0C           Labels · R spacing          Move 12 pixels to the right for the next character.
008D  F5           Labels · R vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
008E  07           Labels · R radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
008F  45           Labels · E character        ASCII 69 identifies the letter E in this size.
0090  0A           Labels · E width            The mask spans 10 pixels horizontally.
0091  0C           Labels · E height           The mask spans 12 pixel rows.
0092  0B           Labels · E spacing          Move 11 pixels to the right for the next character.
0093  F5           Labels · E vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
0094  07           Labels · E radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
0095  53           Labels · S character        ASCII 83 identifies the letter S in this size.
0096  0A           Labels · S width            The mask spans 10 pixels horizontally.
0097  0C           Labels · S height           The mask spans 12 pixel rows.
0098  0B           Labels · S spacing          Move 11 pixels to the right for the next character.
0099  F4           Labels · S vertical position  The top of this mask sits 12 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
009A  07           Labels · S radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
009B  54           Labels · T character        ASCII 84 identifies the letter T in this size.
009C  0A           Labels · T width            The mask spans 10 pixels horizontally.
009D  0C           Labels · T height           The mask spans 12 pixel rows.
009E  0B           Labels · T spacing          Move 11 pixels to the right for the next character.
009F  F5           Labels · T vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
00A0  07           Labels · T radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
00A1  55           Labels · U character        ASCII 85 identifies the letter U in this size.
00A2  0B           Labels · U width            The mask spans 11 pixels horizontally.
00A3  0C           Labels · U height           The mask spans 12 pixel rows.
00A4  0C           Labels · U spacing          Move 12 pixels to the right for the next character.
00A5  F5           Labels · U vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
00A6  07           Labels · U radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
00A7  4D           Labels · M character        ASCII 77 identifies the letter M in this size.
00A8  0D           Labels · M width            The mask spans 13 pixels horizontally.
00A9  0C           Labels · M height           The mask spans 12 pixel rows.
00AA  0E           Labels · M spacing          Move 14 pixels to the right for the next character.
00AB  F5           Labels · M vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
00AC  07           Labels · M radius           The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.

font/src/main.blood  ·  L83   dst.push_u16_le(m.base.to_u16())
00AD  53 45        Main timer · Font offset    Start this size at byte 17,747 in the 47,259-byte expanded font buffer.

font/src/main.blood  ·  L84   dst.push_byte(raw[0])
00AF  16           Main timer · Character slots  Reserve 22 seven-byte character records before the pixel masks.

font/src/main.blood  ·  L85   dst.push_byte(used[idx])
00B0  0C           Main timer · Characters drawn  The rasterizer builds 12 masks for this size at startup.

font/src/main.blood  ·  L86   dst.push_byte(raw[2])
00B1  2D           Main timer · Digit width    Each digit occupies a mask 45 pixels wide.

font/src/main.blood  ·  L87   dst.push_byte(raw[4])
00B2  2D           Main timer · Digit spacing  Advance 45 pixels horizontally before drawing the next digit.

font/src/main.blood  ·  L88   dst.push_byte(digits[idx])
00B3  25           Main timer · Digit stroke radius  The line radius is 37/16 of a pixel (2.3125 px).

font/src/main.blood  ·  L105   dst.push_byte(h|((baseline-256)<<6).to_u8())
00B4  7A           Main timer · Digit 0        The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00B5  38           Main timer · Digit 1        The low six bits give a height of 56 px. The top two put the bottom edge 0 px below the baseline.
00B6  39           Main timer · Digit 2        The low six bits give a height of 57 px. The top two put the bottom edge 0 px below the baseline.
00B7  7A           Main timer · Digit 3        The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00B8  38           Main timer · Digit 4        The low six bits give a height of 56 px. The top two put the bottom edge 0 px below the baseline.
00B9  B9           Main timer · Digit 5        The low six bits give a height of 57 px. The top two put the bottom edge 2 px below the baseline.
00BA  7A           Main timer · Digit 6        The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00BB  78           Main timer · Digit 7        The low six bits give a height of 56 px. The top two put the bottom edge 1 px below the baseline.
00BC  7A           Main timer · Digit 8        The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00BD  7A           Main timer · Digit 9        The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
00BE  3A           Main timer · Colon character  ASCII 58 identifies the colon in this size.
00BF  17           Main timer · Colon width    The mask spans 23 pixels horizontally.
00C0  28           Main timer · Colon height   The mask spans 40 pixel rows.
00C1  18           Main timer · Colon spacing  Move 24 pixels to the right for the next character.
00C2  D8           Main timer · Colon vertical position  The top of this mask sits 40 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
00C3  38           Main timer · Colon radius   The stroke radius is 3.5 px, stored as 56 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
00C4  2E           Main timer · Decimal point character  ASCII 46 identifies the decimal point in this size.
00C5  17           Main timer · Decimal point width  The mask spans 23 pixels horizontally.
00C6  09           Main timer · Decimal point height  The mask spans 9 pixel rows.
00C7  18           Main timer · Decimal point spacing  Move 24 pixels to the right for the next character.
00C8  F8           Main timer · Decimal point vertical position  The top of this mask sits 8 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
00C9  38           Main timer · Decimal point radius  The stroke radius is 3.5 px, stored as 56 sixteenths of a pixel.

font/src/main.blood  ·  L83   dst.push_u16_le(m.base.to_u16())
00CA  F7 AE        Lap time · Font offset      Start this size at byte 44,791 in the 47,259-byte expanded font buffer.

font/src/main.blood  ·  L84   dst.push_byte(raw[0])
00CC  16           Lap time · Character slots  Reserve 22 seven-byte character records before the pixel masks.

font/src/main.blood  ·  L85   dst.push_byte(used[idx])
00CD  0C           Lap time · Characters drawn  The rasterizer builds 12 masks for this size at startup.

font/src/main.blood  ·  L86   dst.push_byte(raw[2])
00CE  0D           Lap time · Digit width      Each digit occupies a mask 13 pixels wide.

font/src/main.blood  ·  L87   dst.push_byte(raw[4])
00CF  0E           Lap time · Digit spacing    Advance 14 pixels horizontally before drawing the next digit.

font/src/main.blood  ·  L88   dst.push_byte(digits[idx])
00D0  09           Lap time · Digit stroke radius  The line radius is 9/16 of a pixel (0.5625 px).

font/src/main.blood  ·  L105   dst.push_byte(h|((baseline-256)<<6).to_u8())
00D1  51           Lap time · Digit 0          The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D2  10           Lap time · Digit 1          The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D3  51           Lap time · Digit 2          The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D4  51           Lap time · Digit 3          The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D5  10           Lap time · Digit 4          The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D6  51           Lap time · Digit 5          The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D7  51           Lap time · Digit 6          The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D8  10           Lap time · Digit 7          The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D9  51           Lap time · Digit 8          The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00DA  51           Lap time · Digit 9          The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
00DB  3A           Lap time · Colon character  ASCII 58 identifies the colon in this size.
00DC  07           Lap time · Colon width      The mask spans 7 pixels horizontally.
00DD  0C           Lap time · Colon height     The mask spans 12 pixel rows.
00DE  08           Lap time · Colon spacing    Move 8 pixels to the right for the next character.
00DF  F5           Lap time · Colon vertical position  The top of this mask sits 11 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
00E0  10           Lap time · Colon radius     The stroke radius is 1 px, stored as 16 sixteenths of a pixel.

font/src/main.blood  ·  L107   dst.push_bytes(raw[p..p+5])
00E1  2E           Lap time · Decimal point character  ASCII 46 identifies the decimal point in this size.
00E2  07           Lap time · Decimal point width  The mask spans 7 pixels horizontally.
00E3  03           Lap time · Decimal point height  The mask spans 3 pixel rows.
00E4  08           Lap time · Decimal point spacing  Move 8 pixels to the right for the next character.
00E5  FE           Lap time · Decimal point vertical position  The top of this mask sits 2 px above the baseline.

font/src/main.blood  ·  L108   dst.push_byte(if idx==2 && i>12 { 7u8 } else { marks[idx] })
00E6  10           Lap time · Decimal point radius  The stroke radius is 1 px, stored as 16 sixteenths of a pixel.

font/src/paths.blood  ·  L7   if c=='0' { return "22 2.6 27 3.3 31 5.3 34.6 9.3 37 14.8 38.6 22 39 29 38.6 36 37 43.4 34.6 48.7 31 52.5 27 54.6 22 55.5 17 54.6 13 52.5 9.5 48.7 7 43.4 5.6 36 5.2 29 5.6 22 7 14.8 9.5 9.3 13 5.3 17 3.3 22 2.6" }
00E7  19           0 · Point count             25 points form 1 stroke. Each point occupies two bytes.
00E8  7D 86        0 · Move to point 1         Lift the pen and start at (22, 2.6) in the reference box. X is 125/256 of the width and Y is 6/128 of the height. The pen-lift bit is set.
00EA  9A 07        0 · Draw to point 2         Draw from the previous point to (27, 3.3) in the reference box. X is 154/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
00EC  B0 0C        0 · Draw to point 3         Draw from the previous point to (31, 5.3) in the reference box. X is 176/256 of the width and Y is 12/128 of the height. The pen-lift bit is clear.
00EE  C5 15        0 · Draw to point 4         Draw from the previous point to (34.6, 9.3) in the reference box. X is 197/256 of the width and Y is 21/128 of the height. The pen-lift bit is clear.
00F0  D2 21        0 · Draw to point 5         Draw from the previous point to (37, 14.8) in the reference box. X is 210/256 of the width and Y is 33/128 of the height. The pen-lift bit is clear.
00F2  DC 31        0 · Draw to point 6         Draw from the previous point to (38.6, 22) in the reference box. X is 220/256 of the width and Y is 49/128 of the height. The pen-lift bit is clear.
00F4  DE 40        0 · Draw to point 7         Draw from the previous point to (39, 29) in the reference box. X is 222/256 of the width and Y is 64/128 of the height. The pen-lift bit is clear.
00F6  DC 4F        0 · Draw to point 8         Draw from the previous point to (38.6, 36) in the reference box. X is 220/256 of the width and Y is 79/128 of the height. The pen-lift bit is clear.
00F8  D2 60        0 · Draw to point 9         Draw from the previous point to (37, 43.4) in the reference box. X is 210/256 of the width and Y is 96/128 of the height. The pen-lift bit is clear.
00FA  C5 6B        0 · Draw to point 10        Draw from the previous point to (34.6, 48.7) in the reference box. X is 197/256 of the width and Y is 107/128 of the height. The pen-lift bit is clear.
00FC  B0 74        0 · Draw to point 11        Draw from the previous point to (31, 52.5) in the reference box. X is 176/256 of the width and Y is 116/128 of the height. The pen-lift bit is clear.
00FE  9A 78        0 · Draw to point 12        Draw from the previous point to (27, 54.6) in the reference box. X is 154/256 of the width and Y is 120/128 of the height. The pen-lift bit is clear.
0100  7D 7A        0 · Draw to point 13        Draw from the previous point to (22, 55.5) in the reference box. X is 125/256 of the width and Y is 122/128 of the height. The pen-lift bit is clear.
0102  61 78        0 · Draw to point 14        Draw from the previous point to (17, 54.6) in the reference box. X is 97/256 of the width and Y is 120/128 of the height. The pen-lift bit is clear.
0104  4A 74        0 · Draw to point 15        Draw from the previous point to (13, 52.5) in the reference box. X is 74/256 of the width and Y is 116/128 of the height. The pen-lift bit is clear.
0106  36 6B        0 · Draw to point 16        Draw from the previous point to (9.5, 48.7) in the reference box. X is 54/256 of the width and Y is 107/128 of the height. The pen-lift bit is clear.
0108  28 60        0 · Draw to point 17        Draw from the previous point to (7, 43.4) in the reference box. X is 40/256 of the width and Y is 96/128 of the height. The pen-lift bit is clear.
010A  20 4F        0 · Draw to point 18        Draw from the previous point to (5.6, 36) in the reference box. X is 32/256 of the width and Y is 79/128 of the height. The pen-lift bit is clear.
010C  1E 40        0 · Draw to point 19        Draw from the previous point to (5.2, 29) in the reference box. X is 30/256 of the width and Y is 64/128 of the height. The pen-lift bit is clear.
010E  20 31        0 · Draw to point 20        Draw from the previous point to (5.6, 22) in the reference box. X is 32/256 of the width and Y is 49/128 of the height. The pen-lift bit is clear.
0110  28 21        0 · Draw to point 21        Draw from the previous point to (7, 14.8) in the reference box. X is 40/256 of the width and Y is 33/128 of the height. The pen-lift bit is clear.
0112  36 15        0 · Draw to point 22        Draw from the previous point to (9.5, 9.3) in the reference box. X is 54/256 of the width and Y is 21/128 of the height. The pen-lift bit is clear.
0114  4A 0C        0 · Draw to point 23        Draw from the previous point to (13, 5.3) in the reference box. X is 74/256 of the width and Y is 12/128 of the height. The pen-lift bit is clear.
0116  61 07        0 · Draw to point 24        Draw from the previous point to (17, 3.3) in the reference box. X is 97/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
0118  7D 06        0 · Draw to point 25        Draw from the previous point to (22, 2.6) in the reference box. X is 125/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L8   if c=='1' { return "9 12 16 11.6 21 9.9 24 6 25.2 1 25.2 56" }
011A  06           1 · Point count             6 points form 1 stroke. Each point occupies two bytes.
011B  33 9B        1 · Move to point 1         Lift the pen and start at (9, 12) in the reference box. X is 51/256 of the width and Y is 27/128 of the height. The pen-lift bit is set.
011D  5B 1B        1 · Draw to point 2         Draw from the previous point to (16, 11.6) in the reference box. X is 91/256 of the width and Y is 27/128 of the height. The pen-lift bit is clear.
011F  77 17        1 · Draw to point 3         Draw from the previous point to (21, 9.9) in the reference box. X is 119/256 of the width and Y is 23/128 of the height. The pen-lift bit is clear.
0121  89 0E        1 · Draw to point 4         Draw from the previous point to (24, 6) in the reference box. X is 137/256 of the width and Y is 14/128 of the height. The pen-lift bit is clear.
0123  8F 02        1 · Draw to point 5         Draw from the previous point to (25.2, 1) in the reference box. X is 143/256 of the width and Y is 2/128 of the height. The pen-lift bit is clear.
0125  8F 7F        1 · Draw to point 6         Draw from the previous point to (25.2, 56) in the reference box. X is 143/256 of the width and Y is 127/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L9   if c=='2' { return "7 17.4 7.8 12 10.3 7.1 14.4 4.2 19.6 2.8 25 2.9 30.7 4.8 34.4 8 36.6 12.5 37 17 35.8 22 33 26 28 30.8 14 40.4 9.7 45 7.4 49.5 6 54.6 38.5 54.6" }
0127  12           2 · Point count             18 points form 1 stroke. Each point occupies two bytes.
0128  28 A7        2 · Move to point 1         Lift the pen and start at (7, 17.4) in the reference box. X is 40/256 of the width and Y is 39/128 of the height. The pen-lift bit is set.
012A  2C 1B        2 · Draw to point 2         Draw from the previous point to (7.8, 12) in the reference box. X is 44/256 of the width and Y is 27/128 of the height. The pen-lift bit is clear.
012C  3B 10        2 · Draw to point 3         Draw from the previous point to (10.3, 7.1) in the reference box. X is 59/256 of the width and Y is 16/128 of the height. The pen-lift bit is clear.
012E  52 09        2 · Draw to point 4         Draw from the previous point to (14.4, 4.2) in the reference box. X is 82/256 of the width and Y is 9/128 of the height. The pen-lift bit is clear.
0130  70 06        2 · Draw to point 5         Draw from the previous point to (19.6, 2.8) in the reference box. X is 112/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
0132  8E 07        2 · Draw to point 6         Draw from the previous point to (25, 2.9) in the reference box. X is 142/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
0134  AF 0B        2 · Draw to point 7         Draw from the previous point to (30.7, 4.8) in the reference box. X is 175/256 of the width and Y is 11/128 of the height. The pen-lift bit is clear.
0136  C4 12        2 · Draw to point 8         Draw from the previous point to (34.4, 8) in the reference box. X is 196/256 of the width and Y is 18/128 of the height. The pen-lift bit is clear.
0138  D0 1C        2 · Draw to point 9         Draw from the previous point to (36.6, 12.5) in the reference box. X is 208/256 of the width and Y is 28/128 of the height. The pen-lift bit is clear.
013A  D2 26        2 · Draw to point 10        Draw from the previous point to (37, 17) in the reference box. X is 210/256 of the width and Y is 38/128 of the height. The pen-lift bit is clear.
013C  CC 31        2 · Draw to point 11        Draw from the previous point to (35.8, 22) in the reference box. X is 204/256 of the width and Y is 49/128 of the height. The pen-lift bit is clear.
013E  BC 3A        2 · Draw to point 12        Draw from the previous point to (33, 26) in the reference box. X is 188/256 of the width and Y is 58/128 of the height. The pen-lift bit is clear.
0140  9F 45        2 · Draw to point 13        Draw from the previous point to (28, 30.8) in the reference box. X is 159/256 of the width and Y is 69/128 of the height. The pen-lift bit is clear.
0142  50 5B        2 · Draw to point 14        Draw from the previous point to (14, 40.4) in the reference box. X is 80/256 of the width and Y is 91/128 of the height. The pen-lift bit is clear.
0144  37 65        2 · Draw to point 15        Draw from the previous point to (9.7, 45) in the reference box. X is 55/256 of the width and Y is 101/128 of the height. The pen-lift bit is clear.
0146  2A 6F        2 · Draw to point 16        Draw from the previous point to (7.4, 49.5) in the reference box. X is 42/256 of the width and Y is 111/128 of the height. The pen-lift bit is clear.
0148  22 7B        2 · Draw to point 17        Draw from the previous point to (6, 54.6) in the reference box. X is 34/256 of the width and Y is 123/128 of the height. The pen-lift bit is clear.
014A  DB 7B        2 · Draw to point 18        Draw from the previous point to (38.5, 54.6) in the reference box. X is 219/256 of the width and Y is 123/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L10   if c=='3' { return "6.8 15.6 8.4 10.2 11.3 6 16.1 3.4 22.4 2.5 28 3.3 32.6 5.7 35.4 9.7 36.2 14 35.4 18.5 33 22.3 29.4 24.8 24 26.6 19.6 26.6 25.7 26.8 30.7 28.4 35 31.4 37.6 35.5 38.4 40.4 37.6 45.5 34.8 50.2 30.1 53.6 25 55.2 19 55.2 13.1 53.7 9 50.5 6.1 45 5.4 40.7" }
014C  1C           3 · Point count             28 points form 1 stroke. Each point occupies two bytes.
014D  27 A2        3 · Move to point 1         Lift the pen and start at (6.8, 15.6) in the reference box. X is 39/256 of the width and Y is 34/128 of the height. The pen-lift bit is set.
014F  30 17        3 · Draw to point 2         Draw from the previous point to (8.4, 10.2) in the reference box. X is 48/256 of the width and Y is 23/128 of the height. The pen-lift bit is clear.
0151  40 0D        3 · Draw to point 3         Draw from the previous point to (11.3, 6) in the reference box. X is 64/256 of the width and Y is 13/128 of the height. The pen-lift bit is clear.
0153  5C 08        3 · Draw to point 4         Draw from the previous point to (16.1, 3.4) in the reference box. X is 92/256 of the width and Y is 8/128 of the height. The pen-lift bit is clear.
0155  7F 06        3 · Draw to point 5         Draw from the previous point to (22.4, 2.5) in the reference box. X is 127/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
0157  9F 07        3 · Draw to point 6         Draw from the previous point to (28, 3.3) in the reference box. X is 159/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
0159  B9 0D        3 · Draw to point 7         Draw from the previous point to (32.6, 5.7) in the reference box. X is 185/256 of the width and Y is 13/128 of the height. The pen-lift bit is clear.
015B  C9 15        3 · Draw to point 8         Draw from the previous point to (35.4, 9.7) in the reference box. X is 201/256 of the width and Y is 21/128 of the height. The pen-lift bit is clear.
015D  CE 1F        3 · Draw to point 9         Draw from the previous point to (36.2, 14) in the reference box. X is 206/256 of the width and Y is 31/128 of the height. The pen-lift bit is clear.
015F  C9 29        3 · Draw to point 10        Draw from the previous point to (35.4, 18.5) in the reference box. X is 201/256 of the width and Y is 41/128 of the height. The pen-lift bit is clear.
0161  BC 31        3 · Draw to point 11        Draw from the previous point to (33, 22.3) in the reference box. X is 188/256 of the width and Y is 49/128 of the height. The pen-lift bit is clear.
0163  A7 37        3 · Draw to point 12        Draw from the previous point to (29.4, 24.8) in the reference box. X is 167/256 of the width and Y is 55/128 of the height. The pen-lift bit is clear.
0165  89 3B        3 · Draw to point 13        Draw from the previous point to (24, 26.6) in the reference box. X is 137/256 of the width and Y is 59/128 of the height. The pen-lift bit is clear.
0167  70 3B        3 · Draw to point 14        Draw from the previous point to (19.6, 26.6) in the reference box. X is 112/256 of the width and Y is 59/128 of the height. The pen-lift bit is clear.
0169  92 3B        3 · Draw to point 15        Draw from the previous point to (25.7, 26.8) in the reference box. X is 146/256 of the width and Y is 59/128 of the height. The pen-lift bit is clear.
016B  AF 3F        3 · Draw to point 16        Draw from the previous point to (30.7, 28.4) in the reference box. X is 175/256 of the width and Y is 63/128 of the height. The pen-lift bit is clear.
016D  C7 45        3 · Draw to point 17        Draw from the previous point to (35, 31.4) in the reference box. X is 199/256 of the width and Y is 69/128 of the height. The pen-lift bit is clear.
016F  D6 4E        3 · Draw to point 18        Draw from the previous point to (37.6, 35.5) in the reference box. X is 214/256 of the width and Y is 78/128 of the height. The pen-lift bit is clear.
0171  DA 59        3 · Draw to point 19        Draw from the previous point to (38.4, 40.4) in the reference box. X is 218/256 of the width and Y is 89/128 of the height. The pen-lift bit is clear.
0173  D6 64        3 · Draw to point 20        Draw from the previous point to (37.6, 45.5) in the reference box. X is 214/256 of the width and Y is 100/128 of the height. The pen-lift bit is clear.
0175  C6 6F        3 · Draw to point 21        Draw from the previous point to (34.8, 50.2) in the reference box. X is 198/256 of the width and Y is 111/128 of the height. The pen-lift bit is clear.
0177  AB 76        3 · Draw to point 22        Draw from the previous point to (30.1, 53.6) in the reference box. X is 171/256 of the width and Y is 118/128 of the height. The pen-lift bit is clear.
0179  8E 7A        3 · Draw to point 23        Draw from the previous point to (25, 55.2) in the reference box. X is 142/256 of the width and Y is 122/128 of the height. The pen-lift bit is clear.
017B  6C 7A        3 · Draw to point 24        Draw from the previous point to (19, 55.2) in the reference box. X is 108/256 of the width and Y is 122/128 of the height. The pen-lift bit is clear.
017D  4B 77        3 · Draw to point 25        Draw from the previous point to (13.1, 53.7) in the reference box. X is 75/256 of the width and Y is 119/128 of the height. The pen-lift bit is clear.
017F  33 6F        3 · Draw to point 26        Draw from the previous point to (9, 50.5) in the reference box. X is 51/256 of the width and Y is 111/128 of the height. The pen-lift bit is clear.
0181  23 63        3 · Draw to point 27        Draw from the previous point to (6.1, 45) in the reference box. X is 35/256 of the width and Y is 99/128 of the height. The pen-lift bit is clear.
0183  1F 5A        3 · Draw to point 28        Draw from the previous point to (5.4, 40.7) in the reference box. X is 31/256 of the width and Y is 90/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L11   if c=='4' { return "30.6 56 30.6 1.8 4.5 39.1 40.1 39.1" }
0185  04           4 · Point count             4 points form 1 stroke. Each point occupies two bytes.
0186  AE FF        4 · Move to point 1         Lift the pen and start at (30.6, 56) in the reference box. X is 174/256 of the width and Y is 127/128 of the height. The pen-lift bit is set.
0188  AE 04        4 · Draw to point 2         Draw from the previous point to (30.6, 1.8) in the reference box. X is 174/256 of the width and Y is 4/128 of the height. The pen-lift bit is clear.
018A  1A 59        4 · Draw to point 3         Draw from the previous point to (4.5, 39.1) in the reference box. X is 26/256 of the width and Y is 89/128 of the height. The pen-lift bit is clear.
018C  E4 59        4 · Draw to point 4         Draw from the previous point to (40.1, 39.1) in the reference box. X is 228/256 of the width and Y is 89/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L12   if c=='5' { return "36.3 2.3 11.6 2.3 7 26.5 11.3 23 16.3 20.8 22.7 20.1 28.6 21.3 33.4 24.3 36.7 29 38 34 38 40.3 36.3 46 32.5 50.5 28.4 53.1 22.1 54.5 16.6 54 11.2 51.9 7.4 47.7 5.4 41.2" }
018E  13           5 · Point count             19 points form 1 stroke. Each point occupies two bytes.
018F  CF 85        5 · Move to point 1         Lift the pen and start at (36.3, 2.3) in the reference box. X is 207/256 of the width and Y is 5/128 of the height. The pen-lift bit is set.
0191  42 05        5 · Draw to point 2         Draw from the previous point to (11.6, 2.3) in the reference box. X is 66/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
0193  28 3C        5 · Draw to point 3         Draw from the previous point to (7, 26.5) in the reference box. X is 40/256 of the width and Y is 60/128 of the height. The pen-lift bit is clear.
0195  40 34        5 · Draw to point 4         Draw from the previous point to (11.3, 23) in the reference box. X is 64/256 of the width and Y is 52/128 of the height. The pen-lift bit is clear.
0197  5D 2F        5 · Draw to point 5         Draw from the previous point to (16.3, 20.8) in the reference box. X is 93/256 of the width and Y is 47/128 of the height. The pen-lift bit is clear.
0199  81 2D        5 · Draw to point 6         Draw from the previous point to (22.7, 20.1) in the reference box. X is 129/256 of the width and Y is 45/128 of the height. The pen-lift bit is clear.
019B  A3 30        5 · Draw to point 7         Draw from the previous point to (28.6, 21.3) in the reference box. X is 163/256 of the width and Y is 48/128 of the height. The pen-lift bit is clear.
019D  BE 37        5 · Draw to point 8         Draw from the previous point to (33.4, 24.3) in the reference box. X is 190/256 of the width and Y is 55/128 of the height. The pen-lift bit is clear.
019F  D1 41        5 · Draw to point 9         Draw from the previous point to (36.7, 29) in the reference box. X is 209/256 of the width and Y is 65/128 of the height. The pen-lift bit is clear.
01A1  D8 4C        5 · Draw to point 10        Draw from the previous point to (38, 34) in the reference box. X is 216/256 of the width and Y is 76/128 of the height. The pen-lift bit is clear.
01A3  D8 5A        5 · Draw to point 11        Draw from the previous point to (38, 40.3) in the reference box. X is 216/256 of the width and Y is 90/128 of the height. The pen-lift bit is clear.
01A5  CF 67        5 · Draw to point 12        Draw from the previous point to (36.3, 46) in the reference box. X is 207/256 of the width and Y is 103/128 of the height. The pen-lift bit is clear.
01A7  B9 71        5 · Draw to point 13        Draw from the previous point to (32.5, 50.5) in the reference box. X is 185/256 of the width and Y is 113/128 of the height. The pen-lift bit is clear.
01A9  A2 77        5 · Draw to point 14        Draw from the previous point to (28.4, 53.1) in the reference box. X is 162/256 of the width and Y is 119/128 of the height. The pen-lift bit is clear.
01AB  7E 7A        5 · Draw to point 15        Draw from the previous point to (22.1, 54.5) in the reference box. X is 126/256 of the width and Y is 122/128 of the height. The pen-lift bit is clear.
01AD  5E 79        5 · Draw to point 16        Draw from the previous point to (16.6, 54) in the reference box. X is 94/256 of the width and Y is 121/128 of the height. The pen-lift bit is clear.
01AF  40 75        5 · Draw to point 17        Draw from the previous point to (11.2, 51.9) in the reference box. X is 64/256 of the width and Y is 117/128 of the height. The pen-lift bit is clear.
01B1  2A 6B        5 · Draw to point 18        Draw from the previous point to (7.4, 47.7) in the reference box. X is 42/256 of the width and Y is 107/128 of the height. The pen-lift bit is clear.
01B3  1F 5D        5 · Draw to point 19        Draw from the previous point to (5.4, 41.2) in the reference box. X is 31/256 of the width and Y is 93/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L13   if c=='6' || c=='9' { return "37.2 12.5 35.1 8.1 31.8 4.9 27 3 21 2.7 15.6 4.1 11.3 7.2 8.5 12 6.2 19.7 5.6 28.7 6 37.8 7.6 45.2 10.4 50 14 53 18.7 54.9 24.4 55.3 30 53.8 34.2 50.9 37.5 46.4 39 41.3 38.8 35.5 37.1 30.2 33 25.9 28.7 23.6 23.1 22.8 18.3 23.4 13.4 25.4 9.5 29.4 7 34.9 6.7 40" }
01B5  1E           6 · Point count             30 points form 1 stroke. Each point occupies two bytes.
01B6  D4 9C        6 · Move to point 1         Lift the pen and start at (37.2, 12.5) in the reference box. X is 212/256 of the width and Y is 28/128 of the height. The pen-lift bit is set.
01B8  C8 12        6 · Draw to point 2         Draw from the previous point to (35.1, 8.1) in the reference box. X is 200/256 of the width and Y is 18/128 of the height. The pen-lift bit is clear.
01BA  B5 0B        6 · Draw to point 3         Draw from the previous point to (31.8, 4.9) in the reference box. X is 181/256 of the width and Y is 11/128 of the height. The pen-lift bit is clear.
01BC  9A 07        6 · Draw to point 4         Draw from the previous point to (27, 3) in the reference box. X is 154/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
01BE  77 06        6 · Draw to point 5         Draw from the previous point to (21, 2.7) in the reference box. X is 119/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
01C0  59 09        6 · Draw to point 6         Draw from the previous point to (15.6, 4.1) in the reference box. X is 89/256 of the width and Y is 9/128 of the height. The pen-lift bit is clear.
01C2  40 10        6 · Draw to point 7         Draw from the previous point to (11.3, 7.2) in the reference box. X is 64/256 of the width and Y is 16/128 of the height. The pen-lift bit is clear.
01C4  30 1A        6 · Draw to point 8         Draw from the previous point to (8.5, 12) in the reference box. X is 48/256 of the width and Y is 26/128 of the height. The pen-lift bit is clear.
01C6  23 2B        6 · Draw to point 9         Draw from the previous point to (6.2, 19.7) in the reference box. X is 35/256 of the width and Y is 43/128 of the height. The pen-lift bit is clear.
01C8  20 3F        6 · Draw to point 10        Draw from the previous point to (5.6, 28.7) in the reference box. X is 32/256 of the width and Y is 63/128 of the height. The pen-lift bit is clear.
01CA  22 53        6 · Draw to point 11        Draw from the previous point to (6, 37.8) in the reference box. X is 34/256 of the width and Y is 83/128 of the height. The pen-lift bit is clear.
01CC  2B 64        6 · Draw to point 12        Draw from the previous point to (7.6, 45.2) in the reference box. X is 43/256 of the width and Y is 100/128 of the height. The pen-lift bit is clear.
01CE  3B 6E        6 · Draw to point 13        Draw from the previous point to (10.4, 50) in the reference box. X is 59/256 of the width and Y is 110/128 of the height. The pen-lift bit is clear.
01D0  50 75        6 · Draw to point 14        Draw from the previous point to (14, 53) in the reference box. X is 80/256 of the width and Y is 117/128 of the height. The pen-lift bit is clear.
01D2  6A 79        6 · Draw to point 15        Draw from the previous point to (18.7, 54.9) in the reference box. X is 106/256 of the width and Y is 121/128 of the height. The pen-lift bit is clear.
01D4  8B 7A        6 · Draw to point 16        Draw from the previous point to (24.4, 55.3) in the reference box. X is 139/256 of the width and Y is 122/128 of the height. The pen-lift bit is clear.
01D6  AB 77        6 · Draw to point 17        Draw from the previous point to (30, 53.8) in the reference box. X is 171/256 of the width and Y is 119/128 of the height. The pen-lift bit is clear.
01D8  C3 70        6 · Draw to point 18        Draw from the previous point to (34.2, 50.9) in the reference box. X is 195/256 of the width and Y is 112/128 of the height. The pen-lift bit is clear.
01DA  D5 66        6 · Draw to point 19        Draw from the previous point to (37.5, 46.4) in the reference box. X is 213/256 of the width and Y is 102/128 of the height. The pen-lift bit is clear.
01DC  DE 5B        6 · Draw to point 20        Draw from the previous point to (39, 41.3) in the reference box. X is 222/256 of the width and Y is 91/128 of the height. The pen-lift bit is clear.
01DE  DD 4E        6 · Draw to point 21        Draw from the previous point to (38.8, 35.5) in the reference box. X is 221/256 of the width and Y is 78/128 of the height. The pen-lift bit is clear.
01E0  D3 43        6 · Draw to point 22        Draw from the previous point to (37.1, 30.2) in the reference box. X is 211/256 of the width and Y is 67/128 of the height. The pen-lift bit is clear.
01E2  BC 39        6 · Draw to point 23        Draw from the previous point to (33, 25.9) in the reference box. X is 188/256 of the width and Y is 57/128 of the height. The pen-lift bit is clear.
01E4  A3 34        6 · Draw to point 24        Draw from the previous point to (28.7, 23.6) in the reference box. X is 163/256 of the width and Y is 52/128 of the height. The pen-lift bit is clear.
01E6  83 32        6 · Draw to point 25        Draw from the previous point to (23.1, 22.8) in the reference box. X is 131/256 of the width and Y is 50/128 of the height. The pen-lift bit is clear.
01E8  68 34        6 · Draw to point 26        Draw from the previous point to (18.3, 23.4) in the reference box. X is 104/256 of the width and Y is 52/128 of the height. The pen-lift bit is clear.
01EA  4C 38        6 · Draw to point 27        Draw from the previous point to (13.4, 25.4) in the reference box. X is 76/256 of the width and Y is 56/128 of the height. The pen-lift bit is clear.
01EC  36 41        6 · Draw to point 28        Draw from the previous point to (9.5, 29.4) in the reference box. X is 54/256 of the width and Y is 65/128 of the height. The pen-lift bit is clear.
01EE  28 4D        6 · Draw to point 29        Draw from the previous point to (7, 34.9) in the reference box. X is 40/256 of the width and Y is 77/128 of the height. The pen-lift bit is clear.
01F0  26 58        6 · Draw to point 30        Draw from the previous point to (6.7, 40) in the reference box. X is 38/256 of the width and Y is 88/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L14   if c=='7' { return "5.6 2.3 37 2.3 29 14.1 23.5 24.2 19.2 34.6 16.5 45 14.6 56" }
01F2  07           7 · Point count             7 points form 1 stroke. Each point occupies two bytes.
01F3  20 85        7 · Move to point 1         Lift the pen and start at (5.6, 2.3) in the reference box. X is 32/256 of the width and Y is 5/128 of the height. The pen-lift bit is set.
01F5  D2 05        7 · Draw to point 2         Draw from the previous point to (37, 2.3) in the reference box. X is 210/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
01F7  A5 20        7 · Draw to point 3         Draw from the previous point to (29, 14.1) in the reference box. X is 165/256 of the width and Y is 32/128 of the height. The pen-lift bit is clear.
01F9  86 37        7 · Draw to point 4         Draw from the previous point to (23.5, 24.2) in the reference box. X is 134/256 of the width and Y is 55/128 of the height. The pen-lift bit is clear.
01FB  6D 4F        7 · Draw to point 5         Draw from the previous point to (19.2, 34.6) in the reference box. X is 109/256 of the width and Y is 79/128 of the height. The pen-lift bit is clear.
01FD  5E 67        7 · Draw to point 6         Draw from the previous point to (16.5, 45) in the reference box. X is 94/256 of the width and Y is 103/128 of the height. The pen-lift bit is clear.
01FF  53 7F        7 · Draw to point 7         Draw from the previous point to (14.6, 56) in the reference box. X is 83/256 of the width and Y is 127/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L15   if c=='8' { return "22 26.6 16.3 25.7 11.6 23.3 8.5 19.6 7.4 15.2 8 10.5 10.3 6.9 14 4.3 18 3 22 2.5 26 3 30 4.3 33.7 6.9 36 10.5 36.6 15.2 35.5 19.6 32.4 23.3 27.7 25.7 22 26.6 16 27.4 11 29.7 7.4 33.5 5.8 38.1 5.8 43.5 7.4 48.3 10.7 52 15.4 54.4 22 55.5 28.6 54.4 33.3 52 36.6 48.3 38.2 43.5 38.2 38.1 36.6 33.5 33 29.7 28 27.4 22 26.6" }
0201  25           8 · Point count             37 points form 1 stroke. Each point occupies two bytes.
0202  7D BB        8 · Move to point 1         Lift the pen and start at (22, 26.6) in the reference box. X is 125/256 of the width and Y is 59/128 of the height. The pen-lift bit is set.
0204  5D 39        8 · Draw to point 2         Draw from the previous point to (16.3, 25.7) in the reference box. X is 93/256 of the width and Y is 57/128 of the height. The pen-lift bit is clear.
0206  42 33        8 · Draw to point 3         Draw from the previous point to (11.6, 23.3) in the reference box. X is 66/256 of the width and Y is 51/128 of the height. The pen-lift bit is clear.
0208  30 2B        8 · Draw to point 4         Draw from the previous point to (8.5, 19.6) in the reference box. X is 48/256 of the width and Y is 43/128 of the height. The pen-lift bit is clear.
020A  2A 22        8 · Draw to point 5         Draw from the previous point to (7.4, 15.2) in the reference box. X is 42/256 of the width and Y is 34/128 of the height. The pen-lift bit is clear.
020C  2E 17        8 · Draw to point 6         Draw from the previous point to (8, 10.5) in the reference box. X is 46/256 of the width and Y is 23/128 of the height. The pen-lift bit is clear.
020E  3B 0F        8 · Draw to point 7         Draw from the previous point to (10.3, 6.9) in the reference box. X is 59/256 of the width and Y is 15/128 of the height. The pen-lift bit is clear.
0210  50 09        8 · Draw to point 8         Draw from the previous point to (14, 4.3) in the reference box. X is 80/256 of the width and Y is 9/128 of the height. The pen-lift bit is clear.
0212  66 07        8 · Draw to point 9         Draw from the previous point to (18, 3) in the reference box. X is 102/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
0214  7D 06        8 · Draw to point 10        Draw from the previous point to (22, 2.5) in the reference box. X is 125/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
0216  94 07        8 · Draw to point 11        Draw from the previous point to (26, 3) in the reference box. X is 148/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
0218  AB 09        8 · Draw to point 12        Draw from the previous point to (30, 4.3) in the reference box. X is 171/256 of the width and Y is 9/128 of the height. The pen-lift bit is clear.
021A  C0 0F        8 · Draw to point 13        Draw from the previous point to (33.7, 6.9) in the reference box. X is 192/256 of the width and Y is 15/128 of the height. The pen-lift bit is clear.
021C  CD 17        8 · Draw to point 14        Draw from the previous point to (36, 10.5) in the reference box. X is 205/256 of the width and Y is 23/128 of the height. The pen-lift bit is clear.
021E  D0 22        8 · Draw to point 15        Draw from the previous point to (36.6, 15.2) in the reference box. X is 208/256 of the width and Y is 34/128 of the height. The pen-lift bit is clear.
0220  CA 2B        8 · Draw to point 16        Draw from the previous point to (35.5, 19.6) in the reference box. X is 202/256 of the width and Y is 43/128 of the height. The pen-lift bit is clear.
0222  B8 33        8 · Draw to point 17        Draw from the previous point to (32.4, 23.3) in the reference box. X is 184/256 of the width and Y is 51/128 of the height. The pen-lift bit is clear.
0224  9E 39        8 · Draw to point 18        Draw from the previous point to (27.7, 25.7) in the reference box. X is 158/256 of the width and Y is 57/128 of the height. The pen-lift bit is clear.
0226  7D 3B        8 · Draw to point 19        Draw from the previous point to (22, 26.6) in the reference box. X is 125/256 of the width and Y is 59/128 of the height. The pen-lift bit is clear.
0228  5B 3C        8 · Draw to point 20        Draw from the previous point to (16, 27.4) in the reference box. X is 91/256 of the width and Y is 60/128 of the height. The pen-lift bit is clear.
022A  3F 42        8 · Draw to point 21        Draw from the previous point to (11, 29.7) in the reference box. X is 63/256 of the width and Y is 66/128 of the height. The pen-lift bit is clear.
022C  2A 4A        8 · Draw to point 22        Draw from the previous point to (7.4, 33.5) in the reference box. X is 42/256 of the width and Y is 74/128 of the height. The pen-lift bit is clear.
022E  21 54        8 · Draw to point 23        Draw from the previous point to (5.8, 38.1) in the reference box. X is 33/256 of the width and Y is 84/128 of the height. The pen-lift bit is clear.
0230  21 60        8 · Draw to point 24        Draw from the previous point to (5.8, 43.5) in the reference box. X is 33/256 of the width and Y is 96/128 of the height. The pen-lift bit is clear.
0232  2A 6B        8 · Draw to point 25        Draw from the previous point to (7.4, 48.3) in the reference box. X is 42/256 of the width and Y is 107/128 of the height. The pen-lift bit is clear.
0234  3D 73        8 · Draw to point 26        Draw from the previous point to (10.7, 52) in the reference box. X is 61/256 of the width and Y is 115/128 of the height. The pen-lift bit is clear.
0236  58 78        8 · Draw to point 27        Draw from the previous point to (15.4, 54.4) in the reference box. X is 88/256 of the width and Y is 120/128 of the height. The pen-lift bit is clear.
0238  7D 7A        8 · Draw to point 28        Draw from the previous point to (22, 55.5) in the reference box. X is 125/256 of the width and Y is 122/128 of the height. The pen-lift bit is clear.
023A  A3 78        8 · Draw to point 29        Draw from the previous point to (28.6, 54.4) in the reference box. X is 163/256 of the width and Y is 120/128 of the height. The pen-lift bit is clear.
023C  BD 73        8 · Draw to point 30        Draw from the previous point to (33.3, 52) in the reference box. X is 189/256 of the width and Y is 115/128 of the height. The pen-lift bit is clear.
023E  D0 6B        8 · Draw to point 31        Draw from the previous point to (36.6, 48.3) in the reference box. X is 208/256 of the width and Y is 107/128 of the height. The pen-lift bit is clear.
0240  D9 60        8 · Draw to point 32        Draw from the previous point to (38.2, 43.5) in the reference box. X is 217/256 of the width and Y is 96/128 of the height. The pen-lift bit is clear.
0242  D9 54        8 · Draw to point 33        Draw from the previous point to (38.2, 38.1) in the reference box. X is 217/256 of the width and Y is 84/128 of the height. The pen-lift bit is clear.
0244  D0 4A        8 · Draw to point 34        Draw from the previous point to (36.6, 33.5) in the reference box. X is 208/256 of the width and Y is 74/128 of the height. The pen-lift bit is clear.
0246  BC 42        8 · Draw to point 35        Draw from the previous point to (33, 29.7) in the reference box. X is 188/256 of the width and Y is 66/128 of the height. The pen-lift bit is clear.
0248  9F 3C        8 · Draw to point 36        Draw from the previous point to (28, 27.4) in the reference box. X is 159/256 of the width and Y is 60/128 of the height. The pen-lift bit is clear.
024A  7D 3B        8 · Draw to point 37        Draw from the previous point to (22, 26.6) in the reference box. X is 125/256 of the width and Y is 59/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L13   if c=='6' || c=='9' { return "37.2 12.5 35.1 8.1 31.8 4.9 27 3 21 2.7 15.6 4.1 11.3 7.2 8.5 12 6.2 19.7 5.6 28.7 6 37.8 7.6 45.2 10.4 50 14 53 18.7 54.9 24.4 55.3 30 53.8 34.2 50.9 37.5 46.4 39 41.3 38.8 35.5 37.1 30.2 33 25.9 28.7 23.6 23.1 22.8 18.3 23.4 13.4 25.4 9.5 29.4 7 34.9 6.7 40" }
024C  1E           9 · Point count             30 points form 1 stroke. Each point occupies two bytes. The packer rotates the 6 by 180 degrees.
024D  27 E4        9 · Move to point 1         Lift the pen and start at (6.9, 45.5) in the reference box. X is 39/256 of the width and Y is 100/128 of the height. The pen-lift bit is set.
024F  33 6E        9 · Draw to point 2         Draw from the previous point to (9.0, 49.9) in the reference box. X is 51/256 of the width and Y is 110/128 of the height. The pen-lift bit is clear.
0251  46 75        9 · Draw to point 3         Draw from the previous point to (12.3, 53.1) in the reference box. X is 70/256 of the width and Y is 117/128 of the height. The pen-lift bit is clear.
0253  61 79        9 · Draw to point 4         Draw from the previous point to (17.1, 55) in the reference box. X is 97/256 of the width and Y is 121/128 of the height. The pen-lift bit is clear.
0255  83 7A        9 · Draw to point 5         Draw from the previous point to (23.1, 55.3) in the reference box. X is 131/256 of the width and Y is 122/128 of the height. The pen-lift bit is clear.
0257  A2 77        9 · Draw to point 6         Draw from the previous point to (28.5, 53.9) in the reference box. X is 162/256 of the width and Y is 119/128 of the height. The pen-lift bit is clear.
0259  BB 70        9 · Draw to point 7         Draw from the previous point to (32.8, 50.8) in the reference box. X is 187/256 of the width and Y is 112/128 of the height. The pen-lift bit is clear.
025B  CB 66        9 · Draw to point 8         Draw from the previous point to (35.6, 46) in the reference box. X is 203/256 of the width and Y is 102/128 of the height. The pen-lift bit is clear.
025D  D8 55        9 · Draw to point 9         Draw from the previous point to (37.9, 38.3) in the reference box. X is 216/256 of the width and Y is 85/128 of the height. The pen-lift bit is clear.
025F  DB 41        9 · Draw to point 10        Draw from the previous point to (38.5, 29.3) in the reference box. X is 219/256 of the width and Y is 65/128 of the height. The pen-lift bit is clear.
0261  D9 2D        9 · Draw to point 11        Draw from the previous point to (38.1, 20.2) in the reference box. X is 217/256 of the width and Y is 45/128 of the height. The pen-lift bit is clear.
0263  D0 1C        9 · Draw to point 12        Draw from the previous point to (36.5, 12.8) in the reference box. X is 208/256 of the width and Y is 28/128 of the height. The pen-lift bit is clear.
0265  C0 12        9 · Draw to point 13        Draw from the previous point to (33.7, 8) in the reference box. X is 192/256 of the width and Y is 18/128 of the height. The pen-lift bit is clear.
0267  AB 0B        9 · Draw to point 14        Draw from the previous point to (30.1, 5) in the reference box. X is 171/256 of the width and Y is 11/128 of the height. The pen-lift bit is clear.
0269  90 07        9 · Draw to point 15        Draw from the previous point to (25.4, 3.1) in the reference box. X is 144/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
026B  70 06        9 · Draw to point 16        Draw from the previous point to (19.7, 2.7) in the reference box. X is 112/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
026D  50 09        9 · Draw to point 17        Draw from the previous point to (14.1, 4.2) in the reference box. X is 80/256 of the width and Y is 9/128 of the height. The pen-lift bit is clear.
026F  38 10        9 · Draw to point 18        Draw from the previous point to (9.9, 7.1) in the reference box. X is 56/256 of the width and Y is 16/128 of the height. The pen-lift bit is clear.
0271  26 1A        9 · Draw to point 19        Draw from the previous point to (6.6, 11.6) in the reference box. X is 38/256 of the width and Y is 26/128 of the height. The pen-lift bit is clear.
0273  1D 25        9 · Draw to point 20        Draw from the previous point to (5.1, 16.7) in the reference box. X is 29/256 of the width and Y is 37/128 of the height. The pen-lift bit is clear.
0275  1E 32        9 · Draw to point 21        Draw from the previous point to (5.3, 22.5) in the reference box. X is 30/256 of the width and Y is 50/128 of the height. The pen-lift bit is clear.
0277  28 3D        9 · Draw to point 22        Draw from the previous point to (7.0, 27.8) in the reference box. X is 40/256 of the width and Y is 61/128 of the height. The pen-lift bit is clear.
0279  3F 47        9 · Draw to point 23        Draw from the previous point to (11.1, 32.1) in the reference box. X is 63/256 of the width and Y is 71/128 of the height. The pen-lift bit is clear.
027B  58 4C        9 · Draw to point 24        Draw from the previous point to (15.4, 34.4) in the reference box. X is 88/256 of the width and Y is 76/128 of the height. The pen-lift bit is clear.
027D  77 4E        9 · Draw to point 25        Draw from the previous point to (21.0, 35.2) in the reference box. X is 119/256 of the width and Y is 78/128 of the height. The pen-lift bit is clear.
027F  93 4C        9 · Draw to point 26        Draw from the previous point to (25.8, 34.6) in the reference box. X is 147/256 of the width and Y is 76/128 of the height. The pen-lift bit is clear.
0281  AF 48        9 · Draw to point 27        Draw from the previous point to (30.7, 32.6) in the reference box. X is 175/256 of the width and Y is 72/128 of the height. The pen-lift bit is clear.
0283  C5 3F        9 · Draw to point 28        Draw from the previous point to (34.6, 28.6) in the reference box. X is 197/256 of the width and Y is 63/128 of the height. The pen-lift bit is clear.
0285  D3 33        9 · Draw to point 29        Draw from the previous point to (37.1, 23.1) in the reference box. X is 211/256 of the width and Y is 51/128 of the height. The pen-lift bit is clear.
0287  D5 28        9 · Draw to point 30        Draw from the previous point to (37.4, 18) in the reference box. X is 213/256 of the width and Y is 40/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L16   if c=='%' { return "21 .2 7 24.2 / 7.5 1.4 10.1 2.4 11.5 4.8 11.5 8.5 10.1 10.9 7.5 11.8 4.7 10.9 3.3 8.4 3.3 4.8 4.7 2.4 7.5 1.4 / 21.4 12.8 24 13.7 25.6 16.2 25.6 20 24 22.4 21.4 23.3 18.8 22.4 17.2 20 17.2 16.2 18.8 13.7 21.4 12.8" }
0289  18           Percent sign · Point count  24 points form 3 strokes. Each point occupies two bytes.
028A  B9 81        Percent sign · Move to point 1  Lift the pen and start at (21, 0.2) in the reference box. X is 185/256 of the width and Y is 1/128 of the height. The pen-lift bit is set.
028C  3E 7C        Percent sign · Draw to point 2  Draw from the previous point to (7, 24.2) in the reference box. X is 62/256 of the width and Y is 124/128 of the height. The pen-lift bit is clear.
028E  42 87        Percent sign · Move to point 3  Lift the pen and start at (7.5, 1.4) in the reference box. X is 66/256 of the width and Y is 7/128 of the height. The pen-lift bit is set.
0290  59 0C        Percent sign · Draw to point 4  Draw from the previous point to (10.1, 2.4) in the reference box. X is 89/256 of the width and Y is 12/128 of the height. The pen-lift bit is clear.
0292  66 19        Percent sign · Draw to point 5  Draw from the previous point to (11.5, 4.8) in the reference box. X is 102/256 of the width and Y is 25/128 of the height. The pen-lift bit is clear.
0294  66 2C        Percent sign · Draw to point 6  Draw from the previous point to (11.5, 8.5) in the reference box. X is 102/256 of the width and Y is 44/128 of the height. The pen-lift bit is clear.
0296  59 38        Percent sign · Draw to point 7  Draw from the previous point to (10.1, 10.9) in the reference box. X is 89/256 of the width and Y is 56/128 of the height. The pen-lift bit is clear.
0298  42 3C        Percent sign · Draw to point 8  Draw from the previous point to (7.5, 11.8) in the reference box. X is 66/256 of the width and Y is 60/128 of the height. The pen-lift bit is clear.
029A  29 38        Percent sign · Draw to point 9  Draw from the previous point to (4.7, 10.9) in the reference box. X is 41/256 of the width and Y is 56/128 of the height. The pen-lift bit is clear.
029C  1D 2B        Percent sign · Draw to point 10  Draw from the previous point to (3.3, 8.4) in the reference box. X is 29/256 of the width and Y is 43/128 of the height. The pen-lift bit is clear.
029E  1D 19        Percent sign · Draw to point 11  Draw from the previous point to (3.3, 4.8) in the reference box. X is 29/256 of the width and Y is 25/128 of the height. The pen-lift bit is clear.
02A0  29 0C        Percent sign · Draw to point 12  Draw from the previous point to (4.7, 2.4) in the reference box. X is 41/256 of the width and Y is 12/128 of the height. The pen-lift bit is clear.
02A2  42 07        Percent sign · Draw to point 13  Draw from the previous point to (7.5, 1.4) in the reference box. X is 66/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
02A4  BD C2        Percent sign · Move to point 14  Lift the pen and start at (21.4, 12.8) in the reference box. X is 189/256 of the width and Y is 66/128 of the height. The pen-lift bit is set.
02A6  D4 46        Percent sign · Draw to point 15  Draw from the previous point to (24, 13.7) in the reference box. X is 212/256 of the width and Y is 70/128 of the height. The pen-lift bit is clear.
02A8  E2 53        Percent sign · Draw to point 16  Draw from the previous point to (25.6, 16.2) in the reference box. X is 226/256 of the width and Y is 83/128 of the height. The pen-lift bit is clear.
02AA  E2 66        Percent sign · Draw to point 17  Draw from the previous point to (25.6, 20) in the reference box. X is 226/256 of the width and Y is 102/128 of the height. The pen-lift bit is clear.
02AC  D4 73        Percent sign · Draw to point 18  Draw from the previous point to (24, 22.4) in the reference box. X is 212/256 of the width and Y is 115/128 of the height. The pen-lift bit is clear.
02AE  BD 77        Percent sign · Draw to point 19  Draw from the previous point to (21.4, 23.3) in the reference box. X is 189/256 of the width and Y is 119/128 of the height. The pen-lift bit is clear.
02B0  A6 73        Percent sign · Draw to point 20  Draw from the previous point to (18.8, 22.4) in the reference box. X is 166/256 of the width and Y is 115/128 of the height. The pen-lift bit is clear.
02B2  98 66        Percent sign · Draw to point 21  Draw from the previous point to (17.2, 20) in the reference box. X is 152/256 of the width and Y is 102/128 of the height. The pen-lift bit is clear.
02B4  98 53        Percent sign · Draw to point 22  Draw from the previous point to (17.2, 16.2) in the reference box. X is 152/256 of the width and Y is 83/128 of the height. The pen-lift bit is clear.
02B6  A6 46        Percent sign · Draw to point 23  Draw from the previous point to (18.8, 13.7) in the reference box. X is 166/256 of the width and Y is 70/128 of the height. The pen-lift bit is clear.
02B8  BD 42        Percent sign · Draw to point 24  Draw from the previous point to (21.4, 12.8) in the reference box. X is 189/256 of the width and Y is 66/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L17   if c==':' { return "10.9 .4 10.9 5.5 / 10.9 34.4 10.9 39.5" }
02BA  04           Colon · Point count         4 points form 2 strokes. Each point occupies two bytes.
02BB  79 81        Colon · Move to point 1     Lift the pen and start at (10.9, 0.4) in the reference box. X is 121/256 of the width and Y is 1/128 of the height. The pen-lift bit is set.
02BD  79 12        Colon · Draw to point 2     Draw from the previous point to (10.9, 5.5) in the reference box. X is 121/256 of the width and Y is 18/128 of the height. The pen-lift bit is clear.
02BF  79 EE        Colon · Move to point 3     Lift the pen and start at (10.9, 34.4) in the reference box. X is 121/256 of the width and Y is 110/128 of the height. The pen-lift bit is set.
02C1  79 7E        Colon · Draw to point 4     Draw from the previous point to (10.9, 39.5) in the reference box. X is 121/256 of the width and Y is 126/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L18   if c=='.' { return "10.9 .4 10.9 8.6" }
02C3  02           Decimal point · Point count  2 points form 1 stroke. Each point occupies two bytes.
02C4  79 86        Decimal point · Move to point 1  Lift the pen and start at (10.9, 0.4) in the reference box. X is 121/256 of the width and Y is 6/128 of the height. The pen-lift bit is set.
02C6  79 7A        Decimal point · Draw to point 2  Draw from the previous point to (10.9, 8.6) in the reference box. X is 121/256 of the width and Y is 122/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L19   if c==' ' { return "" }
02C8  00           Space · Point count         A space advances the text without drawing any strokes.

font/src/paths.blood  ·  L20   if c=='L' { return "1.7 .3 1.7 10.9 8.3 10.9" }
02C9  03           L · Point count             3 points form 1 stroke. Each point occupies two bytes.
02CA  30 83        L · Move to point 1         Lift the pen and start at (1.7, 0.3) in the reference box. X is 48/256 of the width and Y is 3/128 of the height. The pen-lift bit is set.
02CC  30 74        L · Draw to point 2         Draw from the previous point to (1.7, 10.9) in the reference box. X is 48/256 of the width and Y is 116/128 of the height. The pen-lift bit is clear.
02CE  EC 74        L · Draw to point 3         Draw from the previous point to (8.3, 10.9) in the reference box. X is 236/256 of the width and Y is 116/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L21   if c=='A' { return ".7 11 5.3 .5 9.7 11 / 2.3 7.2 8.1 7.2" }
02D0  05           A · Point count             5 points form 2 strokes. Each point occupies two bytes.
02D1  10 F5        A · Move to point 1         Lift the pen and start at (0.7, 11) in the reference box. X is 16/256 of the width and Y is 117/128 of the height. The pen-lift bit is set.
02D3  7B 05        A · Draw to point 2         Draw from the previous point to (5.3, 0.5) in the reference box. X is 123/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
02D5  E2 75        A · Draw to point 3         Draw from the previous point to (9.7, 11) in the reference box. X is 226/256 of the width and Y is 117/128 of the height. The pen-lift bit is clear.
02D7  36 CD        A · Move to point 4         Lift the pen and start at (2.3, 7.2) in the reference box. X is 54/256 of the width and Y is 77/128 of the height. The pen-lift bit is set.
02D9  BD 4D        A · Draw to point 5         Draw from the previous point to (8.1, 7.2) in the reference box. X is 189/256 of the width and Y is 77/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L22   if c=='P' { return "1.7 11 1.7 .5 6.6 .5 8.7 1.6 8.9 3.3 8.2 5.1 6.6 5.9 1.7 5.9" }
02DB  08           P · Point count             8 points form 1 stroke. Each point occupies two bytes.
02DC  2C F5        P · Move to point 1         Lift the pen and start at (1.7, 11) in the reference box. X is 44/256 of the width and Y is 117/128 of the height. The pen-lift bit is set.
02DE  2C 05        P · Draw to point 2         Draw from the previous point to (1.7, 0.5) in the reference box. X is 44/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
02E0  A9 05        P · Draw to point 3         Draw from the previous point to (6.6, 0.5) in the reference box. X is 169/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
02E2  DF 11        P · Draw to point 4         Draw from the previous point to (8.7, 1.6) in the reference box. X is 223/256 of the width and Y is 17/128 of the height. The pen-lift bit is clear.
02E4  E4 23        P · Draw to point 5         Draw from the previous point to (8.9, 3.3) in the reference box. X is 228/256 of the width and Y is 35/128 of the height. The pen-lift bit is clear.
02E6  D2 36        P · Draw to point 6         Draw from the previous point to (8.2, 5.1) in the reference box. X is 210/256 of the width and Y is 54/128 of the height. The pen-lift bit is clear.
02E8  A9 3F        P · Draw to point 7         Draw from the previous point to (6.6, 5.9) in the reference box. X is 169/256 of the width and Y is 63/128 of the height. The pen-lift bit is clear.
02EA  2C 3F        P · Draw to point 8         Draw from the previous point to (1.7, 5.9) in the reference box. X is 44/256 of the width and Y is 63/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L23   if c=='R' { return "1.7 11 1.7 .5 6.9 .5 8.9 1.4 9.2 3.3 8.5 4.9 6.9 5.8 1.7 5.8 / 6.8 5.9 8.6 6.9 9.3 11" }
02EC  0B           R · Point count             11 points form 2 strokes. Each point occupies two bytes.
02ED  28 F5        R · Move to point 1         Lift the pen and start at (1.7, 11) in the reference box. X is 40/256 of the width and Y is 117/128 of the height. The pen-lift bit is set.
02EF  28 05        R · Draw to point 2         Draw from the previous point to (1.7, 0.5) in the reference box. X is 40/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
02F1  A1 05        R · Draw to point 3         Draw from the previous point to (6.9, 0.5) in the reference box. X is 161/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
02F3  CF 0F        R · Draw to point 4         Draw from the previous point to (8.9, 1.4) in the reference box. X is 207/256 of the width and Y is 15/128 of the height. The pen-lift bit is clear.
02F5  D6 23        R · Draw to point 5         Draw from the previous point to (9.2, 3.3) in the reference box. X is 214/256 of the width and Y is 35/128 of the height. The pen-lift bit is clear.
02F7  C6 34        R · Draw to point 6         Draw from the previous point to (8.5, 4.9) in the reference box. X is 198/256 of the width and Y is 52/128 of the height. The pen-lift bit is clear.
02F9  A1 3E        R · Draw to point 7         Draw from the previous point to (6.9, 5.8) in the reference box. X is 161/256 of the width and Y is 62/128 of the height. The pen-lift bit is clear.
02FB  28 3E        R · Draw to point 8         Draw from the previous point to (1.7, 5.8) in the reference box. X is 40/256 of the width and Y is 62/128 of the height. The pen-lift bit is clear.
02FD  9E BF        R · Move to point 9         Lift the pen and start at (6.8, 5.9) in the reference box. X is 158/256 of the width and Y is 63/128 of the height. The pen-lift bit is set.
02FF  C8 4A        R · Draw to point 10        Draw from the previous point to (8.6, 6.9) in the reference box. X is 200/256 of the width and Y is 74/128 of the height. The pen-lift bit is clear.
0301  D8 75        R · Draw to point 11        Draw from the previous point to (9.3, 11) in the reference box. X is 216/256 of the width and Y is 117/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L24   if c=='E' { return "8.5 .5 1.7 .5 1.7 10.9 8.7 10.9 / 1.7 5.5 8.1 5.5" }
0303  06           E · Point count             6 points form 2 strokes. Each point occupies two bytes.
0304  DA 85        E · Move to point 1         Lift the pen and start at (8.5, 0.5) in the reference box. X is 218/256 of the width and Y is 5/128 of the height. The pen-lift bit is set.
0306  2C 05        E · Draw to point 2         Draw from the previous point to (1.7, 0.5) in the reference box. X is 44/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
0308  2C 74        E · Draw to point 3         Draw from the previous point to (1.7, 10.9) in the reference box. X is 44/256 of the width and Y is 116/128 of the height. The pen-lift bit is clear.
030A  DF 74        E · Draw to point 4         Draw from the previous point to (8.7, 10.9) in the reference box. X is 223/256 of the width and Y is 116/128 of the height. The pen-lift bit is clear.
030C  2C BB        E · Move to point 5         Lift the pen and start at (1.7, 5.5) in the reference box. X is 44/256 of the width and Y is 59/128 of the height. The pen-lift bit is set.
030E  CF 3B        E · Draw to point 6         Draw from the previous point to (8.1, 5.5) in the reference box. X is 207/256 of the width and Y is 59/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L25   if c=='S' { return "8.8 3.3 8 1.5 6.4 .7 3.8 .7 2 1.4 1.2 3.1 1.9 4.7 4 5.5 7.6 6.6 8.8 7.7 8.8 9.5 7.7 10.9 5.5 11.6 3.3 11.3 1.5 10.2 1 8.4" }
0310  10           S · Point count             16 points form 1 stroke. Each point occupies two bytes.
0311  E1 A3        S · Move to point 1         Lift the pen and start at (8.8, 3.3) in the reference box. X is 225/256 of the width and Y is 35/128 of the height. The pen-lift bit is set.
0313  CD 10        S · Draw to point 2         Draw from the previous point to (8, 1.5) in the reference box. X is 205/256 of the width and Y is 16/128 of the height. The pen-lift bit is clear.
0315  A4 07        S · Draw to point 3         Draw from the previous point to (6.4, 0.7) in the reference box. X is 164/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
0317  61 07        S · Draw to point 4         Draw from the previous point to (3.8, 0.7) in the reference box. X is 97/256 of the width and Y is 7/128 of the height. The pen-lift bit is clear.
0319  33 0F        S · Draw to point 5         Draw from the previous point to (2, 1.4) in the reference box. X is 51/256 of the width and Y is 15/128 of the height. The pen-lift bit is clear.
031B  1F 21        S · Draw to point 6         Draw from the previous point to (1.2, 3.1) in the reference box. X is 31/256 of the width and Y is 33/128 of the height. The pen-lift bit is clear.
031D  31 32        S · Draw to point 7         Draw from the previous point to (1.9, 4.7) in the reference box. X is 49/256 of the width and Y is 50/128 of the height. The pen-lift bit is clear.
031F  66 3B        S · Draw to point 8         Draw from the previous point to (4, 5.5) in the reference box. X is 102/256 of the width and Y is 59/128 of the height. The pen-lift bit is clear.
0321  C3 46        S · Draw to point 9         Draw from the previous point to (7.6, 6.6) in the reference box. X is 195/256 of the width and Y is 70/128 of the height. The pen-lift bit is clear.
0323  E1 52        S · Draw to point 10        Draw from the previous point to (8.8, 7.7) in the reference box. X is 225/256 of the width and Y is 82/128 of the height. The pen-lift bit is clear.
0325  E1 65        S · Draw to point 11        Draw from the previous point to (8.8, 9.5) in the reference box. X is 225/256 of the width and Y is 101/128 of the height. The pen-lift bit is clear.
0327  C5 74        S · Draw to point 12        Draw from the previous point to (7.7, 10.9) in the reference box. X is 197/256 of the width and Y is 116/128 of the height. The pen-lift bit is clear.
0329  8D 7C        S · Draw to point 13        Draw from the previous point to (5.5, 11.6) in the reference box. X is 141/256 of the width and Y is 124/128 of the height. The pen-lift bit is clear.
032B  54 79        S · Draw to point 14        Draw from the previous point to (3.3, 11.3) in the reference box. X is 84/256 of the width and Y is 121/128 of the height. The pen-lift bit is clear.
032D  26 6D        S · Draw to point 15        Draw from the previous point to (1.5, 10.2) in the reference box. X is 38/256 of the width and Y is 109/128 of the height. The pen-lift bit is clear.
032F  1A 5A        S · Draw to point 16        Draw from the previous point to (1, 8.4) in the reference box. X is 26/256 of the width and Y is 90/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L26   if c=='T' { return ".5 .5 9 .5 / 4.7 .5 4.7 11" }
0331  04           T · Point count             4 points form 2 strokes. Each point occupies two bytes.
0332  0D 85        T · Move to point 1         Lift the pen and start at (0.5, 0.5) in the reference box. X is 13/256 of the width and Y is 5/128 of the height. The pen-lift bit is set.
0334  E6 05        T · Draw to point 2         Draw from the previous point to (9, 0.5) in the reference box. X is 230/256 of the width and Y is 5/128 of the height. The pen-lift bit is clear.
0336  78 85        T · Move to point 3         Lift the pen and start at (4.7, 0.5) in the reference box. X is 120/256 of the width and Y is 5/128 of the height. The pen-lift bit is set.
0338  78 75        T · Draw to point 4         Draw from the previous point to (4.7, 11) in the reference box. X is 120/256 of the width and Y is 117/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L27   if c=='U' { return "1.2 .3 1.2 7.8 2.4 10.4 5.3 11.5 8.2 10.4 9.4 7.8 9.4 .3" }
033A  07           U · Point count             7 points form 1 stroke. Each point occupies two bytes.
033B  1C 83        U · Move to point 1         Lift the pen and start at (1.2, 0.3) in the reference box. X is 28/256 of the width and Y is 3/128 of the height. The pen-lift bit is set.
033D  1C 53        U · Draw to point 2         Draw from the previous point to (1.2, 7.8) in the reference box. X is 28/256 of the width and Y is 83/128 of the height. The pen-lift bit is clear.
033F  38 6F        U · Draw to point 3         Draw from the previous point to (2.4, 10.4) in the reference box. X is 56/256 of the width and Y is 111/128 of the height. The pen-lift bit is clear.
0341  7B 7B        U · Draw to point 4         Draw from the previous point to (5.3, 11.5) in the reference box. X is 123/256 of the width and Y is 123/128 of the height. The pen-lift bit is clear.
0343  BF 6F        U · Draw to point 5         Draw from the previous point to (8.2, 10.4) in the reference box. X is 191/256 of the width and Y is 111/128 of the height. The pen-lift bit is clear.
0345  DB 53        U · Draw to point 6         Draw from the previous point to (9.4, 7.8) in the reference box. X is 219/256 of the width and Y is 83/128 of the height. The pen-lift bit is clear.
0347  DB 03        U · Draw to point 7         Draw from the previous point to (9.4, 0.3) in the reference box. X is 219/256 of the width and Y is 3/128 of the height. The pen-lift bit is clear.

font/src/paths.blood  ·  L28   if c=='M' { return "1.6 11 1.6 .6 2 .6 6.5 10.7 10.9 .6 11.3 .6 11.3 11" }
0349  07           M · Point count             7 points form 1 stroke. Each point occupies two bytes.
034A  20 F5        M · Move to point 1         Lift the pen and start at (1.6, 11) in the reference box. X is 32/256 of the width and Y is 117/128 of the height. The pen-lift bit is set.
034C  20 06        M · Draw to point 2         Draw from the previous point to (1.6, 0.6) in the reference box. X is 32/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
034E  27 06        M · Draw to point 3         Draw from the previous point to (2, 0.6) in the reference box. X is 39/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
0350  80 72        M · Draw to point 4         Draw from the previous point to (6.5, 10.7) in the reference box. X is 128/256 of the width and Y is 114/128 of the height. The pen-lift bit is clear.
0352  D7 06        M · Draw to point 5         Draw from the previous point to (10.9, 0.6) in the reference box. X is 215/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
0354  DF 06        M · Draw to point 6         Draw from the previous point to (11.3, 0.6) in the reference box. X is 223/256 of the width and Y is 6/128 of the height. The pen-lift bit is clear.
0356  DF 75        M · Draw to point 7         Draw from the previous point to (11.3, 11) in the reference box. X is 223/256 of the width and Y is 117/128 of the height. The pen-lift bit is clear.
```

[Back to the firmware map](../bytes.md)
