# AMOLED driver

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x1D8C` through `0x2383`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[panel/src/hardware.blood](../../source/firmware/panel/src/hardware.blood) · [native/src/layout.blood](../../native/src/layout.blood) · [panel/src/panel.blood](../../source/firmware/panel/src/panel.blood)

## panel_init

[panel/src/hardware.blood · line 10](../../source/firmware/panel/src/hardware.blood#L10) · 8 instruction bytes · 0 alignment bytes

```text

panel/src/hardware.blood  ·  L10   pub fn panel_init() needs { Bus } { initialize() }
1D8C  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
1D8F  25 14 00     call8 0x40381b5c            Call panel__initialize using an eight-register window shift.  [target 0x1ED0]
1D92  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel_show

[panel/src/hardware.blood · line 13](../../source/firmware/panel/src/hardware.blood#L13) · 8 instruction bytes · 0 alignment bytes

```text

panel/src/hardware.blood  ·  L13   pub fn panel_show() needs { Bus } { show() }
1D94  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
1D97  25 21 00     call8 0x40381c34            Call panel__show using an eight-register window shift.  [target 0x1FA8]
1D9A  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel_hide

[panel/src/hardware.blood · line 16](../../source/firmware/panel/src/hardware.blood#L16) · 8 instruction bytes · 0 alignment bytes

```text

panel/src/hardware.blood  ·  L16   pub fn panel_hide() needs { Bus } { hide() }
1D9C  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
1D9F  E5 21 00     call8 0x40381c48            Call panel__hide using an eight-register window shift.  [target 0x1FBC]
1DA2  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel_band

[panel/src/hardware.blood · line 23](../../source/firmware/panel/src/hardware.blood#L23) · 22 instruction bytes · 2 alignment bytes

```text

panel/src/hardware.blood  ·  L23   pub fn panel_band(fb:[u16], rect:Band) -> u32 needs { Bus } {
1DA4  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/hardware.blood  ·  L24   band(fb,rect.x,rect.y,rect.w,rect.h)
1DA7  C8 04        l32i.n a12, a4, 0           Load 32 bits from a4 into a12.
1DA9  D8 14        l32i.n a13, a4, 4           Load 32 bits from a4 + 4 into a13.
1DAB  E8 24        l32i.n a14, a4, 8           Load 32 bits from a4 + 8 into a14.
1DAD  F8 34        l32i.n a15, a4, 12          Load 32 bits from a4 + 12 into a15.
1DAF  AD 02        mov.n a10, a2               Copy a2 to a10.
1DB1  BD 03        mov.n a11, a3               Copy a3 to a11.
1DB3  65 4C 00     call8 0x40381f04            Call panel__band using an eight-register window shift.  [target 0x2278]
1DB6  2D 0A        mov.n a2, a10               Copy a10 to a2.

panel/src/hardware.blood  ·  L23   pub fn panel_band(fb:[u16], rect:Band) -> u32 needs { Bus } {
1DB8  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1DBA  00           Function alignment          Zero padding for four-byte function alignment.
1DBB  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__prepare

[panel/src/panel.blood · line 19](../../source/firmware/panel/src/panel.blood#L19) · 52 instruction bytes · 0 alignment bytes

```text

panel/src/panel.blood  ·  L19   fn prepare(pin:u32) needs { Bus } {
1DBC  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L11   priv const PIN:u32 = 0x60004074
1DBF  31 90 F9     l32r a3, 0x4038008c         Load the 32-bit constant 0x60004074 into a3.  [constant at 0x0400]

panel/src/panel.blood  ·  L21   Bus.write32(PIN + pin*4, 0)
1DC2  E0 42 11     slli a4, a2, 2              Shift a2 left by 2 bits into a4, filling with zeros.
1DC5  4A 33        add.n a3, a3, a4            Add a3 and a4 into a3.
1DC7  0C 04        movi.n a4, 0                Set a4 to 0.
1DC9  C0 20 00     memw                        Order earlier memory accesses before later ones.
1DCC  49 03        s32i.n a4, a3, 0            Store the 32 bits of a4 at a3.

panel/src/panel.blood  ·  L12   priv const OUT_SEL:u32 = 0x60004554
1DCE  31 8D F9     l32r a3, 0x40380090         Load the 32-bit constant 0x60004554 into a3.  [constant at 0x0404]

panel/src/panel.blood  ·  L22   Bus.write32(OUT_SEL + pin*4, 0x500)
1DD1  E0 42 11     slli a4, a2, 2              Shift a2 left by 2 bits into a4, filling with zeros.
1DD4  4A 33        add.n a3, a3, a4            Add a3 and a4 into a3.
1DD6  42 A5 00     movi a4, 0x500              Set a4 to 1280.
1DD9  C0 20 00     memw                        Order earlier memory accesses before later ones.
1DDC  49 03        s32i.n a4, a3, 0            Store the 32 bits of a4 at a3.

panel/src/panel.blood  ·  L13   priv const IO_MUX:u32 = 0x60009004
1DDE  31 8A F9     l32r a3, 0x40380094         Load the 32-bit constant 0x60009004 into a3.  [constant at 0x0408]

panel/src/panel.blood  ·  L23   Bus.write32(IO_MUX + pin*4, 0x1800)
1DE1  E0 22 11     slli a2, a2, 2              Shift a2 left by 2 bits into a2, filling with zeros.
1DE4  2A 23        add.n a2, a3, a2            Add a3 and a2 into a2.
1DE6  31 89 F9     l32r a3, 0x40380098         Load the 32-bit constant 0x00001800 into a3.  [constant at 0x040C]
1DE9  C0 20 00     memw                        Order earlier memory accesses before later ones.
1DEC  39 02        s32i.n a3, a2, 0            Store the 32 bits of a3 at a2.

panel/src/panel.blood  ·  L19   fn prepare(pin:u32) needs { Bus } {
1DEE  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel__pulse

[panel/src/panel.blood · line 27](../../source/firmware/panel/src/panel.blood#L27) · 25 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L27   fn pulse() needs { Bus } {
1DF0  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L7   priv const SET1:u32 = 0x60004014
1DF3  21 7E F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L17   priv const SCK:u32 = 64        // GPIO38 in bank 1
1DF6  4C 03        movi.n a3, 64               Set a3 to 64.

panel/src/panel.blood  ·  L29   Bus.write32(SET1,SCK)
1DF8  C0 20 00     memw                        Order earlier memory accesses before later ones.
1DFB  39 52        s32i.n a3, a2, 20           Store the 32 bits of a3 at a2 + 20.

panel/src/panel.blood  ·  L8   priv const CLEAR1:u32 = 0x60004018
1DFD  21 7B F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L17   priv const SCK:u32 = 64        // GPIO38 in bank 1
1E00  4C 03        movi.n a3, 64               Set a3 to 64.

panel/src/panel.blood  ·  L30   Bus.write32(CLEAR1,SCK)
1E02  C0 20 00     memw                        Order earlier memory accesses before later ones.
1E05  39 62        s32i.n a3, a2, 24           Store the 32 bits of a3 at a2 + 24.

panel/src/panel.blood  ·  L27   fn pulse() needs { Bus } {
1E07  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1E09  00           Function alignment          Zero padding for four-byte function alignment.
1E0A  00           Function alignment          Zero padding for four-byte function alignment.
1E0B  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__serial

[panel/src/panel.blood · line 34](../../source/firmware/panel/src/panel.blood#L34) · 53 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L34   fn serial(byte:u32) needs { Bus } {
1E0C  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
1E0F  3D 02        mov.n a3, a2                Copy a2 to a3.

panel/src/panel.blood  ·  L35   for bit in 0..8u32 {
1E11  0C 84        movi.n a4, 8                Set a4 to 8.
1E13  0C 02        movi.n a2, 0                Set a2 to 0.
1E15  47 B2 26     bgeu a2, a4, 0x40381acb     Jump to 0x40381acb if a2 is at least a4 (unsigned).  [target 0x1E3F]

panel/src/panel.blood  ·  L36   Bus.write32(if (byte & (128 >> bit)) != 0 { SET } else { CLEAR },16)
1E18  52 A0 80     movi a5, 128                Set a5 to 128.
1E1B  00 02 40     ssr a2                      Set the right shift amount from the low five bits of a2.
1E1E  50 50 91     srl a5, a5                  Shift a5 right by the prepared shift amount into a5, filling with zeros.
1E21  50 53 10     and a5, a3, a5              Set a5 to the bitwise AND of a3 and a5.
1E24  16 55 00     beqz a5, 0x40381ab9         Jump to 0x40381ab9 if a5 is zero.  [target 0x1E2D]
1E27  51 B8 F9     l32r a5, 0x40380194         Load the 32-bit constant 0x60004008 into a5.  [constant at 0x0508]
1E2A  86 00 00     j 0x40381abc                Jump to 0x40381abc.  [target 0x1E30]
1E2D  51 B7 F9     l32r a5, 0x40380198         Load the 32-bit constant 0x6000400c into a5.  [constant at 0x050C]
1E30  1C 06        movi.n a6, 16               Set a6 to 16.
1E32  C0 20 00     memw                        Order earlier memory accesses before later ones.
1E35  69 05        s32i.n a6, a5, 0            Store the 32 bits of a6 at a5.

panel/src/panel.blood  ·  L37   pulse()
1E37  A5 FB FF     call8 0x40381a7c            Call panel__pulse using an eight-register window shift.  [target 0x1DF0]

panel/src/panel.blood  ·  L35   for bit in 0..8u32 {
1E3A  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
1E3C  46 F5 FF     j 0x40381aa1                Jump to 0x40381aa1.  [target 0x1E15]

panel/src/panel.blood  ·  L34   fn serial(byte:u32) needs { Bus } {
1E3F  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1E41  00           Function alignment          Zero padding for four-byte function alignment.
1E42  00           Function alignment          Zero padding for four-byte function alignment.
1E43  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__nibble

[panel/src/panel.blood · line 42](../../source/firmware/panel/src/panel.blood#L42) · 36 instruction bytes · 0 alignment bytes

```text

panel/src/panel.blood  ·  L42   fn nibble(value:u32) needs { Bus } {
1E44  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L44   let high = (value & 15) << 4
1E47  20 20 34     extui a2, a2, 0, 4          Extract bits 0 through 3 of a2 into a2 and zero-fill the high bits.
1E4A  C0 22 11     slli a2, a2, 4              Shift a2 left by 4 bits into a2, filling with zeros.

panel/src/panel.blood  ·  L6   priv const CLEAR:u32 = 0x6000400c
1E4D  31 67 F9     l32r a3, 0x40380078         Load the 32-bit constant 0x60004000 into a3.  [constant at 0x03EC]

panel/src/panel.blood  ·  L16   priv const DATA:u32 = 0xf0     // GPIO4 through GPIO7
1E50  42 A0 F0     movi a4, 240                Set a4 to 240.

panel/src/panel.blood  ·  L45   Bus.write32(CLEAR, DATA ^ high)
1E53  20 44 30     xor a4, a4, a2              Set a4 to the bitwise XOR of a4 and a2.
1E56  C0 20 00     memw                        Order earlier memory accesses before later ones.
1E59  49 33        s32i.n a4, a3, 12           Store the 32 bits of a4 at a3 + 12.

panel/src/panel.blood  ·  L5   priv const SET:u32 = 0x60004008
1E5B  31 64 F9     l32r a3, 0x40380078         Load the 32-bit constant 0x60004000 into a3.  [constant at 0x03EC]

panel/src/panel.blood  ·  L46   Bus.write32(SET, high)
1E5E  C0 20 00     memw                        Order earlier memory accesses before later ones.
1E61  29 23        s32i.n a2, a3, 8            Store the 32 bits of a2 at a3 + 8.

panel/src/panel.blood  ·  L47   pulse()
1E63  E5 F8 FF     call8 0x40381a7c            Call panel__pulse using an eight-register window shift.  [target 0x1DF0]

panel/src/panel.blood  ·  L42   fn nibble(value:u32) needs { Bus } {
1E66  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel__quad

[panel/src/panel.blood · line 51](../../source/firmware/panel/src/panel.blood#L51) · 16 instruction bytes · 0 alignment bytes

```text

panel/src/panel.blood  ·  L51   fn quad(byte:u32) needs { Bus } {
1E68  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L52   nibble(byte >> 4)
1E6B  20 A4 41     srli a10, a2, 4             Shift a2 right by 4 bits into a10, filling with zeros.
1E6E  65 FD FF     call8 0x40381ad0            Call panel__nibble using an eight-register window shift.  [target 0x1E44]

panel/src/panel.blood  ·  L53   nibble(byte)
1E71  AD 02        mov.n a10, a2               Copy a2 to a10.
1E73  25 FD FF     call8 0x40381ad0            Call panel__nibble using an eight-register window shift.  [target 0x1E44]

panel/src/panel.blood  ·  L51   fn quad(byte:u32) needs { Bus } {
1E76  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel__begin

[panel/src/panel.blood · line 59](../../source/firmware/panel/src/panel.blood#L59) · 36 instruction bytes · 0 alignment bytes

```text

panel/src/panel.blood  ·  L59   fn begin(command:u32, reg:u32) needs { Bus } {
1E78  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L6   priv const CLEAR:u32 = 0x6000400c
1E7B  41 5C F9     l32r a4, 0x40380078         Load the 32-bit constant 0x60004000 into a4.  [constant at 0x03EC]

panel/src/panel.blood  ·  L15   priv const CS:u32 = 0x1000     // GPIO12
1E7E  51 A4 F9     l32r a5, 0x4038019c         Load the 32-bit constant 0x00001000 into a5.  [constant at 0x0510]

panel/src/panel.blood  ·  L60   Bus.write32(CLEAR,CS)
1E81  C0 20 00     memw                        Order earlier memory accesses before later ones.
1E84  59 34        s32i.n a5, a4, 12           Store the 32 bits of a5 at a4 + 12.

panel/src/panel.blood  ·  L61   serial(command)
1E86  AD 02        mov.n a10, a2               Copy a2 to a10.
1E88  25 F8 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L62   serial(0)
1E8B  0C 0A        movi.n a10, 0               Set a10 to 0.
1E8D  E5 F7 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L63   serial(reg)
1E90  AD 03        mov.n a10, a3               Copy a3 to a10.
1E92  A5 F7 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L64   serial(0)
1E95  0C 0A        movi.n a10, 0               Set a10 to 0.
1E97  65 F7 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L59   fn begin(command:u32, reg:u32) needs { Bus } {
1E9A  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel__end

[panel/src/panel.blood · line 67](../../source/firmware/panel/src/panel.blood#L67) · 16 instruction bytes · 0 alignment bytes

```text

panel/src/panel.blood  ·  L67   fn end() needs { Bus } { Bus.write32(SET,CS) }
1E9C  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L5   priv const SET:u32 = 0x60004008
1E9F  21 53 F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L15   priv const CS:u32 = 0x1000     // GPIO12
1EA2  31 9B F9     l32r a3, 0x4038019c         Load the 32-bit constant 0x00001000 into a3.  [constant at 0x0510]

panel/src/panel.blood  ·  L67   fn end() needs { Bus } { Bus.write32(SET,CS) }
1EA5  C0 20 00     memw                        Order earlier memory accesses before later ones.
1EA8  39 22        s32i.n a3, a2, 8            Store the 32 bits of a3 at a2 + 8.
1EAA  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel__command

[panel/src/panel.blood · line 69](../../source/firmware/panel/src/panel.blood#L69) · 15 instruction bytes · 1 alignment bytes

```text

panel/src/panel.blood  ·  L69   fn command(reg:u32) needs { Bus } {
1EAC  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L70   begin(2,reg)
1EAF  0C 2A        movi.n a10, 2               Set a10 to 2.
1EB1  BD 02        mov.n a11, a2               Copy a2 to a11.
1EB3  65 FC FF     call8 0x40381b04            Call panel__begin using an eight-register window shift.  [target 0x1E78]

panel/src/panel.blood  ·  L71   end()
1EB6  65 FE FF     call8 0x40381b28            Call panel__end using an eight-register window shift.  [target 0x1E9C]

panel/src/panel.blood  ·  L69   fn command(reg:u32) needs { Bus } {
1EB9  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1EBB  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__setting

[panel/src/panel.blood · line 75](../../source/firmware/panel/src/panel.blood#L75) · 20 instruction bytes · 0 alignment bytes

```text

panel/src/panel.blood  ·  L75   fn setting(reg:u32, value:u32) needs { Bus } {
1EBC  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L76   begin(2,reg)
1EBF  0C 2A        movi.n a10, 2               Set a10 to 2.
1EC1  BD 02        mov.n a11, a2               Copy a2 to a11.
1EC3  65 FB FF     call8 0x40381b04            Call panel__begin using an eight-register window shift.  [target 0x1E78]

panel/src/panel.blood  ·  L77   serial(value)
1EC6  AD 03        mov.n a10, a3               Copy a3 to a10.
1EC8  25 F4 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L78   end()
1ECB  25 FD FF     call8 0x40381b28            Call panel__end using an eight-register window shift.  [target 0x1E9C]

panel/src/panel.blood  ·  L75   fn setting(reg:u32, value:u32) needs { Bus } {
1ECE  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel__initialize

[panel/src/panel.blood · line 81](../../source/firmware/panel/src/panel.blood#L81) · 213 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L81   pub fn initialize() needs { Bus } {
1ED0  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L5   priv const SET:u32 = 0x60004008
1ED3  21 46 F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L84   Bus.write32(SET,CS|RESET)
1ED6  31 8F F9     l32r a3, 0x403801a0         Load the 32-bit constant 0x00001002 into a3.  [constant at 0x0514]
1ED9  C0 20 00     memw                        Order earlier memory accesses before later ones.
1EDC  39 22        s32i.n a3, a2, 8            Store the 32 bits of a3 at a2 + 8.

panel/src/panel.blood  ·  L6   priv const CLEAR:u32 = 0x6000400c
1EDE  21 43 F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L16   priv const DATA:u32 = 0xf0     // GPIO4 through GPIO7
1EE1  32 A0 F0     movi a3, 240                Set a3 to 240.

panel/src/panel.blood  ·  L85   Bus.write32(CLEAR,DATA)
1EE4  C0 20 00     memw                        Order earlier memory accesses before later ones.
1EE7  39 32        s32i.n a3, a2, 12           Store the 32 bits of a3 at a2 + 12.

panel/src/panel.blood  ·  L8   priv const CLEAR1:u32 = 0x60004018
1EE9  21 40 F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L17   priv const SCK:u32 = 64        // GPIO38 in bank 1
1EEC  4C 03        movi.n a3, 64               Set a3 to 64.

panel/src/panel.blood  ·  L86   Bus.write32(CLEAR1,SCK)
1EEE  C0 20 00     memw                        Order earlier memory accesses before later ones.
1EF1  39 62        s32i.n a3, a2, 24           Store the 32 bits of a3 at a2 + 24.

panel/src/panel.blood  ·  L87   prepare(12)
1EF3  0C CA        movi.n a10, 12              Set a10 to 12.
1EF5  65 EC FF     call8 0x40381a48            Call panel__prepare using an eight-register window shift.  [target 0x1DBC]

panel/src/panel.blood  ·  L88   prepare(1)
1EF8  0C 1A        movi.n a10, 1               Set a10 to 1.
1EFA  25 EC FF     call8 0x40381a48            Call panel__prepare using an eight-register window shift.  [target 0x1DBC]

panel/src/panel.blood  ·  L89   for pin in 4..8u32 { prepare(pin) }
1EFD  0C 83        movi.n a3, 8                Set a3 to 8.
1EFF  0C 42        movi.n a2, 4                Set a2 to 4.
1F01  37 B2 09     bgeu a2, a3, 0x40381b9a     Jump to 0x40381b9a if a2 is at least a3 (unsigned).  [target 0x1F0E]
1F04  AD 02        mov.n a10, a2               Copy a2 to a10.
1F06  65 EB FF     call8 0x40381a48            Call panel__prepare using an eight-register window shift.  [target 0x1DBC]
1F09  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
1F0B  86 FC FF     j 0x40381b8d                Jump to 0x40381b8d.  [target 0x1F01]

panel/src/panel.blood  ·  L90   prepare(38)
1F0E  2C 6A        movi.n a10, 38              Set a10 to 38.
1F10  A5 EA FF     call8 0x40381a48            Call panel__prepare using an eight-register window shift.  [target 0x1DBC]

panel/src/panel.blood  ·  L9   priv const ENABLE:u32 = 0x60004024
1F13  21 36 F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L91   Bus.write32(ENABLE,CS|RESET|DATA)
1F16  31 80 F9     l32r a3, 0x403801a4         Load the 32-bit constant 0x000010f2 into a3.  [constant at 0x0518]
1F19  C0 20 00     memw                        Order earlier memory accesses before later ones.
1F1C  39 92        s32i.n a3, a2, 36           Store the 32 bits of a3 at a2 + 36.

panel/src/panel.blood  ·  L10   priv const ENABLE1:u32 = 0x60004030
1F1E  21 33 F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L17   priv const SCK:u32 = 64        // GPIO38 in bank 1
1F21  4C 03        movi.n a3, 64               Set a3 to 64.

panel/src/panel.blood  ·  L92   Bus.write32(ENABLE1,SCK)
1F23  C0 20 00     memw                        Order earlier memory accesses before later ones.
1F26  39 C2        s32i.n a3, a2, 48           Store the 32 bits of a3 at a2 + 48.

panel/src/panel.blood  ·  L93   Bus.delay_us(10000)
1F28  A1 61 F9     l32r a10, 0x40380138        Load the 32-bit constant 0x00002710 into a10.  [constant at 0x04AC]
1F2B  A5 36 FF     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

panel/src/panel.blood  ·  L6   priv const CLEAR:u32 = 0x6000400c
1F2E  21 2F F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L14   priv const RESET:u32 = 2       // GPIO1
1F31  0C 23        movi.n a3, 2                Set a3 to 2.

panel/src/panel.blood  ·  L94   Bus.write32(CLEAR,RESET)
1F33  C0 20 00     memw                        Order earlier memory accesses before later ones.
1F36  39 32        s32i.n a3, a2, 12           Store the 32 bits of a3 at a2 + 12.

panel/src/panel.blood  ·  L95   Bus.delay_us(200000)
1F38  A1 79 F9     l32r a10, 0x403801a8        Load the 32-bit constant 0x00030d40 into a10.  [constant at 0x051C]
1F3B  A5 35 FF     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

panel/src/panel.blood  ·  L5   priv const SET:u32 = 0x60004008
1F3E  21 2B F9     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L14   priv const RESET:u32 = 2       // GPIO1
1F41  0C 23        movi.n a3, 2                Set a3 to 2.

panel/src/panel.blood  ·  L96   Bus.write32(SET,RESET)
1F43  C0 20 00     memw                        Order earlier memory accesses before later ones.
1F46  39 22        s32i.n a3, a2, 8            Store the 32 bits of a3 at a2 + 8.

panel/src/panel.blood  ·  L97   Bus.delay_us(200000)
1F48  A1 75 F9     l32r a10, 0x403801a8        Load the 32-bit constant 0x00030d40 into a10.  [constant at 0x051C]
1F4B  A5 34 FF     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

panel/src/panel.blood  ·  L98   command(0x11)
1F4E  1C 1A        movi.n a10, 17              Set a10 to 17.
1F50  A5 F5 FF     call8 0x40381b38            Call panel__command using an eight-register window shift.  [target 0x1EAC]

panel/src/panel.blood  ·  L99   Bus.delay_us(120000)
1F53  A1 73 F9     l32r a10, 0x403801ac        Load the 32-bit constant 0x0001d4c0 into a10.  [constant at 0x0520]
1F56  E5 33 FF     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

panel/src/panel.blood  ·  L100   setting(0xfe,0)
1F59  A2 A0 FE     movi a10, 254               Set a10 to 254.
1F5C  0C 0B        movi.n a11, 0               Set a11 to 0.
1F5E  E5 F5 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L101   setting(0xc4,0x80)
1F61  A2 A0 C4     movi a10, 196               Set a10 to 196.
1F64  B2 A0 80     movi a11, 128               Set a11 to 128.
1F67  65 F5 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L102   setting(0x3a,0x55)
1F6A  3C AA        movi.n a10, 58              Set a10 to 58.
1F6C  5C 5B        movi.n a11, 85              Set a11 to 85.
1F6E  E5 F4 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L103   setting(0x53,0x20)
1F71  5C 3A        movi.n a10, 83              Set a10 to 83.
1F73  2C 0B        movi.n a11, 32              Set a11 to 32.
1F75  65 F4 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L104   setting(0x63,0xff)
1F78  A2 A0 63     movi a10, 99                Set a10 to 99.
1F7B  B2 A0 FF     movi a11, 255               Set a11 to 255.
1F7E  E5 F3 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L105   setting(0x51,0)
1F81  5C 1A        movi.n a10, 81              Set a10 to 81.
1F83  0C 0B        movi.n a11, 0               Set a11 to 0.
1F85  65 F3 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L106   setting(0x58,0)
1F88  5C 8A        movi.n a10, 88              Set a10 to 88.
1F8A  0C 0B        movi.n a11, 0               Set a11 to 0.
1F8C  E5 F2 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L107   setting(0x36,0)
1F8F  3C 6A        movi.n a10, 54              Set a10 to 54.
1F91  0C 0B        movi.n a11, 0               Set a11 to 0.
1F93  A5 F2 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L108   command(0x20)
1F96  2C 0A        movi.n a10, 32              Set a10 to 32.
1F98  25 F1 FF     call8 0x40381b38            Call panel__command using an eight-register window shift.  [target 0x1EAC]

panel/src/panel.blood  ·  L109   command(0x28)
1F9B  2C 8A        movi.n a10, 40              Set a10 to 40.
1F9D  E5 F0 FF     call8 0x40381b38            Call panel__command using an eight-register window shift.  [target 0x1EAC]

panel/src/panel.blood  ·  L110   setup_spi()
1FA0  65 05 00     call8 0x40381c84            Call panel__setup_spi using an eight-register window shift.  [target 0x1FF8]

panel/src/panel.blood  ·  L81   pub fn initialize() needs { Bus } {
1FA3  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1FA5  00           Function alignment          Zero padding for four-byte function alignment.
1FA6  00           Function alignment          Zero padding for four-byte function alignment.
1FA7  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__show

[panel/src/panel.blood · line 113](../../source/firmware/panel/src/panel.blood#L113) · 18 instruction bytes · 2 alignment bytes

```text

panel/src/panel.blood  ·  L113   pub fn show() needs { Bus } {
1FA8  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L114   command(0x29)
1FAB  2C 9A        movi.n a10, 41              Set a10 to 41.
1FAD  E5 EF FF     call8 0x40381b38            Call panel__command using an eight-register window shift.  [target 0x1EAC]

panel/src/panel.blood  ·  L115   setting(0x51,128)
1FB0  5C 1A        movi.n a10, 81              Set a10 to 81.
1FB2  B2 A0 80     movi a11, 128               Set a11 to 128.
1FB5  65 F0 FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L113   pub fn show() needs { Bus } {
1FB8  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1FBA  00           Function alignment          Zero padding for four-byte function alignment.
1FBB  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__hide

[panel/src/panel.blood · line 118](../../source/firmware/panel/src/panel.blood#L118) · 17 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L118   pub fn hide() needs { Bus } {
1FBC  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L119   setting(0x51,0)
1FBF  5C 1A        movi.n a10, 81              Set a10 to 81.
1FC1  0C 0B        movi.n a11, 0               Set a11 to 0.
1FC3  A5 EF FF     call8 0x40381b48            Call panel__setting using an eight-register window shift.  [target 0x1EBC]

panel/src/panel.blood  ·  L120   command(0x28)
1FC6  2C 8A        movi.n a10, 40              Set a10 to 40.
1FC8  25 EE FF     call8 0x40381b38            Call panel__command using an eight-register window shift.  [target 0x1EAC]

panel/src/panel.blood  ·  L118   pub fn hide() needs { Bus } {
1FCB  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1FCD  00           Function alignment          Zero padding for four-byte function alignment.
1FCE  00           Function alignment          Zero padding for four-byte function alignment.
1FCF  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__window

[panel/src/panel.blood · line 123](../../source/firmware/panel/src/panel.blood#L123) · 37 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L123   fn window(reg:u32, start:u32, stop:u32) needs { Bus } {
1FD0  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L124   begin(2,reg)
1FD3  0C 2A        movi.n a10, 2               Set a10 to 2.
1FD5  BD 02        mov.n a11, a2               Copy a2 to a11.
1FD7  25 EA FF     call8 0x40381b04            Call panel__begin using an eight-register window shift.  [target 0x1E78]

panel/src/panel.blood  ·  L125   serial(start >> 8)
1FDA  30 A8 41     srli a10, a3, 8             Shift a3 right by 8 bits into a10, filling with zeros.
1FDD  E5 E2 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L126   serial(start)
1FE0  AD 03        mov.n a10, a3               Copy a3 to a10.
1FE2  A5 E2 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L127   serial(stop >> 8)
1FE5  40 A8 41     srli a10, a4, 8             Shift a4 right by 8 bits into a10, filling with zeros.
1FE8  25 E2 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L128   serial(stop)
1FEB  AD 04        mov.n a10, a4               Copy a4 to a10.
1FED  E5 E1 FF     call8 0x40381a98            Call panel__serial using an eight-register window shift.  [target 0x1E0C]

panel/src/panel.blood  ·  L129   end()
1FF0  A5 EA FF     call8 0x40381b28            Call panel__end using an eight-register window shift.  [target 0x1E9C]

panel/src/panel.blood  ·  L123   fn window(reg:u32, start:u32, stop:u32) needs { Bus } {
1FF3  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1FF5  00           Function alignment          Zero padding for four-byte function alignment.
1FF6  00           Function alignment          Zero padding for four-byte function alignment.
1FF7  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__setup_spi

[panel/src/panel.blood · line 142](../../source/firmware/panel/src/panel.blood#L142) · 190 instruction bytes · 2 alignment bytes

```text

panel/src/panel.blood  ·  L142   fn setup_spi() needs { Bus } {
1FF8  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L134   priv const PERIP_CLK:u32 = 0x600c0018
1FFB  21 EF F8     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]
1FFE  31 EE F8     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]

panel/src/panel.blood  ·  L143   Bus.write32(PERIP_CLK,Bus.read32(PERIP_CLK) | SPI2)
2001  C0 20 00     memw                        Order earlier memory accesses before later ones.
2004  38 63        l32i.n a3, a3, 24           Load 32 bits from a3 + 24 into a3.

panel/src/panel.blood  ·  L136   priv const SPI2:u32 = 64
2006  4C 04        movi.n a4, 64               Set a4 to 64.

panel/src/panel.blood  ·  L143   Bus.write32(PERIP_CLK,Bus.read32(PERIP_CLK) | SPI2)
2008  40 33 20     or a3, a3, a4               Set a3 to the bitwise OR of a3 and a4.
200B  C0 20 00     memw                        Order earlier memory accesses before later ones.
200E  39 62        s32i.n a3, a2, 24           Store the 32 bits of a3 at a2 + 24.

panel/src/panel.blood  ·  L135   priv const PERIP_RST:u32 = 0x600c0020
2010  21 EA F8     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]
2013  31 E9 F8     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]

panel/src/panel.blood  ·  L144   Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
2016  C0 20 00     memw                        Order earlier memory accesses before later ones.
2019  38 83        l32i.n a3, a3, 32           Load 32 bits from a3 + 32 into a3.

panel/src/panel.blood  ·  L136   priv const SPI2:u32 = 64
201B  4C 04        movi.n a4, 64               Set a4 to 64.

panel/src/panel.blood  ·  L144   Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
201D  40 33 20     or a3, a3, a4               Set a3 to the bitwise OR of a3 and a4.
2020  C0 20 00     memw                        Order earlier memory accesses before later ones.
2023  39 82        s32i.n a3, a2, 32           Store the 32 bits of a3 at a2 + 32.

panel/src/panel.blood  ·  L135   priv const PERIP_RST:u32 = 0x600c0020
2025  21 E4 F8     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]
2028  31 E4 F8     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]

panel/src/panel.blood  ·  L145   Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) & 0xffffffbf)
202B  C0 20 00     memw                        Order earlier memory accesses before later ones.
202E  38 83        l32i.n a3, a3, 32           Load 32 bits from a3 + 32 into a3.
2030  42 AF BF     movi a4, -65                Set a4 to -65.
2033  40 33 10     and a3, a3, a4              Set a3 to the bitwise AND of a3 and a4.
2036  C0 20 00     memw                        Order earlier memory accesses before later ones.
2039  39 82        s32i.n a3, a2, 32           Store the 32 bits of a3 at a2 + 32.

panel/src/panel.blood  ·  L134   priv const PERIP_CLK:u32 = 0x600c0018
203B  21 DF F8     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]

panel/src/panel.blood  ·  L146   if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
203E  C0 20 00     memw                        Order earlier memory accesses before later ones.
2041  28 62        l32i.n a2, a2, 24           Load 32 bits from a2 + 24 into a2.

panel/src/panel.blood  ·  L136   priv const SPI2:u32 = 64
2043  4C 03        movi.n a3, 64               Set a3 to 64.

panel/src/panel.blood  ·  L146   if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
2045  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
2048  16 F2 00     beqz a2, 0x40381ce7         Jump to 0x40381ce7 if a2 is zero.  [target 0x205B]

panel/src/panel.blood  ·  L135   priv const PERIP_RST:u32 = 0x600c0020
204B  21 DB F8     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]

panel/src/panel.blood  ·  L146   if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
204E  C0 20 00     memw                        Order earlier memory accesses before later ones.
2051  28 82        l32i.n a2, a2, 32           Load 32 bits from a2 + 32 into a2.

panel/src/panel.blood  ·  L136   priv const SPI2:u32 = 64
2053  4C 03        movi.n a3, 64               Set a3 to 64.

panel/src/panel.blood  ·  L146   if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
2055  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
2058  16 12 00     beqz a2, 0x40381ce9         Jump to 0x40381ce9 if a2 is zero.  [target 0x205D]
205B  1D F0        retw.n                      Return to the caller and restore its register window.

panel/src/panel.blood  ·  L147   Bus.write32(CMD+0xe8,7)          // CLK_GATE: PLL 80 MHz, master clock on
205D  21 31 F9     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
2060  0C 73        movi.n a3, 7                Set a3 to 7.
2062  C0 20 00     memw                        Order earlier memory accesses before later ones.
2065  32 62 3A     s32i a3, a2, 232            Store the 32 bits of a3 at a2 + 232.

panel/src/panel.blood  ·  L148   Bus.write32(CMD+0xe0,0)          // SLAVE: master
2068  21 2F F9     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
206B  0C 03        movi.n a3, 0                Set a3 to 0.
206D  C0 20 00     memw                        Order earlier memory accesses before later ones.
2070  32 62 38     s32i a3, a2, 224            Store the 32 bits of a3 at a2 + 224.

panel/src/panel.blood  ·  L149   Bus.write32(CMD+0x08,0x208000)   // CTRL: normal MSB-first, FREAD_QUAD, WP_POL
2073  21 2C F9     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
2076  31 2C F9     l32r a3, 0x403801b4         Load the 32-bit constant 0x00208000 into a3.  [constant at 0x0528]
2079  C0 20 00     memw                        Order earlier memory accesses before later ones.
207C  39 22        s32i.n a3, a2, 8            Store the 32 bits of a3 at a2 + 8.

panel/src/panel.blood  ·  L150   Bus.write32(CMD+0x0c,0x1001)     // CLOCK: N=L=1, H=PRE=0, 40 MHz
207E  21 29 F9     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
2081  31 2A F9     l32r a3, 0x403801b8         Load the 32-bit constant 0x00001001 into a3.  [constant at 0x052C]
2084  C0 20 00     memw                        Order earlier memory accesses before later ones.
2087  39 32        s32i.n a3, a2, 12           Store the 32 bits of a3 at a2 + 12.

panel/src/panel.blood  ·  L151   Bus.write32(CMD+0x20,0)          // MISC: idle low, SDR
2089  21 26 F9     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
208C  0C 03        movi.n a3, 0                Set a3 to 0.
208E  C0 20 00     memw                        Order earlier memory accesses before later ones.
2091  39 82        s32i.n a3, a2, 32           Store the 32 bits of a3 at a2 + 32.

panel/src/panel.blood  ·  L152   Bus.write32(CMD+0x14,0xb8000000) // USER1: 24-bit address
2093  21 24 F9     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
2096  31 26 F9     l32r a3, 0x403801bc         Load the 32-bit constant 0xb8000000 into a3.  [constant at 0x0530]
2099  C0 20 00     memw                        Order earlier memory accesses before later ones.
209C  39 52        s32i.n a3, a2, 20           Store the 32 bits of a3 at a2 + 20.

panel/src/panel.blood  ·  L153   Bus.write32(CMD+0x18,0x70000032) // USER2: 8-bit command 0x32
209E  21 21 F9     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
20A1  31 24 F9     l32r a3, 0x403801c0         Load the 32-bit constant 0x70000032 into a3.  [constant at 0x0534]
20A4  C0 20 00     memw                        Order earlier memory accesses before later ones.
20A7  39 62        s32i.n a3, a2, 24           Store the 32 bits of a3 at a2 + 24.

panel/src/panel.blood  ·  L154   Bus.write32(CMD+0x04,0x003c0000) // ADDR: left-aligned 0x003c00
20A9  21 1E F9     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
20AC  31 23 F9     l32r a3, 0x403801c4         Load the 32-bit constant 0x003c0000 into a3.  [constant at 0x0538]
20AF  C0 20 00     memw                        Order earlier memory accesses before later ones.
20B2  39 12        s32i.n a3, a2, 4            Store the 32 bits of a3 at a2 + 4.

panel/src/panel.blood  ·  L142   fn setup_spi() needs { Bus } {
20B4  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
20B6  00           Function alignment          Zero padding for four-byte function alignment.
20B7  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__route_spi

[panel/src/panel.blood · line 158](../../source/firmware/panel/src/panel.blood#L158) · 65 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L158   fn route_spi() needs { Bus } {
20B8  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L161   Bus.write32(OUT_SEL+4*4,0x400 | 103)
20BB  21 20 F9     l32r a2, 0x403801c8         Load the 32-bit constant 0x60004400 into a2.  [constant at 0x053C]
20BE  32 A4 67     movi a3, 0x467              Set a3 to 1127.
20C1  C0 20 00     memw                        Order earlier memory accesses before later ones.
20C4  32 62 59     s32i a3, a2, 0x164          Store the 32 bits of a3 at a2 + 356.

panel/src/panel.blood  ·  L162   Bus.write32(OUT_SEL+5*4,0x400 | 102)
20C7  21 1D F9     l32r a2, 0x403801c8         Load the 32-bit constant 0x60004400 into a2.  [constant at 0x053C]
20CA  32 A4 66     movi a3, 0x466              Set a3 to 1126.
20CD  C0 20 00     memw                        Order earlier memory accesses before later ones.
20D0  32 62 5A     s32i a3, a2, 0x168          Store the 32 bits of a3 at a2 + 360.

panel/src/panel.blood  ·  L163   Bus.write32(OUT_SEL+6*4,0x400 | 105)
20D3  21 1A F9     l32r a2, 0x403801c8         Load the 32-bit constant 0x60004400 into a2.  [constant at 0x053C]
20D6  32 A4 69     movi a3, 0x469              Set a3 to 1129.
20D9  C0 20 00     memw                        Order earlier memory accesses before later ones.
20DC  32 62 5B     s32i a3, a2, 0x16c          Store the 32 bits of a3 at a2 + 364.

panel/src/panel.blood  ·  L164   Bus.write32(OUT_SEL+7*4,0x400 | 104)
20DF  21 17 F9     l32r a2, 0x403801c8         Load the 32-bit constant 0x60004400 into a2.  [constant at 0x053C]
20E2  32 A4 68     movi a3, 0x468              Set a3 to 1128.
20E5  C0 20 00     memw                        Order earlier memory accesses before later ones.
20E8  32 62 5C     s32i a3, a2, 0x170          Store the 32 bits of a3 at a2 + 368.

panel/src/panel.blood  ·  L165   Bus.write32(OUT_SEL+38*4,0x400 | 101)
20EB  21 14 F9     l32r a2, 0x403801c8         Load the 32-bit constant 0x60004400 into a2.  [constant at 0x053C]
20EE  32 A4 65     movi a3, 0x465              Set a3 to 1125.
20F1  C0 20 00     memw                        Order earlier memory accesses before later ones.
20F4  32 62 7B     s32i a3, a2, 0x1ec          Store the 32 bits of a3 at a2 + 492.

panel/src/panel.blood  ·  L158   fn route_spi() needs { Bus } {
20F7  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
20F9  00           Function alignment          Zero padding for four-byte function alignment.
20FA  00           Function alignment          Zero padding for four-byte function alignment.
20FB  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__route_gpio

[panel/src/panel.blood · line 169](../../source/firmware/panel/src/panel.blood#L169) · 45 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L169   fn route_gpio() needs { Bus } {
20FC  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L170   Bus.write32(OUT_SEL+38*4,0x500)
20FF  21 0F F9     l32r a2, 0x403801c8         Load the 32-bit constant 0x60004400 into a2.  [constant at 0x053C]
2102  32 A5 00     movi a3, 0x500              Set a3 to 1280.
2105  C0 20 00     memw                        Order earlier memory accesses before later ones.
2108  32 62 7B     s32i a3, a2, 0x1ec          Store the 32 bits of a3 at a2 + 492.

panel/src/panel.blood  ·  L171   for pin in 4..8u32 { Bus.write32(OUT_SEL+pin*4,0x500) }
210B  0C 83        movi.n a3, 8                Set a3 to 8.
210D  0C 42        movi.n a2, 4                Set a2 to 4.
210F  37 B2 14     bgeu a2, a3, 0x40381db3     Jump to 0x40381db3 if a2 is at least a3 (unsigned).  [target 0x2127]

panel/src/panel.blood  ·  L12   priv const OUT_SEL:u32 = 0x60004554
2112  41 BC F8     l32r a4, 0x40380090         Load the 32-bit constant 0x60004554 into a4.  [constant at 0x0404]

panel/src/panel.blood  ·  L171   for pin in 4..8u32 { Bus.write32(OUT_SEL+pin*4,0x500) }
2115  E0 52 11     slli a5, a2, 2              Shift a2 left by 2 bits into a5, filling with zeros.
2118  5A 44        add.n a4, a4, a5            Add a4 and a5 into a4.
211A  52 A5 00     movi a5, 0x500              Set a5 to 1280.
211D  C0 20 00     memw                        Order earlier memory accesses before later ones.
2120  59 04        s32i.n a5, a4, 0            Store the 32 bits of a5 at a4.
2122  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
2124  C6 F9 FF     j 0x40381d9b                Jump to 0x40381d9b.  [target 0x210F]

panel/src/panel.blood  ·  L169   fn route_gpio() needs { Bus } {
2127  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
2129  00           Function alignment          Zero padding for four-byte function alignment.
212A  00           Function alignment          Zero padding for four-byte function alignment.
212B  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__idle

[panel/src/panel.blood · line 175](../../source/firmware/panel/src/panel.blood#L175) · 41 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L175   fn idle() -> bool needs { Bus } {
212C  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L176   for i in 0..4096u32 {
212F  31 F8 F8     l32r a3, 0x4038019c         Load the 32-bit constant 0x00001000 into a3.  [constant at 0x0510]
2132  0C 02        movi.n a2, 0                Set a2 to 0.
2134  37 B2 19     bgeu a2, a3, 0x40381ddd     Jump to 0x40381ddd if a2 is at least a3 (unsigned).  [target 0x2151]

panel/src/panel.blood  ·  L137   priv const CMD:u32 = 0x60024000
2137  41 FB F8     l32r a4, 0x403801b0         Load the 32-bit constant 0x60024000 into a4.  [constant at 0x0524]

panel/src/panel.blood  ·  L177   if (Bus.read32(CMD) & (UPDATE | USR)) == 0 { return true }
213A  C0 20 00     memw                        Order earlier memory accesses before later ones.
213D  48 04        l32i.n a4, a4, 0            Load 32 bits from a4 into a4.
213F  51 00 F9     l32r a5, 0x403801cc         Load the 32-bit constant 0x01800000 into a5.  [constant at 0x0540]
2142  50 44 10     and a4, a4, a5              Set a4 to the bitwise AND of a4 and a5.
2145  56 34 00     bnez a4, 0x40381dd8         Jump to 0x40381dd8 if a4 is nonzero.  [target 0x214C]
2148  0C 12        movi.n a2, 1                Set a2 to 1.
214A  1D F0        retw.n                      Return to the caller and restore its register window.

panel/src/panel.blood  ·  L176   for i in 0..4096u32 {
214C  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
214E  86 F8 FF     j 0x40381dc0                Jump to 0x40381dc0.  [target 0x2134]

panel/src/panel.blood  ·  L179   false
2151  0C 02        movi.n a2, 0                Set a2 to 0.

panel/src/panel.blood  ·  L175   fn idle() -> bool needs { Bus } {
2153  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
2155  00           Function alignment          Zero padding for four-byte function alignment.
2156  00           Function alignment          Zero padding for four-byte function alignment.
2157  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__transfer

[panel/src/panel.blood · line 183](../../source/firmware/panel/src/panel.blood#L183) · 92 instruction bytes · 0 alignment bytes

```text

panel/src/panel.blood  ·  L183   fn transfer(words:u32, first:bool) -> bool needs { Bus } {
2158  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
215B  8D 02        mov.n a8, a2                Copy a2 to a8.
215D  2D 03        mov.n a2, a3                Copy a3 to a2.
215F  3D 08        mov.n a3, a8                Copy a8 to a3.

panel/src/panel.blood  ·  L186   Bus.write32(CMD+0x10,if first { 0xc80020c0 } else { 0x080020c0 })
2161  41 F0 F8     l32r a4, 0x403801b0         Load the 32-bit constant 0x60024000 into a4.  [constant at 0x0524]
2164  16 52 00     beqz a2, 0x40381df9         Jump to 0x40381df9 if a2 is zero.  [target 0x216D]
2167  21 F7 F8     l32r a2, 0x403801d0         Load the 32-bit constant 0xc80020c0 into a2.  [constant at 0x0544]
216A  86 00 00     j 0x40381dfc                Jump to 0x40381dfc.  [target 0x2170]
216D  21 F6 F8     l32r a2, 0x403801d4         Load the 32-bit constant 0x080020c0 into a2.  [constant at 0x0548]
2170  C0 20 00     memw                        Order earlier memory accesses before later ones.
2173  29 44        s32i.n a2, a4, 16           Store the 32 bits of a2 at a4 + 16.

panel/src/panel.blood  ·  L187   Bus.write32(CMD+0x1c,words*32-1)
2175  21 EB F8     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
2178  B0 33 11     slli a3, a3, 5              Shift a3 left by 5 bits into a3, filling with zeros.
217B  0B 33        addi.n a3, a3, -1           Subtract 1 from a3 and store in a3.
217D  C0 20 00     memw                        Order earlier memory accesses before later ones.
2180  39 72        s32i.n a3, a2, 28           Store the 32 bits of a3 at a2 + 28.

panel/src/panel.blood  ·  L137   priv const CMD:u32 = 0x60024000
2182  21 E8 F8     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]

panel/src/panel.blood  ·  L138   priv const UPDATE:u32 = 0x800000
2185  31 F1 F8     l32r a3, 0x403801d8         Load the 32-bit constant 0x00800000 into a3.  [constant at 0x054C]

panel/src/panel.blood  ·  L188   Bus.write32(CMD,UPDATE)
2188  C0 20 00     memw                        Order earlier memory accesses before later ones.
218B  39 02        s32i.n a3, a2, 0            Store the 32 bits of a3 at a2.

panel/src/panel.blood  ·  L189   if !idle() { return false }
218D  E5 F9 FF     call8 0x40381db8            Call panel__idle using an eight-register window shift.  [target 0x212C]
2190  56 3A 00     bnez a10, 0x40381e23        Jump to 0x40381e23 if a10 is nonzero.  [target 0x2197]
2193  0C 02        movi.n a2, 0                Set a2 to 0.
2195  1D F0        retw.n                      Return to the caller and restore its register window.

panel/src/panel.blood  ·  L190   Bus.write32(CMD+0x38,0x1000) // TRANS_DONE write-one-to-clear
2197  21 E3 F8     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]
219A  31 DD F8     l32r a3, 0x4038019c         Load the 32-bit constant 0x00001000 into a3.  [constant at 0x0510]
219D  C0 20 00     memw                        Order earlier memory accesses before later ones.
21A0  39 E2        s32i.n a3, a2, 56           Store the 32 bits of a3 at a2 + 56.

panel/src/panel.blood  ·  L137   priv const CMD:u32 = 0x60024000
21A2  21 E0 F8     l32r a2, 0x403801b0         Load the 32-bit constant 0x60024000 into a2.  [constant at 0x0524]

panel/src/panel.blood  ·  L139   priv const USR:u32 = 0x1000000
21A5  31 EA F8     l32r a3, 0x403801dc         Load the 32-bit constant 0x01000000 into a3.  [constant at 0x0550]

panel/src/panel.blood  ·  L191   Bus.write32(CMD,USR)
21A8  C0 20 00     memw                        Order earlier memory accesses before later ones.
21AB  39 02        s32i.n a3, a2, 0            Store the 32 bits of a3 at a2.

panel/src/panel.blood  ·  L192   idle()
21AD  E5 F7 FF     call8 0x40381db8            Call panel__idle using an eight-register window shift.  [target 0x212C]
21B0  2D 0A        mov.n a2, a10               Copy a10 to a2.

panel/src/panel.blood  ·  L183   fn transfer(words:u32, first:bool) -> bool needs { Bus } {
21B2  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel__send_spi

[panel/src/panel.blood · line 196](../../source/firmware/panel/src/panel.blood#L196) · 161 instruction bytes · 3 alignment bytes

```text

panel/src/panel.blood  ·  L196   fn send_spi(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> bool needs { Bus } {
21B4  36 61 00     entry a1, 48                Rotate the register window and reserve 48 stack bytes using a1.
21B7  8D 03        mov.n a8, a3                Copy a3 to a8.
21B9  3D 07        mov.n a3, a7                Copy a7 to a3.
21BB  7D 06        mov.n a7, a6                Copy a6 to a7.
21BD  6D 04        mov.n a6, a4                Copy a4 to a6.
21BF  4D 02        mov.n a4, a2                Copy a2 to a4.
21C1  2D 05        mov.n a2, a5                Copy a5 to a2.
21C3  5D 08        mov.n a5, a8                Copy a8 to a5.

panel/src/panel.blood  ·  L197   let n = 0u32
21C5  0C 0A        movi.n a10, 0               Set a10 to 0.

panel/src/panel.blood  ·  L198   let first = true
21C7  0C 1B        movi.n a11, 1               Set a11 to 1.

panel/src/panel.blood  ·  L199   for row in y..y+h {
21C9  3A 82        add.n a8, a2, a3            Add a2 and a3 into a8.
21CB  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.
21CD  98 01        l32i.n a9, a1, 0            Load 32 bits from the stack at a1 into a9.
21CF  97 B2 71     bgeu a2, a9, 0x40381ed0     Jump to 0x40381ed0 if a2 is at least a9 (unsigned).  [target 0x2244]

panel/src/panel.blood  ·  L200   let start = (row%16)*466+x
21D2  1C 03        movi.n a3, 16               Set a3 to 16.
21D4  30 32 E2     remu a3, a2, a3             Divide unsigned a2 by a3 and put the remainder in a3.
21D7  C2 A1 D2     movi a12, 0x1d2             Set a12 to 466.
21DA  C0 33 82     mull a3, a3, a12            Keep the low 32 bits of a3 times a12 in a3.
21DD  6A 33        add.n a3, a3, a6            Add a3 and a6 into a3.
21DF  8D 03        mov.n a8, a3                Copy a3 to a8.
21E1  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.

panel/src/panel.blood  ·  L201   for pair in 0..(w/2) {
21E3  0C 23        movi.n a3, 2                Set a3 to 2.
21E5  30 87 C2     quou a8, a7, a3             Divide unsigned a7 by a3 and put the quotient in a8.
21E8  89 21        s32i.n a8, a1, 8            Store the 32 bits of a8 at the stack at a1 + 8.
21EA  0C 03        movi.n a3, 0                Set a3 to 0.
21EC  98 21        l32i.n a9, a1, 8            Load 32 bits from the stack at a1 + 8 into a9.
21EE  97 B3 4D     bgeu a3, a9, 0x40381ecb     Jump to 0x40381ecb if a3 is at least a9 (unsigned).  [target 0x223F]

panel/src/panel.blood  ·  L202   let i = start + pair*2
21F1  F0 C3 11     slli a12, a3, 1             Shift a3 left by 1 bit into a12, filling with zeros.
21F4  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
21F6  CA D8        add.n a13, a8, a12          Add a8 and a12 into a13.

panel/src/panel.blood  ·  L203   let low = fb[i.to_u64()].to_u32()
21F8  CD 0D        mov.n a12, a13              Copy a13 to a12.
21FA  57 BC 54     bgeu a12, a5, 0x40381ede    Jump to 0x40381ede if a12 is at least a5 (unsigned).  [target 0x2252]
21FD  CA CC        add.n a12, a12, a12         Add a12 and a12 into a12.
21FF  CA C4        add.n a12, a4, a12          Add a4 and a12 into a12.
2201  C2 1C 00     l16ui a12, a12, 0           Load 16 bits from a12 into a12, zero-extending to 32 bits.
2204  ED 0C        mov.n a14, a12              Copy a12 to a14.

panel/src/panel.blood  ·  L204   let high = fb[(i+1).to_u64()].to_u32()
2206  1B CD        addi.n a12, a13, 1          Add 1 to a13 and store in a12.
2208  57 BC 46     bgeu a12, a5, 0x40381ede    Jump to 0x40381ede if a12 is at least a5 (unsigned).  [target 0x2252]
220B  CA CC        add.n a12, a12, a12         Add a12 and a12 into a12.
220D  CA C4        add.n a12, a4, a12          Add a4 and a12 into a12.
220F  C2 1C 00     l16ui a12, a12, 0           Load 16 bits from a12 into a12, zero-extending to 32 bits.

panel/src/panel.blood  ·  L140   priv const FIFO:u32 = 0x60024098
2212  D1 D0 F8     l32r a13, 0x403801e0        Load the 32-bit constant 0x60024098 into a13.  [constant at 0x0554]

panel/src/panel.blood  ·  L205   Bus.write32(FIFO+4*n,low | (high << 16))
2215  E0 FA 11     slli a15, a10, 2            Shift a10 left by 2 bits into a15, filling with zeros.
2218  FA DD        add.n a13, a13, a15         Add a13 and a15 into a13.
221A  00 CC 11     slli a12, a12, 16           Shift a12 left by 16 bits into a12, filling with zeros.
221D  C0 CE 20     or a12, a14, a12            Set a12 to the bitwise OR of a14 and a12.
2220  C0 20 00     memw                        Order earlier memory accesses before later ones.
2223  C9 0D        s32i.n a12, a13, 0          Store the 32 bits of a12 at a13.

panel/src/panel.blood  ·  L206   n = n+1
2225  1B AA        addi.n a10, a10, 1          Add 1 to a10 and store in a10.

panel/src/panel.blood  ·  L207   if n == 16 {
2227  1C 0C        movi.n a12, 16              Set a12 to 16.
2229  C7 9A 0D     bne a10, a12, 0x40381ec6    Jump to 0x40381ec6 if a10 differs from a12.  [target 0x223A]

panel/src/panel.blood  ·  L208   if !transfer(n,first) { return false }
222C  A5 F2 FF     call8 0x40381de4            Call panel__transfer using an eight-register window shift.  [target 0x2158]
222F  56 3A 00     bnez a10, 0x40381ec2        Jump to 0x40381ec2 if a10 is nonzero.  [target 0x2236]
2232  0C 02        movi.n a2, 0                Set a2 to 0.
2234  1D F0        retw.n                      Return to the caller and restore its register window.

panel/src/panel.blood  ·  L209   n = 0
2236  0C 0A        movi.n a10, 0               Set a10 to 0.

panel/src/panel.blood  ·  L210   first = false
2238  0C 0B        movi.n a11, 0               Set a11 to 0.

panel/src/panel.blood  ·  L201   for pair in 0..(w/2) {
223A  1B 33        addi.n a3, a3, 1            Add 1 to a3 and store in a3.
223C  06 EB FF     j 0x40381e78                Jump to 0x40381e78.  [target 0x21EC]

panel/src/panel.blood  ·  L199   for row in y..y+h {
223F  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
2241  06 E2 FF     j 0x40381e59                Jump to 0x40381e59.  [target 0x21CD]

panel/src/panel.blood  ·  L214   if n != 0 { return transfer(n,first) }
2244  16 6A 00     beqz a10, 0x40381eda        Jump to 0x40381eda if a10 is zero.  [target 0x224E]
2247  25 F1 FF     call8 0x40381de4            Call panel__transfer using an eight-register window shift.  [target 0x2158]
224A  2D 0A        mov.n a2, a10               Copy a10 to a2.
224C  1D F0        retw.n                      Return to the caller and restore its register window.

panel/src/panel.blood  ·  L215   true
224E  0C 12        movi.n a2, 1                Set a2 to 1.

panel/src/panel.blood  ·  L196   fn send_spi(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> bool needs { Bus } {
2250  1D F0        retw.n                      Return to the caller and restore its register window.
2252  00 00 00     ill                         Raise an illegal instruction exception on an out-of-bounds index.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
2255  00           Function alignment          Zero padding for four-byte function alignment.
2256  00           Function alignment          Zero padding for four-byte function alignment.
2257  00           Function alignment          Zero padding for four-byte function alignment.
```

## panel__area

[panel/src/panel.blood · line 218](../../source/firmware/panel/src/panel.blood#L218) · 32 instruction bytes · 0 alignment bytes

```text

panel/src/panel.blood  ·  L218   fn area(x:u32,y:u32,w:u32,h:u32) needs { Bus } {
2258  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

panel/src/panel.blood  ·  L219   window(0x2a,x+6,x+w+5)
225B  2C AA        movi.n a10, 42              Set a10 to 42.
225D  6B B2        addi.n a11, a2, 6           Add 6 to a2 and store in a11.
225F  4A 22        add.n a2, a2, a4            Add a2 and a4 into a2.
2261  5B C2        addi.n a12, a2, 5           Add 5 to a2 and store in a12.
2263  E5 D6 FF     call8 0x40381c5c            Call panel__window using an eight-register window shift.  [target 0x1FD0]

panel/src/panel.blood  ·  L220   window(0x2b,y,y+h-1)
2266  2C BA        movi.n a10, 43              Set a10 to 43.
2268  5A 23        add.n a2, a3, a5            Add a3 and a5 into a2.
226A  0B C2        addi.n a12, a2, -1          Subtract 1 from a2 and store in a12.
226C  BD 03        mov.n a11, a3               Copy a3 to a11.
226E  25 D6 FF     call8 0x40381c5c            Call panel__window using an eight-register window shift.  [target 0x1FD0]

panel/src/panel.blood  ·  L221   command(0x2c)
2271  2C CA        movi.n a10, 44              Set a10 to 44.
2273  A5 C3 FF     call8 0x40381b38            Call panel__command using an eight-register window shift.  [target 0x1EAC]

panel/src/panel.blood  ·  L218   fn area(x:u32,y:u32,w:u32,h:u32) needs { Bus } {
2276  1D F0        retw.n                      Return to the caller and restore its register window.
```

## panel__band

[panel/src/panel.blood · line 226](../../source/firmware/panel/src/panel.blood#L226) · 267 instruction bytes · 1 alignment bytes

```text

panel/src/panel.blood  ·  L226   pub fn band(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> u32 needs { Bus } {
2278  36 61 00     entry a1, 48                Rotate the register window and reserve 48 stack bytes using a1.
227B  29 01        s32i.n a2, a1, 0            Store the 32 bits of a2 at the stack at a1.

panel/src/panel.blood  ·  L227   if fb.len() != 7456 || x >= 466 || y >= 466 || w == 0 || h == 0 ||
227D  21 66 F8     l32r a2, 0x403800a4         Load the 32-bit constant 0x00001d20 into a2.  [constant at 0x0418]
2280  27 93 31     bne a3, a2, 0x40381f41      Jump to 0x40381f41 if a3 differs from a2.  [target 0x22B5]
2283  22 A1 D2     movi a2, 0x1d2              Set a2 to 466.
2286  27 B4 2B     bgeu a4, a2, 0x40381f41     Jump to 0x40381f41 if a4 is at least a2 (unsigned).  [target 0x22B5]
2289  22 A1 D2     movi a2, 0x1d2              Set a2 to 466.
228C  27 B5 25     bgeu a5, a2, 0x40381f41     Jump to 0x40381f41 if a5 is at least a2 (unsigned).  [target 0x22B5]
228F  16 26 02     beqz a6, 0x40381f41         Jump to 0x40381f41 if a6 is zero.  [target 0x22B5]
2292  16 F7 01     beqz a7, 0x40381f41         Jump to 0x40381f41 if a7 is zero.  [target 0x22B5]

panel/src/panel.blood  ·  L228   w > 466-x || h > 466-y || h > 16 || ((x | w) & 1) != 0 { return 0 }
2295  22 A1 D2     movi a2, 0x1d2              Set a2 to 466.
2298  40 22 C0     sub a2, a2, a4              Subtract a4 from a2 into a2.
229B  67 32 16     bltu a2, a6, 0x40381f41     Jump to 0x40381f41 if a2 is less than a6 (unsigned).  [target 0x22B5]
229E  22 A1 D2     movi a2, 0x1d2              Set a2 to 466.
22A1  50 22 C0     sub a2, a2, a5              Subtract a5 from a2 into a2.
22A4  77 32 0D     bltu a2, a7, 0x40381f41     Jump to 0x40381f41 if a2 is less than a7 (unsigned).  [target 0x22B5]
22A7  1C 02        movi.n a2, 16               Set a2 to 16.
22A9  77 32 08     bltu a2, a7, 0x40381f41     Jump to 0x40381f41 if a2 is less than a7 (unsigned).  [target 0x22B5]
22AC  60 24 20     or a2, a4, a6               Set a2 to the bitwise OR of a4 and a6.
22AF  20 20 04     extui a2, a2, 0, 1          Extract bit 0 of a2 into a2 and zero-fill the high bits.
22B2  16 32 00     beqz a2, 0x40381f45         Jump to 0x40381f45 if a2 is zero.  [target 0x22B9]
22B5  0C 02        movi.n a2, 0                Set a2 to 0.
22B7  1D F0        retw.n                      Return to the caller and restore its register window.

panel/src/panel.blood  ·  L229   area(x,y,w,h)
22B9  AD 04        mov.n a10, a4               Copy a4 to a10.
22BB  BD 05        mov.n a11, a5               Copy a5 to a11.
22BD  CD 06        mov.n a12, a6               Copy a6 to a12.
22BF  DD 07        mov.n a13, a7               Copy a7 to a13.
22C1  65 F9 FF     call8 0x40381ee4            Call panel__area using an eight-register window shift.  [target 0x2258]

panel/src/panel.blood  ·  L134   priv const PERIP_CLK:u32 = 0x600c0018
22C4  21 3D F8     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]

panel/src/panel.blood  ·  L230   if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22C7  C0 20 00     memw                        Order earlier memory accesses before later ones.
22CA  28 62        l32i.n a2, a2, 24           Load 32 bits from a2 + 24 into a2.

panel/src/panel.blood  ·  L136   priv const SPI2:u32 = 64
22CC  4C 0A        movi.n a10, 64              Set a10 to 64.

panel/src/panel.blood  ·  L230   if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22CE  A0 22 10     and a2, a2, a10             Set a2 to the bitwise AND of a2 and a10.
22D1  16 B2 05     beqz a2, 0x40381fbc         Jump to 0x40381fbc if a2 is zero.  [target 0x2330]

panel/src/panel.blood  ·  L135   priv const PERIP_RST:u32 = 0x600c0020
22D4  21 39 F8     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]

panel/src/panel.blood  ·  L230   if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22D7  C0 20 00     memw                        Order earlier memory accesses before later ones.
22DA  28 82        l32i.n a2, a2, 32           Load 32 bits from a2 + 32 into a2.

panel/src/panel.blood  ·  L136   priv const SPI2:u32 = 64
22DC  4C 0A        movi.n a10, 64              Set a10 to 64.

panel/src/panel.blood  ·  L230   if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22DE  A0 22 10     and a2, a2, a10             Set a2 to the bitwise AND of a2 and a10.
22E1  56 B2 04     bnez a2, 0x40381fbc         Jump to 0x40381fbc if a2 is nonzero.  [target 0x2330]

panel/src/panel.blood  ·  L231   route_spi()
22E4  25 DD FF     call8 0x40381d44            Call panel__route_spi using an eight-register window shift.  [target 0x20B8]

panel/src/panel.blood  ·  L6   priv const CLEAR:u32 = 0x6000400c
22E7  21 41 F8     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

panel/src/panel.blood  ·  L15   priv const CS:u32 = 0x1000     // GPIO12
22EA  A1 89 F8     l32r a10, 0x4038019c        Load the 32-bit constant 0x00001000 into a10.  [constant at 0x0510]

panel/src/panel.blood  ·  L232   Bus.write32(CLEAR,CS)
22ED  C0 20 00     memw                        Order earlier memory accesses before later ones.
22F0  A9 32        s32i.n a10, a2, 12          Store the 32 bits of a10 at a2 + 12.

panel/src/panel.blood  ·  L233   let ok = send_spi(fb,x,y,w,h)
22F2  A8 01        l32i.n a10, a1, 0           Load 32 bits from the stack at a1 into a10.
22F4  BD 03        mov.n a11, a3               Copy a3 to a11.
22F6  CD 04        mov.n a12, a4               Copy a4 to a12.
22F8  DD 05        mov.n a13, a5               Copy a5 to a13.
22FA  ED 06        mov.n a14, a6               Copy a6 to a14.
22FC  FD 07        mov.n a15, a7               Copy a7 to a15.
22FE  65 EB FF     call8 0x40381e40            Call panel__send_spi using an eight-register window shift.  [target 0x21B4]
2301  2D 0A        mov.n a2, a10               Copy a10 to a2.

panel/src/panel.blood  ·  L234   end()
2303  A5 B9 FF     call8 0x40381b28            Call panel__end using an eight-register window shift.  [target 0x1E9C]

panel/src/panel.blood  ·  L235   route_gpio()
2306  65 DF FF     call8 0x40381d88            Call panel__route_gpio using an eight-register window shift.  [target 0x20FC]

panel/src/panel.blood  ·  L236   if ok { return 1 }
2309  16 32 00     beqz a2, 0x40381f9c         Jump to 0x40381f9c if a2 is zero.  [target 0x2310]
230C  0C 12        movi.n a2, 1                Set a2 to 1.
230E  1D F0        retw.n                      Return to the caller and restore its register window.

panel/src/panel.blood  ·  L135   priv const PERIP_RST:u32 = 0x600c0020
2310  21 2A F8     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]
2313  A1 29 F8     l32r a10, 0x40380044        Load the 32-bit constant 0x600c0000 into a10.  [constant at 0x03B8]

panel/src/panel.blood  ·  L239   Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
2316  C0 20 00     memw                        Order earlier memory accesses before later ones.
2319  A8 8A        l32i.n a10, a10, 32         Load 32 bits from a10 + 32 into a10.

panel/src/panel.blood  ·  L136   priv const SPI2:u32 = 64
231B  4C 0B        movi.n a11, 64              Set a11 to 64.

panel/src/panel.blood  ·  L239   Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
231D  B0 AA 20     or a10, a10, a11            Set a10 to the bitwise OR of a10 and a11.
2320  C0 20 00     memw                        Order earlier memory accesses before later ones.
2323  A9 82        s32i.n a10, a2, 32          Store the 32 bits of a10 at a2 + 32.

panel/src/panel.blood  ·  L240   area(x,y,w,h)
2325  AD 04        mov.n a10, a4               Copy a4 to a10.
2327  BD 05        mov.n a11, a5               Copy a5 to a11.
2329  CD 06        mov.n a12, a6               Copy a6 to a12.
232B  DD 07        mov.n a13, a7               Copy a7 to a13.
232D  A5 F2 FF     call8 0x40381ee4            Call panel__area using an eight-register window shift.  [target 0x2258]

panel/src/panel.blood  ·  L242   begin(0x32,0x3c)
2330  3C 2A        movi.n a10, 50              Set a10 to 50.
2332  3C CB        movi.n a11, 60              Set a11 to 60.
2334  25 B4 FF     call8 0x40381b04            Call panel__begin using an eight-register window shift.  [target 0x1E78]

panel/src/panel.blood  ·  L243   for row in y..y+h {
2337  7A 85        add.n a8, a5, a7            Add a5 and a7 into a8.
2339  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.
233B  98 11        l32i.n a9, a1, 4            Load 32 bits from the stack at a1 + 4 into a9.
233D  97 B5 38     bgeu a5, a9, 0x40382005     Jump to 0x40382005 if a5 is at least a9 (unsigned).  [target 0x2379]

panel/src/panel.blood  ·  L244   let start = (row%16)*466+x
2340  1C 02        movi.n a2, 16               Set a2 to 16.
2342  20 25 E2     remu a2, a5, a2             Divide unsigned a5 by a2 and put the remainder in a2.
2345  72 A1 D2     movi a7, 0x1d2              Set a7 to 466.
2348  70 22 82     mull a2, a2, a7             Keep the low 32 bits of a2 times a7 in a2.
234B  4A 22        add.n a2, a2, a4            Add a2 and a4 into a2.

panel/src/panel.blood  ·  L245   for i in start..start+w {
234D  6A 82        add.n a8, a2, a6            Add a2 and a6 into a8.
234F  89 21        s32i.n a8, a1, 8            Store the 32 bits of a8 at the stack at a1 + 8.
2351  98 21        l32i.n a9, a1, 8            Load 32 bits from the stack at a1 + 8 into a9.
2353  97 B2 1D     bgeu a2, a9, 0x40382000     Jump to 0x40382000 if a2 is at least a9 (unsigned).  [target 0x2374]

panel/src/panel.blood  ·  L246   let word = fb[i.to_u64()].to_u32()
2356  7D 02        mov.n a7, a2                Copy a2 to a7.
2358  37 B7 24     bgeu a7, a3, 0x4038200c     Jump to 0x4038200c if a7 is at least a3 (unsigned).  [target 0x2380]
235B  7A 77        add.n a7, a7, a7            Add a7 and a7 into a7.
235D  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
235F  7A 78        add.n a7, a8, a7            Add a8 and a7 into a7.
2361  72 17 00     l16ui a7, a7, 0             Load 16 bits from a7 into a7, zero-extending to 32 bits.

panel/src/panel.blood  ·  L247   quad(word)
2364  AD 07        mov.n a10, a7               Copy a7 to a10.
2366  25 B0 FF     call8 0x40381af4            Call panel__quad using an eight-register window shift.  [target 0x1E68]

panel/src/panel.blood  ·  L248   quad(word >> 8)
2369  70 A8 41     srli a10, a7, 8             Shift a7 right by 8 bits into a10, filling with zeros.
236C  A5 AF FF     call8 0x40381af4            Call panel__quad using an eight-register window shift.  [target 0x1E68]

panel/src/panel.blood  ·  L245   for i in start..start+w {
236F  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
2371  06 F7 FF     j 0x40381fdd                Jump to 0x40381fdd.  [target 0x2351]

panel/src/panel.blood  ·  L243   for row in y..y+h {
2374  1B 55        addi.n a5, a5, 1            Add 1 to a5 and store in a5.
2376  46 F0 FF     j 0x40381fc7                Jump to 0x40381fc7.  [target 0x233B]

panel/src/panel.blood  ·  L251   end()
2379  25 B2 FF     call8 0x40381b28            Call panel__end using an eight-register window shift.  [target 0x1E9C]

panel/src/panel.blood  ·  L252   1
237C  0C 12        movi.n a2, 1                Set a2 to 1.

panel/src/panel.blood  ·  L226   pub fn band(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> u32 needs { Bus } {
237E  1D F0        retw.n                      Return to the caller and restore its register window.
2380  00 00 00     ill                         Raise an illegal instruction exception on an out-of-bounds index.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
2383  00           Function alignment          Zero padding for four-byte function alignment.
```

[Back to the firmware map](../bytes.md)
