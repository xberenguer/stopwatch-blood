# AMOLED and battery drivers

← [Buttons, timing and the watch face](03-stopwatch.md) · [Key](README.md#reading-a-row) · [Font rasterizer and image trailer](05-rasterizer.md) →

**`1D8C–2703`** · Follow a strip of pixels through the [panel driver](../../source/firmware/panel/src/panel.blood), or see how the watch [reads the battery](../../source/firmware/battery/src/battery.blood) over I²C.

<details>
<summary><code>1D8C–2383</code> &nbsp; <strong>AMOLED driver</strong> &nbsp; · &nbsp; 1,528 B · 25 functions</summary>

<details>
<summary><code>1D8C–1D93</code> &nbsp; <strong>panel_init</strong> &nbsp; · &nbsp; 8 B</summary>

[panel/hardware.blood · L10](../../source/firmware/panel/src/hardware.blood#L10) · 3 instructions

```
L10  pub fn panel_init() needs { Bus } { initialize() }
1D8C  36 41 00  entry a1, 32  | Stack 32 B
1D8F  25 14 00  call8 0x40381b5c  | Call initialize 1ED0
1D92  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1D94–1D9B</code> &nbsp; <strong>panel_show</strong> &nbsp; · &nbsp; 8 B</summary>

[panel/hardware.blood · L13](../../source/firmware/panel/src/hardware.blood#L13) · 3 instructions

```
L13  pub fn panel_show() needs { Bus } { show() }
1D94  36 41 00  entry a1, 32  | Stack 32 B
1D97  25 21 00  call8 0x40381c34  | Call show 1FA8
1D9A  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1D9C–1DA3</code> &nbsp; <strong>panel_hide</strong> &nbsp; · &nbsp; 8 B</summary>

[panel/hardware.blood · L16](../../source/firmware/panel/src/hardware.blood#L16) · 3 instructions

```
L16  pub fn panel_hide() needs { Bus } { hide() }
1D9C  36 41 00  entry a1, 32  | Stack 32 B
1D9F  E5 21 00  call8 0x40381c48  | Call hide 1FBC
1DA2  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1DA4–1DBB</code> &nbsp; <strong>panel_band</strong> &nbsp; · &nbsp; 24 B</summary>

[panel/hardware.blood · L23](../../source/firmware/panel/src/hardware.blood#L23) · 10 instructions

```
L23  pub fn panel_band(fb:[u16], rect:Band) -> u32 needs { Bus } {
1DA4  36 41 00  entry a1, 32  | Stack 32 B

L24  band(fb,rect.x,rect.y,rect.w,rect.h)
1DA7  C8 04     l32i.n a12, a4, 0  | a12=u32[a4]
1DA9  D8 14     l32i.n a13, a4, 4  | a13=u32[a4+4]
1DAB  E8 24     l32i.n a14, a4, 8  | a14=u32[a4+8]
1DAD  F8 34     l32i.n a15, a4, 12  | a15=u32[a4+12]
1DAF  AD 02     mov.n a10, a2  | a10=a2
1DB1  BD 03     mov.n a11, a3  | a11=a3
1DB3  65 4C 00  call8 0x40381f04  | Call band 2278
1DB6  2D 0A     mov.n a2, a10  | a2=a10

L23  pub fn panel_band(fb:[u16], rect:Band) -> u32 needs { Bus } {
1DB8  1D F0     retw.n  | Return

1DBA  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1DBC–1DEF</code> &nbsp; <strong>prepare</strong> &nbsp; · &nbsp; 52 B</summary>

[panel/panel.blood · L19](../../source/firmware/panel/src/panel.blood#L19) · 20 instructions

```
L19  fn prepare(pin:u32) needs { Bus } {
1DBC  36 41 00  entry a1, 32  | Stack 32 B

L11  priv const PIN:u32 = 0x60004074
1DBF  31 90 F9  l32r a3, 0x4038008c  | a3=0x60004074 @0400

L21  Bus.write32(PIN + pin*4, 0)
1DC2  E0 42 11  slli a4, a2, 2  | a4=a2<<2
1DC5  4A 33     add.n a3, a3, a4  | a3=a3+a4
1DC7  0C 04     movi.n a4, 0  | a4=0
1DC9  C0 20 00  memw  | Memory barrier
1DCC  49 03     s32i.n a4, a3, 0  | u32[a3]=a4

L12  priv const OUT_SEL:u32 = 0x60004554
1DCE  31 8D F9  l32r a3, 0x40380090  | a3=0x60004554 @0404

L22  Bus.write32(OUT_SEL + pin*4, 0x500)
1DD1  E0 42 11  slli a4, a2, 2  | a4=a2<<2
1DD4  4A 33     add.n a3, a3, a4  | a3=a3+a4
1DD6  42 A5 00  movi a4, 0x500  | a4=1280
1DD9  C0 20 00  memw  | Memory barrier
1DDC  49 03     s32i.n a4, a3, 0  | u32[a3]=a4

L13  priv const IO_MUX:u32 = 0x60009004
1DDE  31 8A F9  l32r a3, 0x40380094  | a3=0x60009004 @0408

L23  Bus.write32(IO_MUX + pin*4, 0x1800)
1DE1  E0 22 11  slli a2, a2, 2  | a2=a2<<2
1DE4  2A 23     add.n a2, a3, a2  | a2=a3+a2
1DE6  31 89 F9  l32r a3, 0x40380098  | a3=0x1800 @040C
1DE9  C0 20 00  memw  | Memory barrier
1DEC  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L19  fn prepare(pin:u32) needs { Bus } {
1DEE  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1DF0–1E0B</code> &nbsp; <strong>pulse</strong> &nbsp; · &nbsp; 28 B</summary>

[panel/panel.blood · L27](../../source/firmware/panel/src/panel.blood#L27) · 10 instructions

```
L27  fn pulse() needs { Bus } {
1DF0  36 41 00  entry a1, 32  | Stack 32 B

L7  priv const SET1:u32 = 0x60004014
1DF3  21 7E F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L17  priv const SCK:u32 = 64        // GPIO38 in bank 1
1DF6  4C 03     movi.n a3, 64  | a3=64

L29  Bus.write32(SET1,SCK)
1DF8  C0 20 00  memw  | Memory barrier
1DFB  39 52     s32i.n a3, a2, 20  | u32[a2+20]=a3

L8  priv const CLEAR1:u32 = 0x60004018
1DFD  21 7B F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L17  priv const SCK:u32 = 64        // GPIO38 in bank 1
1E00  4C 03     movi.n a3, 64  | a3=64

L30  Bus.write32(CLEAR1,SCK)
1E02  C0 20 00  memw  | Memory barrier
1E05  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L27  fn pulse() needs { Bus } {
1E07  1D F0     retw.n  | Return

1E09  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1E0C–1E43</code> &nbsp; <strong>serial</strong> &nbsp; · &nbsp; 56 B</summary>

[panel/panel.blood · L34](../../source/firmware/panel/src/panel.blood#L34) · 20 instructions

```
L34  fn serial(byte:u32) needs { Bus } {
1E0C  36 41 00  entry a1, 32  | Stack 32 B
1E0F  3D 02     mov.n a3, a2  | a3=a2

L35  for bit in 0..8u32 {
1E11  0C 84     movi.n a4, 8  | a4=8
1E13  0C 02     movi.n a2, 0  | a2=0
1E15  47 B2 26  bgeu a2, a4, 0x40381acb  | If a2>=a4 unsigned go 1E3F

L36  Bus.write32(if (byte & (128 >> bit)) != 0 { SET } else { CLEAR },16)
1E18  52 A0 80  movi a5, 128  | a5=128
1E1B  00 02 40  ssr a2  | Set right shift to a2&31
1E1E  50 50 91  srl a5, a5  | a5=a5>>shift
1E21  50 53 10  and a5, a3, a5  | a5=a3&a5
1E24  16 55 00  beqz a5, 0x40381ab9  | If a5==0 go 1E2D
1E27  51 B8 F9  l32r a5, 0x40380194  | a5=0x60004008 @0508
1E2A  86 00 00  j 0x40381abc  | Jump 1E30
1E2D  51 B7 F9  l32r a5, 0x40380198  | a5=0x6000400C @050C
1E30  1C 06     movi.n a6, 16  | a6=16
1E32  C0 20 00  memw  | Memory barrier
1E35  69 05     s32i.n a6, a5, 0  | u32[a5]=a6

L37  pulse()
1E37  A5 FB FF  call8 0x40381a7c  | Call pulse 1DF0

L35  for bit in 0..8u32 {
1E3A  1B 22     addi.n a2, a2, 1  | a2=a2+1
1E3C  46 F5 FF  j 0x40381aa1  | Jump 1E15

L34  fn serial(byte:u32) needs { Bus } {
1E3F  1D F0     retw.n  | Return

1E41  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1E44–1E67</code> &nbsp; <strong>nibble</strong> &nbsp; · &nbsp; 36 B</summary>

[panel/panel.blood · L42](../../source/firmware/panel/src/panel.blood#L42) · 13 instructions

```
L42  fn nibble(value:u32) needs { Bus } {
1E44  36 41 00  entry a1, 32  | Stack 32 B

L44  let high = (value & 15) << 4
1E47  20 20 34  extui a2, a2, 0, 4  | a2=a2 bits 0..3
1E4A  C0 22 11  slli a2, a2, 4  | a2=a2<<4

L6  priv const CLEAR:u32 = 0x6000400c
1E4D  31 67 F9  l32r a3, 0x40380078  | a3=0x60004000 @03EC

L16  priv const DATA:u32 = 0xf0     // GPIO4 through GPIO7
1E50  42 A0 F0  movi a4, 240  | a4=240

L45  Bus.write32(CLEAR, DATA ^ high)
1E53  20 44 30  xor a4, a4, a2  | a4=a4^a2
1E56  C0 20 00  memw  | Memory barrier
1E59  49 33     s32i.n a4, a3, 12  | u32[a3+12]=a4

L5  priv const SET:u32 = 0x60004008
1E5B  31 64 F9  l32r a3, 0x40380078  | a3=0x60004000 @03EC

L46  Bus.write32(SET, high)
1E5E  C0 20 00  memw  | Memory barrier
1E61  29 23     s32i.n a2, a3, 8  | u32[a3+8]=a2

L47  pulse()
1E63  E5 F8 FF  call8 0x40381a7c  | Call pulse 1DF0

L42  fn nibble(value:u32) needs { Bus } {
1E66  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1E68–1E77</code> &nbsp; <strong>quad</strong> &nbsp; · &nbsp; 16 B</summary>

[panel/panel.blood · L51](../../source/firmware/panel/src/panel.blood#L51) · 6 instructions

```
L51  fn quad(byte:u32) needs { Bus } {
1E68  36 41 00  entry a1, 32  | Stack 32 B

L52  nibble(byte >> 4)
1E6B  20 A4 41  srli a10, a2, 4  | a10=a2>>4
1E6E  65 FD FF  call8 0x40381ad0  | Call nibble 1E44

L53  nibble(byte)
1E71  AD 02     mov.n a10, a2  | a10=a2
1E73  25 FD FF  call8 0x40381ad0  | Call nibble 1E44

L51  fn quad(byte:u32) needs { Bus } {
1E76  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1E78–1E9B</code> &nbsp; <strong>begin</strong> &nbsp; · &nbsp; 36 B</summary>

[panel/panel.blood · L59](../../source/firmware/panel/src/panel.blood#L59) · 14 instructions

```
L59  fn begin(command:u32, reg:u32) needs { Bus } {
1E78  36 41 00  entry a1, 32  | Stack 32 B

L6  priv const CLEAR:u32 = 0x6000400c
1E7B  41 5C F9  l32r a4, 0x40380078  | a4=0x60004000 @03EC

L15  priv const CS:u32 = 0x1000     // GPIO12
1E7E  51 A4 F9  l32r a5, 0x4038019c  | a5=0x1000 @0510

L60  Bus.write32(CLEAR,CS)
1E81  C0 20 00  memw  | Memory barrier
1E84  59 34     s32i.n a5, a4, 12  | u32[a4+12]=a5

L61  serial(command)
1E86  AD 02     mov.n a10, a2  | a10=a2
1E88  25 F8 FF  call8 0x40381a98  | Call serial 1E0C

L62  serial(0)
1E8B  0C 0A     movi.n a10, 0  | a10=0
1E8D  E5 F7 FF  call8 0x40381a98  | Call serial 1E0C

L63  serial(reg)
1E90  AD 03     mov.n a10, a3  | a10=a3
1E92  A5 F7 FF  call8 0x40381a98  | Call serial 1E0C

L64  serial(0)
1E95  0C 0A     movi.n a10, 0  | a10=0
1E97  65 F7 FF  call8 0x40381a98  | Call serial 1E0C

L59  fn begin(command:u32, reg:u32) needs { Bus } {
1E9A  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1E9C–1EAB</code> &nbsp; <strong>end</strong> &nbsp; · &nbsp; 16 B</summary>

[panel/panel.blood · L67](../../source/firmware/panel/src/panel.blood#L67) · 6 instructions

```
L67  fn end() needs { Bus } { Bus.write32(SET,CS) }
1E9C  36 41 00  entry a1, 32  | Stack 32 B

L5  priv const SET:u32 = 0x60004008
1E9F  21 53 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L15  priv const CS:u32 = 0x1000     // GPIO12
1EA2  31 9B F9  l32r a3, 0x4038019c  | a3=0x1000 @0510

L67  fn end() needs { Bus } { Bus.write32(SET,CS) }
1EA5  C0 20 00  memw  | Memory barrier
1EA8  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3
1EAA  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1EAC–1EBB</code> &nbsp; <strong>command</strong> &nbsp; · &nbsp; 16 B</summary>

[panel/panel.blood · L69](../../source/firmware/panel/src/panel.blood#L69) · 6 instructions

```
L69  fn command(reg:u32) needs { Bus } {
1EAC  36 41 00  entry a1, 32  | Stack 32 B

L70  begin(2,reg)
1EAF  0C 2A     movi.n a10, 2  | a10=2
1EB1  BD 02     mov.n a11, a2  | a11=a2
1EB3  65 FC FF  call8 0x40381b04  | Call begin 1E78

L71  end()
1EB6  65 FE FF  call8 0x40381b28  | Call end 1E9C

L69  fn command(reg:u32) needs { Bus } {
1EB9  1D F0     retw.n  | Return

1EBB  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>1EBC–1ECF</code> &nbsp; <strong>setting</strong> &nbsp; · &nbsp; 20 B</summary>

[panel/panel.blood · L75](../../source/firmware/panel/src/panel.blood#L75) · 8 instructions

```
L75  fn setting(reg:u32, value:u32) needs { Bus } {
1EBC  36 41 00  entry a1, 32  | Stack 32 B

L76  begin(2,reg)
1EBF  0C 2A     movi.n a10, 2  | a10=2
1EC1  BD 02     mov.n a11, a2  | a11=a2
1EC3  65 FB FF  call8 0x40381b04  | Call begin 1E78

L77  serial(value)
1EC6  AD 03     mov.n a10, a3  | a10=a3
1EC8  25 F4 FF  call8 0x40381a98  | Call serial 1E0C

L78  end()
1ECB  25 FD FF  call8 0x40381b28  | Call end 1E9C

L75  fn setting(reg:u32, value:u32) needs { Bus } {
1ECE  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1ED0–1FA7</code> &nbsp; <strong>initialize</strong> &nbsp; · &nbsp; 216 B</summary>

[panel/panel.blood · L81](../../source/firmware/panel/src/panel.blood#L81) · 82 instructions

```
L81  pub fn initialize() needs { Bus } {
1ED0  36 41 00  entry a1, 32  | Stack 32 B

L5  priv const SET:u32 = 0x60004008
1ED3  21 46 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L84  Bus.write32(SET,CS|RESET)
1ED6  31 8F F9  l32r a3, 0x403801a0  | a3=0x1002 @0514
1ED9  C0 20 00  memw  | Memory barrier
1EDC  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3

L6  priv const CLEAR:u32 = 0x6000400c
1EDE  21 43 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L16  priv const DATA:u32 = 0xf0     // GPIO4 through GPIO7
1EE1  32 A0 F0  movi a3, 240  | a3=240

L85  Bus.write32(CLEAR,DATA)
1EE4  C0 20 00  memw  | Memory barrier
1EE7  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L8  priv const CLEAR1:u32 = 0x60004018
1EE9  21 40 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L17  priv const SCK:u32 = 64        // GPIO38 in bank 1
1EEC  4C 03     movi.n a3, 64  | a3=64

L86  Bus.write32(CLEAR1,SCK)
1EEE  C0 20 00  memw  | Memory barrier
1EF1  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L87  prepare(12)
1EF3  0C CA     movi.n a10, 12  | a10=12
1EF5  65 EC FF  call8 0x40381a48  | Call prepare 1DBC

L88  prepare(1)
1EF8  0C 1A     movi.n a10, 1  | a10=1
1EFA  25 EC FF  call8 0x40381a48  | Call prepare 1DBC

L89  for pin in 4..8u32 { prepare(pin) }
1EFD  0C 83     movi.n a3, 8  | a3=8
1EFF  0C 42     movi.n a2, 4  | a2=4
1F01  37 B2 09  bgeu a2, a3, 0x40381b9a  | If a2>=a3 unsigned go 1F0E
1F04  AD 02     mov.n a10, a2  | a10=a2
1F06  65 EB FF  call8 0x40381a48  | Call prepare 1DBC
1F09  1B 22     addi.n a2, a2, 1  | a2=a2+1
1F0B  86 FC FF  j 0x40381b8d  | Jump 1F01

L90  prepare(38)
1F0E  2C 6A     movi.n a10, 38  | a10=38
1F10  A5 EA FF  call8 0x40381a48  | Call prepare 1DBC

L9  priv const ENABLE:u32 = 0x60004024
1F13  21 36 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L91  Bus.write32(ENABLE,CS|RESET|DATA)
1F16  31 80 F9  l32r a3, 0x403801a4  | a3=0x10F2 @0518
1F19  C0 20 00  memw  | Memory barrier
1F1C  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L10  priv const ENABLE1:u32 = 0x60004030
1F1E  21 33 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L17  priv const SCK:u32 = 64        // GPIO38 in bank 1
1F21  4C 03     movi.n a3, 64  | a3=64

L92  Bus.write32(ENABLE1,SCK)
1F23  C0 20 00  memw  | Memory barrier
1F26  39 C2     s32i.n a3, a2, 48  | u32[a2+48]=a3

L93  Bus.delay_us(10000)
1F28  A1 61 F9  l32r a10, 0x40380138  | a10=0x2710 @04AC
1F2B  A5 36 FF  call8 0x40380f20  | Call delay_us 1294

L6  priv const CLEAR:u32 = 0x6000400c
1F2E  21 2F F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L14  priv const RESET:u32 = 2       // GPIO1
1F31  0C 23     movi.n a3, 2  | a3=2

L94  Bus.write32(CLEAR,RESET)
1F33  C0 20 00  memw  | Memory barrier
1F36  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L95  Bus.delay_us(200000)
1F38  A1 79 F9  l32r a10, 0x403801a8  | a10=0x30D40 @051C
1F3B  A5 35 FF  call8 0x40380f20  | Call delay_us 1294

L5  priv const SET:u32 = 0x60004008
1F3E  21 2B F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L14  priv const RESET:u32 = 2       // GPIO1
1F41  0C 23     movi.n a3, 2  | a3=2

L96  Bus.write32(SET,RESET)
1F43  C0 20 00  memw  | Memory barrier
1F46  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3

L97  Bus.delay_us(200000)
1F48  A1 75 F9  l32r a10, 0x403801a8  | a10=0x30D40 @051C
1F4B  A5 34 FF  call8 0x40380f20  | Call delay_us 1294

L98  command(0x11)
1F4E  1C 1A     movi.n a10, 17  | a10=17
1F50  A5 F5 FF  call8 0x40381b38  | Call command 1EAC

L99  Bus.delay_us(120000)
1F53  A1 73 F9  l32r a10, 0x403801ac  | a10=0x1D4C0 @0520
1F56  E5 33 FF  call8 0x40380f20  | Call delay_us 1294

L100  setting(0xfe,0)
1F59  A2 A0 FE  movi a10, 254  | a10=254
1F5C  0C 0B     movi.n a11, 0  | a11=0
1F5E  E5 F5 FF  call8 0x40381b48  | Call setting 1EBC

L101  setting(0xc4,0x80)
1F61  A2 A0 C4  movi a10, 196  | a10=196
1F64  B2 A0 80  movi a11, 128  | a11=128
1F67  65 F5 FF  call8 0x40381b48  | Call setting 1EBC

L102  setting(0x3a,0x55)
1F6A  3C AA     movi.n a10, 58  | a10=58
1F6C  5C 5B     movi.n a11, 85  | a11=85
1F6E  E5 F4 FF  call8 0x40381b48  | Call setting 1EBC

L103  setting(0x53,0x20)
1F71  5C 3A     movi.n a10, 83  | a10=83
1F73  2C 0B     movi.n a11, 32  | a11=32
1F75  65 F4 FF  call8 0x40381b48  | Call setting 1EBC

L104  setting(0x63,0xff)
1F78  A2 A0 63  movi a10, 99  | a10=99
1F7B  B2 A0 FF  movi a11, 255  | a11=255
1F7E  E5 F3 FF  call8 0x40381b48  | Call setting 1EBC

L105  setting(0x51,0)
1F81  5C 1A     movi.n a10, 81  | a10=81
1F83  0C 0B     movi.n a11, 0  | a11=0
1F85  65 F3 FF  call8 0x40381b48  | Call setting 1EBC

L106  setting(0x58,0)
1F88  5C 8A     movi.n a10, 88  | a10=88
1F8A  0C 0B     movi.n a11, 0  | a11=0
1F8C  E5 F2 FF  call8 0x40381b48  | Call setting 1EBC

L107  setting(0x36,0)
1F8F  3C 6A     movi.n a10, 54  | a10=54
1F91  0C 0B     movi.n a11, 0  | a11=0
1F93  A5 F2 FF  call8 0x40381b48  | Call setting 1EBC

L108  command(0x20)
1F96  2C 0A     movi.n a10, 32  | a10=32
1F98  25 F1 FF  call8 0x40381b38  | Call command 1EAC

L109  command(0x28)
1F9B  2C 8A     movi.n a10, 40  | a10=40
1F9D  E5 F0 FF  call8 0x40381b38  | Call command 1EAC

L110  setup_spi()
1FA0  65 05 00  call8 0x40381c84  | Call setup_spi 1FF8

L81  pub fn initialize() needs { Bus } {
1FA3  1D F0     retw.n  | Return

1FA5  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1FA8–1FBB</code> &nbsp; <strong>show</strong> &nbsp; · &nbsp; 20 B</summary>

[panel/panel.blood · L113](../../source/firmware/panel/src/panel.blood#L113) · 7 instructions

```
L113  pub fn show() needs { Bus } {
1FA8  36 41 00  entry a1, 32  | Stack 32 B

L114  command(0x29)
1FAB  2C 9A     movi.n a10, 41  | a10=41
1FAD  E5 EF FF  call8 0x40381b38  | Call command 1EAC

L115  setting(0x51,128)
1FB0  5C 1A     movi.n a10, 81  | a10=81
1FB2  B2 A0 80  movi a11, 128  | a11=128
1FB5  65 F0 FF  call8 0x40381b48  | Call setting 1EBC

L113  pub fn show() needs { Bus } {
1FB8  1D F0     retw.n  | Return

1FBA  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1FBC–1FCF</code> &nbsp; <strong>hide</strong> &nbsp; · &nbsp; 20 B</summary>

[panel/panel.blood · L118](../../source/firmware/panel/src/panel.blood#L118) · 7 instructions

```
L118  pub fn hide() needs { Bus } {
1FBC  36 41 00  entry a1, 32  | Stack 32 B

L119  setting(0x51,0)
1FBF  5C 1A     movi.n a10, 81  | a10=81
1FC1  0C 0B     movi.n a11, 0  | a11=0
1FC3  A5 EF FF  call8 0x40381b48  | Call setting 1EBC

L120  command(0x28)
1FC6  2C 8A     movi.n a10, 40  | a10=40
1FC8  25 EE FF  call8 0x40381b38  | Call command 1EAC

L118  pub fn hide() needs { Bus } {
1FCB  1D F0     retw.n  | Return

1FCD  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1FD0–1FF7</code> &nbsp; <strong>window</strong> &nbsp; · &nbsp; 40 B</summary>

[panel/panel.blood · L123](../../source/firmware/panel/src/panel.blood#L123) · 14 instructions

```
L123  fn window(reg:u32, start:u32, stop:u32) needs { Bus } {
1FD0  36 41 00  entry a1, 32  | Stack 32 B

L124  begin(2,reg)
1FD3  0C 2A     movi.n a10, 2  | a10=2
1FD5  BD 02     mov.n a11, a2  | a11=a2
1FD7  25 EA FF  call8 0x40381b04  | Call begin 1E78

L125  serial(start >> 8)
1FDA  30 A8 41  srli a10, a3, 8  | a10=a3>>8
1FDD  E5 E2 FF  call8 0x40381a98  | Call serial 1E0C

L126  serial(start)
1FE0  AD 03     mov.n a10, a3  | a10=a3
1FE2  A5 E2 FF  call8 0x40381a98  | Call serial 1E0C

L127  serial(stop >> 8)
1FE5  40 A8 41  srli a10, a4, 8  | a10=a4>>8
1FE8  25 E2 FF  call8 0x40381a98  | Call serial 1E0C

L128  serial(stop)
1FEB  AD 04     mov.n a10, a4  | a10=a4
1FED  E5 E1 FF  call8 0x40381a98  | Call serial 1E0C

L129  end()
1FF0  A5 EA FF  call8 0x40381b28  | Call end 1E9C

L123  fn window(reg:u32, start:u32, stop:u32) needs { Bus } {
1FF3  1D F0     retw.n  | Return

1FF5  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1FF8–20B7</code> &nbsp; <strong>setup_spi</strong> &nbsp; · &nbsp; 192 B</summary>

[panel/panel.blood · L142](../../source/firmware/panel/src/panel.blood#L142) · 71 instructions

```
L142  fn setup_spi() needs { Bus } {
1FF8  36 41 00  entry a1, 32  | Stack 32 B

L134  priv const PERIP_CLK:u32 = 0x600c0018
1FFB  21 EF F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
1FFE  31 EE F8  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L143  Bus.write32(PERIP_CLK,Bus.read32(PERIP_CLK) | SPI2)
2001  C0 20 00  memw  | Memory barrier
2004  38 63     l32i.n a3, a3, 24  | a3=u32[a3+24]

L136  priv const SPI2:u32 = 64
2006  4C 04     movi.n a4, 64  | a4=64

L143  Bus.write32(PERIP_CLK,Bus.read32(PERIP_CLK) | SPI2)
2008  40 33 20  or a3, a3, a4  | a3=a3|a4
200B  C0 20 00  memw  | Memory barrier
200E  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L135  priv const PERIP_RST:u32 = 0x600c0020
2010  21 EA F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
2013  31 E9 F8  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L144  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
2016  C0 20 00  memw  | Memory barrier
2019  38 83     l32i.n a3, a3, 32  | a3=u32[a3+32]

L136  priv const SPI2:u32 = 64
201B  4C 04     movi.n a4, 64  | a4=64

L144  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
201D  40 33 20  or a3, a3, a4  | a3=a3|a4
2020  C0 20 00  memw  | Memory barrier
2023  39 82     s32i.n a3, a2, 32  | u32[a2+32]=a3

L135  priv const PERIP_RST:u32 = 0x600c0020
2025  21 E4 F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
2028  31 E4 F8  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L145  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) & 0xffffffbf)
202B  C0 20 00  memw  | Memory barrier
202E  38 83     l32i.n a3, a3, 32  | a3=u32[a3+32]
2030  42 AF BF  movi a4, -65  | a4=-65
2033  40 33 10  and a3, a3, a4  | a3=a3&a4
2036  C0 20 00  memw  | Memory barrier
2039  39 82     s32i.n a3, a2, 32  | u32[a2+32]=a3

L134  priv const PERIP_CLK:u32 = 0x600c0018
203B  21 DF F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L146  if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
203E  C0 20 00  memw  | Memory barrier
2041  28 62     l32i.n a2, a2, 24  | a2=u32[a2+24]

L136  priv const SPI2:u32 = 64
2043  4C 03     movi.n a3, 64  | a3=64

L146  if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
2045  30 22 10  and a2, a2, a3  | a2=a2&a3
2048  16 F2 00  beqz a2, 0x40381ce7  | If a2==0 go 205B

L135  priv const PERIP_RST:u32 = 0x600c0020
204B  21 DB F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L146  if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
204E  C0 20 00  memw  | Memory barrier
2051  28 82     l32i.n a2, a2, 32  | a2=u32[a2+32]

L136  priv const SPI2:u32 = 64
2053  4C 03     movi.n a3, 64  | a3=64

L146  if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
2055  30 22 10  and a2, a2, a3  | a2=a2&a3
2058  16 12 00  beqz a2, 0x40381ce9  | If a2==0 go 205D
205B  1D F0     retw.n  | Return

L147  Bus.write32(CMD+0xe8,7)          // CLK_GATE: PLL 80 MHz, master clock on
205D  21 31 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2060  0C 73     movi.n a3, 7  | a3=7
2062  C0 20 00  memw  | Memory barrier
2065  32 62 3A  s32i a3, a2, 232  | u32[a2+232]=a3

L148  Bus.write32(CMD+0xe0,0)          // SLAVE: master
2068  21 2F F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
206B  0C 03     movi.n a3, 0  | a3=0
206D  C0 20 00  memw  | Memory barrier
2070  32 62 38  s32i a3, a2, 224  | u32[a2+224]=a3

L149  Bus.write32(CMD+0x08,0x208000)   // CTRL: normal MSB-first, FREAD_QUAD, WP_POL
2073  21 2C F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2076  31 2C F9  l32r a3, 0x403801b4  | a3=0x208000 @0528
2079  C0 20 00  memw  | Memory barrier
207C  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3

L150  Bus.write32(CMD+0x0c,0x1001)     // CLOCK: N=L=1, H=PRE=0, 40 MHz
207E  21 29 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2081  31 2A F9  l32r a3, 0x403801b8  | a3=0x1001 @052C
2084  C0 20 00  memw  | Memory barrier
2087  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L151  Bus.write32(CMD+0x20,0)          // MISC: idle low, SDR
2089  21 26 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
208C  0C 03     movi.n a3, 0  | a3=0
208E  C0 20 00  memw  | Memory barrier
2091  39 82     s32i.n a3, a2, 32  | u32[a2+32]=a3

L152  Bus.write32(CMD+0x14,0xb8000000) // USER1: 24-bit address
2093  21 24 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2096  31 26 F9  l32r a3, 0x403801bc  | a3=0xB8000000 @0530
2099  C0 20 00  memw  | Memory barrier
209C  39 52     s32i.n a3, a2, 20  | u32[a2+20]=a3

L153  Bus.write32(CMD+0x18,0x70000032) // USER2: 8-bit command 0x32
209E  21 21 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
20A1  31 24 F9  l32r a3, 0x403801c0  | a3=0x70000032 @0534
20A4  C0 20 00  memw  | Memory barrier
20A7  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L154  Bus.write32(CMD+0x04,0x003c0000) // ADDR: left-aligned 0x003c00
20A9  21 1E F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
20AC  31 23 F9  l32r a3, 0x403801c4  | a3=0x3C0000 @0538
20AF  C0 20 00  memw  | Memory barrier
20B2  39 12     s32i.n a3, a2, 4  | u32[a2+4]=a3

L142  fn setup_spi() needs { Bus } {
20B4  1D F0     retw.n  | Return

20B6  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>20B8–20FB</code> &nbsp; <strong>route_spi</strong> &nbsp; · &nbsp; 68 B</summary>

[panel/panel.blood · L158](../../source/firmware/panel/src/panel.blood#L158) · 22 instructions

```
L158  fn route_spi() needs { Bus } {
20B8  36 41 00  entry a1, 32  | Stack 32 B

L161  Bus.write32(OUT_SEL+4*4,0x400 | 103)
20BB  21 20 F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20BE  32 A4 67  movi a3, 0x467  | a3=1127
20C1  C0 20 00  memw  | Memory barrier
20C4  32 62 59  s32i a3, a2, 0x164  | u32[a2+0x164]=a3

L162  Bus.write32(OUT_SEL+5*4,0x400 | 102)
20C7  21 1D F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20CA  32 A4 66  movi a3, 0x466  | a3=1126
20CD  C0 20 00  memw  | Memory barrier
20D0  32 62 5A  s32i a3, a2, 0x168  | u32[a2+0x168]=a3

L163  Bus.write32(OUT_SEL+6*4,0x400 | 105)
20D3  21 1A F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20D6  32 A4 69  movi a3, 0x469  | a3=1129
20D9  C0 20 00  memw  | Memory barrier
20DC  32 62 5B  s32i a3, a2, 0x16c  | u32[a2+0x16c]=a3

L164  Bus.write32(OUT_SEL+7*4,0x400 | 104)
20DF  21 17 F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20E2  32 A4 68  movi a3, 0x468  | a3=1128
20E5  C0 20 00  memw  | Memory barrier
20E8  32 62 5C  s32i a3, a2, 0x170  | u32[a2+0x170]=a3

L165  Bus.write32(OUT_SEL+38*4,0x400 | 101)
20EB  21 14 F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20EE  32 A4 65  movi a3, 0x465  | a3=1125
20F1  C0 20 00  memw  | Memory barrier
20F4  32 62 7B  s32i a3, a2, 0x1ec  | u32[a2+0x1ec]=a3

L158  fn route_spi() needs { Bus } {
20F7  1D F0     retw.n  | Return

20F9  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>20FC–212B</code> &nbsp; <strong>route_gpio</strong> &nbsp; · &nbsp; 48 B</summary>

[panel/panel.blood · L169](../../source/firmware/panel/src/panel.blood#L169) · 17 instructions

```
L169  fn route_gpio() needs { Bus } {
20FC  36 41 00  entry a1, 32  | Stack 32 B

L170  Bus.write32(OUT_SEL+38*4,0x500)
20FF  21 0F F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
2102  32 A5 00  movi a3, 0x500  | a3=1280
2105  C0 20 00  memw  | Memory barrier
2108  32 62 7B  s32i a3, a2, 0x1ec  | u32[a2+0x1ec]=a3

L171  for pin in 4..8u32 { Bus.write32(OUT_SEL+pin*4,0x500) }
210B  0C 83     movi.n a3, 8  | a3=8
210D  0C 42     movi.n a2, 4  | a2=4
210F  37 B2 14  bgeu a2, a3, 0x40381db3  | If a2>=a3 unsigned go 2127

L12  priv const OUT_SEL:u32 = 0x60004554
2112  41 BC F8  l32r a4, 0x40380090  | a4=0x60004554 @0404

L171  for pin in 4..8u32 { Bus.write32(OUT_SEL+pin*4,0x500) }
2115  E0 52 11  slli a5, a2, 2  | a5=a2<<2
2118  5A 44     add.n a4, a4, a5  | a4=a4+a5
211A  52 A5 00  movi a5, 0x500  | a5=1280
211D  C0 20 00  memw  | Memory barrier
2120  59 04     s32i.n a5, a4, 0  | u32[a4]=a5
2122  1B 22     addi.n a2, a2, 1  | a2=a2+1
2124  C6 F9 FF  j 0x40381d9b  | Jump 210F

L169  fn route_gpio() needs { Bus } {
2127  1D F0     retw.n  | Return

2129  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>212C–2157</code> &nbsp; <strong>idle</strong> &nbsp; · &nbsp; 44 B</summary>

[panel/panel.blood · L175](../../source/firmware/panel/src/panel.blood#L175) · 16 instructions

```
L175  fn idle() -> bool needs { Bus } {
212C  36 41 00  entry a1, 32  | Stack 32 B

L176  for i in 0..4096u32 {
212F  31 F8 F8  l32r a3, 0x4038019c  | a3=0x1000 @0510
2132  0C 02     movi.n a2, 0  | a2=0
2134  37 B2 19  bgeu a2, a3, 0x40381ddd  | If a2>=a3 unsigned go 2151

L137  priv const CMD:u32 = 0x60024000
2137  41 FB F8  l32r a4, 0x403801b0  | a4=0x60024000 @0524

L177  if (Bus.read32(CMD) & (UPDATE | USR)) == 0 { return true }
213A  C0 20 00  memw  | Memory barrier
213D  48 04     l32i.n a4, a4, 0  | a4=u32[a4]
213F  51 00 F9  l32r a5, 0x403801cc  | a5=0x1800000 @0540
2142  50 44 10  and a4, a4, a5  | a4=a4&a5
2145  56 34 00  bnez a4, 0x40381dd8  | If a4!=0 go 214C
2148  0C 12     movi.n a2, 1  | a2=1
214A  1D F0     retw.n  | Return

L176  for i in 0..4096u32 {
214C  1B 22     addi.n a2, a2, 1  | a2=a2+1
214E  86 F8 FF  j 0x40381dc0  | Jump 2134

L179  false
2151  0C 02     movi.n a2, 0  | a2=0

L175  fn idle() -> bool needs { Bus } {
2153  1D F0     retw.n  | Return

2155  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>2158–21B3</code> &nbsp; <strong>transfer</strong> &nbsp; · &nbsp; 92 B</summary>

[panel/panel.blood · L183](../../source/firmware/panel/src/panel.blood#L183) · 35 instructions

```
L183  fn transfer(words:u32, first:bool) -> bool needs { Bus } {
2158  36 41 00  entry a1, 32  | Stack 32 B
215B  8D 02     mov.n a8, a2  | a8=a2
215D  2D 03     mov.n a2, a3  | a2=a3
215F  3D 08     mov.n a3, a8  | a3=a8

L186  Bus.write32(CMD+0x10,if first { 0xc80020c0 } else { 0x080020c0 })
2161  41 F0 F8  l32r a4, 0x403801b0  | a4=0x60024000 @0524
2164  16 52 00  beqz a2, 0x40381df9  | If a2==0 go 216D
2167  21 F7 F8  l32r a2, 0x403801d0  | a2=0xC80020C0 @0544
216A  86 00 00  j 0x40381dfc  | Jump 2170
216D  21 F6 F8  l32r a2, 0x403801d4  | a2=0x80020C0 @0548
2170  C0 20 00  memw  | Memory barrier
2173  29 44     s32i.n a2, a4, 16  | u32[a4+16]=a2

L187  Bus.write32(CMD+0x1c,words*32-1)
2175  21 EB F8  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2178  B0 33 11  slli a3, a3, 5  | a3=a3<<5
217B  0B 33     addi.n a3, a3, -1  | a3=a3-1
217D  C0 20 00  memw  | Memory barrier
2180  39 72     s32i.n a3, a2, 28  | u32[a2+28]=a3

L137  priv const CMD:u32 = 0x60024000
2182  21 E8 F8  l32r a2, 0x403801b0  | a2=0x60024000 @0524

L138  priv const UPDATE:u32 = 0x800000
2185  31 F1 F8  l32r a3, 0x403801d8  | a3=0x800000 @054C

L188  Bus.write32(CMD,UPDATE)
2188  C0 20 00  memw  | Memory barrier
218B  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L189  if !idle() { return false }
218D  E5 F9 FF  call8 0x40381db8  | Call idle 212C
2190  56 3A 00  bnez a10, 0x40381e23  | If a10!=0 go 2197
2193  0C 02     movi.n a2, 0  | a2=0
2195  1D F0     retw.n  | Return

L190  Bus.write32(CMD+0x38,0x1000) // TRANS_DONE write-one-to-clear
2197  21 E3 F8  l32r a2, 0x403801b0  | a2=0x60024000 @0524
219A  31 DD F8  l32r a3, 0x4038019c  | a3=0x1000 @0510
219D  C0 20 00  memw  | Memory barrier
21A0  39 E2     s32i.n a3, a2, 56  | u32[a2+56]=a3

L137  priv const CMD:u32 = 0x60024000
21A2  21 E0 F8  l32r a2, 0x403801b0  | a2=0x60024000 @0524

L139  priv const USR:u32 = 0x1000000
21A5  31 EA F8  l32r a3, 0x403801dc  | a3=0x1000000 @0550

L191  Bus.write32(CMD,USR)
21A8  C0 20 00  memw  | Memory barrier
21AB  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L192  idle()
21AD  E5 F7 FF  call8 0x40381db8  | Call idle 212C
21B0  2D 0A     mov.n a2, a10  | a2=a10

L183  fn transfer(words:u32, first:bool) -> bool needs { Bus } {
21B2  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>21B4–2257</code> &nbsp; <strong>send_spi</strong> &nbsp; · &nbsp; 164 B</summary>

[panel/panel.blood · L196](../../source/firmware/panel/src/panel.blood#L196) · 68 instructions

```
L196  fn send_spi(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> bool needs { Bus } {
21B4  36 61 00  entry a1, 48  | Stack 48 B
21B7  8D 03     mov.n a8, a3  | a8=a3
21B9  3D 07     mov.n a3, a7  | a3=a7
21BB  7D 06     mov.n a7, a6  | a7=a6
21BD  6D 04     mov.n a6, a4  | a6=a4
21BF  4D 02     mov.n a4, a2  | a4=a2
21C1  2D 05     mov.n a2, a5  | a2=a5
21C3  5D 08     mov.n a5, a8  | a5=a8

L197  let n = 0u32
21C5  0C 0A     movi.n a10, 0  | a10=0

L198  let first = true
21C7  0C 1B     movi.n a11, 1  | a11=1

L199  for row in y..y+h {
21C9  3A 82     add.n a8, a2, a3  | a8=a2+a3
21CB  89 01     s32i.n a8, a1, 0  | u32[a1]=a8
21CD  98 01     l32i.n a9, a1, 0  | a9=u32[a1]
21CF  97 B2 71  bgeu a2, a9, 0x40381ed0  | If a2>=a9 unsigned go 2244

L200  let start = (row%16)*466+x
21D2  1C 03     movi.n a3, 16  | a3=16
21D4  30 32 E2  remu a3, a2, a3  | a3=a2%a3
21D7  C2 A1 D2  movi a12, 0x1d2  | a12=466
21DA  C0 33 82  mull a3, a3, a12  | a3=a3*a12
21DD  6A 33     add.n a3, a3, a6  | a3=a3+a6
21DF  8D 03     mov.n a8, a3  | a8=a3
21E1  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L201  for pair in 0..(w/2) {
21E3  0C 23     movi.n a3, 2  | a3=2
21E5  30 87 C2  quou a8, a7, a3  | a8=a7/a3
21E8  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8
21EA  0C 03     movi.n a3, 0  | a3=0
21EC  98 21     l32i.n a9, a1, 8  | a9=u32[a1+8]
21EE  97 B3 4D  bgeu a3, a9, 0x40381ecb  | If a3>=a9 unsigned go 223F

L202  let i = start + pair*2
21F1  F0 C3 11  slli a12, a3, 1  | a12=a3<<1
21F4  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
21F6  CA D8     add.n a13, a8, a12  | a13=a8+a12

L203  let low = fb[i.to_u64()].to_u32()
21F8  CD 0D     mov.n a12, a13  | a12=a13
21FA  57 BC 54  bgeu a12, a5, 0x40381ede  | If a12>=a5 unsigned go 2252
21FD  CA CC     add.n a12, a12, a12  | a12=a12+a12
21FF  CA C4     add.n a12, a4, a12  | a12=a4+a12
2201  C2 1C 00  l16ui a12, a12, 0  | a12=u16[a12]
2204  ED 0C     mov.n a14, a12  | a14=a12

L204  let high = fb[(i+1).to_u64()].to_u32()
2206  1B CD     addi.n a12, a13, 1  | a12=a13+1
2208  57 BC 46  bgeu a12, a5, 0x40381ede  | If a12>=a5 unsigned go 2252
220B  CA CC     add.n a12, a12, a12  | a12=a12+a12
220D  CA C4     add.n a12, a4, a12  | a12=a4+a12
220F  C2 1C 00  l16ui a12, a12, 0  | a12=u16[a12]

L140  priv const FIFO:u32 = 0x60024098
2212  D1 D0 F8  l32r a13, 0x403801e0  | a13=0x60024098 @0554

L205  Bus.write32(FIFO+4*n,low | (high << 16))
2215  E0 FA 11  slli a15, a10, 2  | a15=a10<<2
2218  FA DD     add.n a13, a13, a15  | a13=a13+a15
221A  00 CC 11  slli a12, a12, 16  | a12=a12<<16
221D  C0 CE 20  or a12, a14, a12  | a12=a14|a12
2220  C0 20 00  memw  | Memory barrier
2223  C9 0D     s32i.n a12, a13, 0  | u32[a13]=a12

L206  n = n+1
2225  1B AA     addi.n a10, a10, 1  | a10=a10+1

L207  if n == 16 {
2227  1C 0C     movi.n a12, 16  | a12=16
2229  C7 9A 0D  bne a10, a12, 0x40381ec6  | If a10!=a12 go 223A

L208  if !transfer(n,first) { return false }
222C  A5 F2 FF  call8 0x40381de4  | Call transfer 2158
222F  56 3A 00  bnez a10, 0x40381ec2  | If a10!=0 go 2236
2232  0C 02     movi.n a2, 0  | a2=0
2234  1D F0     retw.n  | Return

L209  n = 0
2236  0C 0A     movi.n a10, 0  | a10=0

L210  first = false
2238  0C 0B     movi.n a11, 0  | a11=0

L201  for pair in 0..(w/2) {
223A  1B 33     addi.n a3, a3, 1  | a3=a3+1
223C  06 EB FF  j 0x40381e78  | Jump 21EC

L199  for row in y..y+h {
223F  1B 22     addi.n a2, a2, 1  | a2=a2+1
2241  06 E2 FF  j 0x40381e59  | Jump 21CD

L214  if n != 0 { return transfer(n,first) }
2244  16 6A 00  beqz a10, 0x40381eda  | If a10==0 go 224E
2247  25 F1 FF  call8 0x40381de4  | Call transfer 2158
224A  2D 0A     mov.n a2, a10  | a2=a10
224C  1D F0     retw.n  | Return

L215  true
224E  0C 12     movi.n a2, 1  | a2=1

L196  fn send_spi(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> bool needs { Bus } {
2250  1D F0     retw.n  | Return
2252  00 00 00  ill  | Trap

2255  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>2258–2277</code> &nbsp; <strong>area</strong> &nbsp; · &nbsp; 32 B</summary>

[panel/panel.blood · L218](../../source/firmware/panel/src/panel.blood#L218) · 14 instructions

```
L218  fn area(x:u32,y:u32,w:u32,h:u32) needs { Bus } {
2258  36 41 00  entry a1, 32  | Stack 32 B

L219  window(0x2a,x+6,x+w+5)
225B  2C AA     movi.n a10, 42  | a10=42
225D  6B B2     addi.n a11, a2, 6  | a11=a2+6
225F  4A 22     add.n a2, a2, a4  | a2=a2+a4
2261  5B C2     addi.n a12, a2, 5  | a12=a2+5
2263  E5 D6 FF  call8 0x40381c5c  | Call window 1FD0

L220  window(0x2b,y,y+h-1)
2266  2C BA     movi.n a10, 43  | a10=43
2268  5A 23     add.n a2, a3, a5  | a2=a3+a5
226A  0B C2     addi.n a12, a2, -1  | a12=a2-1
226C  BD 03     mov.n a11, a3  | a11=a3
226E  25 D6 FF  call8 0x40381c5c  | Call window 1FD0

L221  command(0x2c)
2271  2C CA     movi.n a10, 44  | a10=44
2273  A5 C3 FF  call8 0x40381b38  | Call command 1EAC

L218  fn area(x:u32,y:u32,w:u32,h:u32) needs { Bus } {
2276  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2278–2383</code> &nbsp; <strong>band</strong> &nbsp; · &nbsp; 268 B</summary>

[panel/panel.blood · L226](../../source/firmware/panel/src/panel.blood#L226) · 105 instructions

```
L226  pub fn band(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> u32 needs { Bus } {
2278  36 61 00  entry a1, 48  | Stack 48 B
227B  29 01     s32i.n a2, a1, 0  | u32[a1]=a2

L227  if fb.len() != 7456 || x >= 466 || y >= 466 || w == 0 || h == 0 ||
227D  21 66 F8  l32r a2, 0x403800a4  | a2=0x1D20 @0418
2280  27 93 31  bne a3, a2, 0x40381f41  | If a3!=a2 go 22B5
2283  22 A1 D2  movi a2, 0x1d2  | a2=466
2286  27 B4 2B  bgeu a4, a2, 0x40381f41  | If a4>=a2 unsigned go 22B5
2289  22 A1 D2  movi a2, 0x1d2  | a2=466
228C  27 B5 25  bgeu a5, a2, 0x40381f41  | If a5>=a2 unsigned go 22B5
228F  16 26 02  beqz a6, 0x40381f41  | If a6==0 go 22B5
2292  16 F7 01  beqz a7, 0x40381f41  | If a7==0 go 22B5

L228  w > 466-x || h > 466-y || h > 16 || ((x | w) & 1) != 0 { return 0 }
2295  22 A1 D2  movi a2, 0x1d2  | a2=466
2298  40 22 C0  sub a2, a2, a4  | a2=a2-a4
229B  67 32 16  bltu a2, a6, 0x40381f41  | If a2<a6 unsigned go 22B5
229E  22 A1 D2  movi a2, 0x1d2  | a2=466
22A1  50 22 C0  sub a2, a2, a5  | a2=a2-a5
22A4  77 32 0D  bltu a2, a7, 0x40381f41  | If a2<a7 unsigned go 22B5
22A7  1C 02     movi.n a2, 16  | a2=16
22A9  77 32 08  bltu a2, a7, 0x40381f41  | If a2<a7 unsigned go 22B5
22AC  60 24 20  or a2, a4, a6  | a2=a4|a6
22AF  20 20 04  extui a2, a2, 0, 1  | a2=a2 bit 0
22B2  16 32 00  beqz a2, 0x40381f45  | If a2==0 go 22B9
22B5  0C 02     movi.n a2, 0  | a2=0
22B7  1D F0     retw.n  | Return

L229  area(x,y,w,h)
22B9  AD 04     mov.n a10, a4  | a10=a4
22BB  BD 05     mov.n a11, a5  | a11=a5
22BD  CD 06     mov.n a12, a6  | a12=a6
22BF  DD 07     mov.n a13, a7  | a13=a7
22C1  65 F9 FF  call8 0x40381ee4  | Call area 2258

L134  priv const PERIP_CLK:u32 = 0x600c0018
22C4  21 3D F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L230  if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22C7  C0 20 00  memw  | Memory barrier
22CA  28 62     l32i.n a2, a2, 24  | a2=u32[a2+24]

L136  priv const SPI2:u32 = 64
22CC  4C 0A     movi.n a10, 64  | a10=64

L230  if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22CE  A0 22 10  and a2, a2, a10  | a2=a2&a10
22D1  16 B2 05  beqz a2, 0x40381fbc  | If a2==0 go 2330

L135  priv const PERIP_RST:u32 = 0x600c0020
22D4  21 39 F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L230  if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22D7  C0 20 00  memw  | Memory barrier
22DA  28 82     l32i.n a2, a2, 32  | a2=u32[a2+32]

L136  priv const SPI2:u32 = 64
22DC  4C 0A     movi.n a10, 64  | a10=64

L230  if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22DE  A0 22 10  and a2, a2, a10  | a2=a2&a10
22E1  56 B2 04  bnez a2, 0x40381fbc  | If a2!=0 go 2330

L231  route_spi()
22E4  25 DD FF  call8 0x40381d44  | Call route_spi 20B8

L6  priv const CLEAR:u32 = 0x6000400c
22E7  21 41 F8  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L15  priv const CS:u32 = 0x1000     // GPIO12
22EA  A1 89 F8  l32r a10, 0x4038019c  | a10=0x1000 @0510

L232  Bus.write32(CLEAR,CS)
22ED  C0 20 00  memw  | Memory barrier
22F0  A9 32     s32i.n a10, a2, 12  | u32[a2+12]=a10

L233  let ok = send_spi(fb,x,y,w,h)
22F2  A8 01     l32i.n a10, a1, 0  | a10=u32[a1]
22F4  BD 03     mov.n a11, a3  | a11=a3
22F6  CD 04     mov.n a12, a4  | a12=a4
22F8  DD 05     mov.n a13, a5  | a13=a5
22FA  ED 06     mov.n a14, a6  | a14=a6
22FC  FD 07     mov.n a15, a7  | a15=a7
22FE  65 EB FF  call8 0x40381e40  | Call send_spi 21B4
2301  2D 0A     mov.n a2, a10  | a2=a10

L234  end()
2303  A5 B9 FF  call8 0x40381b28  | Call end 1E9C

L235  route_gpio()
2306  65 DF FF  call8 0x40381d88  | Call route_gpio 20FC

L236  if ok { return 1 }
2309  16 32 00  beqz a2, 0x40381f9c  | If a2==0 go 2310
230C  0C 12     movi.n a2, 1  | a2=1
230E  1D F0     retw.n  | Return

L135  priv const PERIP_RST:u32 = 0x600c0020
2310  21 2A F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
2313  A1 29 F8  l32r a10, 0x40380044  | a10=0x600C0000 @03B8

L239  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
2316  C0 20 00  memw  | Memory barrier
2319  A8 8A     l32i.n a10, a10, 32  | a10=u32[a10+32]

L136  priv const SPI2:u32 = 64
231B  4C 0B     movi.n a11, 64  | a11=64

L239  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
231D  B0 AA 20  or a10, a10, a11  | a10=a10|a11
2320  C0 20 00  memw  | Memory barrier
2323  A9 82     s32i.n a10, a2, 32  | u32[a2+32]=a10

L240  area(x,y,w,h)
2325  AD 04     mov.n a10, a4  | a10=a4
2327  BD 05     mov.n a11, a5  | a11=a5
2329  CD 06     mov.n a12, a6  | a12=a6
232B  DD 07     mov.n a13, a7  | a13=a7
232D  A5 F2 FF  call8 0x40381ee4  | Call area 2258

L242  begin(0x32,0x3c)
2330  3C 2A     movi.n a10, 50  | a10=50
2332  3C CB     movi.n a11, 60  | a11=60
2334  25 B4 FF  call8 0x40381b04  | Call begin 1E78

L243  for row in y..y+h {
2337  7A 85     add.n a8, a5, a7  | a8=a5+a7
2339  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8
233B  98 11     l32i.n a9, a1, 4  | a9=u32[a1+4]
233D  97 B5 38  bgeu a5, a9, 0x40382005  | If a5>=a9 unsigned go 2379

L244  let start = (row%16)*466+x
2340  1C 02     movi.n a2, 16  | a2=16
2342  20 25 E2  remu a2, a5, a2  | a2=a5%a2
2345  72 A1 D2  movi a7, 0x1d2  | a7=466
2348  70 22 82  mull a2, a2, a7  | a2=a2*a7
234B  4A 22     add.n a2, a2, a4  | a2=a2+a4

L245  for i in start..start+w {
234D  6A 82     add.n a8, a2, a6  | a8=a2+a6
234F  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8
2351  98 21     l32i.n a9, a1, 8  | a9=u32[a1+8]
2353  97 B2 1D  bgeu a2, a9, 0x40382000  | If a2>=a9 unsigned go 2374

L246  let word = fb[i.to_u64()].to_u32()
2356  7D 02     mov.n a7, a2  | a7=a2
2358  37 B7 24  bgeu a7, a3, 0x4038200c  | If a7>=a3 unsigned go 2380
235B  7A 77     add.n a7, a7, a7  | a7=a7+a7
235D  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
235F  7A 78     add.n a7, a8, a7  | a7=a8+a7
2361  72 17 00  l16ui a7, a7, 0  | a7=u16[a7]

L247  quad(word)
2364  AD 07     mov.n a10, a7  | a10=a7
2366  25 B0 FF  call8 0x40381af4  | Call quad 1E68

L248  quad(word >> 8)
2369  70 A8 41  srli a10, a7, 8  | a10=a7>>8
236C  A5 AF FF  call8 0x40381af4  | Call quad 1E68

L245  for i in start..start+w {
236F  1B 22     addi.n a2, a2, 1  | a2=a2+1
2371  06 F7 FF  j 0x40381fdd  | Jump 2351

L243  for row in y..y+h {
2374  1B 55     addi.n a5, a5, 1  | a5=a5+1
2376  46 F0 FF  j 0x40381fc7  | Jump 233B

L251  end()
2379  25 B2 FF  call8 0x40381b28  | Call end 1E9C

L252  1
237C  0C 12     movi.n a2, 1  | a2=1

L226  pub fn band(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> u32 needs { Bus } {
237E  1D F0     retw.n  | Return
2380  00 00 00  ill  | Trap

2383  00        Align next function to 4 bytes
```

</details>

</details>


<details>
<summary><code>2384–2703</code> &nbsp; <strong>Battery and power</strong> &nbsp; · &nbsp; 896 B · 13 functions</summary>

<details>
<summary><code>2384–23B7</code> &nbsp; <strong>configure</strong> &nbsp; · &nbsp; 52 B</summary>

[battery/battery.blood · L18](../../source/firmware/battery/src/battery.blood#L18) · 20 instructions

```
L18  fn configure(pin:u32) needs { Bus } {
2384  36 41 00  entry a1, 32  | Stack 32 B

L19  Bus.write32(0x60004074 + pin*4, 4)
2387  31 1E F8  l32r a3, 0x4038008c  | a3=0x60004074 @0400
238A  E0 42 11  slli a4, a2, 2  | a4=a2<<2
238D  4A 33     add.n a3, a3, a4  | a3=a3+a4
238F  0C 44     movi.n a4, 4  | a4=4
2391  C0 20 00  memw  | Memory barrier
2394  49 03     s32i.n a4, a3, 0  | u32[a3]=a4

L20  Bus.write32(0x60004554 + pin*4, 0x500)
2396  31 1B F8  l32r a3, 0x40380090  | a3=0x60004554 @0404
2399  E0 42 11  slli a4, a2, 2  | a4=a2<<2
239C  4A 33     add.n a3, a3, a4  | a3=a3+a4
239E  42 A5 00  movi a4, 0x500  | a4=1280
23A1  C0 20 00  memw  | Memory barrier
23A4  49 03     s32i.n a4, a3, 0  | u32[a3]=a4

L21  Bus.write32(0x60009004 + pin*4, 0x1b00)
23A6  31 18 F8  l32r a3, 0x40380094  | a3=0x60009004 @0408
23A9  E0 22 11  slli a2, a2, 2  | a2=a2<<2
23AC  2A 23     add.n a2, a3, a2  | a2=a3+a2
23AE  31 11 F8  l32r a3, 0x40380080  | a3=0x1B00 @03F4
23B1  C0 20 00  memw  | Memory barrier
23B4  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L18  fn configure(pin:u32) needs { Bus } {
23B6  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>23B8–23C3</code> &nbsp; <strong>wait_half</strong> &nbsp; · &nbsp; 12 B</summary>

[battery/battery.blood · L25](../../source/firmware/battery/src/battery.blood#L25) · 4 instructions

```
L25  fn wait_half() needs { Bus } { Bus.delay_us(5) }
23B8  36 41 00  entry a1, 32  | Stack 32 B
23BB  0C 5A     movi.n a10, 5  | a10=5
23BD  65 ED FE  call8 0x40380f20  | Call delay_us 1294
23C0  1D F0     retw.n  | Return

23C2  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>23C4–23FF</code> &nbsp; <strong>raise_clock</strong> &nbsp; · &nbsp; 60 B</summary>

[battery/battery.blood · L28](../../source/firmware/battery/src/battery.blood#L28) · 22 instructions

```
L28  fn raise_clock() -> bool needs { Bus } {
23C4  36 41 00  entry a1, 32  | Stack 32 B

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
23C7  21 09 F8  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L10  priv const SCL:u32 = 0x4000 // GPIO14
23CA  31 0C F8  l32r a3, 0x40380088  | a3=0x4000 @03FC

L29  Bus.write32(RELEASE,SCL)
23CD  C0 20 00  memw  | Memory barrier
23D0  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L30  for i in 0..250u32 {
23D2  32 A0 FA  movi a3, 250  | a3=250
23D5  0C 02     movi.n a2, 0  | a2=0
23D7  37 B2 1E  bgeu a2, a3, 0x40382085  | If a2>=a3 unsigned go 23F9

L13  priv const INPUT:u32 = 0x6000403c
23DA  41 04 F8  l32r a4, 0x40380078  | a4=0x60004000 @03EC

L31  if Bus.read32(INPUT) & SCL != 0 { return true }
23DD  C0 20 00  memw  | Memory barrier
23E0  48 F4     l32i.n a4, a4, 60  | a4=u32[a4+60]

L10  priv const SCL:u32 = 0x4000 // GPIO14
23E2  51 06 F8  l32r a5, 0x40380088  | a5=0x4000 @03FC

L31  if Bus.read32(INPUT) & SCL != 0 { return true }
23E5  50 44 10  and a4, a4, a5  | a4=a4&a5
23E8  16 34 00  beqz a4, 0x4038207b  | If a4==0 go 23EF
23EB  0C 12     movi.n a2, 1  | a2=1
23ED  1D F0     retw.n  | Return

L32  Bus.delay_us(1)
23EF  0C 1A     movi.n a10, 1  | a10=1
23F1  25 EA FE  call8 0x40380f20  | Call delay_us 1294

L30  for i in 0..250u32 {
23F4  1B 22     addi.n a2, a2, 1  | a2=a2+1
23F6  46 F7 FF  j 0x40382063  | Jump 23D7

L34  false
23F9  0C 02     movi.n a2, 0  | a2=0

L28  fn raise_clock() -> bool needs { Bus } {
23FB  1D F0     retw.n  | Return

23FD  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>2400–244F</code> &nbsp; <strong>start</strong> &nbsp; · &nbsp; 80 B</summary>

[battery/battery.blood · L37](../../source/firmware/battery/src/battery.blood#L37) · 30 instructions

```
L37  fn start() -> bool needs { Bus } {
2400  36 41 00  entry a1, 32  | Stack 32 B

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2403  21 FA F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L9  priv const SDA:u32 = 0x8000 // GPIO15
2406  31 0F F8  l32r a3, 0x403800d0  | a3=0x8000 @0444

L38  Bus.write32(RELEASE,SDA)
2409  C0 20 00  memw  | Memory barrier
240C  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L39  wait_half()
240E  A5 FA FF  call8 0x40382044  | Call wait_half 23B8

L40  if !raise_clock() { return false }
2411  25 FB FF  call8 0x40382050  | Call raise_clock 23C4
2414  56 3A 00  bnez a10, 0x403820a7  | If a10!=0 go 241B
2417  0C 02     movi.n a2, 0  | a2=0
2419  1D F0     retw.n  | Return

L41  wait_half()
241B  E5 F9 FF  call8 0x40382044  | Call wait_half 23B8

L13  priv const INPUT:u32 = 0x6000403c
241E  21 F3 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L43  if Bus.read32(INPUT) & SDA == 0 { return false }
2421  C0 20 00  memw  | Memory barrier
2424  28 F2     l32i.n a2, a2, 60  | a2=u32[a2+60]

L9  priv const SDA:u32 = 0x8000 // GPIO15
2426  31 07 F8  l32r a3, 0x403800d0  | a3=0x8000 @0444

L43  if Bus.read32(INPUT) & SDA == 0 { return false }
2429  30 22 10  and a2, a2, a3  | a2=a2&a3
242C  56 32 00  bnez a2, 0x403820bf  | If a2!=0 go 2433
242F  0C 02     movi.n a2, 0  | a2=0
2431  1D F0     retw.n  | Return

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2433  21 EE F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L9  priv const SDA:u32 = 0x8000 // GPIO15
2436  31 03 F8  l32r a3, 0x403800d0  | a3=0x8000 @0444

L44  Bus.write32(LOW,SDA)
2439  C0 20 00  memw  | Memory barrier
243C  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L45  wait_half()
243E  A5 F7 FF  call8 0x40382044  | Call wait_half 23B8

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2441  21 EA F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L10  priv const SCL:u32 = 0x4000 // GPIO14
2444  31 EE F7  l32r a3, 0x40380088  | a3=0x4000 @03FC

L46  Bus.write32(LOW,SCL)
2447  C0 20 00  memw  | Memory barrier
244A  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L47  true
244C  0C 12     movi.n a2, 1  | a2=1

L37  fn start() -> bool needs { Bus } {
244E  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2450–24A3</code> &nbsp; <strong>stop</strong> &nbsp; · &nbsp; 84 B</summary>

[battery/battery.blood · L50](../../source/firmware/battery/src/battery.blood#L50) · 30 instructions

```
L50  fn stop() -> bool needs { Bus } {
2450  36 41 00  entry a1, 32  | Stack 32 B

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2453  21 E6 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L10  priv const SCL:u32 = 0x4000 // GPIO14
2456  31 E9 F7  l32r a3, 0x40380088  | a3=0x4000 @03FC

L51  Bus.write32(LOW,SCL)
2459  C0 20 00  memw  | Memory barrier
245C  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
245E  21 E3 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L9  priv const SDA:u32 = 0x8000 // GPIO15
2461  31 F8 F7  l32r a3, 0x403800d0  | a3=0x8000 @0444

L52  Bus.write32(LOW,SDA)
2464  C0 20 00  memw  | Memory barrier
2467  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L53  wait_half()
2469  E5 F4 FF  call8 0x40382044  | Call wait_half 23B8

L54  let high = raise_clock()
246C  65 F5 FF  call8 0x40382050  | Call raise_clock 23C4
246F  2D 0A     mov.n a2, a10  | a2=a10

L55  wait_half()
2471  65 F4 FF  call8 0x40382044  | Call wait_half 23B8

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2474  31 DE F7  l32r a3, 0x40380078  | a3=0x60004000 @03EC

L9  priv const SDA:u32 = 0x8000 // GPIO15
2477  41 F3 F7  l32r a4, 0x403800d0  | a4=0x8000 @0444

L56  Bus.write32(RELEASE,SDA)
247A  C0 20 00  memw  | Memory barrier
247D  49 A3     s32i.n a4, a3, 40  | u32[a3+40]=a4

L57  wait_half()
247F  A5 F3 FF  call8 0x40382044  | Call wait_half 23B8

L58  high && (Bus.read32(INPUT) & (SDA | SCL)) == (SDA | SCL)
2482  0C 03     movi.n a3, 0  | a3=0
2484  16 52 01  beqz a2, 0x40382129  | If a2==0 go 249D

L13  priv const INPUT:u32 = 0x6000403c
2487  21 D9 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L58  high && (Bus.read32(INPUT) & (SDA | SCL)) == (SDA | SCL)
248A  C0 20 00  memw  | Memory barrier
248D  28 F2     l32i.n a2, a2, 60  | a2=u32[a2+60]
248F  41 32 F8  l32r a4, 0x403801e4  | a4=0xC000 @0558
2492  40 22 10  and a2, a2, a4  | a2=a2&a4
2495  41 30 F8  l32r a4, 0x403801e4  | a4=0xC000 @0558
2498  47 92 01  bne a2, a4, 0x40382129  | If a2!=a4 go 249D
249B  0C 13     movi.n a3, 1  | a3=1

L50  fn stop() -> bool needs { Bus } {
249D  2D 03     mov.n a2, a3  | a2=a3
249F  1D F0     retw.n  | Return

24A1  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>24A4–24EF</code> &nbsp; <strong>bit</strong> &nbsp; · &nbsp; 76 B</summary>

[battery/battery.blood · L63](../../source/firmware/battery/src/battery.blood#L63) · 28 instructions

```
L63  fn bit(high:bool) -> i32 needs { Bus } {
24A4  36 41 00  entry a1, 32  | Stack 32 B

L64  Bus.write32(if high { RELEASE } else { LOW }, SDA)
24A7  16 52 00  beqz a2, 0x4038213c  | If a2==0 go 24B0
24AA  21 2C F8  l32r a2, 0x403801e8  | a2=0x60004028 @055C
24AD  86 00 00  j 0x4038213f  | Jump 24B3
24B0  21 2C F8  l32r a2, 0x403801ec  | a2=0x60004024 @0560

L9  priv const SDA:u32 = 0x8000 // GPIO15
24B3  31 E4 F7  l32r a3, 0x403800d0  | a3=0x8000 @0444

L64  Bus.write32(if high { RELEASE } else { LOW }, SDA)
24B6  C0 20 00  memw  | Memory barrier
24B9  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L65  wait_half()
24BB  E5 EF FF  call8 0x40382044  | Call wait_half 23B8

L66  if !raise_clock() { return -1 }
24BE  65 F0 FF  call8 0x40382050  | Call raise_clock 23C4
24C1  56 3A 00  bnez a10, 0x40382154  | If a10!=0 go 24C8
24C4  7C F2     movi.n a2, -1  | a2=-1
24C6  1D F0     retw.n  | Return

L67  wait_half()
24C8  E5 EE FF  call8 0x40382044  | Call wait_half 23B8

L13  priv const INPUT:u32 = 0x6000403c
24CB  21 C8 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L68  let sampled = if Bus.read32(INPUT) & SDA == 0 { 0i32 } else { 1i32 }
24CE  C0 20 00  memw  | Memory barrier
24D1  28 F2     l32i.n a2, a2, 60  | a2=u32[a2+60]

L9  priv const SDA:u32 = 0x8000 // GPIO15
24D3  31 DC F7  l32r a3, 0x403800d0  | a3=0x8000 @0444

L68  let sampled = if Bus.read32(INPUT) & SDA == 0 { 0i32 } else { 1i32 }
24D6  30 22 10  and a2, a2, a3  | a2=a2&a3
24D9  56 42 00  bnez a2, 0x4038216d  | If a2!=0 go 24E1
24DC  0C 02     movi.n a2, 0  | a2=0
24DE  46 00 00  j 0x4038216f  | Jump 24E3
24E1  0C 12     movi.n a2, 1  | a2=1

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
24E3  31 C2 F7  l32r a3, 0x40380078  | a3=0x60004000 @03EC

L10  priv const SCL:u32 = 0x4000 // GPIO14
24E6  41 C5 F7  l32r a4, 0x40380088  | a4=0x4000 @03FC

L69  Bus.write32(LOW,SCL)
24E9  C0 20 00  memw  | Memory barrier
24EC  49 93     s32i.n a4, a3, 36  | u32[a3+36]=a4

L63  fn bit(high:bool) -> i32 needs { Bus } {
24EE  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>24F0–2543</code> &nbsp; <strong>send</strong> &nbsp; · &nbsp; 84 B</summary>

[battery/battery.blood · L74](../../source/firmware/battery/src/battery.blood#L74) · 34 instructions

```
L74  fn send(byte:u32) -> bool needs { Bus } {
24F0  36 41 00  entry a1, 32  | Stack 32 B
24F3  4D 02     mov.n a4, a2  | a4=a2

L75  for i in 0..8u32 {
24F5  0C 85     movi.n a5, 8  | a5=8
24F7  0C 02     movi.n a2, 0  | a2=0
24F9  57 B2 39  bgeu a2, a5, 0x403821c2  | If a2>=a5 unsigned go 2536

L76  let high = byte & (128 >> i) != 0
24FC  32 A0 80  movi a3, 128  | a3=128
24FF  00 02 40  ssr a2  | Set right shift to a2&31
2502  30 30 91  srl a3, a3  | a3=a3>>shift
2505  30 34 10  and a3, a4, a3  | a3=a4&a3
2508  56 43 00  bnez a3, 0x4038219c  | If a3!=0 go 2510
250B  0C 03     movi.n a3, 0  | a3=0
250D  46 00 00  j 0x4038219e  | Jump 2512
2510  0C 13     movi.n a3, 1  | a3=1

L77  let value = bit(high)
2512  AD 03     mov.n a10, a3  | a10=a3
2514  E5 F8 FF  call8 0x40382130  | Call bit 24A4
2517  6D 0A     mov.n a6, a10  | a6=a10

L78  if value < 0 || ((value == 1) != high) { return false }
2519  0C 07     movi.n a7, 0  | a7=0
251B  77 26 0E  blt a6, a7, 0x403821b9  | If a6<a7 signed go 252D
251E  0C 17     movi.n a7, 1  | a7=1
2520  77 16 04  beq a6, a7, 0x403821b4  | If a6==a7 go 2528
2523  0C 06     movi.n a6, 0  | a6=0
2525  46 00 00  j 0x403821b6  | Jump 252A
2528  0C 16     movi.n a6, 1  | a6=1
252A  37 16 03  beq a6, a3, 0x403821bd  | If a6==a3 go 2531
252D  0C 02     movi.n a2, 0  | a2=0
252F  1D F0     retw.n  | Return

L75  for i in 0..8u32 {
2531  1B 22     addi.n a2, a2, 1  | a2=a2+1
2533  86 F0 FF  j 0x40382185  | Jump 24F9

L80  bit(true) == 0
2536  0C 1A     movi.n a10, 1  | a10=1
2538  A5 F6 FF  call8 0x40382130  | Call bit 24A4
253B  0C 02     movi.n a2, 0  | a2=0
253D  56 1A 00  bnez a10, 0x403821ce  | If a10!=0 go 2542
2540  0C 12     movi.n a2, 1  | a2=1

L74  fn send(byte:u32) -> bool needs { Bus } {
2542  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2544–257B</code> &nbsp; <strong>receive</strong> &nbsp; · &nbsp; 56 B</summary>

[battery/battery.blood · L84](../../source/firmware/battery/src/battery.blood#L84) · 23 instructions

```
L84  fn receive() -> i32 needs { Bus } {
2544  36 41 00  entry a1, 32  | Stack 32 B

L85  let value = 0i32
2547  0C 02     movi.n a2, 0  | a2=0

L86  for i in 0..8u32 {
2549  0C 84     movi.n a4, 8  | a4=8
254B  0C 03     movi.n a3, 0  | a3=0
254D  47 B3 19  bgeu a3, a4, 0x403821f6  | If a3>=a4 unsigned go 256A

L87  let next = bit(true)
2550  0C 1A     movi.n a10, 1  | a10=1
2552  25 F5 FF  call8 0x40382130  | Call bit 24A4
2555  5D 0A     mov.n a5, a10  | a5=a10

L88  if next < 0 { return -1 }
2557  0C 06     movi.n a6, 0  | a6=0
2559  67 A5 03  bge a5, a6, 0x403821ec  | If a5>=a6 signed go 2560
255C  7C F2     movi.n a2, -1  | a2=-1
255E  1D F0     retw.n  | Return

L89  value = value*2 + next
2560  F0 22 11  slli a2, a2, 1  | a2=a2<<1
2563  5A 22     add.n a2, a2, a5  | a2=a2+a5

L86  for i in 0..8u32 {
2565  1B 33     addi.n a3, a3, 1  | a3=a3+1
2567  86 F8 FF  j 0x403821d9  | Jump 254D

L92  if bit(true) != 1 { return -1 }
256A  0C 1A     movi.n a10, 1  | a10=1
256C  65 F3 FF  call8 0x40382130  | Call bit 24A4
256F  0C 13     movi.n a3, 1  | a3=1
2571  37 1A 03  beq a10, a3, 0x40382204  | If a10==a3 go 2578
2574  7C F2     movi.n a2, -1  | a2=-1
2576  1D F0     retw.n  | Return

L84  fn receive() -> i32 needs { Bus } {
2578  1D F0     retw.n  | Return

257A  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>257C–25DF</code> &nbsp; <strong>transaction</strong> &nbsp; · &nbsp; 100 B</summary>

[battery/battery.blood · L97](../../source/firmware/battery/src/battery.blood#L97) · 38 instructions

```
L97  fn transaction(address:u32, reg:u32, data:i32) -> i32 needs { Bus } {
257C  36 41 00  entry a1, 32  | Stack 32 B
257F  5D 03     mov.n a5, a3  | a5=a3
2581  3D 02     mov.n a3, a2  | a3=a2

L98  if !start() {
2583  E5 E7 FF  call8 0x4038208c  | Call start 2400
2586  56 EA 00  bnez a10, 0x40382224  | If a10!=0 go 2598

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2589  21 98 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L99  Bus.write32(RELEASE,SCL | SDA)
258C  31 F3 F7  l32r a3, 0x403801e4  | a3=0xC000 @0558
258F  C0 20 00  memw  | Memory barrier
2592  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L100  return -1
2594  7C F2     movi.n a2, -1  | a2=-1
2596  1D F0     retw.n  | Return

L102  let result = -1i32
2598  7C F2     movi.n a2, -1  | a2=-1

L103  if send(address*2) && send(reg) {
259A  F0 A3 11  slli a10, a3, 1  | a10=a3<<1
259D  25 F5 FF  call8 0x4038217c  | Call send 24F0
25A0  16 FA 02  beqz a10, 0x4038225f  | If a10==0 go 25D3
25A3  AD 05     mov.n a10, a5  | a10=a5
25A5  A5 F4 FF  call8 0x4038217c  | Call send 24F0
25A8  16 7A 02  beqz a10, 0x4038225f  | If a10==0 go 25D3

L104  if data >= 0 {
25AB  0C 05     movi.n a5, 0  | a5=0
25AD  57 24 0C  blt a4, a5, 0x40382249  | If a4<a5 signed go 25BD

L105  if send(data.to_u32()) { result = 0 }
25B0  AD 04     mov.n a10, a4  | a10=a4
25B2  E5 F3 FF  call8 0x4038217c  | Call send 24F0
25B5  16 1A 00  beqz a10, 0x40382246  | If a10==0 go 25BA
25B8  0C 02     movi.n a2, 0  | a2=0

L104  if data >= 0 {
25BA  46 05 00  j 0x4038225f  | Jump 25D3

L106  } else if start() && send(address*2+1) {
25BD  25 E4 FF  call8 0x4038208c  | Call start 2400
25C0  16 FA 00  beqz a10, 0x4038225f  | If a10==0 go 25D3
25C3  F0 33 11  slli a3, a3, 1  | a3=a3<<1
25C6  1B A3     addi.n a10, a3, 1  | a10=a3+1
25C8  65 F2 FF  call8 0x4038217c  | Call send 24F0
25CB  16 4A 00  beqz a10, 0x4038225f  | If a10==0 go 25D3

L107  result = receive()
25CE  65 F7 FF  call8 0x403821d0  | Call receive 2544
25D1  2D 0A     mov.n a2, a10  | a2=a10

L110  if !stop() { return -1 }
25D3  E5 E7 FF  call8 0x403820dc  | Call stop 2450
25D6  56 3A 00  bnez a10, 0x40382269  | If a10!=0 go 25DD
25D9  7C F2     movi.n a2, -1  | a2=-1
25DB  1D F0     retw.n  | Return

L97  fn transaction(address:u32, reg:u32, data:i32) -> i32 needs { Bus } {
25DD  1D F0     retw.n  | Return

25DF  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>25E0–25EF</code> &nbsp; <strong>read</strong> &nbsp; · &nbsp; 16 B</summary>

[battery/battery.blood · L114](../../source/firmware/battery/src/battery.blood#L114) · 7 instructions

```
L114  fn read(address:u32, reg:u32) -> i32 needs { Bus } {
25E0  36 41 00  entry a1, 32  | Stack 32 B

L115  transaction(address,reg,-1)
25E3  7C FC     movi.n a12, -1  | a12=-1
25E5  AD 02     mov.n a10, a2  | a10=a2
25E7  BD 03     mov.n a11, a3  | a11=a3
25E9  25 F9 FF  call8 0x40382208  | Call transaction 257C
25EC  2D 0A     mov.n a2, a10  | a2=a10

L114  fn read(address:u32, reg:u32) -> i32 needs { Bus } {
25EE  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>25F0–268F</code> &nbsp; <strong>battery_init</strong> &nbsp; · &nbsp; 160 B</summary>

[battery/battery.blood · L121](../../source/firmware/battery/src/battery.blood#L121) · 63 instructions

```
L121  pub fn battery_init() needs { Bus } {
25F0  36 41 00  entry a1, 32  | Stack 32 B

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
25F3  21 7E F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L122  Bus.write32(RELEASE,SCL | SDA)
25F6  31 D8 F7  l32r a3, 0x403801e4  | a3=0xC000 @0558
25F9  C0 20 00  memw  | Memory barrier
25FC  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L123  Bus.write32(0x6000400c,SCL | SDA)
25FE  21 7B F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC
2601  31 D5 F7  l32r a3, 0x403801e4  | a3=0xC000 @0558
2604  C0 20 00  memw  | Memory barrier
2607  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L124  configure(15)
2609  0C FA     movi.n a10, 15  | a10=15
260B  A5 D7 FF  call8 0x40382010  | Call configure 2384

L125  configure(14)
260E  0C EA     movi.n a10, 14  | a10=14
2610  25 D7 FF  call8 0x40382010  | Call configure 2384

L126  if read(0x6b,0) == 5 {
2613  A2 A0 6B  movi a10, 107  | a10=107
2616  0C 0B     movi.n a11, 0  | a11=0
2618  65 FC FF  call8 0x4038226c  | Call read 25E0
261B  0C 52     movi.n a2, 5  | a2=5
261D  27 9A 38  bne a10, a2, 0x403822e5  | If a10!=a2 go 2659

L127  let r8 = read(0x6b,8)
2620  A2 A0 6B  movi a10, 107  | a10=107
2623  0C 8B     movi.n a11, 8  | a11=8
2625  A5 FB FF  call8 0x4038226c  | Call read 25E0
2628  2D 0A     mov.n a2, a10  | a2=a10

L128  if r8 >= 0 { let _ = transaction(0x6b,8,r8 & 252) }
262A  0C 03     movi.n a3, 0  | a3=0
262C  37 22 0D  blt a2, a3, 0x403822c9  | If a2<a3 signed go 263D
262F  A2 A0 6B  movi a10, 107  | a10=107
2632  0C 8B     movi.n a11, 8  | a11=8
2634  32 A0 FC  movi a3, 252  | a3=252
2637  30 C2 10  and a12, a2, a3  | a12=a2&a3
263A  25 F4 FF  call8 0x40382208  | Call transaction 257C

L129  let r2 = read(0x6b,2)
263D  A2 A0 6B  movi a10, 107  | a10=107
2640  0C 2B     movi.n a11, 2  | a11=2
2642  E5 F9 FF  call8 0x4038226c  | Call read 25E0
2645  2D 0A     mov.n a2, a10  | a2=a10

L130  if r2 >= 0 { let _ = transaction(0x6b,2,r2 | 2) }
2647  0C 03     movi.n a3, 0  | a3=0
2649  37 22 0C  blt a2, a3, 0x403822e5  | If a2<a3 signed go 2659
264C  A2 A0 6B  movi a10, 107  | a10=107
264F  0C 2B     movi.n a11, 2  | a11=2
2651  0C 23     movi.n a3, 2  | a3=2
2653  30 C2 20  or a12, a2, a3  | a12=a2|a3
2656  65 F2 FF  call8 0x40382208  | Call transaction 257C

L132  if read(0x40,1) >= 0 {
2659  4C 0A     movi.n a10, 64  | a10=64
265B  0C 1B     movi.n a11, 1  | a11=1
265D  25 F8 FF  call8 0x4038226c  | Call read 25E0
2660  0C 02     movi.n a2, 0  | a2=0
2662  27 2A 28  blt a10, a2, 0x4038231a  | If a10<a2 signed go 268E

L133  for r in 0x47u32..0x4du32 { let _ = transaction(0x40,r,255) }
2665  4C D3     movi.n a3, 77  | a3=77
2667  4C 72     movi.n a2, 71  | a2=71
2669  37 B2 0E  bgeu a2, a3, 0x40382307  | If a2>=a3 unsigned go 267B
266C  4C 0A     movi.n a10, 64  | a10=64
266E  C2 A0 FF  movi a12, 255  | a12=255
2671  BD 02     mov.n a11, a2  | a11=a2
2673  A5 F0 FF  call8 0x40382208  | Call transaction 257C
2676  1B 22     addi.n a2, a2, 1  | a2=a2+1
2678  46 FB FF  j 0x403822f5  | Jump 2669

L134  let _ = transaction(0x40,1,127)
267B  4C 0A     movi.n a10, 64  | a10=64
267D  0C 1B     movi.n a11, 1  | a11=1
267F  C2 A0 7F  movi a12, 127  | a12=127
2682  A5 EF FF  call8 0x40382208  | Call transaction 257C

L135  let _ = transaction(0x40,6,7)
2685  4C 0A     movi.n a10, 64  | a10=64
2687  0C 6B     movi.n a11, 6  | a11=6
2689  0C 7C     movi.n a12, 7  | a12=7
268B  25 EF FF  call8 0x40382208  | Call transaction 257C

L121  pub fn battery_init() needs { Bus } {
268E  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2690–26B3</code> &nbsp; <strong>battery_only</strong> &nbsp; · &nbsp; 36 B</summary>

[battery/battery.blood · L140](../../source/firmware/battery/src/battery.blood#L140) · 15 instructions

```
L140  pub fn battery_only() -> i32 needs { Bus } {
2690  36 41 00  entry a1, 32  | Stack 32 B

L14  priv const PMIC:u32 = 0x34
2693  3C 4A     movi.n a10, 52  | a10=52

L141  let value = read(PMIC,0)
2695  0C 0B     movi.n a11, 0  | a11=0
2697  A5 F4 FF  call8 0x4038226c  | Call read 25E0
269A  2D 0A     mov.n a2, a10  | a2=a10

L142  if value >= 0 && (value & 40) == 8 { 1 } else { 0 }
269C  0C 03     movi.n a3, 0  | a3=0
269E  37 22 0E  blt a2, a3, 0x4038233c  | If a2<a3 signed go 26B0
26A1  2C 83     movi.n a3, 40  | a3=40
26A3  30 22 10  and a2, a2, a3  | a2=a2&a3
26A6  0C 83     movi.n a3, 8  | a3=8
26A8  37 92 04  bne a2, a3, 0x4038233c  | If a2!=a3 go 26B0
26AB  0C 12     movi.n a2, 1  | a2=1
26AD  46 00 00  j 0x4038233e  | Jump 26B2
26B0  0C 02     movi.n a2, 0  | a2=0

L140  pub fn battery_only() -> i32 needs { Bus } {
26B2  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>26B4–2703</code> &nbsp; <strong>battery_percent</strong> &nbsp; · &nbsp; 80 B</summary>

[battery/battery.blood · L146](../../source/firmware/battery/src/battery.blood#L146) · 32 instructions

```
L146  pub fn battery_percent() -> i32 needs { Bus } {
26B4  36 41 00  entry a1, 32  | Stack 32 B

L14  priv const PMIC:u32 = 0x34
26B7  3C 4A     movi.n a10, 52  | a10=52

L147  let status = read(PMIC,0)
26B9  0C 0B     movi.n a11, 0  | a11=0
26BB  65 F2 FF  call8 0x4038226c  | Call read 25E0
26BE  2D 0A     mov.n a2, a10  | a2=a10

L148  if status < 0 || (status & 8) == 0 { return -1 }
26C0  0C 03     movi.n a3, 0  | a3=0
26C2  37 22 07  blt a2, a3, 0x40382359  | If a2<a3 signed go 26CD
26C5  0C 83     movi.n a3, 8  | a3=8
26C7  30 22 10  and a2, a2, a3  | a2=a2&a3
26CA  56 32 00  bnez a2, 0x4038235d  | If a2!=0 go 26D1
26CD  7C F2     movi.n a2, -1  | a2=-1
26CF  1D F0     retw.n  | Return

L14  priv const PMIC:u32 = 0x34
26D1  3C 4A     movi.n a10, 52  | a10=52

L149  let gauge = read(PMIC,0x18)
26D3  1C 8B     movi.n a11, 24  | a11=24
26D5  A5 F0 FF  call8 0x4038226c  | Call read 25E0
26D8  2D 0A     mov.n a2, a10  | a2=a10

L150  if gauge < 0 || (gauge & 8) == 0 { return -1 }
26DA  0C 03     movi.n a3, 0  | a3=0
26DC  37 22 07  blt a2, a3, 0x40382373  | If a2<a3 signed go 26E7
26DF  0C 83     movi.n a3, 8  | a3=8
26E1  30 22 10  and a2, a2, a3  | a2=a2&a3
26E4  56 32 00  bnez a2, 0x40382377  | If a2!=0 go 26EB
26E7  7C F2     movi.n a2, -1  | a2=-1
26E9  1D F0     retw.n  | Return

L14  priv const PMIC:u32 = 0x34
26EB  3C 4A     movi.n a10, 52  | a10=52

L151  let percent = read(PMIC,0xa4)
26ED  B2 A0 A4  movi a11, 164  | a11=164
26F0  E5 EE FF  call8 0x4038226c  | Call read 25E0
26F3  2D 0A     mov.n a2, a10  | a2=a10

L152  if percent > 100 { -1 } else { percent }
26F5  32 A0 64  movi a3, 100  | a3=100
26F8  27 A3 04  bge a3, a2, 0x4038238c  | If a3>=a2 signed go 2700
26FB  7C F2     movi.n a2, -1  | a2=-1
26FD  C6 FF FF  j 0x4038238c  | Jump 2700

L146  pub fn battery_percent() -> i32 needs { Bus } {
2700  1D F0     retw.n  | Return

2702  00 00     Align next function to 4 bytes
```

</details>

</details>

← [Buttons, timing and the watch face](03-stopwatch.md) · [Key](README.md#reading-a-row) · [Font rasterizer and image trailer](05-rasterizer.md) →

[Back to the explorer](../../README.md#firmware-explorer) · [Back to the watch](../../README.md#stopwatch-in-blood)
