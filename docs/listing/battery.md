# Battery

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x2384` through `0x2703`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[battery/src/battery.blood](../../source/firmware/battery/src/battery.blood) · [native/src/layout.blood](../../native/src/layout.blood)

## battery__configure

[battery/src/battery.blood · line 18](../../source/firmware/battery/src/battery.blood#L18) · 52 instruction bytes · 0 alignment bytes

```text

battery/src/battery.blood  ·  L18   fn configure(pin:u32) needs { Bus } {
2384  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L19   Bus.write32(0x60004074 + pin*4, 4)
2387  31 1E F8     l32r a3, 0x4038008c         Load the 32-bit constant 0x60004074 into a3.  [constant at 0x0400]
238A  E0 42 11     slli a4, a2, 2              Shift a2 left by 2 bits into a4, filling with zeros.
238D  4A 33        add.n a3, a3, a4            Add a3 and a4 into a3.
238F  0C 44        movi.n a4, 4                Set a4 to 4.
2391  C0 20 00     memw                        Order earlier memory accesses before later ones.
2394  49 03        s32i.n a4, a3, 0            Store the 32 bits of a4 at a3.

battery/src/battery.blood  ·  L20   Bus.write32(0x60004554 + pin*4, 0x500)
2396  31 1B F8     l32r a3, 0x40380090         Load the 32-bit constant 0x60004554 into a3.  [constant at 0x0404]
2399  E0 42 11     slli a4, a2, 2              Shift a2 left by 2 bits into a4, filling with zeros.
239C  4A 33        add.n a3, a3, a4            Add a3 and a4 into a3.
239E  42 A5 00     movi a4, 0x500              Set a4 to 1280.
23A1  C0 20 00     memw                        Order earlier memory accesses before later ones.
23A4  49 03        s32i.n a4, a3, 0            Store the 32 bits of a4 at a3.

battery/src/battery.blood  ·  L21   Bus.write32(0x60009004 + pin*4, 0x1b00)
23A6  31 18 F8     l32r a3, 0x40380094         Load the 32-bit constant 0x60009004 into a3.  [constant at 0x0408]
23A9  E0 22 11     slli a2, a2, 2              Shift a2 left by 2 bits into a2, filling with zeros.
23AC  2A 23        add.n a2, a3, a2            Add a3 and a2 into a2.
23AE  31 11 F8     l32r a3, 0x40380080         Load the 32-bit constant 0x00001b00 into a3.  [constant at 0x03F4]
23B1  C0 20 00     memw                        Order earlier memory accesses before later ones.
23B4  39 02        s32i.n a3, a2, 0            Store the 32 bits of a3 at a2.

battery/src/battery.blood  ·  L18   fn configure(pin:u32) needs { Bus } {
23B6  1D F0        retw.n                      Return to the caller and restore its register window.
```

## battery__wait_half

[battery/src/battery.blood · line 25](../../source/firmware/battery/src/battery.blood#L25) · 10 instruction bytes · 2 alignment bytes

```text

battery/src/battery.blood  ·  L25   fn wait_half() needs { Bus } { Bus.delay_us(5) }
23B8  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
23BB  0C 5A        movi.n a10, 5               Set a10 to 5.
23BD  65 ED FE     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]
23C0  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
23C2  00           Function alignment          Zero padding for four-byte function alignment.
23C3  00           Function alignment          Zero padding for four-byte function alignment.
```

## battery__raise_clock

[battery/src/battery.blood · line 28](../../source/firmware/battery/src/battery.blood#L28) · 57 instruction bytes · 3 alignment bytes

```text

battery/src/battery.blood  ·  L28   fn raise_clock() -> bool needs { Bus } {
23C4  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L12   priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
23C7  21 09 F8     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L10   priv const SCL:u32 = 0x4000 // GPIO14
23CA  31 0C F8     l32r a3, 0x40380088         Load the 32-bit constant 0x00004000 into a3.  [constant at 0x03FC]

battery/src/battery.blood  ·  L29   Bus.write32(RELEASE,SCL)
23CD  C0 20 00     memw                        Order earlier memory accesses before later ones.
23D0  39 A2        s32i.n a3, a2, 40           Store the 32 bits of a3 at a2 + 40.

battery/src/battery.blood  ·  L30   for i in 0..250u32 {
23D2  32 A0 FA     movi a3, 250                Set a3 to 250.
23D5  0C 02        movi.n a2, 0                Set a2 to 0.
23D7  37 B2 1E     bgeu a2, a3, 0x40382085     Jump to 0x40382085 if a2 is at least a3 (unsigned).  [target 0x23F9]

battery/src/battery.blood  ·  L13   priv const INPUT:u32 = 0x6000403c
23DA  41 04 F8     l32r a4, 0x40380078         Load the 32-bit constant 0x60004000 into a4.  [constant at 0x03EC]

battery/src/battery.blood  ·  L31   if Bus.read32(INPUT) & SCL != 0 { return true }
23DD  C0 20 00     memw                        Order earlier memory accesses before later ones.
23E0  48 F4        l32i.n a4, a4, 60           Load 32 bits from a4 + 60 into a4.

battery/src/battery.blood  ·  L10   priv const SCL:u32 = 0x4000 // GPIO14
23E2  51 06 F8     l32r a5, 0x40380088         Load the 32-bit constant 0x00004000 into a5.  [constant at 0x03FC]

battery/src/battery.blood  ·  L31   if Bus.read32(INPUT) & SCL != 0 { return true }
23E5  50 44 10     and a4, a4, a5              Set a4 to the bitwise AND of a4 and a5.
23E8  16 34 00     beqz a4, 0x4038207b         Jump to 0x4038207b if a4 is zero.  [target 0x23EF]
23EB  0C 12        movi.n a2, 1                Set a2 to 1.
23ED  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L32   Bus.delay_us(1)
23EF  0C 1A        movi.n a10, 1               Set a10 to 1.
23F1  25 EA FE     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

battery/src/battery.blood  ·  L30   for i in 0..250u32 {
23F4  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
23F6  46 F7 FF     j 0x40382063                Jump to 0x40382063.  [target 0x23D7]

battery/src/battery.blood  ·  L34   false
23F9  0C 02        movi.n a2, 0                Set a2 to 0.

battery/src/battery.blood  ·  L28   fn raise_clock() -> bool needs { Bus } {
23FB  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
23FD  00           Function alignment          Zero padding for four-byte function alignment.
23FE  00           Function alignment          Zero padding for four-byte function alignment.
23FF  00           Function alignment          Zero padding for four-byte function alignment.
```

## battery__start

[battery/src/battery.blood · line 37](../../source/firmware/battery/src/battery.blood#L37) · 80 instruction bytes · 0 alignment bytes

```text

battery/src/battery.blood  ·  L37   fn start() -> bool needs { Bus } {
2400  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L12   priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2403  21 FA F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L9   priv const SDA:u32 = 0x8000 // GPIO15
2406  31 0F F8     l32r a3, 0x403800d0         Load the 32-bit constant 0x00008000 into a3.  [constant at 0x0444]

battery/src/battery.blood  ·  L38   Bus.write32(RELEASE,SDA)
2409  C0 20 00     memw                        Order earlier memory accesses before later ones.
240C  39 A2        s32i.n a3, a2, 40           Store the 32 bits of a3 at a2 + 40.

battery/src/battery.blood  ·  L39   wait_half()
240E  A5 FA FF     call8 0x40382044            Call battery__wait_half using an eight-register window shift.  [target 0x23B8]

battery/src/battery.blood  ·  L40   if !raise_clock() { return false }
2411  25 FB FF     call8 0x40382050            Call battery__raise_clock using an eight-register window shift.  [target 0x23C4]
2414  56 3A 00     bnez a10, 0x403820a7        Jump to 0x403820a7 if a10 is nonzero.  [target 0x241B]
2417  0C 02        movi.n a2, 0                Set a2 to 0.
2419  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L41   wait_half()
241B  E5 F9 FF     call8 0x40382044            Call battery__wait_half using an eight-register window shift.  [target 0x23B8]

battery/src/battery.blood  ·  L13   priv const INPUT:u32 = 0x6000403c
241E  21 F3 F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L43   if Bus.read32(INPUT) & SDA == 0 { return false }
2421  C0 20 00     memw                        Order earlier memory accesses before later ones.
2424  28 F2        l32i.n a2, a2, 60           Load 32 bits from a2 + 60 into a2.

battery/src/battery.blood  ·  L9   priv const SDA:u32 = 0x8000 // GPIO15
2426  31 07 F8     l32r a3, 0x403800d0         Load the 32-bit constant 0x00008000 into a3.  [constant at 0x0444]

battery/src/battery.blood  ·  L43   if Bus.read32(INPUT) & SDA == 0 { return false }
2429  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
242C  56 32 00     bnez a2, 0x403820bf         Jump to 0x403820bf if a2 is nonzero.  [target 0x2433]
242F  0C 02        movi.n a2, 0                Set a2 to 0.
2431  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L11   priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2433  21 EE F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L9   priv const SDA:u32 = 0x8000 // GPIO15
2436  31 03 F8     l32r a3, 0x403800d0         Load the 32-bit constant 0x00008000 into a3.  [constant at 0x0444]

battery/src/battery.blood  ·  L44   Bus.write32(LOW,SDA)
2439  C0 20 00     memw                        Order earlier memory accesses before later ones.
243C  39 92        s32i.n a3, a2, 36           Store the 32 bits of a3 at a2 + 36.

battery/src/battery.blood  ·  L45   wait_half()
243E  A5 F7 FF     call8 0x40382044            Call battery__wait_half using an eight-register window shift.  [target 0x23B8]

battery/src/battery.blood  ·  L11   priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2441  21 EA F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L10   priv const SCL:u32 = 0x4000 // GPIO14
2444  31 EE F7     l32r a3, 0x40380088         Load the 32-bit constant 0x00004000 into a3.  [constant at 0x03FC]

battery/src/battery.blood  ·  L46   Bus.write32(LOW,SCL)
2447  C0 20 00     memw                        Order earlier memory accesses before later ones.
244A  39 92        s32i.n a3, a2, 36           Store the 32 bits of a3 at a2 + 36.

battery/src/battery.blood  ·  L47   true
244C  0C 12        movi.n a2, 1                Set a2 to 1.

battery/src/battery.blood  ·  L37   fn start() -> bool needs { Bus } {
244E  1D F0        retw.n                      Return to the caller and restore its register window.
```

## battery__stop

[battery/src/battery.blood · line 50](../../source/firmware/battery/src/battery.blood#L50) · 81 instruction bytes · 3 alignment bytes

```text

battery/src/battery.blood  ·  L50   fn stop() -> bool needs { Bus } {
2450  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L11   priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2453  21 E6 F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L10   priv const SCL:u32 = 0x4000 // GPIO14
2456  31 E9 F7     l32r a3, 0x40380088         Load the 32-bit constant 0x00004000 into a3.  [constant at 0x03FC]

battery/src/battery.blood  ·  L51   Bus.write32(LOW,SCL)
2459  C0 20 00     memw                        Order earlier memory accesses before later ones.
245C  39 92        s32i.n a3, a2, 36           Store the 32 bits of a3 at a2 + 36.

battery/src/battery.blood  ·  L11   priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
245E  21 E3 F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L9   priv const SDA:u32 = 0x8000 // GPIO15
2461  31 F8 F7     l32r a3, 0x403800d0         Load the 32-bit constant 0x00008000 into a3.  [constant at 0x0444]

battery/src/battery.blood  ·  L52   Bus.write32(LOW,SDA)
2464  C0 20 00     memw                        Order earlier memory accesses before later ones.
2467  39 92        s32i.n a3, a2, 36           Store the 32 bits of a3 at a2 + 36.

battery/src/battery.blood  ·  L53   wait_half()
2469  E5 F4 FF     call8 0x40382044            Call battery__wait_half using an eight-register window shift.  [target 0x23B8]

battery/src/battery.blood  ·  L54   let high = raise_clock()
246C  65 F5 FF     call8 0x40382050            Call battery__raise_clock using an eight-register window shift.  [target 0x23C4]
246F  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L55   wait_half()
2471  65 F4 FF     call8 0x40382044            Call battery__wait_half using an eight-register window shift.  [target 0x23B8]

battery/src/battery.blood  ·  L12   priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2474  31 DE F7     l32r a3, 0x40380078         Load the 32-bit constant 0x60004000 into a3.  [constant at 0x03EC]

battery/src/battery.blood  ·  L9   priv const SDA:u32 = 0x8000 // GPIO15
2477  41 F3 F7     l32r a4, 0x403800d0         Load the 32-bit constant 0x00008000 into a4.  [constant at 0x0444]

battery/src/battery.blood  ·  L56   Bus.write32(RELEASE,SDA)
247A  C0 20 00     memw                        Order earlier memory accesses before later ones.
247D  49 A3        s32i.n a4, a3, 40           Store the 32 bits of a4 at a3 + 40.

battery/src/battery.blood  ·  L57   wait_half()
247F  A5 F3 FF     call8 0x40382044            Call battery__wait_half using an eight-register window shift.  [target 0x23B8]

battery/src/battery.blood  ·  L58   high && (Bus.read32(INPUT) & (SDA | SCL)) == (SDA | SCL)
2482  0C 03        movi.n a3, 0                Set a3 to 0.
2484  16 52 01     beqz a2, 0x40382129         Jump to 0x40382129 if a2 is zero.  [target 0x249D]

battery/src/battery.blood  ·  L13   priv const INPUT:u32 = 0x6000403c
2487  21 D9 F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L58   high && (Bus.read32(INPUT) & (SDA | SCL)) == (SDA | SCL)
248A  C0 20 00     memw                        Order earlier memory accesses before later ones.
248D  28 F2        l32i.n a2, a2, 60           Load 32 bits from a2 + 60 into a2.
248F  41 32 F8     l32r a4, 0x403801e4         Load the 32-bit constant 0x0000c000 into a4.  [constant at 0x0558]
2492  40 22 10     and a2, a2, a4              Set a2 to the bitwise AND of a2 and a4.
2495  41 30 F8     l32r a4, 0x403801e4         Load the 32-bit constant 0x0000c000 into a4.  [constant at 0x0558]
2498  47 92 01     bne a2, a4, 0x40382129      Jump to 0x40382129 if a2 differs from a4.  [target 0x249D]
249B  0C 13        movi.n a3, 1                Set a3 to 1.

battery/src/battery.blood  ·  L50   fn stop() -> bool needs { Bus } {
249D  2D 03        mov.n a2, a3                Copy a3 to a2.
249F  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
24A1  00           Function alignment          Zero padding for four-byte function alignment.
24A2  00           Function alignment          Zero padding for four-byte function alignment.
24A3  00           Function alignment          Zero padding for four-byte function alignment.
```

## battery__bit

[battery/src/battery.blood · line 63](../../source/firmware/battery/src/battery.blood#L63) · 76 instruction bytes · 0 alignment bytes

```text

battery/src/battery.blood  ·  L63   fn bit(high:bool) -> i32 needs { Bus } {
24A4  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L64   Bus.write32(if high { RELEASE } else { LOW }, SDA)
24A7  16 52 00     beqz a2, 0x4038213c         Jump to 0x4038213c if a2 is zero.  [target 0x24B0]
24AA  21 2C F8     l32r a2, 0x403801e8         Load the 32-bit constant 0x60004028 into a2.  [constant at 0x055C]
24AD  86 00 00     j 0x4038213f                Jump to 0x4038213f.  [target 0x24B3]
24B0  21 2C F8     l32r a2, 0x403801ec         Load the 32-bit constant 0x60004024 into a2.  [constant at 0x0560]

battery/src/battery.blood  ·  L9   priv const SDA:u32 = 0x8000 // GPIO15
24B3  31 E4 F7     l32r a3, 0x403800d0         Load the 32-bit constant 0x00008000 into a3.  [constant at 0x0444]

battery/src/battery.blood  ·  L64   Bus.write32(if high { RELEASE } else { LOW }, SDA)
24B6  C0 20 00     memw                        Order earlier memory accesses before later ones.
24B9  39 02        s32i.n a3, a2, 0            Store the 32 bits of a3 at a2.

battery/src/battery.blood  ·  L65   wait_half()
24BB  E5 EF FF     call8 0x40382044            Call battery__wait_half using an eight-register window shift.  [target 0x23B8]

battery/src/battery.blood  ·  L66   if !raise_clock() { return -1 }
24BE  65 F0 FF     call8 0x40382050            Call battery__raise_clock using an eight-register window shift.  [target 0x23C4]
24C1  56 3A 00     bnez a10, 0x40382154        Jump to 0x40382154 if a10 is nonzero.  [target 0x24C8]
24C4  7C F2        movi.n a2, -1               Set a2 to -1.
24C6  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L67   wait_half()
24C8  E5 EE FF     call8 0x40382044            Call battery__wait_half using an eight-register window shift.  [target 0x23B8]

battery/src/battery.blood  ·  L13   priv const INPUT:u32 = 0x6000403c
24CB  21 C8 F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L68   let sampled = if Bus.read32(INPUT) & SDA == 0 { 0i32 } else { 1i32 }
24CE  C0 20 00     memw                        Order earlier memory accesses before later ones.
24D1  28 F2        l32i.n a2, a2, 60           Load 32 bits from a2 + 60 into a2.

battery/src/battery.blood  ·  L9   priv const SDA:u32 = 0x8000 // GPIO15
24D3  31 DC F7     l32r a3, 0x403800d0         Load the 32-bit constant 0x00008000 into a3.  [constant at 0x0444]

battery/src/battery.blood  ·  L68   let sampled = if Bus.read32(INPUT) & SDA == 0 { 0i32 } else { 1i32 }
24D6  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
24D9  56 42 00     bnez a2, 0x4038216d         Jump to 0x4038216d if a2 is nonzero.  [target 0x24E1]
24DC  0C 02        movi.n a2, 0                Set a2 to 0.
24DE  46 00 00     j 0x4038216f                Jump to 0x4038216f.  [target 0x24E3]
24E1  0C 12        movi.n a2, 1                Set a2 to 1.

battery/src/battery.blood  ·  L11   priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
24E3  31 C2 F7     l32r a3, 0x40380078         Load the 32-bit constant 0x60004000 into a3.  [constant at 0x03EC]

battery/src/battery.blood  ·  L10   priv const SCL:u32 = 0x4000 // GPIO14
24E6  41 C5 F7     l32r a4, 0x40380088         Load the 32-bit constant 0x00004000 into a4.  [constant at 0x03FC]

battery/src/battery.blood  ·  L69   Bus.write32(LOW,SCL)
24E9  C0 20 00     memw                        Order earlier memory accesses before later ones.
24EC  49 93        s32i.n a4, a3, 36           Store the 32 bits of a4 at a3 + 36.

battery/src/battery.blood  ·  L63   fn bit(high:bool) -> i32 needs { Bus } {
24EE  1D F0        retw.n                      Return to the caller and restore its register window.
```

## battery__send

[battery/src/battery.blood · line 74](../../source/firmware/battery/src/battery.blood#L74) · 84 instruction bytes · 0 alignment bytes

```text

battery/src/battery.blood  ·  L74   fn send(byte:u32) -> bool needs { Bus } {
24F0  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
24F3  4D 02        mov.n a4, a2                Copy a2 to a4.

battery/src/battery.blood  ·  L75   for i in 0..8u32 {
24F5  0C 85        movi.n a5, 8                Set a5 to 8.
24F7  0C 02        movi.n a2, 0                Set a2 to 0.
24F9  57 B2 39     bgeu a2, a5, 0x403821c2     Jump to 0x403821c2 if a2 is at least a5 (unsigned).  [target 0x2536]

battery/src/battery.blood  ·  L76   let high = byte & (128 >> i) != 0
24FC  32 A0 80     movi a3, 128                Set a3 to 128.
24FF  00 02 40     ssr a2                      Set the right shift amount from the low five bits of a2.
2502  30 30 91     srl a3, a3                  Shift a3 right by the prepared shift amount into a3, filling with zeros.
2505  30 34 10     and a3, a4, a3              Set a3 to the bitwise AND of a4 and a3.
2508  56 43 00     bnez a3, 0x4038219c         Jump to 0x4038219c if a3 is nonzero.  [target 0x2510]
250B  0C 03        movi.n a3, 0                Set a3 to 0.
250D  46 00 00     j 0x4038219e                Jump to 0x4038219e.  [target 0x2512]
2510  0C 13        movi.n a3, 1                Set a3 to 1.

battery/src/battery.blood  ·  L77   let value = bit(high)
2512  AD 03        mov.n a10, a3               Copy a3 to a10.
2514  E5 F8 FF     call8 0x40382130            Call battery__bit using an eight-register window shift.  [target 0x24A4]
2517  6D 0A        mov.n a6, a10               Copy a10 to a6.

battery/src/battery.blood  ·  L78   if value < 0 || ((value == 1) != high) { return false }
2519  0C 07        movi.n a7, 0                Set a7 to 0.
251B  77 26 0E     blt a6, a7, 0x403821b9      Jump to 0x403821b9 if a6 is less than a7 (signed).  [target 0x252D]
251E  0C 17        movi.n a7, 1                Set a7 to 1.
2520  77 16 04     beq a6, a7, 0x403821b4      Jump to 0x403821b4 if a6 equals a7.  [target 0x2528]
2523  0C 06        movi.n a6, 0                Set a6 to 0.
2525  46 00 00     j 0x403821b6                Jump to 0x403821b6.  [target 0x252A]
2528  0C 16        movi.n a6, 1                Set a6 to 1.
252A  37 16 03     beq a6, a3, 0x403821bd      Jump to 0x403821bd if a6 equals a3.  [target 0x2531]
252D  0C 02        movi.n a2, 0                Set a2 to 0.
252F  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L75   for i in 0..8u32 {
2531  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
2533  86 F0 FF     j 0x40382185                Jump to 0x40382185.  [target 0x24F9]

battery/src/battery.blood  ·  L80   bit(true) == 0
2536  0C 1A        movi.n a10, 1               Set a10 to 1.
2538  A5 F6 FF     call8 0x40382130            Call battery__bit using an eight-register window shift.  [target 0x24A4]
253B  0C 02        movi.n a2, 0                Set a2 to 0.
253D  56 1A 00     bnez a10, 0x403821ce        Jump to 0x403821ce if a10 is nonzero.  [target 0x2542]
2540  0C 12        movi.n a2, 1                Set a2 to 1.

battery/src/battery.blood  ·  L74   fn send(byte:u32) -> bool needs { Bus } {
2542  1D F0        retw.n                      Return to the caller and restore its register window.
```

## battery__receive

[battery/src/battery.blood · line 84](../../source/firmware/battery/src/battery.blood#L84) · 54 instruction bytes · 2 alignment bytes

```text

battery/src/battery.blood  ·  L84   fn receive() -> i32 needs { Bus } {
2544  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L85   let value = 0i32
2547  0C 02        movi.n a2, 0                Set a2 to 0.

battery/src/battery.blood  ·  L86   for i in 0..8u32 {
2549  0C 84        movi.n a4, 8                Set a4 to 8.
254B  0C 03        movi.n a3, 0                Set a3 to 0.
254D  47 B3 19     bgeu a3, a4, 0x403821f6     Jump to 0x403821f6 if a3 is at least a4 (unsigned).  [target 0x256A]

battery/src/battery.blood  ·  L87   let next = bit(true)
2550  0C 1A        movi.n a10, 1               Set a10 to 1.
2552  25 F5 FF     call8 0x40382130            Call battery__bit using an eight-register window shift.  [target 0x24A4]
2555  5D 0A        mov.n a5, a10               Copy a10 to a5.

battery/src/battery.blood  ·  L88   if next < 0 { return -1 }
2557  0C 06        movi.n a6, 0                Set a6 to 0.
2559  67 A5 03     bge a5, a6, 0x403821ec      Jump to 0x403821ec if a5 is at least a6 (signed).  [target 0x2560]
255C  7C F2        movi.n a2, -1               Set a2 to -1.
255E  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L89   value = value*2 + next
2560  F0 22 11     slli a2, a2, 1              Shift a2 left by 1 bit into a2, filling with zeros.
2563  5A 22        add.n a2, a2, a5            Add a2 and a5 into a2.

battery/src/battery.blood  ·  L86   for i in 0..8u32 {
2565  1B 33        addi.n a3, a3, 1            Add 1 to a3 and store in a3.
2567  86 F8 FF     j 0x403821d9                Jump to 0x403821d9.  [target 0x254D]

battery/src/battery.blood  ·  L92   if bit(true) != 1 { return -1 }
256A  0C 1A        movi.n a10, 1               Set a10 to 1.
256C  65 F3 FF     call8 0x40382130            Call battery__bit using an eight-register window shift.  [target 0x24A4]
256F  0C 13        movi.n a3, 1                Set a3 to 1.
2571  37 1A 03     beq a10, a3, 0x40382204     Jump to 0x40382204 if a10 equals a3.  [target 0x2578]
2574  7C F2        movi.n a2, -1               Set a2 to -1.
2576  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L84   fn receive() -> i32 needs { Bus } {
2578  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
257A  00           Function alignment          Zero padding for four-byte function alignment.
257B  00           Function alignment          Zero padding for four-byte function alignment.
```

## battery__transaction

[battery/src/battery.blood · line 97](../../source/firmware/battery/src/battery.blood#L97) · 99 instruction bytes · 1 alignment bytes

```text

battery/src/battery.blood  ·  L97   fn transaction(address:u32, reg:u32, data:i32) -> i32 needs { Bus } {
257C  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
257F  5D 03        mov.n a5, a3                Copy a3 to a5.
2581  3D 02        mov.n a3, a2                Copy a2 to a3.

battery/src/battery.blood  ·  L98   if !start() {
2583  E5 E7 FF     call8 0x4038208c            Call battery__start using an eight-register window shift.  [target 0x2400]
2586  56 EA 00     bnez a10, 0x40382224        Jump to 0x40382224 if a10 is nonzero.  [target 0x2598]

battery/src/battery.blood  ·  L12   priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2589  21 98 F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L99   Bus.write32(RELEASE,SCL | SDA)
258C  31 F3 F7     l32r a3, 0x403801e4         Load the 32-bit constant 0x0000c000 into a3.  [constant at 0x0558]
258F  C0 20 00     memw                        Order earlier memory accesses before later ones.
2592  39 A2        s32i.n a3, a2, 40           Store the 32 bits of a3 at a2 + 40.

battery/src/battery.blood  ·  L100   return -1
2594  7C F2        movi.n a2, -1               Set a2 to -1.
2596  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L102   let result = -1i32
2598  7C F2        movi.n a2, -1               Set a2 to -1.

battery/src/battery.blood  ·  L103   if send(address*2) && send(reg) {
259A  F0 A3 11     slli a10, a3, 1             Shift a3 left by 1 bit into a10, filling with zeros.
259D  25 F5 FF     call8 0x4038217c            Call battery__send using an eight-register window shift.  [target 0x24F0]
25A0  16 FA 02     beqz a10, 0x4038225f        Jump to 0x4038225f if a10 is zero.  [target 0x25D3]
25A3  AD 05        mov.n a10, a5               Copy a5 to a10.
25A5  A5 F4 FF     call8 0x4038217c            Call battery__send using an eight-register window shift.  [target 0x24F0]
25A8  16 7A 02     beqz a10, 0x4038225f        Jump to 0x4038225f if a10 is zero.  [target 0x25D3]

battery/src/battery.blood  ·  L104   if data >= 0 {
25AB  0C 05        movi.n a5, 0                Set a5 to 0.
25AD  57 24 0C     blt a4, a5, 0x40382249      Jump to 0x40382249 if a4 is less than a5 (signed).  [target 0x25BD]

battery/src/battery.blood  ·  L105   if send(data.to_u32()) { result = 0 }
25B0  AD 04        mov.n a10, a4               Copy a4 to a10.
25B2  E5 F3 FF     call8 0x4038217c            Call battery__send using an eight-register window shift.  [target 0x24F0]
25B5  16 1A 00     beqz a10, 0x40382246        Jump to 0x40382246 if a10 is zero.  [target 0x25BA]
25B8  0C 02        movi.n a2, 0                Set a2 to 0.

battery/src/battery.blood  ·  L104   if data >= 0 {
25BA  46 05 00     j 0x4038225f                Jump to 0x4038225f.  [target 0x25D3]

battery/src/battery.blood  ·  L106   } else if start() && send(address*2+1) {
25BD  25 E4 FF     call8 0x4038208c            Call battery__start using an eight-register window shift.  [target 0x2400]
25C0  16 FA 00     beqz a10, 0x4038225f        Jump to 0x4038225f if a10 is zero.  [target 0x25D3]
25C3  F0 33 11     slli a3, a3, 1              Shift a3 left by 1 bit into a3, filling with zeros.
25C6  1B A3        addi.n a10, a3, 1           Add 1 to a3 and store in a10.
25C8  65 F2 FF     call8 0x4038217c            Call battery__send using an eight-register window shift.  [target 0x24F0]
25CB  16 4A 00     beqz a10, 0x4038225f        Jump to 0x4038225f if a10 is zero.  [target 0x25D3]

battery/src/battery.blood  ·  L107   result = receive()
25CE  65 F7 FF     call8 0x403821d0            Call battery__receive using an eight-register window shift.  [target 0x2544]
25D1  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L110   if !stop() { return -1 }
25D3  E5 E7 FF     call8 0x403820dc            Call battery__stop using an eight-register window shift.  [target 0x2450]
25D6  56 3A 00     bnez a10, 0x40382269        Jump to 0x40382269 if a10 is nonzero.  [target 0x25DD]
25D9  7C F2        movi.n a2, -1               Set a2 to -1.
25DB  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L97   fn transaction(address:u32, reg:u32, data:i32) -> i32 needs { Bus } {
25DD  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
25DF  00           Function alignment          Zero padding for four-byte function alignment.
```

## battery__read

[battery/src/battery.blood · line 114](../../source/firmware/battery/src/battery.blood#L114) · 16 instruction bytes · 0 alignment bytes

```text

battery/src/battery.blood  ·  L114   fn read(address:u32, reg:u32) -> i32 needs { Bus } {
25E0  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L115   transaction(address,reg,-1)
25E3  7C FC        movi.n a12, -1              Set a12 to -1.
25E5  AD 02        mov.n a10, a2               Copy a2 to a10.
25E7  BD 03        mov.n a11, a3               Copy a3 to a11.
25E9  25 F9 FF     call8 0x40382208            Call battery__transaction using an eight-register window shift.  [target 0x257C]
25EC  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L114   fn read(address:u32, reg:u32) -> i32 needs { Bus } {
25EE  1D F0        retw.n                      Return to the caller and restore its register window.
```

## battery_init

[battery/src/battery.blood · line 121](../../source/firmware/battery/src/battery.blood#L121) · 160 instruction bytes · 0 alignment bytes

```text

battery/src/battery.blood  ·  L121   pub fn battery_init() needs { Bus } {
25F0  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L12   priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
25F3  21 7E F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]

battery/src/battery.blood  ·  L122   Bus.write32(RELEASE,SCL | SDA)
25F6  31 D8 F7     l32r a3, 0x403801e4         Load the 32-bit constant 0x0000c000 into a3.  [constant at 0x0558]
25F9  C0 20 00     memw                        Order earlier memory accesses before later ones.
25FC  39 A2        s32i.n a3, a2, 40           Store the 32 bits of a3 at a2 + 40.

battery/src/battery.blood  ·  L123   Bus.write32(0x6000400c,SCL | SDA)
25FE  21 7B F7     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
2601  31 D5 F7     l32r a3, 0x403801e4         Load the 32-bit constant 0x0000c000 into a3.  [constant at 0x0558]
2604  C0 20 00     memw                        Order earlier memory accesses before later ones.
2607  39 32        s32i.n a3, a2, 12           Store the 32 bits of a3 at a2 + 12.

battery/src/battery.blood  ·  L124   configure(15)
2609  0C FA        movi.n a10, 15              Set a10 to 15.
260B  A5 D7 FF     call8 0x40382010            Call battery__configure using an eight-register window shift.  [target 0x2384]

battery/src/battery.blood  ·  L125   configure(14)
260E  0C EA        movi.n a10, 14              Set a10 to 14.
2610  25 D7 FF     call8 0x40382010            Call battery__configure using an eight-register window shift.  [target 0x2384]

battery/src/battery.blood  ·  L126   if read(0x6b,0) == 5 {
2613  A2 A0 6B     movi a10, 107               Set a10 to 107.
2616  0C 0B        movi.n a11, 0               Set a11 to 0.
2618  65 FC FF     call8 0x4038226c            Call battery__read using an eight-register window shift.  [target 0x25E0]
261B  0C 52        movi.n a2, 5                Set a2 to 5.
261D  27 9A 38     bne a10, a2, 0x403822e5     Jump to 0x403822e5 if a10 differs from a2.  [target 0x2659]

battery/src/battery.blood  ·  L127   let r8 = read(0x6b,8)
2620  A2 A0 6B     movi a10, 107               Set a10 to 107.
2623  0C 8B        movi.n a11, 8               Set a11 to 8.
2625  A5 FB FF     call8 0x4038226c            Call battery__read using an eight-register window shift.  [target 0x25E0]
2628  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L128   if r8 >= 0 { let _ = transaction(0x6b,8,r8 & 252) }
262A  0C 03        movi.n a3, 0                Set a3 to 0.
262C  37 22 0D     blt a2, a3, 0x403822c9      Jump to 0x403822c9 if a2 is less than a3 (signed).  [target 0x263D]
262F  A2 A0 6B     movi a10, 107               Set a10 to 107.
2632  0C 8B        movi.n a11, 8               Set a11 to 8.
2634  32 A0 FC     movi a3, 252                Set a3 to 252.
2637  30 C2 10     and a12, a2, a3             Set a12 to the bitwise AND of a2 and a3.
263A  25 F4 FF     call8 0x40382208            Call battery__transaction using an eight-register window shift.  [target 0x257C]

battery/src/battery.blood  ·  L129   let r2 = read(0x6b,2)
263D  A2 A0 6B     movi a10, 107               Set a10 to 107.
2640  0C 2B        movi.n a11, 2               Set a11 to 2.
2642  E5 F9 FF     call8 0x4038226c            Call battery__read using an eight-register window shift.  [target 0x25E0]
2645  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L130   if r2 >= 0 { let _ = transaction(0x6b,2,r2 | 2) }
2647  0C 03        movi.n a3, 0                Set a3 to 0.
2649  37 22 0C     blt a2, a3, 0x403822e5      Jump to 0x403822e5 if a2 is less than a3 (signed).  [target 0x2659]
264C  A2 A0 6B     movi a10, 107               Set a10 to 107.
264F  0C 2B        movi.n a11, 2               Set a11 to 2.
2651  0C 23        movi.n a3, 2                Set a3 to 2.
2653  30 C2 20     or a12, a2, a3              Set a12 to the bitwise OR of a2 and a3.
2656  65 F2 FF     call8 0x40382208            Call battery__transaction using an eight-register window shift.  [target 0x257C]

battery/src/battery.blood  ·  L132   if read(0x40,1) >= 0 {
2659  4C 0A        movi.n a10, 64              Set a10 to 64.
265B  0C 1B        movi.n a11, 1               Set a11 to 1.
265D  25 F8 FF     call8 0x4038226c            Call battery__read using an eight-register window shift.  [target 0x25E0]
2660  0C 02        movi.n a2, 0                Set a2 to 0.
2662  27 2A 28     blt a10, a2, 0x4038231a     Jump to 0x4038231a if a10 is less than a2 (signed).  [target 0x268E]

battery/src/battery.blood  ·  L133   for r in 0x47u32..0x4du32 { let _ = transaction(0x40,r,255) }
2665  4C D3        movi.n a3, 77               Set a3 to 77.
2667  4C 72        movi.n a2, 71               Set a2 to 71.
2669  37 B2 0E     bgeu a2, a3, 0x40382307     Jump to 0x40382307 if a2 is at least a3 (unsigned).  [target 0x267B]
266C  4C 0A        movi.n a10, 64              Set a10 to 64.
266E  C2 A0 FF     movi a12, 255               Set a12 to 255.
2671  BD 02        mov.n a11, a2               Copy a2 to a11.
2673  A5 F0 FF     call8 0x40382208            Call battery__transaction using an eight-register window shift.  [target 0x257C]
2676  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
2678  46 FB FF     j 0x403822f5                Jump to 0x403822f5.  [target 0x2669]

battery/src/battery.blood  ·  L134   let _ = transaction(0x40,1,127)
267B  4C 0A        movi.n a10, 64              Set a10 to 64.
267D  0C 1B        movi.n a11, 1               Set a11 to 1.
267F  C2 A0 7F     movi a12, 127               Set a12 to 127.
2682  A5 EF FF     call8 0x40382208            Call battery__transaction using an eight-register window shift.  [target 0x257C]

battery/src/battery.blood  ·  L135   let _ = transaction(0x40,6,7)
2685  4C 0A        movi.n a10, 64              Set a10 to 64.
2687  0C 6B        movi.n a11, 6               Set a11 to 6.
2689  0C 7C        movi.n a12, 7               Set a12 to 7.
268B  25 EF FF     call8 0x40382208            Call battery__transaction using an eight-register window shift.  [target 0x257C]

battery/src/battery.blood  ·  L121   pub fn battery_init() needs { Bus } {
268E  1D F0        retw.n                      Return to the caller and restore its register window.
```

## battery_only

[battery/src/battery.blood · line 140](../../source/firmware/battery/src/battery.blood#L140) · 36 instruction bytes · 0 alignment bytes

```text

battery/src/battery.blood  ·  L140   pub fn battery_only() -> i32 needs { Bus } {
2690  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L14   priv const PMIC:u32 = 0x34
2693  3C 4A        movi.n a10, 52              Set a10 to 52.

battery/src/battery.blood  ·  L141   let value = read(PMIC,0)
2695  0C 0B        movi.n a11, 0               Set a11 to 0.
2697  A5 F4 FF     call8 0x4038226c            Call battery__read using an eight-register window shift.  [target 0x25E0]
269A  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L142   if value >= 0 && (value & 40) == 8 { 1 } else { 0 }
269C  0C 03        movi.n a3, 0                Set a3 to 0.
269E  37 22 0E     blt a2, a3, 0x4038233c      Jump to 0x4038233c if a2 is less than a3 (signed).  [target 0x26B0]
26A1  2C 83        movi.n a3, 40               Set a3 to 40.
26A3  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
26A6  0C 83        movi.n a3, 8                Set a3 to 8.
26A8  37 92 04     bne a2, a3, 0x4038233c      Jump to 0x4038233c if a2 differs from a3.  [target 0x26B0]
26AB  0C 12        movi.n a2, 1                Set a2 to 1.
26AD  46 00 00     j 0x4038233e                Jump to 0x4038233e.  [target 0x26B2]
26B0  0C 02        movi.n a2, 0                Set a2 to 0.

battery/src/battery.blood  ·  L140   pub fn battery_only() -> i32 needs { Bus } {
26B2  1D F0        retw.n                      Return to the caller and restore its register window.
```

## battery_percent

[battery/src/battery.blood · line 146](../../source/firmware/battery/src/battery.blood#L146) · 78 instruction bytes · 2 alignment bytes

```text

battery/src/battery.blood  ·  L146   pub fn battery_percent() -> i32 needs { Bus } {
26B4  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

battery/src/battery.blood  ·  L14   priv const PMIC:u32 = 0x34
26B7  3C 4A        movi.n a10, 52              Set a10 to 52.

battery/src/battery.blood  ·  L147   let status = read(PMIC,0)
26B9  0C 0B        movi.n a11, 0               Set a11 to 0.
26BB  65 F2 FF     call8 0x4038226c            Call battery__read using an eight-register window shift.  [target 0x25E0]
26BE  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L148   if status < 0 || (status & 8) == 0 { return -1 }
26C0  0C 03        movi.n a3, 0                Set a3 to 0.
26C2  37 22 07     blt a2, a3, 0x40382359      Jump to 0x40382359 if a2 is less than a3 (signed).  [target 0x26CD]
26C5  0C 83        movi.n a3, 8                Set a3 to 8.
26C7  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
26CA  56 32 00     bnez a2, 0x4038235d         Jump to 0x4038235d if a2 is nonzero.  [target 0x26D1]
26CD  7C F2        movi.n a2, -1               Set a2 to -1.
26CF  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L14   priv const PMIC:u32 = 0x34
26D1  3C 4A        movi.n a10, 52              Set a10 to 52.

battery/src/battery.blood  ·  L149   let gauge = read(PMIC,0x18)
26D3  1C 8B        movi.n a11, 24              Set a11 to 24.
26D5  A5 F0 FF     call8 0x4038226c            Call battery__read using an eight-register window shift.  [target 0x25E0]
26D8  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L150   if gauge < 0 || (gauge & 8) == 0 { return -1 }
26DA  0C 03        movi.n a3, 0                Set a3 to 0.
26DC  37 22 07     blt a2, a3, 0x40382373      Jump to 0x40382373 if a2 is less than a3 (signed).  [target 0x26E7]
26DF  0C 83        movi.n a3, 8                Set a3 to 8.
26E1  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
26E4  56 32 00     bnez a2, 0x40382377         Jump to 0x40382377 if a2 is nonzero.  [target 0x26EB]
26E7  7C F2        movi.n a2, -1               Set a2 to -1.
26E9  1D F0        retw.n                      Return to the caller and restore its register window.

battery/src/battery.blood  ·  L14   priv const PMIC:u32 = 0x34
26EB  3C 4A        movi.n a10, 52              Set a10 to 52.

battery/src/battery.blood  ·  L151   let percent = read(PMIC,0xa4)
26ED  B2 A0 A4     movi a11, 164               Set a11 to 164.
26F0  E5 EE FF     call8 0x4038226c            Call battery__read using an eight-register window shift.  [target 0x25E0]
26F3  2D 0A        mov.n a2, a10               Copy a10 to a2.

battery/src/battery.blood  ·  L152   if percent > 100 { -1 } else { percent }
26F5  32 A0 64     movi a3, 100                Set a3 to 100.
26F8  27 A3 04     bge a3, a2, 0x4038238c      Jump to 0x4038238c if a3 is at least a2 (signed).  [target 0x2700]
26FB  7C F2        movi.n a2, -1               Set a2 to -1.
26FD  C6 FF FF     j 0x4038238c                Jump to 0x4038238c.  [target 0x2700]

battery/src/battery.blood  ·  L146   pub fn battery_percent() -> i32 needs { Bus } {
2700  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
2702  00           Function alignment          Zero padding for four-byte function alignment.
2703  00           Function alignment          Zero padding for four-byte function alignment.
```

[Back to the firmware map](../bytes.md)
