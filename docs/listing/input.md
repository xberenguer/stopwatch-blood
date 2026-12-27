# Buttons and timer

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x11D4` through `0x12BB`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[io/src/io.blood](../../source/firmware/io/src/io.blood) · [native/src/layout.blood](../../native/src/layout.blood) · [io/src/delay.blood](../../source/firmware/io/src/delay.blood)

## buttons

[io/src/io.blood · line 11](../../source/firmware/io/src/io.blood#L11) · 33 instruction bytes · 3 alignment bytes

```text

io/src/io.blood  ·  L11   pub fn buttons() -> u32 needs { Reg } {
11D4  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

io/src/io.blood  ·  L12   let gpio = Reg.read(0x6000403c)
11D7  21 85 FC     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
11DA  C0 20 00     memw                        Order earlier memory accesses before later ones.
11DD  28 F2        l32i.n a2, a2, 60           Read both button pins in a single 32-bit load. The base address 0x60004000 plus 60 bytes gives the GPIO register at 0x6000403C.

io/src/io.blood  ·  L14   ((gpio >> 3) & 1) | (((gpio ^ 1) & 1) << 1)
11DF  20 33 41     srli a3, a2, 3              Shift a2 right by 3 bits into a3, filling with zeros.
11E2  30 30 04     extui a3, a3, 0, 1          Extract bit 0 of a3 into a3 and zero-fill the high bits.
11E5  0C 14        movi.n a4, 1                Set a4 to 1.
11E7  40 22 30     xor a2, a2, a4              Set a2 to the bitwise XOR of a2 and a4.
11EA  20 20 04     extui a2, a2, 0, 1          Extract bit 0 of a2 into a2 and zero-fill the high bits.
11ED  F0 22 11     slli a2, a2, 1              Shift a2 left by 1 bit into a2, filling with zeros.
11F0  20 23 20     or a2, a3, a2               Set a2 to the bitwise OR of a3 and a2.

io/src/io.blood  ·  L11   pub fn buttons() -> u32 needs { Reg } {
11F3  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
11F5  00           Function alignment          Zero padding for four-byte function alignment.
11F6  00           Function alignment          Zero padding for four-byte function alignment.
11F7  00           Function alignment          Zero padding for four-byte function alignment.
```

## now_us

[io/src/io.blood · line 18](../../source/firmware/io/src/io.blood#L18) · 94 instruction bytes · 2 alignment bytes

```text

io/src/io.blood  ·  L18   pub fn now_us() -> u64 needs { Reg } {
11F8  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

io/src/io.blood  ·  L21   Reg.write(0x60023004,0x40000000)
11FB  21 65 FC     l32r a2, 0x4038001c         Load the 32-bit constant 0x60023000 into a2.  [constant at 0x0390]
11FE  31 65 FC     l32r a3, 0x40380020         Load the 32-bit constant 0x40000000 into a3.  [constant at 0x0394]
1201  C0 20 00     memw                        Order earlier memory accesses before later ones.
1204  39 12        s32i.n a3, a2, 4            Store the 32 bits of a3 at a2 + 4.

io/src/io.blood  ·  L22   while Reg.read(0x60023004) & 0x20000000 == 0 {}
1206  21 62 FC     l32r a2, 0x4038001c         Load the 32-bit constant 0x60023000 into a2.  [constant at 0x0390]
1209  C0 20 00     memw                        Order earlier memory accesses before later ones.
120C  28 12        l32i.n a2, a2, 4            Load 32 bits from a2 + 4 into a2.
120E  31 62 FC     l32r a3, 0x40380024         Load the 32-bit constant 0x20000000 into a3.  [constant at 0x0398]
1211  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
1214  56 22 00     bnez a2, 0x40380ea6         Jump to 0x40380ea6 if a2 is nonzero.  [target 0x121A]
1217  C6 FA FF     j 0x40380e92                Jump to 0x40380e92.  [target 0x1206]

io/src/io.blood  ·  L23   let lo = Reg.read(0x60023044)
121A  21 5D FC     l32r a2, 0x4038001c         Load the 32-bit constant 0x60023000 into a2.  [constant at 0x0390]
121D  C0 20 00     memw                        Order earlier memory accesses before later ones.
1220  22 22 11     l32i a2, a2, 68             Load 32 bits from a2 + 68 into a2.

io/src/io.blood  ·  L25   let hi = Reg.read(0x60023040)
1223  31 5B FC     l32r a3, 0x4038001c         Load the 32-bit constant 0x60023000 into a3.  [constant at 0x0390]
1226  C0 20 00     memw                        Order earlier memory accesses before later ones.
1229  32 23 10     l32i a3, a3, 64             Load 32 bits from a3 + 64 into a3.
122C  4D 03        mov.n a4, a3                Copy a3 to a4.

io/src/io.blood  ·  L26   let again = Reg.read(0x60023044)
122E  31 58 FC     l32r a3, 0x4038001c         Load the 32-bit constant 0x60023000 into a3.  [constant at 0x0390]
1231  C0 20 00     memw                        Order earlier memory accesses before later ones.
1234  32 23 11     l32i a3, a3, 68             Load 32 bits from a3 + 68 into a3.

io/src/io.blood  ·  L27   if lo == again { return ((hi.to_u64() << 32) | lo.to_u64()) >> 4 }
1237  37 92 13     bne a2, a3, 0x40380eda      Jump to 0x40380eda if a2 differs from a3.  [target 0x124E]
123A  3D 02        mov.n a3, a2                Copy a2 to a3.
123C  2D 04        mov.n a2, a4                Copy a4 to a2.
123E  20 44 41     srli a4, a2, 4              Shift a2 right by 4 bits into a4, filling with zeros.
1241  40 22 01     slli a2, a2, 28             Shift a2 left by 28 bits into a2, filling with zeros.
1244  30 34 41     srli a3, a3, 4              Shift a3 right by 4 bits into a3, filling with zeros.
1247  30 22 20     or a2, a2, a3               Set a2 to the bitwise OR of a2 and a3.
124A  3D 04        mov.n a3, a4                Copy a4 to a3.
124C  1D F0        retw.n                      Return to the caller and restore its register window.

io/src/io.blood  ·  L28   lo = again
124E  2D 03        mov.n a2, a3                Copy a3 to a2.

io/src/io.blood  ·  L24   loop {
1250  C6 F3 FF     j 0x40380eaf                Jump to 0x40380eaf.  [target 0x1223]

io/src/io.blood  ·  L18   pub fn now_us() -> u64 needs { Reg } {
1253  00 00 00     ill                         Trap if control falls through the timer retry loop.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1256  00           Function alignment          Zero padding for four-byte function alignment.
1257  00           Function alignment          Zero padding for four-byte function alignment.
```

## io__timer_low

[io/src/delay.blood · line 6](../../source/firmware/io/src/delay.blood#L6) · 59 instruction bytes · 1 alignment bytes

```text

io/src/delay.blood  ·  L6   fn timer_low() -> u32 needs { Reg } {
1258  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

io/src/delay.blood  ·  L7   Reg.write(0x60023004,0x40000000)
125B  21 4D FC     l32r a2, 0x4038001c         Load the 32-bit constant 0x60023000 into a2.  [constant at 0x0390]
125E  31 4D FC     l32r a3, 0x40380020         Load the 32-bit constant 0x40000000 into a3.  [constant at 0x0394]
1261  C0 20 00     memw                        Order earlier memory accesses before later ones.
1264  39 12        s32i.n a3, a2, 4            Store the 32 bits of a3 at a2 + 4.

io/src/delay.blood  ·  L8   for trial in 0..256u32 {
1266  32 A1 00     movi a3, 0x100              Set a3 to 256.
1269  0C 02        movi.n a2, 0                Set a2 to 0.
126B  37 B2 20     bgeu a2, a3, 0x40380f1b     Jump to 0x40380f1b if a2 is at least a3 (unsigned).  [target 0x128F]

io/src/delay.blood  ·  L9   if Reg.read(0x60023004) & 0x20000000 != 0 {
126E  41 48 FC     l32r a4, 0x4038001c         Load the 32-bit constant 0x60023000 into a4.  [constant at 0x0390]
1271  C0 20 00     memw                        Order earlier memory accesses before later ones.
1274  48 14        l32i.n a4, a4, 4            Load 32 bits from a4 + 4 into a4.
1276  51 48 FC     l32r a5, 0x40380024         Load the 32-bit constant 0x20000000 into a5.  [constant at 0x0398]
1279  50 44 10     and a4, a4, a5              Set a4 to the bitwise AND of a4 and a5.
127C  16 A4 00     beqz a4, 0x40380f16         Jump to 0x40380f16 if a4 is zero.  [target 0x128A]

io/src/delay.blood  ·  L10   return Reg.read(0x60023044)
127F  21 44 FC     l32r a2, 0x4038001c         Load the 32-bit constant 0x60023000 into a2.  [constant at 0x0390]
1282  C0 20 00     memw                        Order earlier memory accesses before later ones.
1285  22 22 11     l32i a2, a2, 68             Load 32 bits from a2 + 68 into a2.
1288  1D F0        retw.n                      Return to the caller and restore its register window.

io/src/delay.blood  ·  L8   for trial in 0..256u32 {
128A  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
128C  C6 F6 FF     j 0x40380ef7                Jump to 0x40380ef7.  [target 0x126B]

io/src/delay.blood  ·  L13   0
128F  0C 02        movi.n a2, 0                Set a2 to 0.

io/src/delay.blood  ·  L6   fn timer_low() -> u32 needs { Reg } {
1291  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1293  00           Function alignment          Zero padding for four-byte function alignment.
```

## delay_us

[io/src/delay.blood · line 17](../../source/firmware/io/src/delay.blood#L17) · 39 instruction bytes · 1 alignment bytes

```text

io/src/delay.blood  ·  L17   pub fn delay_us(us:u32) needs { Reg } {
1294  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

io/src/delay.blood  ·  L18   let first = timer_low()
1297  25 FC FF     call8 0x40380ee4            Call io__timer_low using an eight-register window shift.  [target 0x1258]
129A  4D 0A        mov.n a4, a10               Copy a10 to a4.

io/src/delay.blood  ·  L19   let ticks = us << 4
129C  C0 32 11     slli a3, a2, 4              Shift a2 left by 4 bits into a3, filling with zeros.

io/src/delay.blood  ·  L20   for spin in 0..(ticks+256) {
129F  22 A1 00     movi a2, 0x100              Set a2 to 256.
12A2  2A 53        add.n a5, a3, a2            Add a3 and a2 into a5.
12A4  0C 02        movi.n a2, 0                Set a2 to 0.
12A6  57 B2 0F     bgeu a2, a5, 0x40380f45     Jump to 0x40380f45 if a2 is at least a5 (unsigned).  [target 0x12B9]

io/src/delay.blood  ·  L21   if timer_low().wrapping_sub(first) >= ticks { return }
12A9  E5 FA FF     call8 0x40380ee4            Call io__timer_low using an eight-register window shift.  [target 0x1258]
12AC  40 6A C0     sub a6, a10, a4             Subtract a4 from a10 into a6.
12AF  37 36 01     bltu a6, a3, 0x40380f40     Jump to 0x40380f40 if a6 is less than a3 (unsigned).  [target 0x12B4]
12B2  1D F0        retw.n                      Return to the caller and restore its register window.

io/src/delay.blood  ·  L20   for spin in 0..(ticks+256) {
12B4  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
12B6  06 FB FF     j 0x40380f32                Jump to 0x40380f32.  [target 0x12A6]

io/src/delay.blood  ·  L17   pub fn delay_us(us:u32) needs { Reg } {
12B9  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
12BB  00           Function alignment          Zero padding for four-byte function alignment.
```

[Back to the firmware map](../bytes.md)
