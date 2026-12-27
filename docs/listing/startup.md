# Startup and sleep

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x056C` through `0x11D3`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[release/src/main.blood](../../source/firmware/release/src/main.blood) · [native/src/layout.blood](../../native/src/layout.blood)

## blood_entry

[release/src/main.blood · line 159](../../source/firmware/release/src/main.blood#L159) · 415 instruction bytes · 1 alignment bytes

```text

release/src/main.blood  ·  L159   pub fn entry() needs { Chip } {
056C  36 81 00     entry a1, 64                Rotate the register window and reserve 64 stack bytes using a1.

release/src/main.blood  ·  L160   if !cold_start() {
056F  65 21 00     call8 0x40380410            Call release__cold_start using an eight-register window shift.  [target 0x0784]
0572  56 8A 00     bnez a10, 0x4038020a        Jump to 0x4038020a if a10 is nonzero.  [target 0x057E]

release/src/main.blood  ·  L161   while true { Chip.delay_us(20000) }
0575  A1 7F FF     l32r a10, 0x40380000        Load the 32-bit constant 0x00004e20 into a10.  [constant at 0x0374]
0578  A5 D1 00     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]
057B  86 FD FF     j 0x40380201                Jump to 0x40380201.  [target 0x0575]

release/src/main.blood  ·  L163   setup_io()
057E  25 3F 00     call8 0x403805fc            Call release__setup_io using an eight-register window shift.  [target 0x0970]

release/src/main.blood  ·  L164   for word in 0..1024u32 { Chip.write(STATE+word*4,0) }
0581  32 A4 00     movi a3, 0x400              Set a3 to 1024.
0584  0C 02        movi.n a2, 0                Set a2 to 0.
0586  37 B2 13     bgeu a2, a3, 0x40380229     Jump to 0x40380229 if a2 is at least a3 (unsigned).  [target 0x059D]

release/src/main.blood  ·  L95   priv const STATE:u32 = 0x3fcb0000
0589  41 7B FF     l32r a4, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a4.  [constant at 0x0378]

release/src/main.blood  ·  L164   for word in 0..1024u32 { Chip.write(STATE+word*4,0) }
058C  E0 52 11     slli a5, a2, 2              Shift a2 left by 2 bits into a5, filling with zeros.
058F  5A 44        add.n a4, a4, a5            Add a4 and a5 into a4.
0591  0C 05        movi.n a5, 0                Set a5 to 0.
0593  C0 20 00     memw                        Order earlier memory accesses before later ones.
0596  59 04        s32i.n a5, a4, 0            Store the 32 bits of a5 at a4.
0598  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
059A  06 FA FF     j 0x40380212                Jump to 0x40380212.  [target 0x0586]

release/src/main.blood  ·  L166   poll()
059D  65 46 00     call8 0x40380690            Call release__poll using an eight-register window shift.  [target 0x0A04]

release/src/main.blood  ·  L93   priv const FONTS:u32 = 0x3fca0000
05A0  A1 77 FF     l32r a10, 0x40380008        Load the 32-bit constant 0x3fca0000 into a10.  [constant at 0x037C]

release/src/main.blood  ·  L167   let n = Chip.inflate(FONTS,47259,0x3fc98000,824,0)
05A3  B1 77 FF     l32r a11, 0x4038000c        Load the 32-bit constant 0x0000b89b into a11.  [constant at 0x0380]
05A6  C1 77 FF     l32r a12, 0x40380010        Load the 32-bit constant 0x3fc98000 into a12.  [constant at 0x0384]
05A9  D2 A3 38     movi a13, 0x338             Set a13 to 824.
05AC  0C 0E        movi.n a14, 0               Set a14 to 0.
05AE  65 52 02     call8 0x40382760            Call inflate_masks using an eight-register window shift.  [target 0x2AD4]
05B1  2D 0A        mov.n a2, a10               Copy a10 to a2.

release/src/main.blood  ·  L168   while n != 47259 {
05B3  31 73 FF     l32r a3, 0x4038000c         Load the 32-bit constant 0x0000b89b into a3.  [constant at 0x0380]
05B6  37 12 08     beq a2, a3, 0x4038024e      Jump to 0x4038024e if a2 equals a3.  [target 0x05C2]

release/src/main.blood  ·  L169   Chip.delay_us(100000) }
05B9  A1 73 FF     l32r a10, 0x40380014        Load the 32-bit constant 0x000186a0 into a10.  [constant at 0x0388]
05BC  65 CD 00     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

release/src/main.blood  ·  L168   while n != 47259 {
05BF  06 FC FF     j 0x4038023f                Jump to 0x4038023f.  [target 0x05B3]

release/src/main.blood  ·  L170   Chip.power()
05C2  E5 02 02     call8 0x4038227c            Call battery_init using an eight-register window shift.  [target 0x25F0]

release/src/main.blood  ·  L171   Chip.init()
05C5  65 7C 01     call8 0x40381a18            Call panel_init using an eight-register window shift.  [target 0x1D8C]

release/src/main.blood  ·  L172   poll()
05C8  A5 43 00     call8 0x40380690            Call release__poll using an eight-register window shift.  [target 0x0A04]

release/src/main.blood  ·  L173   draw(-1,2)
05CB  7C FA        movi.n a10, -1              Set a10 to -1.
05CD  0C 2B        movi.n a11, 2               Set a11 to 2.
05CF  25 49 00     call8 0x403806ec            Call release__draw using an eight-register window shift.  [target 0x0A60]

release/src/main.blood  ·  L174   Chip.show()
05D2  25 7C 01     call8 0x40381a20            Call panel_show using an eight-register window shift.  [target 0x1D94]

release/src/main.blood  ·  L175   let last = Chip.now()
05D5  25 C2 00     call8 0x40380e84            Call now_us using an eight-register window shift.  [target 0x11F8]
05D8  5D 0A        mov.n a5, a10               Copy a10 to a5.
05DA  7D 0B        mov.n a7, a11               Copy a11 to a7.

release/src/main.blood  ·  L176   let shown = 0u32
05DC  0C 02        movi.n a2, 0                Set a2 to 0.

release/src/main.blood  ·  L177   let laps = 0u32
05DE  0C 08        movi.n a8, 0                Set a8 to 0.
05E0  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

release/src/main.blood  ·  L178   let zero = true
05E2  0C 18        movi.n a8, 1                Set a8 to 1.
05E4  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.

release/src/main.blood  ·  L180   poll()
05E6  E5 41 00     call8 0x40380690            Call release__poll using an eight-register window shift.  [target 0x0A04]

release/src/main.blood  ·  L181   let now = Chip.now()
05E9  E5 C0 00     call8 0x40380e84            Call now_us using an eight-register window shift.  [target 0x11F8]
05EC  6D 0A        mov.n a6, a10               Copy a10 to a6.
05EE  8D 0B        mov.n a8, a11               Copy a11 to a8.
05F0  89 21        s32i.n a8, a1, 8            Store the 32 bits of a8 at the stack at a1 + 8.

release/src/main.blood  ·  L182   let status = Chip.read(LIVE+20)
05F2  31 61 FF     l32r a3, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a3.  [constant at 0x0378]
05F5  C0 20 00     memw                        Order earlier memory accesses before later ones.
05F8  82 A1 14     movi a8, 0x114              Set a8 to 276.
05FB  8A 83        add.n a8, a3, a8            Add a3 and a8 into a8.
05FD  38 08        l32i.n a3, a8, 0            Load 32 bits from a8 into a3.

release/src/main.blood  ·  L183   let screen = status >> 1
05FF  30 41 41     srli a4, a3, 1              Shift a3 right by 1 bit into a4, filling with zeros.

release/src/main.blood  ·  L184   let lap = Chip.read(LIVE+16)
0602  A1 5D FF     l32r a10, 0x40380004        Load the 32-bit constant 0x3fcb0000 into a10.  [constant at 0x0378]
0605  C0 20 00     memw                        Order earlier memory accesses before later ones.
0608  82 A1 10     movi a8, 0x110              Set a8 to 272.
060B  8A 8A        add.n a8, a10, a8           Add a10 and a8 into a8.
060D  A8 08        l32i.n a10, a8, 0           Load 32 bits from a8 into a10.
060F  8D 0A        mov.n a8, a10               Copy a10 to a8.
0611  89 31        s32i.n a8, a1, 12           Store the 32 bits of a8 at the stack at a1 + 12.

release/src/main.blood  ·  L185   let at_zero = Chip.read(LIVE) == 0 && Chip.read(LIVE+4) == 0
0613  0C 0A        movi.n a10, 0               Set a10 to 0.

release/src/main.blood  ·  L96   priv const LIVE:u32 = 0x3fcb0100
0615  B1 58 FF     l32r a11, 0x40380004        Load the 32-bit constant 0x3fcb0000 into a11.  [constant at 0x0378]

release/src/main.blood  ·  L185   let at_zero = Chip.read(LIVE) == 0 && Chip.read(LIVE+4) == 0
0618  C0 20 00     memw                        Order earlier memory accesses before later ones.
061B  82 A1 00     movi a8, 0x100              Set a8 to 256.
061E  8A 8B        add.n a8, a11, a8           Add a11 and a8 into a8.
0620  B8 08        l32i.n a11, a8, 0           Load 32 bits from a8 into a11.
0622  56 1B 01     bnez a11, 0x403802c3        Jump to 0x403802c3 if a11 is nonzero.  [target 0x0637]
0625  B1 54 FF     l32r a11, 0x40380004        Load the 32-bit constant 0x3fcb0000 into a11.  [constant at 0x0378]
0628  C0 20 00     memw                        Order earlier memory accesses before later ones.
062B  82 A1 04     movi a8, 0x104              Set a8 to 260.
062E  8A 8B        add.n a8, a11, a8           Add a11 and a8 into a8.
0630  B8 08        l32i.n a11, a8, 0           Load 32 bits from a8 into a11.
0632  56 1B 00     bnez a11, 0x403802c3        Jump to 0x403802c3 if a11 is nonzero.  [target 0x0637]
0635  0C 1A        movi.n a10, 1               Set a10 to 1.
0637  8D 0A        mov.n a8, a10               Copy a10 to a8.
0639  89 41        s32i.n a8, a1, 16           Store the 32 bits of a8 at the stack at a1 + 16.

release/src/main.blood  ·  L186   let changed = status != shown || lap != laps || (screen == 0 && at_zero != zero)
063B  0C 0A        movi.n a10, 0               Set a10 to 0.
063D  27 93 10     bne a3, a2, 0x403802dd      Jump to 0x403802dd if a3 differs from a2.  [target 0x0651]
0640  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
0642  98 01        l32i.n a9, a1, 0            Load 32 bits from the stack at a1 into a9.
0644  97 98 09     bne a8, a9, 0x403802dd      Jump to 0x403802dd if a8 differs from a9.  [target 0x0651]
0647  56 84 00     bnez a4, 0x403802df         Jump to 0x403802df if a4 is nonzero.  [target 0x0653]
064A  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
064C  98 11        l32i.n a9, a1, 4            Load 32 bits from the stack at a1 + 4 into a9.
064E  97 18 01     beq a8, a9, 0x403802df      Jump to 0x403802df if a8 equals a9.  [target 0x0653]
0651  0C 1A        movi.n a10, 1               Set a10 to 1.

release/src/main.blood  ·  L187   if screen == 0 {
0653  56 E4 06     bnez a4, 0x40380351         Jump to 0x40380351 if a4 is nonzero.  [target 0x06C5]

release/src/main.blood  ·  L188   if changed || (status == 1 && now-last >= 20000) {
0656  56 FA 03     bnez a10, 0x40380325        Jump to 0x40380325 if a10 is nonzero.  [target 0x0699]
0659  0C 1B        movi.n a11, 1               Set a11 to 1.
065B  B7 93 63     bne a3, a11, 0x4038034e     Jump to 0x4038034e if a3 differs from a11.  [target 0x06C2]
065E  50 C6 C0     sub a12, a6, a5             Subtract a5 from a6 into a12.
0661  0C 0B        movi.n a11, 0               Set a11 to 0.
0663  57 B6 01     bgeu a6, a5, 0x403802f4     Jump to 0x403802f4 if a6 is at least a5 (unsigned).  [target 0x0668]
0666  0C 1B        movi.n a11, 1               Set a11 to 1.
0668  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
066A  70 D8 C0     sub a13, a8, a7             Subtract a7 from a8 into a13.
066D  B0 BD C0     sub a11, a13, a11           Subtract a11 from a13 into a11.
0670  D1 41 FF     l32r a13, 0x40380000        Load the 32-bit constant 0x00004e20 into a13.  [constant at 0x0374]
0673  0C 0E        movi.n a14, 0               Set a14 to 0.
0675  D7 BC 04     bgeu a12, a13, 0x40380309   Jump to 0x40380309 if a12 is at least a13 (unsigned).  [target 0x067D]
0678  0C 0C        movi.n a12, 0               Set a12 to 0.
067A  46 00 00     j 0x4038030b                Jump to 0x4038030b.  [target 0x067F]
067D  0C 1C        movi.n a12, 1               Set a12 to 1.
067F  0C 0D        movi.n a13, 0               Set a13 to 0.
0681  56 1B 00     bnez a11, 0x40380312        Jump to 0x40380312 if a11 is nonzero.  [target 0x0686]
0684  0C 1D        movi.n a13, 1               Set a13 to 1.
0686  B7 3E 04     bltu a14, a11, 0x4038031a   Jump to 0x4038031a if a14 is less than a11 (unsigned).  [target 0x068E]
0689  0C 0B        movi.n a11, 0               Set a11 to 0.
068B  46 00 00     j 0x4038031c                Jump to 0x4038031c.  [target 0x0690]
068E  0C 1B        movi.n a11, 1               Set a11 to 1.
0690  C0 CD 10     and a12, a13, a12           Set a12 to the bitwise AND of a13 and a12.
0693  C0 BB 20     or a11, a11, a12            Set a11 to the bitwise OR of a11 and a12.
0696  16 8B 02     beqz a11, 0x4038034e        Jump to 0x4038034e if a11 is zero.  [target 0x06C2]

release/src/main.blood  ·  L189   draw(-1,if shown >= 2 { 2 } else if changed { 1 } else { 0 })
0699  7C F5        movi.n a5, -1               Set a5 to -1.
069B  0C 27        movi.n a7, 2                Set a7 to 2.
069D  77 32 04     bltu a2, a7, 0x40380331     Jump to 0x40380331 if a2 is less than a7 (unsigned).  [target 0x06A5]
06A0  0C 2B        movi.n a11, 2               Set a11 to 2.
06A2  46 02 00     j 0x4038033b                Jump to 0x4038033b.  [target 0x06AF]
06A5  16 4A 00     beqz a10, 0x40380339        Jump to 0x40380339 if a10 is zero.  [target 0x06AD]
06A8  0C 1B        movi.n a11, 1               Set a11 to 1.
06AA  46 00 00     j 0x4038033b                Jump to 0x4038033b.  [target 0x06AF]
06AD  0C 0B        movi.n a11, 0               Set a11 to 0.
06AF  AD 05        mov.n a10, a5               Copy a5 to a10.
06B1  E5 3A 00     call8 0x403806ec            Call release__draw using an eight-register window shift.  [target 0x0A60]

release/src/main.blood  ·  L190   if shown >= 2 { Chip.show() }
06B4  0C 25        movi.n a5, 2                Set a5 to 2.
06B6  57 32 02     bltu a2, a5, 0x40380348     Jump to 0x40380348 if a2 is less than a5 (unsigned).  [target 0x06BC]
06B9  A5 6D 01     call8 0x40381a20            Call panel_show using an eight-register window shift.  [target 0x1D94]

release/src/main.blood  ·  L191   last = now
06BC  5D 06        mov.n a5, a6                Copy a6 to a5.
06BE  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
06C0  7D 08        mov.n a7, a8                Copy a8 to a7.

release/src/main.blood  ·  L187   if screen == 0 {
06C2  46 09 00     j 0x40380377                Jump to 0x40380377.  [target 0x06EB]

release/src/main.blood  ·  L193   } else if changed {
06C5  16 2A 02     beqz a10, 0x40380377        Jump to 0x40380377 if a10 is zero.  [target 0x06EB]

release/src/main.blood  ·  L194   Chip.hide()
06C8  25 6D 01     call8 0x40381a28            Call panel_hide using an eight-register window shift.  [target 0x1D9C]

release/src/main.blood  ·  L195   if screen == 3 {
06CB  0C 32        movi.n a2, 3                Set a2 to 3.
06CD  27 94 1A     bne a4, a2, 0x40380377      Jump to 0x40380377 if a4 differs from a2.  [target 0x06EB]

release/src/main.blood  ·  L196   let percent = Chip.level()
06D0  25 FE 01     call8 0x40382340            Call battery_percent using an eight-register window shift.  [target 0x26B4]

release/src/main.blood  ·  L197   if percent >= 0 {
06D3  0C 02        movi.n a2, 0                Set a2 to 0.
06D5  27 2A 12     blt a10, a2, 0x40380377     Jump to 0x40380377 if a10 is less than a2 (signed).  [target 0x06EB]

release/src/main.blood  ·  L198   draw(percent,2)
06D8  0C 2B        movi.n a11, 2               Set a11 to 2.
06DA  65 38 00     call8 0x403806ec            Call release__draw using an eight-register window shift.  [target 0x0A60]

release/src/main.blood  ·  L199   if Chip.keys() & 2 != 0 { Chip.show() }
06DD  65 AF 00     call8 0x40380e60            Call buttons using an eight-register window shift.  [target 0x11D4]
06E0  0C 22        movi.n a2, 2                Set a2 to 2.
06E2  20 2A 10     and a2, a10, a2             Set a2 to the bitwise AND of a10 and a2.
06E5  16 22 00     beqz a2, 0x40380377         Jump to 0x40380377 if a2 is zero.  [target 0x06EB]
06E8  A5 6A 01     call8 0x40381a20            Call panel_show using an eight-register window shift.  [target 0x1D94]

release/src/main.blood  ·  L203   zero = at_zero
06EB  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
06ED  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.

release/src/main.blood  ·  L204   shown = status
06EF  2D 03        mov.n a2, a3                Copy a3 to a2.

release/src/main.blood  ·  L205   laps = lap
06F1  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
06F3  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

release/src/main.blood  ·  L206   if screen == 1 {
06F5  0C 13        movi.n a3, 1                Set a3 to 1.
06F7  37 94 05     bne a4, a3, 0x4038038c      Jump to 0x4038038c if a4 differs from a3.  [target 0x0700]

release/src/main.blood  ·  L207   off_screen()
06FA  65 96 00     call8 0x40380cec            Call release__off_screen using an eight-register window shift.  [target 0x1060]

release/src/main.blood  ·  L206   if screen == 1 {
06FD  46 01 00     j 0x40380392                Jump to 0x40380392.  [target 0x0706]

release/src/main.blood  ·  L209   Chip.delay_us(200)
0700  A2 A0 C8     movi a10, 200               Set a10 to 200.
0703  25 B9 00     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

release/src/main.blood  ·  L179   while true {
0706  06 B7 FF     j 0x40380272                Jump to 0x40380272.  [target 0x05E6]

release/src/main.blood  ·  L159   pub fn entry() needs { Chip } {
0709  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
070B  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__end_watchdog

[release/src/main.blood · line 31](../../source/firmware/release/src/main.blood#L31) · 51 instruction bytes · 1 alignment bytes

```text

release/src/main.blood  ·  L31   fn end_watchdog(config:u32, protect:u32, keep:u32) -> bool needs { Chip } {
070C  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L34   let v = Chip.read(config)
070F  C0 20 00     memw                        Order earlier memory accesses before later ones.
0712  58 02        l32i.n a5, a2, 0            Load 32 bits from a2 into a5.

release/src/main.blood  ·  L35   Chip.write(protect,0x50d83aa1)
0714  61 1E FF     l32r a6, 0x40380018         Load the 32-bit constant 0x50d83aa1 into a6.  [constant at 0x038C]
0717  C0 20 00     memw                        Order earlier memory accesses before later ones.
071A  69 03        s32i.n a6, a3, 0            Store the 32 bits of a6 at a3.

release/src/main.blood  ·  L36   Chip.write(config,v & keep)
071C  40 55 10     and a5, a5, a4              Set a5 to the bitwise AND of a5 and a4.
071F  C0 20 00     memw                        Order earlier memory accesses before later ones.
0722  59 02        s32i.n a5, a2, 0            Store the 32 bits of a5 at a2.

release/src/main.blood  ·  L37   Chip.write(protect,0)
0724  0C 05        movi.n a5, 0                Set a5 to 0.
0726  C0 20 00     memw                        Order earlier memory accesses before later ones.
0729  59 03        s32i.n a5, a3, 0            Store the 32 bits of a5 at a3.

release/src/main.blood  ·  L38   (Chip.read(config) | keep) == keep
072B  C0 20 00     memw                        Order earlier memory accesses before later ones.
072E  28 02        l32i.n a2, a2, 0            Load 32 bits from a2 into a2.
0730  40 22 20     or a2, a2, a4               Set a2 to the bitwise OR of a2 and a4.
0733  47 12 04     beq a2, a4, 0x403803c7      Jump to 0x403803c7 if a2 equals a4.  [target 0x073B]
0736  0C 02        movi.n a2, 0                Set a2 to 0.
0738  46 00 00     j 0x403803c9                Jump to 0x403803c9.  [target 0x073D]
073B  0C 12        movi.n a2, 1                Set a2 to 1.

release/src/main.blood  ·  L31   fn end_watchdog(config:u32, protect:u32, keep:u32) -> bool needs { Chip } {
073D  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
073F  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__snapshot

[release/src/main.blood · line 42](../../source/firmware/release/src/main.blood#L42) · 65 instruction bytes · 3 alignment bytes

```text

release/src/main.blood  ·  L42   fn snapshot() -> u32 needs { Chip } {
0740  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L43   Chip.write(TIMER+4,0x40000000)
0743  21 13 FF     l32r a2, 0x4038001c         Load the 32-bit constant 0x60023000 into a2.  [constant at 0x0390]
0746  31 13 FF     l32r a3, 0x40380020         Load the 32-bit constant 0x40000000 into a3.  [constant at 0x0394]
0749  C0 20 00     memw                        Order earlier memory accesses before later ones.
074C  39 12        s32i.n a3, a2, 4            Store the 32 bits of a3 at a2 + 4.

release/src/main.blood  ·  L44   for i in 0..256u32 {
074E  32 A1 00     movi a3, 0x100              Set a3 to 256.
0751  0C 02        movi.n a2, 0                Set a2 to 0.
0753  37 B2 26     bgeu a2, a3, 0x40380409     Jump to 0x40380409 if a2 is at least a3 (unsigned).  [target 0x077D]

release/src/main.blood  ·  L45   if Chip.read(TIMER+4) & 0x20000000 != 0 {
0756  41 0E FF     l32r a4, 0x4038001c         Load the 32-bit constant 0x60023000 into a4.  [constant at 0x0390]
0759  C0 20 00     memw                        Order earlier memory accesses before later ones.
075C  48 14        l32i.n a4, a4, 4            Load 32 bits from a4 + 4 into a4.
075E  51 0E FF     l32r a5, 0x40380024         Load the 32-bit constant 0x20000000 into a5.  [constant at 0x0398]
0761  50 44 10     and a4, a4, a5              Set a4 to the bitwise AND of a4 and a5.
0764  16 04 01     beqz a4, 0x40380404         Jump to 0x40380404 if a4 is zero.  [target 0x0778]

release/src/main.blood  ·  L46   return Chip.read(TIMER+0x44) & 0x7fffffff
0767  21 0A FF     l32r a2, 0x4038001c         Load the 32-bit constant 0x60023000 into a2.  [constant at 0x0390]
076A  C0 20 00     memw                        Order earlier memory accesses before later ones.
076D  22 22 11     l32i a2, a2, 68             Load 32 bits from a2 + 68 into a2.
0770  31 0B FF     l32r a3, 0x40380028         Load the 32-bit constant 0x7fffffff into a3.  [constant at 0x039C]
0773  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
0776  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L44   for i in 0..256u32 {
0778  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
077A  46 F5 FF     j 0x403803df                Jump to 0x403803df.  [target 0x0753]

release/src/main.blood  ·  L49   0xffffffff
077D  7C F2        movi.n a2, -1               Set a2 to -1.

release/src/main.blood  ·  L42   fn snapshot() -> u32 needs { Chip } {
077F  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
0781  00           Function alignment          Zero padding for four-byte function alignment.
0782  00           Function alignment          Zero padding for four-byte function alignment.
0783  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__cold_start

[release/src/main.blood · line 53](../../source/firmware/release/src/main.blood#L53) · 490 instruction bytes · 2 alignment bytes

```text

release/src/main.blood  ·  L53   fn cold_start() -> bool needs { Chip } {
0784  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L54   if !disconnect_irqs() { return false }
0787  E5 9F 00     call8 0x40380e10            Call release__disconnect_irqs using an eight-register window shift.  [target 0x1184]
078A  56 3A 00     bnez a10, 0x4038041d        Jump to 0x4038041d if a10 is nonzero.  [target 0x0791]
078D  0C 02        movi.n a2, 0                Set a2 to 0.
078F  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L56   let swd = Chip.read(0x600080b4)
0791  21 03 FF     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
0794  C0 20 00     memw                        Order earlier memory accesses before later ones.
0797  22 22 2D     l32i a2, a2, 180            Load 32 bits from a2 + 180 into a2.

release/src/main.blood  ·  L57   Chip.write(0x600080b8,0x8f1d312a)
079A  31 01 FF     l32r a3, 0x4038002c         Load the 32-bit constant 0x60008000 into a3.  [constant at 0x03A0]
079D  41 01 FF     l32r a4, 0x40380030         Load the 32-bit constant 0x8f1d312a into a4.  [constant at 0x03A4]
07A0  C0 20 00     memw                        Order earlier memory accesses before later ones.
07A3  42 63 2E     s32i a4, a3, 184            Store the 32 bits of a4 at a3 + 184.

release/src/main.blood  ·  L58   Chip.write(0x600080b4,swd | 0x80000000)
07A6  31 FE FE     l32r a3, 0x4038002c         Load the 32-bit constant 0x60008000 into a3.  [constant at 0x03A0]
07A9  41 FF FE     l32r a4, 0x40380034         Load the 32-bit constant 0x80000000 into a4.  [constant at 0x03A8]
07AC  40 22 20     or a2, a2, a4               Set a2 to the bitwise OR of a2 and a4.
07AF  C0 20 00     memw                        Order earlier memory accesses before later ones.
07B2  22 63 2D     s32i a2, a3, 180            Store the 32 bits of a2 at a3 + 180.

release/src/main.blood  ·  L59   Chip.write(0x600080b8,0)
07B5  21 FA FE     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
07B8  0C 03        movi.n a3, 0                Set a3 to 0.
07BA  C0 20 00     memw                        Order earlier memory accesses before later ones.
07BD  32 62 2E     s32i a3, a2, 184            Store the 32 bits of a3 at a2 + 184.

release/src/main.blood  ·  L60   let rtc = end_watchdog(0x60008098,0x600080b0,0x7fffefff)
07C0  A1 FB FE     l32r a10, 0x40380038        Load the 32-bit constant 0x60008098 into a10.  [constant at 0x03AC]
07C3  B1 FB FE     l32r a11, 0x4038003c        Load the 32-bit constant 0x600080b0 into a11.  [constant at 0x03B0]
07C6  C1 FB FE     l32r a12, 0x40380040        Load the 32-bit constant 0x7fffefff into a12.  [constant at 0x03B4]
07C9  25 F4 FF     call8 0x40380398            Call release__end_watchdog using an eight-register window shift.  [target 0x070C]
07CC  2D 0A        mov.n a2, a10               Copy a10 to a2.

release/src/main.blood  ·  L25   priv const CLK0:u32 = 0x600c0018
07CE  31 FA FE     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]
07D1  41 F9 FE     l32r a4, 0x40380044         Load the 32-bit constant 0x600c0000 into a4.  [constant at 0x03B8]

release/src/main.blood  ·  L62   Chip.write(CLK0,Chip.read(CLK0) | 0x2000a000)
07D4  C0 20 00     memw                        Order earlier memory accesses before later ones.
07D7  48 64        l32i.n a4, a4, 24           Load 32 bits from a4 + 24 into a4.
07D9  51 F8 FE     l32r a5, 0x40380048         Load the 32-bit constant 0x2000a000 into a5.  [constant at 0x03BC]
07DC  50 44 20     or a4, a4, a5               Set a4 to the bitwise OR of a4 and a5.
07DF  C0 20 00     memw                        Order earlier memory accesses before later ones.
07E2  49 63        s32i.n a4, a3, 24           Store the 32 bits of a4 at a3 + 24.

release/src/main.blood  ·  L26   priv const RST0:u32 = 0x600c0020
07E4  31 F5 FE     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]
07E7  41 F4 FE     l32r a4, 0x40380044         Load the 32-bit constant 0x600c0000 into a4.  [constant at 0x03B8]

release/src/main.blood  ·  L63   Chip.write(RST0,Chip.read(RST0) & 0xdfff5fff)
07EA  C0 20 00     memw                        Order earlier memory accesses before later ones.
07ED  48 84        l32i.n a4, a4, 32           Load 32 bits from a4 + 32 into a4.
07EF  51 F4 FE     l32r a5, 0x4038004c         Load the 32-bit constant 0xdfff5fff into a5.  [constant at 0x03C0]
07F2  50 44 10     and a4, a4, a5              Set a4 to the bitwise AND of a4 and a5.
07F5  C0 20 00     memw                        Order earlier memory accesses before later ones.
07F8  49 83        s32i.n a4, a3, 32           Store the 32 bits of a4 at a3 + 32.

release/src/main.blood  ·  L25   priv const CLK0:u32 = 0x600c0018
07FA  31 EF FE     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]

release/src/main.blood  ·  L64   if Chip.read(CLK0) & 0x2000a000 != 0x2000a000 || Chip.read(RST0) & 0x2000a000 != 0 { return false }
07FD  C0 20 00     memw                        Order earlier memory accesses before later ones.
0800  38 63        l32i.n a3, a3, 24           Load 32 bits from a3 + 24 into a3.
0802  41 EE FE     l32r a4, 0x40380048         Load the 32-bit constant 0x2000a000 into a4.  [constant at 0x03BC]
0805  40 33 10     and a3, a3, a4              Set a3 to the bitwise AND of a3 and a4.
0808  41 ED FE     l32r a4, 0x40380048         Load the 32-bit constant 0x2000a000 into a4.  [constant at 0x03BC]
080B  47 93 10     bne a3, a4, 0x403804ab      Jump to 0x403804ab if a3 differs from a4.  [target 0x081F]

release/src/main.blood  ·  L26   priv const RST0:u32 = 0x600c0020
080E  31 EA FE     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]

release/src/main.blood  ·  L64   if Chip.read(CLK0) & 0x2000a000 != 0x2000a000 || Chip.read(RST0) & 0x2000a000 != 0 { return false }
0811  C0 20 00     memw                        Order earlier memory accesses before later ones.
0814  38 83        l32i.n a3, a3, 32           Load 32 bits from a3 + 32 into a3.
0816  41 E9 FE     l32r a4, 0x40380048         Load the 32-bit constant 0x2000a000 into a4.  [constant at 0x03BC]
0819  40 33 10     and a3, a3, a4              Set a3 to the bitwise AND of a3 and a4.
081C  16 33 00     beqz a3, 0x403804af         Jump to 0x403804af if a3 is zero.  [target 0x0823]
081F  0C 02        movi.n a2, 0                Set a2 to 0.
0821  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L65   let tg0 = end_watchdog(0x6001f048,0x6001f064,0x7fffbfff)
0823  A1 E8 FE     l32r a10, 0x40380050        Load the 32-bit constant 0x6001f048 into a10.  [constant at 0x03C4]
0826  B1 E8 FE     l32r a11, 0x40380054        Load the 32-bit constant 0x6001f064 into a11.  [constant at 0x03C8]
0829  C1 E8 FE     l32r a12, 0x40380058        Load the 32-bit constant 0x7fffbfff into a12.  [constant at 0x03CC]
082C  E5 ED FF     call8 0x40380398            Call release__end_watchdog using an eight-register window shift.  [target 0x070C]
082F  3D 0A        mov.n a3, a10               Copy a10 to a3.

release/src/main.blood  ·  L66   let tg1 = end_watchdog(0x60020048,0x60020064,0x7fffbfff)
0831  A1 E7 FE     l32r a10, 0x4038005c        Load the 32-bit constant 0x60020048 into a10.  [constant at 0x03D0]
0834  B1 E8 FE     l32r a11, 0x40380060        Load the 32-bit constant 0x60020064 into a11.  [constant at 0x03D4]
0837  C1 E5 FE     l32r a12, 0x40380058        Load the 32-bit constant 0x7fffbfff into a12.  [constant at 0x03CC]
083A  25 ED FF     call8 0x40380398            Call release__end_watchdog using an eight-register window shift.  [target 0x070C]

release/src/main.blood  ·  L67   if !rtc || !tg0 || !tg1 || Chip.read(0x600080b4) & 0x80000000 == 0 { return false }
083D  16 72 01     beqz a2, 0x403804e4         Jump to 0x403804e4 if a2 is zero.  [target 0x0858]
0840  16 43 01     beqz a3, 0x403804e4         Jump to 0x403804e4 if a3 is zero.  [target 0x0858]
0843  16 1A 01     beqz a10, 0x403804e4        Jump to 0x403804e4 if a10 is zero.  [target 0x0858]
0846  21 D6 FE     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
0849  C0 20 00     memw                        Order earlier memory accesses before later ones.
084C  22 22 2D     l32i a2, a2, 180            Load 32 bits from a2 + 180 into a2.
084F  31 D6 FE     l32r a3, 0x40380034         Load the 32-bit constant 0x80000000 into a3.  [constant at 0x03A8]
0852  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
0855  56 32 00     bnez a2, 0x403804e8         Jump to 0x403804e8 if a2 is nonzero.  [target 0x085C]
0858  0C 02        movi.n a2, 0                Set a2 to 0.
085A  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L27   priv const CLK1:u32 = 0x600c001c
085C  21 D7 FE     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]

release/src/main.blood  ·  L69   if Chip.read(CLK1) & 0x400 == 0 { Chip.write(CLK1,Chip.read(CLK1) | 0x400) }
085F  C0 20 00     memw                        Order earlier memory accesses before later ones.
0862  28 72        l32i.n a2, a2, 28           Load 32 bits from a2 + 28 into a2.
0864  32 A4 00     movi a3, 0x400              Set a3 to 1024.
0867  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
086A  56 52 01     bnez a2, 0x4038050f         Jump to 0x4038050f if a2 is nonzero.  [target 0x0883]

release/src/main.blood  ·  L27   priv const CLK1:u32 = 0x600c001c
086D  21 D2 FE     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]
0870  31 D2 FE     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]

release/src/main.blood  ·  L69   if Chip.read(CLK1) & 0x400 == 0 { Chip.write(CLK1,Chip.read(CLK1) | 0x400) }
0873  C0 20 00     memw                        Order earlier memory accesses before later ones.
0876  38 73        l32i.n a3, a3, 28           Load 32 bits from a3 + 28 into a3.
0878  42 A4 00     movi a4, 0x400              Set a4 to 1024.
087B  40 33 20     or a3, a3, a4               Set a3 to the bitwise OR of a3 and a4.
087E  C0 20 00     memw                        Order earlier memory accesses before later ones.
0881  39 72        s32i.n a3, a2, 28           Store the 32 bits of a3 at a2 + 28.

release/src/main.blood  ·  L28   priv const RST1:u32 = 0x600c0024
0883  21 CD FE     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]

release/src/main.blood  ·  L70   if Chip.read(RST1) & 0x400 != 0 { Chip.write(RST1,Chip.read(RST1) & 0xfffffbff) }
0886  C0 20 00     memw                        Order earlier memory accesses before later ones.
0889  28 92        l32i.n a2, a2, 36           Load 32 bits from a2 + 36 into a2.
088B  32 A4 00     movi a3, 0x400              Set a3 to 1024.
088E  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
0891  16 52 01     beqz a2, 0x40380536         Jump to 0x40380536 if a2 is zero.  [target 0x08AA]

release/src/main.blood  ·  L28   priv const RST1:u32 = 0x600c0024
0894  21 C9 FE     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]
0897  31 C8 FE     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]

release/src/main.blood  ·  L70   if Chip.read(RST1) & 0x400 != 0 { Chip.write(RST1,Chip.read(RST1) & 0xfffffbff) }
089A  C0 20 00     memw                        Order earlier memory accesses before later ones.
089D  38 93        l32i.n a3, a3, 36           Load 32 bits from a3 + 36 into a3.
089F  42 AB FF     movi a4, 0xfffffbff         Set a4 to -1025 (0xfffffbff).
08A2  40 33 10     and a3, a3, a4              Set a3 to the bitwise AND of a3 and a4.
08A5  C0 20 00     memw                        Order earlier memory accesses before later ones.
08A8  39 92        s32i.n a3, a2, 36           Store the 32 bits of a3 at a2 + 36.

release/src/main.blood  ·  L27   priv const CLK1:u32 = 0x600c001c
08AA  21 C3 FE     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]

release/src/main.blood  ·  L71   if Chip.read(CLK1) & 0x400 == 0 || Chip.read(RST1) & 0x400 != 0 { return false }
08AD  C0 20 00     memw                        Order earlier memory accesses before later ones.
08B0  28 72        l32i.n a2, a2, 28           Load 32 bits from a2 + 28 into a2.
08B2  32 A4 00     movi a3, 0x400              Set a3 to 1024.
08B5  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
08B8  16 02 01     beqz a2, 0x40380558         Jump to 0x40380558 if a2 is zero.  [target 0x08CC]

release/src/main.blood  ·  L28   priv const RST1:u32 = 0x600c0024
08BB  21 BF FE     l32r a2, 0x40380044         Load the 32-bit constant 0x600c0000 into a2.  [constant at 0x03B8]

release/src/main.blood  ·  L71   if Chip.read(CLK1) & 0x400 == 0 || Chip.read(RST1) & 0x400 != 0 { return false }
08BE  C0 20 00     memw                        Order earlier memory accesses before later ones.
08C1  28 92        l32i.n a2, a2, 36           Load 32 bits from a2 + 36 into a2.
08C3  32 A4 00     movi a3, 0x400              Set a3 to 1024.
08C6  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
08C9  16 32 00     beqz a2, 0x4038055c         Jump to 0x4038055c if a2 is zero.  [target 0x08D0]
08CC  0C 02        movi.n a2, 0                Set a2 to 0.
08CE  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L74   for attempt in 0..2u32 {
08D0  0C 24        movi.n a4, 2                Set a4 to 2.
08D2  0C 02        movi.n a2, 0                Set a2 to 0.
08D4  47 32 02     bltu a2, a4, 0x40380566     Jump to 0x40380566 if a2 is less than a4 (unsigned).  [target 0x08DA]
08D7  C6 23 00     j 0x403805f6                Jump to 0x403805f6.  [target 0x096A]

release/src/main.blood  ·  L75   if attempt == 1 {
08DA  0C 13        movi.n a3, 1                Set a3 to 1.
08DC  37 92 2B     bne a2, a3, 0x40380597      Jump to 0x40380597 if a2 differs from a3.  [target 0x090B]

release/src/main.blood  ·  L26   priv const RST0:u32 = 0x600c0020
08DF  31 B6 FE     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]
08E2  51 B5 FE     l32r a5, 0x40380044         Load the 32-bit constant 0x600c0000 into a5.  [constant at 0x03B8]

release/src/main.blood  ·  L76   Chip.write(RST0,Chip.read(RST0) | 0x20000000)
08E5  C0 20 00     memw                        Order earlier memory accesses before later ones.
08E8  58 85        l32i.n a5, a5, 32           Load 32 bits from a5 + 32 into a5.
08EA  61 AB FE     l32r a6, 0x40380024         Load the 32-bit constant 0x20000000 into a6.  [constant at 0x0398]
08ED  60 55 20     or a5, a5, a6               Set a5 to the bitwise OR of a5 and a6.
08F0  C0 20 00     memw                        Order earlier memory accesses before later ones.
08F3  59 83        s32i.n a5, a3, 32           Store the 32 bits of a5 at a3 + 32.

release/src/main.blood  ·  L26   priv const RST0:u32 = 0x600c0020
08F5  31 B0 FE     l32r a3, 0x40380044         Load the 32-bit constant 0x600c0000 into a3.  [constant at 0x03B8]
08F8  51 B0 FE     l32r a5, 0x40380044         Load the 32-bit constant 0x600c0000 into a5.  [constant at 0x03B8]

release/src/main.blood  ·  L77   Chip.write(RST0,Chip.read(RST0) & 0xdfffffff)
08FB  C0 20 00     memw                        Order earlier memory accesses before later ones.
08FE  58 85        l32i.n a5, a5, 32           Load 32 bits from a5 + 32 into a5.
0900  61 B6 FE     l32r a6, 0x40380064         Load the 32-bit constant 0xdfffffff into a6.  [constant at 0x03D8]
0903  60 55 10     and a5, a5, a6              Set a5 to the bitwise AND of a5 and a6.
0906  C0 20 00     memw                        Order earlier memory accesses before later ones.
0909  59 83        s32i.n a5, a3, 32           Store the 32 bits of a5 at a3 + 32.

release/src/main.blood  ·  L24   priv const TIMER:u32 = 0x60023000
090B  31 A1 FE     l32r a3, 0x4038001c         Load the 32-bit constant 0x60023000 into a3.  [constant at 0x0390]
090E  51 A0 FE     l32r a5, 0x4038001c         Load the 32-bit constant 0x60023000 into a5.  [constant at 0x0390]

release/src/main.blood  ·  L79   Chip.write(TIMER,(Chip.read(TIMER) & 0xe7ffffff) | 0x40000001)
0911  C0 20 00     memw                        Order earlier memory accesses before later ones.
0914  58 05        l32i.n a5, a5, 0            Load 32 bits from a5 into a5.
0916  61 B1 FE     l32r a6, 0x40380068         Load the 32-bit constant 0xe7ffffff into a6.  [constant at 0x03DC]
0919  60 55 10     and a5, a5, a6              Set a5 to the bitwise AND of a5 and a6.
091C  61 B1 FE     l32r a6, 0x4038006c         Load the 32-bit constant 0x40000001 into a6.  [constant at 0x03E0]
091F  60 55 20     or a5, a5, a6               Set a5 to the bitwise OR of a5 and a6.
0922  C0 20 00     memw                        Order earlier memory accesses before later ones.
0925  59 03        s32i.n a5, a3, 0            Store the 32 bits of a5 at a3.

release/src/main.blood  ·  L80   let a = snapshot()
0927  A5 E1 FF     call8 0x403803cc            Call release__snapshot using an eight-register window shift.  [target 0x0740]
092A  3D 0A        mov.n a3, a10               Copy a10 to a3.

release/src/main.blood  ·  L81   if a == 0xffffffff { continue }
092C  7C F5        movi.n a5, -1               Set a5 to -1.
092E  57 93 02     bne a3, a5, 0x403805c0      Jump to 0x403805c0 if a3 differs from a5.  [target 0x0934]
0931  06 0C 00     j 0x403805f1                Jump to 0x403805f1.  [target 0x0965]

release/src/main.blood  ·  L82   Chip.delay_us(256)
0934  A2 A1 00     movi a10, 0x100             Set a10 to 256.
0937  E5 95 00     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

release/src/main.blood  ·  L83   let b = snapshot()
093A  65 E0 FF     call8 0x403803cc            Call release__snapshot using an eight-register window shift.  [target 0x0740]
093D  5D 0A        mov.n a5, a10               Copy a10 to a5.

release/src/main.blood  ·  L84   if b == 0xffffffff { continue }
093F  7C F6        movi.n a6, -1               Set a6 to -1.
0941  67 95 02     bne a5, a6, 0x403805d3      Jump to 0x403805d3 if a5 differs from a6.  [target 0x0947]
0944  46 07 00     j 0x403805f1                Jump to 0x403805f1.  [target 0x0965]

release/src/main.blood  ·  L85   let ticks = (b+0x80000000-a) & 0x7fffffff
0947  61 98 FE     l32r a6, 0x40380034         Load the 32-bit constant 0x80000000 into a6.  [constant at 0x03A8]
094A  6A 55        add.n a5, a5, a6            Add a5 and a6 into a5.
094C  30 35 C0     sub a3, a5, a3              Subtract a3 from a5 into a3.
094F  51 93 FE     l32r a5, 0x40380028         Load the 32-bit constant 0x7fffffff into a5.  [constant at 0x039C]
0952  50 33 10     and a3, a3, a5              Set a3 to the bitwise AND of a3 and a5.

release/src/main.blood  ·  L86   if ticks >= 3584 && ticks <= 4864 { return true }
0955  51 A3 FE     l32r a5, 0x40380070         Load the 32-bit constant 0x00000e00 into a5.  [constant at 0x03E4]
0958  57 33 09     bltu a3, a5, 0x403805f1     Jump to 0x403805f1 if a3 is less than a5 (unsigned).  [target 0x0965]
095B  51 A3 FE     l32r a5, 0x40380074         Load the 32-bit constant 0x00001300 into a5.  [constant at 0x03E8]
095E  37 35 03     bltu a5, a3, 0x403805f1     Jump to 0x403805f1 if a5 is less than a3 (unsigned).  [target 0x0965]
0961  0C 12        movi.n a2, 1                Set a2 to 1.
0963  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L74   for attempt in 0..2u32 {
0965  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
0967  46 DA FF     j 0x40380560                Jump to 0x40380560.  [target 0x08D4]

release/src/main.blood  ·  L88   false
096A  0C 02        movi.n a2, 0                Set a2 to 0.

release/src/main.blood  ·  L53   fn cold_start() -> bool needs { Chip } {
096C  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
096E  00           Function alignment          Zero padding for four-byte function alignment.
096F  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__setup_io

[release/src/main.blood · line 102](../../source/firmware/release/src/main.blood#L102) · 148 instruction bytes · 0 alignment bytes

```text

release/src/main.blood  ·  L102   fn setup_io() needs { Chip } {
0970  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L104   Chip.write(0x60004028,9)
0973  21 9E FE     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
0976  0C 93        movi.n a3, 9                Set a3 to 9.
0978  C0 20 00     memw                        Order earlier memory accesses before later ones.
097B  39 A2        s32i.n a3, a2, 40           Store the 32 bits of a3 at a2 + 40.

release/src/main.blood  ·  L105   Chip.write(0x60009004,0x1b00)
097D  21 9C FE     l32r a2, 0x4038007c         Load the 32-bit constant 0x60009000 into a2.  [constant at 0x03F0]
0980  31 9D FE     l32r a3, 0x40380080         Load the 32-bit constant 0x00001b00 into a3.  [constant at 0x03F4]
0983  C0 20 00     memw                        Order earlier memory accesses before later ones.
0986  39 12        s32i.n a3, a2, 4            Store the 32 bits of a3 at a2 + 4.

release/src/main.blood  ·  L106   Chip.write(0x60009010,0x1a00)
0988  21 9A FE     l32r a2, 0x4038007c         Load the 32-bit constant 0x60009000 into a2.  [constant at 0x03F0]
098B  31 9B FE     l32r a3, 0x40380084         Load the 32-bit constant 0x00001a00 into a3.  [constant at 0x03F8]
098E  C0 20 00     memw                        Order earlier memory accesses before later ones.
0991  39 42        s32i.n a3, a2, 16           Store the 32 bits of a3 at a2 + 16.

release/src/main.blood  ·  L108   Chip.write(0x6000400c,4)
0993  21 96 FE     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
0996  0C 43        movi.n a3, 4                Set a3 to 4.
0998  C0 20 00     memw                        Order earlier memory accesses before later ones.
099B  39 32        s32i.n a3, a2, 12           Store the 32 bits of a3 at a2 + 12.

release/src/main.blood  ·  L109   Chip.write(0x60004018,0x4000)
099D  21 93 FE     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
09A0  31 97 FE     l32r a3, 0x40380088         Load the 32-bit constant 0x00004000 into a3.  [constant at 0x03FC]
09A3  C0 20 00     memw                        Order earlier memory accesses before later ones.
09A6  39 62        s32i.n a3, a2, 24           Store the 32 bits of a3 at a2 + 24.

release/src/main.blood  ·  L110   for i in 0..2u32 {
09A8  0C 24        movi.n a4, 2                Set a4 to 2.
09AA  0C 02        movi.n a2, 0                Set a2 to 0.
09AC  47 B2 3D     bgeu a2, a4, 0x40380679     Jump to 0x40380679 if a2 is at least a4 (unsigned).  [target 0x09ED]

release/src/main.blood  ·  L111   let pin = if i == 0 { 2u32 } else { 46u32 }
09AF  56 42 00     bnez a2, 0x40380643         Jump to 0x40380643 if a2 is nonzero.  [target 0x09B7]
09B2  0C 23        movi.n a3, 2                Set a3 to 2.
09B4  46 00 00     j 0x40380645                Jump to 0x40380645.  [target 0x09B9]
09B7  2C E3        movi.n a3, 46               Set a3 to 46.

release/src/main.blood  ·  L112   Chip.write(0x60004074+pin*4,0)
09B9  51 91 FE     l32r a5, 0x4038008c         Load the 32-bit constant 0x60004074 into a5.  [constant at 0x0400]
09BC  E0 63 11     slli a6, a3, 2              Shift a3 left by 2 bits into a6, filling with zeros.
09BF  6A 55        add.n a5, a5, a6            Add a5 and a6 into a5.
09C1  0C 06        movi.n a6, 0                Set a6 to 0.
09C3  C0 20 00     memw                        Order earlier memory accesses before later ones.
09C6  69 05        s32i.n a6, a5, 0            Store the 32 bits of a6 at a5.

release/src/main.blood  ·  L113   Chip.write(0x60004554+pin*4,0x500)
09C8  51 8F FE     l32r a5, 0x40380090         Load the 32-bit constant 0x60004554 into a5.  [constant at 0x0404]
09CB  E0 63 11     slli a6, a3, 2              Shift a3 left by 2 bits into a6, filling with zeros.
09CE  6A 55        add.n a5, a5, a6            Add a5 and a6 into a5.
09D0  62 A5 00     movi a6, 0x500              Set a6 to 1280.
09D3  C0 20 00     memw                        Order earlier memory accesses before later ones.
09D6  69 05        s32i.n a6, a5, 0            Store the 32 bits of a6 at a5.

release/src/main.blood  ·  L114   Chip.write(0x60009004+pin*4,0x1800)
09D8  51 8C FE     l32r a5, 0x40380094         Load the 32-bit constant 0x60009004 into a5.  [constant at 0x0408]
09DB  E0 33 11     slli a3, a3, 2              Shift a3 left by 2 bits into a3, filling with zeros.
09DE  3A 35        add.n a3, a5, a3            Add a5 and a3 into a3.
09E0  51 8B FE     l32r a5, 0x40380098         Load the 32-bit constant 0x00001800 into a5.  [constant at 0x040C]
09E3  C0 20 00     memw                        Order earlier memory accesses before later ones.
09E6  59 03        s32i.n a5, a3, 0            Store the 32 bits of a5 at a3.

release/src/main.blood  ·  L110   for i in 0..2u32 {
09E8  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
09EA  86 EF FF     j 0x40380638                Jump to 0x40380638.  [target 0x09AC]

release/src/main.blood  ·  L116   Chip.write(0x60004024,4)
09ED  21 7F FE     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
09F0  0C 43        movi.n a3, 4                Set a3 to 4.
09F2  C0 20 00     memw                        Order earlier memory accesses before later ones.
09F5  39 92        s32i.n a3, a2, 36           Store the 32 bits of a3 at a2 + 36.

release/src/main.blood  ·  L117   Chip.write(0x60004030,0x4000)
09F7  21 7D FE     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
09FA  31 80 FE     l32r a3, 0x40380088         Load the 32-bit constant 0x00004000 into a3.  [constant at 0x03FC]
09FD  C0 20 00     memw                        Order earlier memory accesses before later ones.
0A00  39 C2        s32i.n a3, a2, 48           Store the 32 bits of a3 at a2 + 48.

release/src/main.blood  ·  L102   fn setup_io() needs { Chip } {
0A02  1D F0        retw.n                      Return to the caller and restore its register window.
```

## release__poll

[release/src/main.blood · line 121](../../source/firmware/release/src/main.blood#L121) · 34 instruction bytes · 2 alignment bytes

```text

release/src/main.blood  ·  L121   fn poll() needs { Chip } {
0A04  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L95   priv const STATE:u32 = 0x3fcb0000
0A07  21 5C FE     l32r a2, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a2.  [constant at 0x0378]

release/src/main.blood  ·  L122   Chip.sample(STATE,Chip.now(),Chip.keys().to_u64(),LIVE)
0A0A  E5 7E 00     call8 0x40380e84            Call now_us using an eight-register window shift.  [target 0x11F8]
0A0D  3D 0A        mov.n a3, a10               Copy a10 to a3.
0A0F  4D 0B        mov.n a4, a11               Copy a11 to a4.
0A11  25 7C 00     call8 0x40380e60            Call buttons using an eight-register window shift.  [target 0x11D4]
0A14  0C 0E        movi.n a14, 0               Set a14 to 0.

release/src/main.blood  ·  L96   priv const LIVE:u32 = 0x3fcb0100
0A16  F1 7E FE     l32r a15, 0x4038009c        Load the 32-bit constant 0x3fcb0100 into a15.  [constant at 0x0410]

release/src/main.blood  ·  L122   Chip.sample(STATE,Chip.now(),Chip.keys().to_u64(),LIVE)
0A19  BD 03        mov.n a11, a3               Copy a3 to a11.
0A1B  CD 04        mov.n a12, a4               Copy a4 to a12.
0A1D  DD 0A        mov.n a13, a10              Copy a10 to a13.
0A1F  AD 02        mov.n a10, a2               Copy a2 to a10.
0A21  A5 AF 00     call8 0x403811a8            Call step using an eight-register window shift.  [target 0x151C]

release/src/main.blood  ·  L121   fn poll() needs { Chip } {
0A24  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
0A26  00           Function alignment          Zero padding for four-byte function alignment.
0A27  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__band

[release/src/main.blood · line 128](../../source/firmware/release/src/main.blood#L128) · 53 instruction bytes · 3 alignment bytes

```text

release/src/main.blood  ·  L128   fn band(x:u32,y:u32,w:u32,h:u32) needs { Chip } {
0A28  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L98   priv const RECT:u32 = 0x3fcb0140
0A2B  61 53 FE     l32r a6, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a6.  [constant at 0x0378]

release/src/main.blood  ·  L129   Chip.write(RECT,x)
0A2E  C0 20 00     memw                        Order earlier memory accesses before later ones.
0A31  22 66 50     s32i a2, a6, 0x140          Store the 32 bits of a2 at a6 + 320.

release/src/main.blood  ·  L130   Chip.write(RECT+4,y)
0A34  21 51 FE     l32r a2, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a2.  [constant at 0x0378]
0A37  C0 20 00     memw                        Order earlier memory accesses before later ones.
0A3A  32 62 51     s32i a3, a2, 0x144          Store the 32 bits of a3 at a2 + 324.

release/src/main.blood  ·  L131   Chip.write(RECT+8,w)
0A3D  21 4E FE     l32r a2, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a2.  [constant at 0x0378]
0A40  C0 20 00     memw                        Order earlier memory accesses before later ones.
0A43  42 62 52     s32i a4, a2, 0x148          Store the 32 bits of a4 at a2 + 328.

release/src/main.blood  ·  L132   Chip.write(RECT+12,h)
0A46  21 4C FE     l32r a2, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a2.  [constant at 0x0378]
0A49  C0 20 00     memw                        Order earlier memory accesses before later ones.
0A4C  52 62 53     s32i a5, a2, 0x14c          Store the 32 bits of a5 at a2 + 332.

release/src/main.blood  ·  L94   priv const TILE:u32 = 0x3fcac000
0A4F  A1 71 FE     l32r a10, 0x403800a0        Load the 32-bit constant 0x3fcac000 into a10.  [constant at 0x0414]

release/src/main.blood  ·  L133   let _ = Chip.send(TILE,7456,RECT)
0A52  B1 71 FE     l32r a11, 0x403800a4        Load the 32-bit constant 0x00001d20 into a11.  [constant at 0x0418]

release/src/main.blood  ·  L98   priv const RECT:u32 = 0x3fcb0140
0A55  C1 71 FE     l32r a12, 0x403800a8        Load the 32-bit constant 0x3fcb0140 into a12.  [constant at 0x041C]

release/src/main.blood  ·  L133   let _ = Chip.send(TILE,7456,RECT)
0A58  A5 34 01     call8 0x40381a30            Call panel_band using an eight-register window shift.  [target 0x1DA4]

release/src/main.blood  ·  L128   fn band(x:u32,y:u32,w:u32,h:u32) needs { Chip } {
0A5B  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
0A5D  00           Function alignment          Zero padding for four-byte function alignment.
0A5E  00           Function alignment          Zero padding for four-byte function alignment.
0A5F  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__draw

[release/src/main.blood · line 137](../../source/firmware/release/src/main.blood#L137) · 209 instruction bytes · 3 alignment bytes

```text

release/src/main.blood  ·  L137   fn draw(pct:i32,mode:u32) needs { Chip } {
0A60  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
0A63  5D 02        mov.n a5, a2                Copy a2 to a5.

release/src/main.blood  ·  L138   let mask = if mode == 2 { 0x3fffffffu32 } else if mode == 1 { 0x1fffff0u32 } else { Chip.dirty(FRAME,LIVE) }
0A65  0C 22        movi.n a2, 2                Set a2 to 2.
0A67  27 93 05     bne a3, a2, 0x403806fc      Jump to 0x403806fc if a3 differs from a2.  [target 0x0A70]
0A6A  61 6D FE     l32r a6, 0x403800ac         Load the 32-bit constant 0x3fffffff into a6.  [constant at 0x0420]
0A6D  46 05 00     j 0x40380712                Jump to 0x40380712.  [target 0x0A86]
0A70  0C 12        movi.n a2, 1                Set a2 to 1.
0A72  27 93 05     bne a3, a2, 0x40380707      Jump to 0x40380707 if a3 differs from a2.  [target 0x0A7B]
0A75  61 6B FE     l32r a6, 0x403800b0         Load the 32-bit constant 0x01fffff0 into a6.  [constant at 0x0424]
0A78  86 02 00     j 0x40380712                Jump to 0x40380712.  [target 0x0A86]

release/src/main.blood  ·  L97   priv const FRAME:u32 = 0x3fcb0120
0A7B  A1 6B FE     l32r a10, 0x403800b4        Load the 32-bit constant 0x3fcb0120 into a10.  [constant at 0x0428]

release/src/main.blood  ·  L96   priv const LIVE:u32 = 0x3fcb0100
0A7E  B1 64 FE     l32r a11, 0x4038009c        Load the 32-bit constant 0x3fcb0100 into a11.  [constant at 0x0410]

release/src/main.blood  ·  L138   let mask = if mode == 2 { 0x3fffffffu32 } else if mode == 1 { 0x1fffff0u32 } else { Chip.dirty(FRAME,LIVE) }
0A81  65 DE 00     call8 0x403814f4            Call dirty_tiles using an eight-register window shift.  [target 0x1868]
0A84  6D 0A        mov.n a6, a10               Copy a10 to a6.

release/src/main.blood  ·  L139   for i in 0..6u32 { Chip.write(FRAME+i*4,Chip.read(LIVE+i*4)) }
0A86  0C 64        movi.n a4, 6                Set a4 to 6.
0A88  0C 02        movi.n a2, 0                Set a2 to 0.
0A8A  47 B2 1E     bgeu a2, a4, 0x40380738     Jump to 0x40380738 if a2 is at least a4 (unsigned).  [target 0x0AAC]

release/src/main.blood  ·  L97   priv const FRAME:u32 = 0x3fcb0120
0A8D  71 66 FE     l32r a7, 0x403800b4         Load the 32-bit constant 0x3fcb0120 into a7.  [constant at 0x0428]

release/src/main.blood  ·  L139   for i in 0..6u32 { Chip.write(FRAME+i*4,Chip.read(LIVE+i*4)) }
0A90  E0 A2 11     slli a10, a2, 2             Shift a2 left by 2 bits into a10, filling with zeros.
0A93  AA 77        add.n a7, a7, a10           Add a7 and a10 into a7.

release/src/main.blood  ·  L96   priv const LIVE:u32 = 0x3fcb0100
0A95  A1 5E FE     l32r a10, 0x4038009c        Load the 32-bit constant 0x3fcb0100 into a10.  [constant at 0x0410]

release/src/main.blood  ·  L139   for i in 0..6u32 { Chip.write(FRAME+i*4,Chip.read(LIVE+i*4)) }
0A98  E0 B2 11     slli a11, a2, 2             Shift a2 left by 2 bits into a11, filling with zeros.
0A9B  BA AA        add.n a10, a10, a11         Add a10 and a11 into a10.
0A9D  C0 20 00     memw                        Order earlier memory accesses before later ones.
0AA0  A8 0A        l32i.n a10, a10, 0          Load 32 bits from a10 into a10.
0AA2  C0 20 00     memw                        Order earlier memory accesses before later ones.
0AA5  A9 07        s32i.n a10, a7, 0           Store the 32 bits of a10 at a7.
0AA7  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
0AA9  46 F7 FF     j 0x40380716                Jump to 0x40380716.  [target 0x0A8A]

release/src/main.blood  ·  L140   for tile in 0..30u32 {
0AAC  1C E7        movi.n a7, 30               Set a7 to 30.
0AAE  0C 02        movi.n a2, 0                Set a2 to 0.
0AB0  77 B2 7B     bgeu a2, a7, 0x403807bb     Jump to 0x403807bb if a2 is at least a7 (unsigned).  [target 0x0B2F]

release/src/main.blood  ·  L141   if mask & (1u32 << tile) == 0 { continue }
0AB3  0C 14        movi.n a4, 1                Set a4 to 1.
0AB5  00 12 40     ssl a2                      Set the left shift amount from the low five bits of a2.
0AB8  00 44 A1     sll a4, a4                  Shift a4 left by the prepared shift amount into a4, filling with zeros.
0ABB  40 46 10     and a4, a6, a4              Set a4 to the bitwise AND of a6 and a4.
0ABE  56 24 00     bnez a4, 0x40380750         Jump to 0x40380750 if a4 is nonzero.  [target 0x0AC4]
0AC1  46 19 00     j 0x403807b6                Jump to 0x403807b6.  [target 0x0B2A]

release/src/main.blood  ·  L142   let y = tile*16
0AC4  C0 42 11     slli a4, a2, 4              Shift a2 left by 4 bits into a4, filling with zeros.

release/src/main.blood  ·  L143   Chip.write(ROWS+2048,tile)
0AC7  A1 59 FE     l32r a10, 0x403800b8        Load the 32-bit constant 0x3fcb1800 into a10.  [constant at 0x042C]
0ACA  C0 20 00     memw                        Order earlier memory accesses before later ones.
0ACD  29 0A        s32i.n a2, a10, 0           Store the 32 bits of a2 at a10.

release/src/main.blood  ·  L99   priv const ROWS:u32 = 0x3fcb1000
0ACF  A1 58 FE     l32r a10, 0x403800bc        Load the 32-bit constant 0x3fcb1000 into a10.  [constant at 0x0430]

release/src/main.blood  ·  L94   priv const TILE:u32 = 0x3fcac000
0AD2  B1 50 FE     l32r a11, 0x403800a0        Load the 32-bit constant 0x3fcac000 into a11.  [constant at 0x0414]

release/src/main.blood  ·  L93   priv const FONTS:u32 = 0x3fca0000
0AD5  C1 29 FE     l32r a12, 0x40380008        Load the 32-bit constant 0x3fca0000 into a12.  [constant at 0x037C]

release/src/main.blood  ·  L97   priv const FRAME:u32 = 0x3fcb0120
0AD8  D1 54 FE     l32r a13, 0x403800b4        Load the 32-bit constant 0x3fcb0120 into a13.  [constant at 0x0428]

release/src/main.blood  ·  L144   Chip.paint(ROWS,TILE,FONTS,FRAME,pct)
0ADB  ED 05        mov.n a14, a5               Copy a5 to a14.
0ADD  25 0C 01     call8 0x4038182c            Call paint_window using an eight-register window shift.  [target 0x1BA0]

release/src/main.blood  ·  L145   if mode == 2 {
0AE0  0C 2A        movi.n a10, 2               Set a10 to 2.
0AE2  A7 93 18     bne a3, a10, 0x4038078a     Jump to 0x4038078a if a3 differs from a10.  [target 0x0AFE]

release/src/main.blood  ·  L146   band(0,y,466,if tile < 29 {16} else {2})
0AE5  0C 0A        movi.n a10, 0               Set a10 to 0.
0AE7  C2 A1 D2     movi a12, 0x1d2             Set a12 to 466.
0AEA  1C DB        movi.n a11, 29              Set a11 to 29.
0AEC  B7 B2 04     bgeu a2, a11, 0x40380780    Jump to 0x40380780 if a2 is at least a11 (unsigned).  [target 0x0AF4]
0AEF  1C 0D        movi.n a13, 16              Set a13 to 16.
0AF1  46 00 00     j 0x40380782                Jump to 0x40380782.  [target 0x0AF6]
0AF4  0C 2D        movi.n a13, 2               Set a13 to 2.
0AF6  BD 04        mov.n a11, a4               Copy a4 to a11.
0AF8  E5 F2 FF     call8 0x403806b4            Call release__band using an eight-register window shift.  [target 0x0A28]

release/src/main.blood  ·  L145   if mode == 2 {
0AFB  06 0A 00     j 0x403807b3                Jump to 0x403807b3.  [target 0x0B27]

release/src/main.blood  ·  L148   band(182,y,102,16)
0AFE  A2 A0 B6     movi a10, 182               Set a10 to 182.
0B01  C2 A0 66     movi a12, 102               Set a12 to 102.
0B04  1C 0D        movi.n a13, 16              Set a13 to 16.
0B06  BD 04        mov.n a11, a4               Copy a4 to a11.
0B08  E5 F1 FF     call8 0x403806b4            Call release__band using an eight-register window shift.  [target 0x0A28]

release/src/main.blood  ·  L149   if mode == 1 {
0B0B  0C 1A        movi.n a10, 1               Set a10 to 1.
0B0D  A7 93 16     bne a3, a10, 0x403807b3     Jump to 0x403807b3 if a3 differs from a10.  [target 0x0B27]

release/src/main.blood  ·  L150   band(88,y,74,16)
0B10  5C 8A        movi.n a10, 88              Set a10 to 88.
0B12  4C AC        movi.n a12, 74              Set a12 to 74.
0B14  1C 0D        movi.n a13, 16              Set a13 to 16.
0B16  BD 04        mov.n a11, a4               Copy a4 to a11.
0B18  E5 F0 FF     call8 0x403806b4            Call release__band using an eight-register window shift.  [target 0x0A28]

release/src/main.blood  ·  L151   band(338,y,32,16)
0B1B  A2 A1 52     movi a10, 0x152             Set a10 to 338.
0B1E  2C 0C        movi.n a12, 32              Set a12 to 32.
0B20  1C 0D        movi.n a13, 16              Set a13 to 16.
0B22  BD 04        mov.n a11, a4               Copy a4 to a11.
0B24  25 F0 FF     call8 0x403806b4            Call release__band using an eight-register window shift.  [target 0x0A28]

release/src/main.blood  ·  L154   poll()
0B27  E5 ED FF     call8 0x40380690            Call release__poll using an eight-register window shift.  [target 0x0A04]

release/src/main.blood  ·  L140   for tile in 0..30u32 {
0B2A  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
0B2C  06 E0 FF     j 0x4038073c                Jump to 0x4038073c.  [target 0x0AB0]

release/src/main.blood  ·  L137   fn draw(pct:i32,mode:u32) needs { Chip } {
0B2F  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
0B31  00           Function alignment          Zero padding for four-byte function alignment.
0B32  00           Function alignment          Zero padding for four-byte function alignment.
0B33  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__rtc_inputs

[release/src/main.blood · line 224](../../source/firmware/release/src/main.blood#L224) · 49 instruction bytes · 3 alignment bytes

```text

release/src/main.blood  ·  L224   pub fn rtc_inputs() -> u32 needs { Chip } {
0B34  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L225   let g = Chip.read(RTC_GPIO+0x3c)
0B37  21 2D FE     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
0B3A  C0 20 00     memw                        Order earlier memory accesses before later ones.
0B3D  28 F2        l32i.n a2, a2, 60           Load 32 bits from a2 + 60 into a2.

release/src/main.blood  ·  L226   ((g >> 3) & 1) | (((g ^ 1) & 1) << 1) | (Chip.read(0x60038004) & 4)
0B3F  20 33 41     srli a3, a2, 3              Shift a2 right by 3 bits into a3, filling with zeros.
0B42  30 30 04     extui a3, a3, 0, 1          Extract bit 0 of a3 into a3 and zero-fill the high bits.
0B45  0C 14        movi.n a4, 1                Set a4 to 1.
0B47  40 22 30     xor a2, a2, a4              Set a2 to the bitwise XOR of a2 and a4.
0B4A  20 20 04     extui a2, a2, 0, 1          Extract bit 0 of a2 into a2 and zero-fill the high bits.
0B4D  F0 22 11     slli a2, a2, 1              Shift a2 left by 1 bit into a2, filling with zeros.
0B50  20 23 20     or a2, a3, a2               Set a2 to the bitwise OR of a3 and a2.
0B53  31 38 FE     l32r a3, 0x403800c0         Load the 32-bit constant 0x60038000 into a3.  [constant at 0x0434]
0B56  C0 20 00     memw                        Order earlier memory accesses before later ones.
0B59  38 13        l32i.n a3, a3, 4            Load 32 bits from a3 + 4 into a3.
0B5B  0C 44        movi.n a4, 4                Set a4 to 4.
0B5D  40 33 10     and a3, a3, a4              Set a3 to the bitwise AND of a3 and a4.
0B60  30 22 20     or a2, a2, a3               Set a2 to the bitwise OR of a2 and a3.

release/src/main.blood  ·  L224   pub fn rtc_inputs() -> u32 needs { Chip } {
0B63  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
0B65  00           Function alignment          Zero padding for four-byte function alignment.
0B66  00           Function alignment          Zero padding for four-byte function alignment.
0B67  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__rtc_ticks

[release/src/main.blood · line 232](../../source/firmware/release/src/main.blood#L232) · 75 instruction bytes · 1 alignment bytes

```text

release/src/main.blood  ·  L232   fn rtc_ticks() -> u64 needs { Chip } {
0B68  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L233   let select = Chip.read(RTC_BASE+0x0c) & 0x38000000
0B6B  21 0D FE     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
0B6E  C0 20 00     memw                        Order earlier memory accesses before later ones.
0B71  28 32        l32i.n a2, a2, 12           Load 32 bits from a2 + 12 into a2.
0B73  31 31 FE     l32r a3, 0x403800c4         Load the 32-bit constant 0x38000000 into a3.  [constant at 0x0438]
0B76  30 32 10     and a3, a2, a3              Set a3 to the bitwise AND of a2 and a3.

release/src/main.blood  ·  L234   for i in 0..10u32 {
0B79  0C A4        movi.n a4, 10               Set a4 to 10.
0B7B  0C 02        movi.n a2, 0                Set a2 to 0.
0B7D  47 B2 17     bgeu a2, a4, 0x40380824     Jump to 0x40380824 if a2 is at least a4 (unsigned).  [target 0x0B98]

release/src/main.blood  ·  L235   Chip.write(RTC_BASE+0x0c,select | 0x80000000)
0B80  51 08 FE     l32r a5, 0x4038002c         Load the 32-bit constant 0x60008000 into a5.  [constant at 0x03A0]
0B83  61 09 FE     l32r a6, 0x40380034         Load the 32-bit constant 0x80000000 into a6.  [constant at 0x03A8]
0B86  60 63 20     or a6, a3, a6               Set a6 to the bitwise OR of a3 and a6.
0B89  C0 20 00     memw                        Order earlier memory accesses before later ones.
0B8C  69 35        s32i.n a6, a5, 12           Store the 32 bits of a6 at a5 + 12.

release/src/main.blood  ·  L236   Chip.delay_us(1)
0B8E  0C 1A        movi.n a10, 1               Set a10 to 1.
0B90  25 70 00     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

release/src/main.blood  ·  L234   for i in 0..10u32 {
0B93  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
0B95  06 F9 FF     j 0x40380809                Jump to 0x40380809.  [target 0x0B7D]

release/src/main.blood  ·  L238   let high = Chip.read(RTC_BASE+0x14) & 65535
0B98  21 02 FE     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
0B9B  C0 20 00     memw                        Order earlier memory accesses before later ones.
0B9E  28 52        l32i.n a2, a2, 20           Load 32 bits from a2 + 20 into a2.
0BA0  20 20 F4     extui a2, a2, 0, 16         Extract bits 0 through 15 of a2 into a2 and zero-fill the high bits.

release/src/main.blood  ·  L239   (high.to_u64()<<32) | Chip.read(RTC_BASE+0x10).to_u64()
0BA3  31 FF FD     l32r a3, 0x4038002c         Load the 32-bit constant 0x60008000 into a3.  [constant at 0x03A0]
0BA6  C0 20 00     memw                        Order earlier memory accesses before later ones.
0BA9  38 43        l32i.n a3, a3, 16           Load 32 bits from a3 + 16 into a3.

release/src/main.blood  ·  L232   fn rtc_ticks() -> u64 needs { Chip } {
0BAB  8D 03        mov.n a8, a3                Copy a3 to a8.
0BAD  3D 02        mov.n a3, a2                Copy a2 to a3.
0BAF  2D 08        mov.n a2, a8                Copy a8 to a2.
0BB1  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
0BB3  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__rtc_request

[release/src/main.blood · line 246](../../source/firmware/release/src/main.blood#L246) · 450 instruction bytes · 2 alignment bytes

```text

release/src/main.blood  ·  L246   fn rtc_request(ticks:u32) -> u32 needs { Chip } {
0BB4  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
0BB7  5D 02        mov.n a5, a2                Copy a2 to a5.

release/src/main.blood  ·  L247   let check = rtc_ticks()
0BB9  E5 FA FF     call8 0x403807f4            Call release__rtc_ticks using an eight-register window shift.  [target 0x0B68]
0BBC  4D 0A        mov.n a4, a10               Copy a10 to a4.
0BBE  6D 0B        mov.n a6, a11               Copy a11 to a6.

release/src/main.blood  ·  L248   Chip.delay_us(128)
0BC0  A2 A0 80     movi a10, 128               Set a10 to 128.
0BC3  25 6D 00     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

release/src/main.blood  ·  L249   let start = rtc_ticks()
0BC6  25 FA FF     call8 0x403807f4            Call release__rtc_ticks using an eight-register window shift.  [target 0x0B68]
0BC9  3D 0A        mov.n a3, a10               Copy a10 to a3.
0BCB  2D 0B        mov.n a2, a11               Copy a11 to a2.

release/src/main.blood  ·  L250   if start < check+8 || start > check+40 { return 64 }
0BCD  8B 74        addi.n a7, a4, 8            Add 8 to a4 and store in a7.
0BCF  0C 0A        movi.n a10, 0               Set a10 to 0.
0BD1  47 B7 01     bgeu a7, a4, 0x40380862     Jump to 0x40380862 if a7 is at least a4 (unsigned).  [target 0x0BD6]
0BD4  0C 1A        movi.n a10, 1               Set a10 to 1.
0BD6  BD 06        mov.n a11, a6               Copy a6 to a11.
0BD8  AA AB        add.n a10, a11, a10         Add a11 and a10 into a10.
0BDA  77 33 04     bltu a3, a7, 0x4038086e     Jump to 0x4038086e if a3 is less than a7 (unsigned).  [target 0x0BE2]
0BDD  0C 07        movi.n a7, 0                Set a7 to 0.
0BDF  46 00 00     j 0x40380870                Jump to 0x40380870.  [target 0x0BE4]
0BE2  0C 17        movi.n a7, 1                Set a7 to 1.
0BE4  0C 0B        movi.n a11, 0               Set a11 to 0.
0BE6  A7 92 01     bne a2, a10, 0x40380877     Jump to 0x40380877 if a2 differs from a10.  [target 0x0BEB]
0BE9  0C 1B        movi.n a11, 1               Set a11 to 1.
0BEB  A7 32 04     bltu a2, a10, 0x4038087f    Jump to 0x4038087f if a2 is less than a10 (unsigned).  [target 0x0BF3]
0BEE  0C 0A        movi.n a10, 0               Set a10 to 0.
0BF0  46 00 00     j 0x40380881                Jump to 0x40380881.  [target 0x0BF5]
0BF3  0C 1A        movi.n a10, 1               Set a10 to 1.
0BF5  70 7B 10     and a7, a11, a7             Set a7 to the bitwise AND of a11 and a7.
0BF8  70 7A 20     or a7, a10, a7              Set a7 to the bitwise OR of a10 and a7.
0BFB  56 F7 02     bnez a7, 0x403808ba         Jump to 0x403808ba if a7 is nonzero.  [target 0x0C2E]
0BFE  72 C4 28     addi a7, a4, 40             Add 40 to a4 and store in a7.
0C01  47 37 04     bltu a7, a4, 0x40380895     Jump to 0x40380895 if a7 is less than a4 (unsigned).  [target 0x0C09]
0C04  0C 04        movi.n a4, 0                Set a4 to 0.
0C06  46 00 00     j 0x40380897                Jump to 0x40380897.  [target 0x0C0B]
0C09  0C 14        movi.n a4, 1                Set a4 to 1.
0C0B  4A 46        add.n a4, a6, a4            Add a6 and a4 into a4.
0C0D  0C 06        movi.n a6, 0                Set a6 to 0.
0C0F  37 B7 01     bgeu a7, a3, 0x403808a0     Jump to 0x403808a0 if a7 is at least a3 (unsigned).  [target 0x0C14]
0C12  0C 16        movi.n a6, 1                Set a6 to 1.
0C14  0C 07        movi.n a7, 0                Set a7 to 0.
0C16  27 94 01     bne a4, a2, 0x403808a7      Jump to 0x403808a7 if a4 differs from a2.  [target 0x0C1B]
0C19  0C 17        movi.n a7, 1                Set a7 to 1.
0C1B  27 34 04     bltu a4, a2, 0x403808af     Jump to 0x403808af if a4 is less than a2 (unsigned).  [target 0x0C23]
0C1E  0C 04        movi.n a4, 0                Set a4 to 0.
0C20  46 00 00     j 0x403808b1                Jump to 0x403808b1.  [target 0x0C25]
0C23  0C 14        movi.n a4, 1                Set a4 to 1.
0C25  60 67 10     and a6, a7, a6              Set a6 to the bitwise AND of a7 and a6.
0C28  60 44 20     or a4, a4, a6               Set a4 to the bitwise OR of a4 and a6.
0C2B  16 34 00     beqz a4, 0x403808be         Jump to 0x403808be if a4 is zero.  [target 0x0C32]
0C2E  4C 02        movi.n a2, 64               Set a2 to 64.
0C30  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L251   let target = start+ticks.to_u64()
0C32  4D 05        mov.n a4, a5                Copy a5 to a4.
0C34  4A 43        add.n a4, a3, a4            Add a3 and a4 into a4.
0C36  0C 06        movi.n a6, 0                Set a6 to 0.
0C38  37 B4 01     bgeu a4, a3, 0x403808c9     Jump to 0x403808c9 if a4 is at least a3 (unsigned).  [target 0x0C3D]
0C3B  0C 16        movi.n a6, 1                Set a6 to 1.
0C3D  7D 02        mov.n a7, a2                Copy a2 to a7.
0C3F  6A 77        add.n a7, a7, a6            Add a7 and a6 into a7.
0C41  6D 04        mov.n a6, a4                Copy a4 to a6.
0C43  4D 07        mov.n a4, a7                Copy a7 to a4.

release/src/main.blood  ·  L252   if target >= 0x1000000000000u64 { return 64 }
0C45  0C 0A        movi.n a10, 0               Set a10 to 0.
0C47  71 FD FD     l32r a7, 0x403800c8         Load the 32-bit constant 0x00010000 into a7.  [constant at 0x043C]
0C4A  A7 B6 04     bgeu a6, a10, 0x403808de    Jump to 0x403808de if a6 is at least a10 (unsigned).  [target 0x0C52]
0C4D  0C 0A        movi.n a10, 0               Set a10 to 0.
0C4F  46 00 00     j 0x403808e0                Jump to 0x403808e0.  [target 0x0C54]
0C52  0C 1A        movi.n a10, 1               Set a10 to 1.
0C54  0C 0B        movi.n a11, 0               Set a11 to 0.
0C56  77 94 01     bne a4, a7, 0x403808e7      Jump to 0x403808e7 if a4 differs from a7.  [target 0x0C5B]
0C59  0C 1B        movi.n a11, 1               Set a11 to 1.
0C5B  47 37 04     bltu a7, a4, 0x403808ef     Jump to 0x403808ef if a7 is less than a4 (unsigned).  [target 0x0C63]
0C5E  0C 07        movi.n a7, 0                Set a7 to 0.
0C60  46 00 00     j 0x403808f1                Jump to 0x403808f1.  [target 0x0C65]
0C63  0C 17        movi.n a7, 1                Set a7 to 1.
0C65  A0 AB 10     and a10, a11, a10           Set a10 to the bitwise AND of a11 and a10.
0C68  A0 77 20     or a7, a7, a10              Set a7 to the bitwise OR of a7 and a10.
0C6B  16 37 00     beqz a7, 0x403808fe         Jump to 0x403808fe if a7 is zero.  [target 0x0C72]
0C6E  4C 02        movi.n a2, 64               Set a2 to 64.
0C70  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L253   Chip.write(RTC_BASE+0x4c,0x403) // W1C only wake, reject and main timer
0C72  71 CB FD     l32r a7, 0x4038002c         Load the 32-bit constant 0x60008000 into a7.  [constant at 0x03A0]
0C75  A2 A4 03     movi a10, 0x403             Set a10 to 1027.
0C78  C0 20 00     memw                        Order earlier memory accesses before later ones.
0C7B  A2 67 13     s32i a10, a7, 76            Store the 32 bits of a10 at a7 + 76.

release/src/main.blood  ·  L254   Chip.write(RTC_BASE+4,(target & 0xffffffffu64).to_u32())
0C7E  71 C8 FD     l32r a7, 0x4038002c         Load the 32-bit constant 0x60008000 into a7.  [constant at 0x03A0]
0C81  7C FA        movi.n a10, -1              Set a10 to -1.
0C83  A0 66 10     and a6, a6, a10             Set a6 to the bitwise AND of a6 and a10.
0C86  C0 20 00     memw                        Order earlier memory accesses before later ones.
0C89  69 17        s32i.n a6, a7, 4            Store the 32 bits of a6 at a7 + 4.

release/src/main.blood  ·  L255   Chip.write(RTC_BASE+8,(target >> 32).to_u32() | 0x10000)
0C8B  61 C5 FD     l32r a6, 0x4038002c         Load the 32-bit constant 0x60008000 into a6.  [constant at 0x03A0]
0C8E  71 EB FD     l32r a7, 0x403800c8         Load the 32-bit constant 0x00010000 into a7.  [constant at 0x043C]
0C91  70 44 20     or a4, a4, a7               Set a4 to the bitwise OR of a4 and a7.
0C94  C0 20 00     memw                        Order earlier memory accesses before later ones.
0C97  49 26        s32i.n a4, a6, 8            Store the 32 bits of a4 at a6 + 8.

release/src/main.blood  ·  L256   let event = rtc_inputs()
0C99  A5 E9 FF     call8 0x403807c0            Call release__rtc_inputs using an eight-register window shift.  [target 0x0B34]
0C9C  4D 0A        mov.n a4, a10               Copy a10 to a4.

release/src/main.blood  ·  L257   if event != 0 || Chip.read(RTC_BASE+0x44) & 0x403 != 0 { return 64 | event }
0C9E  56 14 01     bnez a4, 0x4038093f         Jump to 0x4038093f if a4 is nonzero.  [target 0x0CB3]
0CA1  61 BF FD     l32r a6, 0x4038002c         Load the 32-bit constant 0x60008000 into a6.  [constant at 0x03A0]
0CA4  C0 20 00     memw                        Order earlier memory accesses before later ones.
0CA7  62 26 11     l32i a6, a6, 68             Load 32 bits from a6 + 68 into a6.
0CAA  72 A4 03     movi a7, 0x403              Set a7 to 1027.
0CAD  70 66 10     and a6, a6, a7              Set a6 to the bitwise AND of a6 and a7.
0CB0  16 66 00     beqz a6, 0x40380946         Jump to 0x40380946 if a6 is zero.  [target 0x0CBA]
0CB3  4C 02        movi.n a2, 64               Set a2 to 64.
0CB5  40 22 20     or a2, a2, a4               Set a2 to the bitwise OR of a2 and a4.
0CB8  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L258   let bridge = Chip.read(RTC_BASE+0x18) & 0x400000
0CBA  41 B9 FD     l32r a4, 0x4038002c         Load the 32-bit constant 0x60008000 into a4.  [constant at 0x03A0]
0CBD  C0 20 00     memw                        Order earlier memory accesses before later ones.
0CC0  48 64        l32i.n a4, a4, 24           Load 32 bits from a4 + 24 into a4.
0CC2  61 DF FD     l32r a6, 0x403800cc         Load the 32-bit constant 0x00400000 into a6.  [constant at 0x0440]
0CC5  60 64 10     and a6, a4, a6              Set a6 to the bitwise AND of a4 and a6.

release/src/main.blood  ·  L259   Chip.write(RTC_BASE+0x18,bridge | 0x80000000)
0CC8  41 B6 FD     l32r a4, 0x4038002c         Load the 32-bit constant 0x60008000 into a4.  [constant at 0x03A0]
0CCB  71 B7 FD     l32r a7, 0x40380034         Load the 32-bit constant 0x80000000 into a7.  [constant at 0x03A8]
0CCE  70 76 20     or a7, a6, a7               Set a7 to the bitwise OR of a6 and a7.
0CD1  C0 20 00     memw                        Order earlier memory accesses before later ones.
0CD4  79 64        s32i.n a7, a4, 24           Store the 32 bits of a7 at a4 + 24.

release/src/main.blood  ·  L262   for i in 0..32768u32 {
0CD6  A1 DB FD     l32r a10, 0x403800d0        Load the 32-bit constant 0x00008000 into a10.  [constant at 0x0444]
0CD9  0C 04        movi.n a4, 0                Set a4 to 0.
0CDB  A7 34 02     bltu a4, a10, 0x4038096d    Jump to 0x4038096d if a4 is less than a10 (unsigned).  [target 0x0CE1]
0CDE  C6 21 00     j 0x403809f5                Jump to 0x403809f5.  [target 0x0D69]

release/src/main.blood  ·  L263   let raw = Chip.read(RTC_BASE+0x44)
0CE1  71 AF FD     l32r a7, 0x4038002c         Load the 32-bit constant 0x60008000 into a7.  [constant at 0x03A0]
0CE4  C0 20 00     memw                        Order earlier memory accesses before later ones.
0CE7  72 27 11     l32i a7, a7, 68             Load 32 bits from a7 + 68 into a7.

release/src/main.blood  ·  L264   if raw & 2 != 0 { return 32 }
0CEA  0C 2B        movi.n a11, 2               Set a11 to 2.
0CEC  B0 B7 10     and a11, a7, a11            Set a11 to the bitwise AND of a7 and a11.
0CEF  16 3B 00     beqz a11, 0x40380982        Jump to 0x40380982 if a11 is zero.  [target 0x0CF6]
0CF2  2C 02        movi.n a2, 32               Set a2 to 32.
0CF4  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L265   if raw & 1 != 0 {
0CF6  70 70 04     extui a7, a7, 0, 1          Extract bit 0 of a7 into a7 and zero-fill the high bits.
0CF9  16 77 06     beqz a7, 0x403809f0         Jump to 0x403809f0 if a7 is zero.  [target 0x0D64]

release/src/main.blood  ·  L266   let cause = Chip.read(RTC_BASE+0x130)
0CFC  41 A9 FD     l32r a4, 0x4038002c         Load the 32-bit constant 0x60008000 into a4.  [constant at 0x03A0]
0CFF  C0 20 00     memw                        Order earlier memory accesses before later ones.
0D02  82 A1 30     movi a8, 0x130              Set a8 to 304.
0D05  8A 84        add.n a8, a4, a8            Add a4 and a8 into a8.
0D07  48 08        l32i.n a4, a8, 0            Load 32 bits from a8 into a4.

release/src/main.blood  ·  L267   let result = (cause & 8) | ((cause & 4)<<2)
0D09  0C 86        movi.n a6, 8                Set a6 to 8.
0D0B  60 64 10     and a6, a4, a6              Set a6 to the bitwise AND of a4 and a6.
0D0E  0C 47        movi.n a7, 4                Set a7 to 4.
0D10  70 44 10     and a4, a4, a7              Set a4 to the bitwise AND of a4 and a7.
0D13  E0 44 11     slli a4, a4, 2              Shift a4 left by 2 bits into a4, filling with zeros.
0D16  40 46 20     or a4, a6, a4               Set a4 to the bitwise OR of a6 and a4.

release/src/main.blood  ·  L268   if result == 0 { return 64 }
0D19  56 34 00     bnez a4, 0x403809ac         Jump to 0x403809ac if a4 is nonzero.  [target 0x0D20]
0D1C  4C 02        movi.n a2, 64               Set a2 to 64.
0D1E  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L269   if ticks == 256 {
0D20  62 A1 00     movi a6, 0x100              Set a6 to 256.
0D23  67 95 39     bne a5, a6, 0x403809ec      Jump to 0x403809ec if a5 differs from a6.  [target 0x0D60]

release/src/main.blood  ·  L270   let end = rtc_ticks()
0D26  25 E4 FF     call8 0x403807f4            Call release__rtc_ticks using an eight-register window shift.  [target 0x0B68]
0D29  5D 0A        mov.n a5, a10               Copy a10 to a5.
0D2B  6D 0B        mov.n a6, a11               Copy a11 to a6.

release/src/main.blood  ·  L271   if end < start { return 64 }
0D2D  0C 07        movi.n a7, 0                Set a7 to 0.
0D2F  37 B5 01     bgeu a5, a3, 0x403809c0     Jump to 0x403809c0 if a5 is at least a3 (unsigned).  [target 0x0D34]
0D32  0C 17        movi.n a7, 1                Set a7 to 1.
0D34  0C 0A        movi.n a10, 0               Set a10 to 0.
0D36  27 96 01     bne a6, a2, 0x403809c7      Jump to 0x403809c7 if a6 differs from a2.  [target 0x0D3B]
0D39  0C 1A        movi.n a10, 1               Set a10 to 1.
0D3B  27 36 04     bltu a6, a2, 0x403809cf     Jump to 0x403809cf if a6 is less than a2 (unsigned).  [target 0x0D43]
0D3E  0C 02        movi.n a2, 0                Set a2 to 0.
0D40  46 00 00     j 0x403809d1                Jump to 0x403809d1.  [target 0x0D45]
0D43  0C 12        movi.n a2, 1                Set a2 to 1.
0D45  70 6A 10     and a6, a10, a7             Set a6 to the bitwise AND of a10 and a7.
0D48  60 22 20     or a2, a2, a6               Set a2 to the bitwise OR of a2 and a6.
0D4B  16 32 00     beqz a2, 0x403809de         Jump to 0x403809de if a2 is zero.  [target 0x0D52]
0D4E  4C 02        movi.n a2, 64               Set a2 to 64.
0D50  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L272   return result | (((end-start) & 65535).to_u32()<<16)
0D52  30 25 C0     sub a2, a5, a3              Subtract a3 from a5 into a2.
0D55  20 20 F4     extui a2, a2, 0, 16         Extract bits 0 through 15 of a2 into a2 and zero-fill the high bits.
0D58  00 22 11     slli a2, a2, 16             Shift a2 left by 16 bits into a2, filling with zeros.
0D5B  20 24 20     or a2, a4, a2               Set a2 to the bitwise OR of a4 and a2.
0D5E  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L274   return result
0D60  2D 04        mov.n a2, a4                Copy a4 to a2.
0D62  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L262   for i in 0..32768u32 {
0D64  1B 44        addi.n a4, a4, 1            Add 1 to a4 and store in a4.
0D66  46 DC FF     j 0x40380967                Jump to 0x40380967.  [target 0x0CDB]

release/src/main.blood  ·  L277   Chip.write(RTC_BASE+0x18,bridge)
0D69  21 8D FD     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
0D6C  C0 20 00     memw                        Order earlier memory accesses before later ones.
0D6F  69 62        s32i.n a6, a2, 24           Store the 32 bits of a6 at a2 + 24.

release/src/main.blood  ·  L278   128
0D71  22 A0 80     movi a2, 128                Set a2 to 128.

release/src/main.blood  ·  L246   fn rtc_request(ticks:u32) -> u32 needs { Chip } {
0D74  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
0D76  00           Function alignment          Zero padding for four-byte function alignment.
0D77  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__rtc_light

[release/src/main.blood · line 284](../../source/firmware/release/src/main.blood#L284) · 742 instruction bytes · 2 alignment bytes

```text

release/src/main.blood  ·  L284   pub fn rtc_light(ticks:u32) -> u32 needs { Chip } {
0D78  36 A1 00     entry a1, 80                Rotate the register window and reserve 80 stack bytes using a1.

release/src/main.blood  ·  L285   let event = rtc_inputs()
0D7B  A5 DB FF     call8 0x403807c0            Call release__rtc_inputs using an eight-register window shift.  [target 0x0B34]
0D7E  3D 0A        mov.n a3, a10               Copy a10 to a3.

release/src/main.blood  ·  L286   if event != 0 { return 64 | event }
0D80  16 63 00     beqz a3, 0x40380a16         Jump to 0x40380a16 if a3 is zero.  [target 0x0D8A]
0D83  4C 02        movi.n a2, 64               Set a2 to 64.
0D85  30 22 20     or a2, a2, a3               Set a2 to the bitwise OR of a2 and a3.
0D88  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L287   if ticks != 256 && ticks != 81920 { return 64 }
0D8A  32 A1 00     movi a3, 0x100              Set a3 to 256.
0D8D  37 12 09     beq a2, a3, 0x40380a26      Jump to 0x40380a26 if a2 equals a3.  [target 0x0D9A]
0D90  31 AE FD     l32r a3, 0x403800d4         Load the 32-bit constant 0x00014000 into a3.  [constant at 0x0448]
0D93  37 12 03     beq a2, a3, 0x40380a26      Jump to 0x40380a26 if a2 equals a3.  [target 0x0D9A]
0D96  4C 02        movi.n a2, 64               Set a2 to 64.
0D98  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L220   priv const RTC_BASE:u32 = 0x60008000
0D9A  31 81 FD     l32r a3, 0x4038002c         Load the 32-bit constant 0x60008000 into a3.  [constant at 0x03A0]

release/src/main.blood  ·  L288   let options = Chip.read(RTC_BASE) & 0x7fffffff
0D9D  C0 20 00     memw                        Order earlier memory accesses before later ones.
0DA0  38 03        l32i.n a3, a3, 0            Load 32 bits from a3 into a3.
0DA2  41 7E FD     l32r a4, 0x40380028         Load the 32-bit constant 0x7fffffff into a4.  [constant at 0x039C]
0DA5  40 33 10     and a3, a3, a4              Set a3 to the bitwise AND of a3 and a4.

release/src/main.blood  ·  L289   let clock = Chip.read(RTC_BASE+0x74)
0DA8  41 7E FD     l32r a4, 0x4038002c         Load the 32-bit constant 0x60008000 into a4.  [constant at 0x03A0]
0DAB  C0 20 00     memw                        Order earlier memory accesses before later ones.
0DAE  42 24 1D     l32i a4, a4, 116            Load 32 bits from a4 + 116 into a4.

release/src/main.blood  ·  L290   let digital = Chip.read(RTC_BASE+0x90)
0DB1  51 7B FD     l32r a5, 0x4038002c         Load the 32-bit constant 0x60008000 into a5.  [constant at 0x03A0]
0DB4  C0 20 00     memw                        Order earlier memory accesses before later ones.
0DB7  52 25 24     l32i a5, a5, 144            Load 32 bits from a5 + 144 into a5.

release/src/main.blood  ·  L291   let periph = Chip.read(RTC_BASE+0x88)
0DBA  61 79 FD     l32r a6, 0x4038002c         Load the 32-bit constant 0x60008000 into a6.  [constant at 0x03A0]
0DBD  C0 20 00     memw                        Order earlier memory accesses before later ones.
0DC0  62 26 22     l32i a6, a6, 136            Load 32 bits from a6 + 136 into a6.

release/src/main.blood  ·  L292   let reg = Chip.read(RTC_BASE+0x84)
0DC3  71 77 FD     l32r a7, 0x4038002c         Load the 32-bit constant 0x60008000 into a7.  [constant at 0x03A0]
0DC6  C0 20 00     memw                        Order earlier memory accesses before later ones.
0DC9  72 27 21     l32i a7, a7, 132            Load 32 bits from a7 + 132 into a7.

release/src/main.blood  ·  L293   let pin0 = Chip.read(RTC_GPIO+0x74)
0DCC  A1 88 FD     l32r a10, 0x40380078        Load the 32-bit constant 0x60004000 into a10.  [constant at 0x03EC]
0DCF  C0 20 00     memw                        Order earlier memory accesses before later ones.
0DD2  A2 2A 1D     l32i a10, a10, 116          Load 32 bits from a10 + 116 into a10.
0DD5  8D 0A        mov.n a8, a10               Copy a10 to a8.
0DD7  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

release/src/main.blood  ·  L294   let pin3 = Chip.read(RTC_GPIO+0x80)
0DD9  A1 84 FD     l32r a10, 0x40380078        Load the 32-bit constant 0x60004000 into a10.  [constant at 0x03EC]
0DDC  C0 20 00     memw                        Order earlier memory accesses before later ones.
0DDF  A2 2A 20     l32i a10, a10, 128          Load 32 bits from a10 + 128 into a10.
0DE2  8D 0A        mov.n a8, a10               Copy a10 to a8.
0DE4  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.

release/src/main.blood  ·  L297   if options & 0x1540 != 0 || clock & 0xca000000 != 0 ||
0DE6  A1 99 FD     l32r a10, 0x403800d8        Load the 32-bit constant 0x00001540 into a10.  [constant at 0x044C]
0DE9  A0 A3 10     and a10, a3, a10            Set a10 to the bitwise AND of a3 and a10.
0DEC  56 6A 05     bnez a10, 0x40380ad2        Jump to 0x40380ad2 if a10 is nonzero.  [target 0x0E46]
0DEF  A1 98 FD     l32r a10, 0x403800dc        Load the 32-bit constant 0xca000000 into a10.  [constant at 0x0450]
0DF2  A0 A4 10     and a10, a4, a10            Set a10 to the bitwise AND of a4 and a10.
0DF5  56 DA 04     bnez a10, 0x40380ad2        Jump to 0x40380ad2 if a10 is nonzero.  [target 0x0E46]

release/src/main.blood  ·  L298   digital & 0x282008 != 0 || periph & 0x40000 != 0 || reg & 0x40000000 != 0 ||
0DF8  A1 97 FD     l32r a10, 0x403800e0        Load the 32-bit constant 0x00282008 into a10.  [constant at 0x0454]
0DFB  A0 A5 10     and a10, a5, a10            Set a10 to the bitwise AND of a5 and a10.
0DFE  56 4A 04     bnez a10, 0x40380ad2        Jump to 0x40380ad2 if a10 is nonzero.  [target 0x0E46]
0E01  A1 95 FD     l32r a10, 0x403800e4        Load the 32-bit constant 0x00040000 into a10.  [constant at 0x0458]
0E04  A0 A6 10     and a10, a6, a10            Set a10 to the bitwise AND of a6 and a10.
0E07  56 BA 03     bnez a10, 0x40380ad2        Jump to 0x40380ad2 if a10 is nonzero.  [target 0x0E46]
0E0A  A1 62 FD     l32r a10, 0x40380020        Load the 32-bit constant 0x40000000 into a10.  [constant at 0x0394]
0E0D  A0 A7 10     and a10, a7, a10            Set a10 to the bitwise AND of a7 and a10.
0E10  56 2A 03     bnez a10, 0x40380ad2        Jump to 0x40380ad2 if a10 is nonzero.  [target 0x0E46]

release/src/main.blood  ·  L299   (pin0 | pin3) & 0x3e400 != 0 || Chip.read(RTC_BASE+0x18) & 0x80000000 != 0 ||
0E13  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
0E15  98 11        l32i.n a9, a1, 4            Load 32 bits from the stack at a1 + 4 into a9.
0E17  90 A8 20     or a10, a8, a9              Set a10 to the bitwise OR of a8 and a9.
0E1A  B1 90 FD     l32r a11, 0x403800e8        Load the 32-bit constant 0x0003e400 into a11.  [constant at 0x045C]
0E1D  B0 AA 10     and a10, a10, a11           Set a10 to the bitwise AND of a10 and a11.
0E20  56 2A 02     bnez a10, 0x40380ad2        Jump to 0x40380ad2 if a10 is nonzero.  [target 0x0E46]
0E23  A1 5F FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0E26  C0 20 00     memw                        Order earlier memory accesses before later ones.
0E29  A8 6A        l32i.n a10, a10, 24         Load 32 bits from a10 + 24 into a10.
0E2B  B1 5F FD     l32r a11, 0x40380034        Load the 32-bit constant 0x80000000 into a11.  [constant at 0x03A8]
0E2E  B0 AA 10     and a10, a10, a11           Set a10 to the bitwise AND of a10 and a11.
0E31  56 1A 01     bnez a10, 0x40380ad2        Jump to 0x40380ad2 if a10 is nonzero.  [target 0x0E46]

release/src/main.blood  ·  L300   Chip.read(RTC_BASE+0x40) & 0x403 != 0 { return 64 }
0E34  A1 5B FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0E37  C0 20 00     memw                        Order earlier memory accesses before later ones.
0E3A  A2 2A 10     l32i a10, a10, 64           Load 32 bits from a10 + 64 into a10.
0E3D  B2 A4 03     movi a11, 0x403             Set a11 to 1027.
0E40  B0 AA 10     and a10, a10, a11           Set a10 to the bitwise AND of a10 and a11.
0E43  16 3A 00     beqz a10, 0x40380ad6        Jump to 0x40380ad6 if a10 is zero.  [target 0x0E4A]
0E46  4C 02        movi.n a2, 64               Set a2 to 64.
0E48  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L301   let sdio = Chip.read(RTC_BASE+0x7c)
0E4A  A1 55 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0E4D  C0 20 00     memw                        Order earlier memory accesses before later ones.
0E50  A2 2A 1F     l32i a10, a10, 124          Load 32 bits from a10 + 124 into a10.
0E53  8D 0A        mov.n a8, a10               Copy a10 to a8.
0E55  89 21        s32i.n a8, a1, 8            Store the 32 bits of a8 at the stack at a1 + 8.

release/src/main.blood  ·  L302   let timing = Chip.read(RTC_BASE+0x1c)
0E57  A1 52 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0E5A  C0 20 00     memw                        Order earlier memory accesses before later ones.
0E5D  A8 7A        l32i.n a10, a10, 28         Load 32 bits from a10 + 28 into a10.
0E5F  8D 0A        mov.n a8, a10               Copy a10 to a8.
0E61  89 31        s32i.n a8, a1, 12           Store the 32 bits of a8 at the stack at a1 + 12.

release/src/main.blood  ·  L303   let wake = Chip.read(RTC_BASE+0x3c)
0E63  A1 4F FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0E66  C0 20 00     memw                        Order earlier memory accesses before later ones.
0E69  A8 FA        l32i.n a10, a10, 60         Load 32 bits from a10 + 60 into a10.
0E6B  8D 0A        mov.n a8, a10               Copy a10 to a8.
0E6D  89 41        s32i.n a8, a1, 16           Store the 32 bits of a8 at the stack at a1 + 16.

release/src/main.blood  ·  L304   let reject = Chip.read(RTC_BASE+0x68)
0E6F  A1 4C FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0E72  C0 20 00     memw                        Order earlier memory accesses before later ones.
0E75  A2 2A 1A     l32i a10, a10, 104          Load 32 bits from a10 + 104 into a10.
0E78  8D 0A        mov.n a8, a10               Copy a10 to a8.
0E7A  89 51        s32i.n a8, a1, 20           Store the 32 bits of a8 at the stack at a1 + 20.

release/src/main.blood  ·  L305   let oldlo = Chip.read(RTC_BASE+4)
0E7C  A1 49 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0E7F  C0 20 00     memw                        Order earlier memory accesses before later ones.
0E82  A8 1A        l32i.n a10, a10, 4          Load 32 bits from a10 + 4 into a10.
0E84  8D 0A        mov.n a8, a10               Copy a10 to a8.
0E86  89 71        s32i.n a8, a1, 28           Store the 32 bits of a8 at the stack at a1 + 28.

release/src/main.blood  ·  L306   let oldhi = Chip.read(RTC_BASE+8) & 65535
0E88  A1 46 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0E8B  C0 20 00     memw                        Order earlier memory accesses before later ones.
0E8E  A8 2A        l32i.n a10, a10, 8          Load 32 bits from a10 + 8 into a10.
0E90  A0 A0 F4     extui a10, a10, 0, 16       Extract bits 0 through 15 of a10 into a10 and zero-fill the high bits.
0E93  8D 0A        mov.n a8, a10               Copy a10 to a8.
0E95  89 81        s32i.n a8, a1, 32           Store the 32 bits of a8 at the stack at a1 + 32.

release/src/main.blood  ·  L220   priv const RTC_BASE:u32 = 0x60008000
0E97  A1 42 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]

release/src/main.blood  ·  L309   Chip.write(RTC_BASE,options | 0x2a80)
0E9A  B1 71 FD     l32r a11, 0x403800ec        Load the 32-bit constant 0x00002a80 into a11.  [constant at 0x0460]
0E9D  B0 B3 20     or a11, a3, a11             Set a11 to the bitwise OR of a3 and a11.
0EA0  C0 20 00     memw                        Order earlier memory accesses before later ones.
0EA3  B9 0A        s32i.n a11, a10, 0          Store the 32 bits of a11 at a10.

release/src/main.blood  ·  L310   Chip.write(RTC_BASE+0x74,clock | 0x14008000)
0EA5  A1 3E FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0EA8  B1 6F FD     l32r a11, 0x403800f0        Load the 32-bit constant 0x14008000 into a11.  [constant at 0x0464]
0EAB  B0 B4 20     or a11, a4, a11             Set a11 to the bitwise OR of a4 and a11.
0EAE  C0 20 00     memw                        Order earlier memory accesses before later ones.
0EB1  B2 6A 1D     s32i a11, a10, 116          Store the 32 bits of a11 at a10 + 116.

release/src/main.blood  ·  L311   Chip.write(RTC_BASE+0x84,reg | 0x80000000)
0EB4  A1 3B FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0EB7  B1 3C FD     l32r a11, 0x40380034        Load the 32-bit constant 0x80000000 into a11.  [constant at 0x03A8]
0EBA  B0 B7 20     or a11, a7, a11             Set a11 to the bitwise OR of a7 and a11.
0EBD  C0 20 00     memw                        Order earlier memory accesses before later ones.
0EC0  B2 6A 21     s32i a11, a10, 132          Store the 32 bits of a11 at a10 + 132.

release/src/main.blood  ·  L312   Chip.write(RTC_BASE+0x7c,sdio & 0xffdfffff)
0EC3  A1 37 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0EC6  B1 68 FD     l32r a11, 0x403800f4        Load the 32-bit constant 0xffdfffff into a11.  [constant at 0x0468]
0EC9  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
0ECB  B0 B8 10     and a11, a8, a11            Set a11 to the bitwise AND of a8 and a11.
0ECE  C0 20 00     memw                        Order earlier memory accesses before later ones.
0ED1  B2 6A 1F     s32i a11, a10, 124          Store the 32 bits of a11 at a10 + 124.

release/src/main.blood  ·  L313   Chip.write(RTC_BASE+0x88,periph & 0xffefffff)
0ED4  A1 33 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0ED7  B1 65 FD     l32r a11, 0x403800f8        Load the 32-bit constant 0xffefffff into a11.  [constant at 0x046C]
0EDA  B0 B6 10     and a11, a6, a11            Set a11 to the bitwise AND of a6 and a11.
0EDD  C0 20 00     memw                        Order earlier memory accesses before later ones.
0EE0  B2 6A 22     s32i a11, a10, 136          Store the 32 bits of a11 at a10 + 136.

release/src/main.blood  ·  L315   Chip.write(RTC_BASE+0x90,(digital & 0x07ffffff) | 16)
0EE3  A1 2F FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0EE6  B1 62 FD     l32r a11, 0x403800fc        Load the 32-bit constant 0x07ffffff into a11.  [constant at 0x0470]
0EE9  B0 B5 10     and a11, a5, a11            Set a11 to the bitwise AND of a5 and a11.
0EEC  1C 0C        movi.n a12, 16              Set a12 to 16.
0EEE  C0 BB 20     or a11, a11, a12            Set a11 to the bitwise OR of a11 and a12.
0EF1  C0 20 00     memw                        Order earlier memory accesses before later ones.
0EF4  B2 6A 24     s32i a11, a10, 144          Store the 32 bits of a11 at a10 + 144.

release/src/main.blood  ·  L316   Chip.write(RTC_BASE+0x1c,timing | 1)
0EF7  A1 2A FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0EFA  0C 1B        movi.n a11, 1               Set a11 to 1.
0EFC  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
0EFE  B0 B8 20     or a11, a8, a11             Set a11 to the bitwise OR of a8 and a11.
0F01  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F04  B9 7A        s32i.n a11, a10, 28         Store the 32 bits of a11 at a10 + 28.

release/src/main.blood  ·  L317   Chip.write(RTC_BASE+0x3c,(wake & 0x7fff) | 0x60000)
0F06  A1 26 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0F09  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
0F0B  80 B0 E4     extui a11, a8, 0, 15        Extract bits 0 through 14 of a8 into a11 and zero-fill the high bits.
0F0E  C1 59 FD     l32r a12, 0x40380100        Load the 32-bit constant 0x00060000 into a12.  [constant at 0x0474]
0F11  C0 BB 20     or a11, a11, a12            Set a11 to the bitwise OR of a11 and a12.
0F14  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F17  B9 FA        s32i.n a11, a10, 60         Store the 32 bits of a11 at a10 + 60.

release/src/main.blood  ·  L318   Chip.write(RTC_BASE+0x68,(reject & 0x80000fff) | 0x4000c000)
0F19  A1 21 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0F1C  B1 57 FD     l32r a11, 0x40380104        Load the 32-bit constant 0x80000fff into a11.  [constant at 0x0478]
0F1F  88 51        l32i.n a8, a1, 20           Load 32 bits from the stack at a1 + 20 into a8.
0F21  B0 B8 10     and a11, a8, a11            Set a11 to the bitwise AND of a8 and a11.
0F24  C1 56 FD     l32r a12, 0x40380108        Load the 32-bit constant 0x4000c000 into a12.  [constant at 0x047C]
0F27  C0 BB 20     or a11, a11, a12            Set a11 to the bitwise OR of a11 and a12.
0F2A  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F2D  B2 6A 1A     s32i a11, a10, 104          Store the 32 bits of a11 at a10 + 104.

release/src/main.blood  ·  L319   Chip.write(RTC_GPIO+0x4c,9)
0F30  A1 2F FD     l32r a10, 0x40380078        Load the 32-bit constant 0x60004000 into a10.  [constant at 0x03EC]
0F33  0C 9B        movi.n a11, 9               Set a11 to 9.
0F35  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F38  B2 6A 13     s32i a11, a10, 76           Store the 32 bits of a11 at a10 + 76.

release/src/main.blood  ·  L320   Chip.write(RTC_GPIO+0x74,(pin0 & 0xfffff87f) | 0x2600) // GPIO0 low
0F3B  A1 2C FD     l32r a10, 0x40380078        Load the 32-bit constant 0x60004000 into a10.  [constant at 0x03EC]
0F3E  B2 A8 7F     movi a11, 0xfffff87f        Set a11 to -1921 (0xfffff87f).
0F41  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
0F43  B0 B8 10     and a11, a8, a11            Set a11 to the bitwise AND of a8 and a11.
0F46  C1 4E FD     l32r a12, 0x4038010c        Load the 32-bit constant 0x00002600 into a12.  [constant at 0x0480]
0F49  C0 BB 20     or a11, a11, a12            Set a11 to the bitwise OR of a11 and a12.
0F4C  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F4F  B2 6A 1D     s32i a11, a10, 116          Store the 32 bits of a11 at a10 + 116.

release/src/main.blood  ·  L321   Chip.write(RTC_GPIO+0x80,(pin3 & 0xfffff87f) | 0x2680) // GPIO3 high
0F52  A1 26 FD     l32r a10, 0x40380078        Load the 32-bit constant 0x60004000 into a10.  [constant at 0x03EC]
0F55  B2 A8 7F     movi a11, 0xfffff87f        Set a11 to -1921 (0xfffff87f).
0F58  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
0F5A  B0 B8 10     and a11, a8, a11            Set a11 to the bitwise AND of a8 and a11.
0F5D  C1 49 FD     l32r a12, 0x40380110        Load the 32-bit constant 0x00002680 into a12.  [constant at 0x0484]
0F60  C0 BB 20     or a11, a11, a12            Set a11 to the bitwise OR of a11 and a12.
0F63  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F66  B2 6A 20     s32i a11, a10, 128          Store the 32 bits of a11 at a10 + 128.

release/src/main.blood  ·  L322   let result = 64u32
0F69  4C 08        movi.n a8, 64               Set a8 to 64.
0F6B  89 61        s32i.n a8, a1, 24           Store the 32 bits of a8 at the stack at a1 + 24.

release/src/main.blood  ·  L323   if Chip.read(RTC_BASE+0x90) & 0xf8000010 == 16 &&
0F6D  A1 0C FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0F70  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F73  A2 2A 24     l32i a10, a10, 144          Load 32 bits from a10 + 144 into a10.
0F76  B1 44 FD     l32r a11, 0x40380114        Load the 32-bit constant 0xf8000010 into a11.  [constant at 0x0488]
0F79  B0 AA 10     and a10, a10, a11           Set a10 to the bitwise AND of a10 and a11.
0F7C  1C 0B        movi.n a11, 16              Set a11 to 16.
0F7E  B7 9A 3B     bne a10, a11, 0x40380c49    Jump to 0x40380c49 if a10 differs from a11.  [target 0x0FBD]

release/src/main.blood  ·  L324   Chip.read(RTC_BASE+0x3c) >> 15 == 12 &&
0F81  A1 07 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0F84  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F87  A8 FA        l32i.n a10, a10, 60         Load 32 bits from a10 + 60 into a10.
0F89  A0 AF 41     srli a10, a10, 15           Shift a10 right by 15 bits into a10, filling with zeros.
0F8C  0C CB        movi.n a11, 12              Set a11 to 12.
0F8E  B7 9A 2B     bne a10, a11, 0x40380c49    Jump to 0x40380c49 if a10 differs from a11.  [target 0x0FBD]

release/src/main.blood  ·  L325   Chip.read(RTC_BASE+0x68) & 0x7ffff000 == 0x4000c000 &&
0F91  A1 03 FD     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0F94  C0 20 00     memw                        Order earlier memory accesses before later ones.
0F97  A2 2A 1A     l32i a10, a10, 104          Load 32 bits from a10 + 104 into a10.
0F9A  B1 3C FD     l32r a11, 0x40380118        Load the 32-bit constant 0x7ffff000 into a11.  [constant at 0x048C]
0F9D  B0 AA 10     and a10, a10, a11           Set a10 to the bitwise AND of a10 and a11.
0FA0  B1 37 FD     l32r a11, 0x40380108        Load the 32-bit constant 0x4000c000 into a11.  [constant at 0x047C]
0FA3  B7 9A 16     bne a10, a11, 0x40380c49    Jump to 0x40380c49 if a10 differs from a11.  [target 0x0FBD]

release/src/main.blood  ·  L326   Chip.read(RTC_BASE+0x1c) & 1 != 0 {
0FA6  A1 FE FC     l32r a10, 0x4038002c        Load the 32-bit constant 0x60008000 into a10.  [constant at 0x03A0]
0FA9  C0 20 00     memw                        Order earlier memory accesses before later ones.
0FAC  A8 7A        l32i.n a10, a10, 28         Load 32 bits from a10 + 28 into a10.
0FAE  A0 A0 04     extui a10, a10, 0, 1        Extract bit 0 of a10 into a10 and zero-fill the high bits.
0FB1  16 8A 00     beqz a10, 0x40380c49        Jump to 0x40380c49 if a10 is zero.  [target 0x0FBD]

release/src/main.blood  ·  L327   result = rtc_request(ticks)
0FB4  AD 02        mov.n a10, a2               Copy a2 to a10.
0FB6  E5 BF FF     call8 0x40380840            Call release__rtc_request using an eight-register window shift.  [target 0x0BB4]
0FB9  8D 0A        mov.n a8, a10               Copy a10 to a8.
0FBB  89 61        s32i.n a8, a1, 24           Store the 32 bits of a8 at the stack at a1 + 24.

release/src/main.blood  ·  L331   Chip.write(RTC_BASE+8,oldhi)
0FBD  21 F8 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
0FC0  98 81        l32i.n a9, a1, 32           Load 32 bits from the stack at a1 + 32 into a9.
0FC2  C0 20 00     memw                        Order earlier memory accesses before later ones.
0FC5  99 22        s32i.n a9, a2, 8            Store the 32 bits of a9 at a2 + 8.

release/src/main.blood  ·  L332   Chip.write(RTC_BASE+4,oldlo)
0FC7  21 F6 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
0FCA  98 71        l32i.n a9, a1, 28           Load 32 bits from the stack at a1 + 28 into a9.
0FCC  C0 20 00     memw                        Order earlier memory accesses before later ones.
0FCF  99 12        s32i.n a9, a2, 4            Store the 32 bits of a9 at a2 + 4.

release/src/main.blood  ·  L333   Chip.write(RTC_BASE+0x4c,0x403)
0FD1  21 F3 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
0FD4  A2 A4 03     movi a10, 0x403             Set a10 to 1027.
0FD7  C0 20 00     memw                        Order earlier memory accesses before later ones.
0FDA  A2 62 13     s32i a10, a2, 76            Store the 32 bits of a10 at a2 + 76.

release/src/main.blood  ·  L334   Chip.write(RTC_GPIO+0x74,pin0)
0FDD  21 03 FD     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
0FE0  98 01        l32i.n a9, a1, 0            Load 32 bits from the stack at a1 into a9.
0FE2  C0 20 00     memw                        Order earlier memory accesses before later ones.
0FE5  92 62 1D     s32i a9, a2, 116            Store the 32 bits of a9 at a2 + 116.

release/src/main.blood  ·  L335   Chip.write(RTC_GPIO+0x80,pin3)
0FE8  21 01 FD     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
0FEB  98 11        l32i.n a9, a1, 4            Load 32 bits from the stack at a1 + 4 into a9.
0FED  C0 20 00     memw                        Order earlier memory accesses before later ones.
0FF0  92 62 20     s32i a9, a2, 128            Store the 32 bits of a9 at a2 + 128.

release/src/main.blood  ·  L336   Chip.write(RTC_GPIO+0x4c,9)
0FF3  21 FE FC     l32r a2, 0x40380078         Load the 32-bit constant 0x60004000 into a2.  [constant at 0x03EC]
0FF6  0C 9A        movi.n a10, 9               Set a10 to 9.
0FF8  C0 20 00     memw                        Order earlier memory accesses before later ones.
0FFB  A2 62 13     s32i a10, a2, 76            Store the 32 bits of a10 at a2 + 76.

release/src/main.blood  ·  L337   Chip.write(RTC_BASE+0x68,reject)
0FFE  21 E8 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
1001  98 51        l32i.n a9, a1, 20           Load 32 bits from the stack at a1 + 20 into a9.
1003  C0 20 00     memw                        Order earlier memory accesses before later ones.
1006  92 62 1A     s32i a9, a2, 104            Store the 32 bits of a9 at a2 + 104.

release/src/main.blood  ·  L338   Chip.write(RTC_BASE+0x3c,wake)
1009  21 E5 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
100C  98 41        l32i.n a9, a1, 16           Load 32 bits from the stack at a1 + 16 into a9.
100E  C0 20 00     memw                        Order earlier memory accesses before later ones.
1011  99 F2        s32i.n a9, a2, 60           Store the 32 bits of a9 at a2 + 60.

release/src/main.blood  ·  L339   Chip.write(RTC_BASE+0x1c,timing)
1013  21 E3 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
1016  98 31        l32i.n a9, a1, 12           Load 32 bits from the stack at a1 + 12 into a9.
1018  C0 20 00     memw                        Order earlier memory accesses before later ones.
101B  99 72        s32i.n a9, a2, 28           Store the 32 bits of a9 at a2 + 28.

release/src/main.blood  ·  L340   Chip.write(RTC_BASE+0x90,digital)
101D  21 E0 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
1020  C0 20 00     memw                        Order earlier memory accesses before later ones.
1023  52 62 24     s32i a5, a2, 144            Store the 32 bits of a5 at a2 + 144.

release/src/main.blood  ·  L341   Chip.write(RTC_BASE+0x88,periph)
1026  21 DE FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
1029  C0 20 00     memw                        Order earlier memory accesses before later ones.
102C  62 62 22     s32i a6, a2, 136            Store the 32 bits of a6 at a2 + 136.

release/src/main.blood  ·  L342   Chip.write(RTC_BASE+0x7c,sdio)
102F  21 DC FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
1032  98 21        l32i.n a9, a1, 8            Load 32 bits from the stack at a1 + 8 into a9.
1034  C0 20 00     memw                        Order earlier memory accesses before later ones.
1037  92 62 1F     s32i a9, a2, 124            Store the 32 bits of a9 at a2 + 124.

release/src/main.blood  ·  L343   Chip.write(RTC_BASE+0x84,reg)
103A  21 D9 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
103D  C0 20 00     memw                        Order earlier memory accesses before later ones.
1040  72 62 21     s32i a7, a2, 132            Store the 32 bits of a7 at a2 + 132.

release/src/main.blood  ·  L344   Chip.write(RTC_BASE+0x74,clock)
1043  21 D7 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]
1046  C0 20 00     memw                        Order earlier memory accesses before later ones.
1049  42 62 1D     s32i a4, a2, 116            Store the 32 bits of a4 at a2 + 116.

release/src/main.blood  ·  L220   priv const RTC_BASE:u32 = 0x60008000
104C  21 D5 FC     l32r a2, 0x4038002c         Load the 32-bit constant 0x60008000 into a2.  [constant at 0x03A0]

release/src/main.blood  ·  L345   Chip.write(RTC_BASE,options)
104F  C0 20 00     memw                        Order earlier memory accesses before later ones.
1052  39 02        s32i.n a3, a2, 0            Store the 32 bits of a3 at a2.

release/src/main.blood  ·  L346   result | rtc_inputs()
1054  E5 AD FF     call8 0x403807c0            Call release__rtc_inputs using an eight-register window shift.  [target 0x0B34]
1057  88 61        l32i.n a8, a1, 24           Load 32 bits from the stack at a1 + 24 into a8.
1059  A0 28 20     or a2, a8, a10              Set a2 to the bitwise OR of a8 and a10.

release/src/main.blood  ·  L284   pub fn rtc_light(ticks:u32) -> u32 needs { Chip } {
105C  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
105E  00           Function alignment          Zero padding for four-byte function alignment.
105F  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__off_screen

[release/src/main.blood · line 352](../../source/firmware/release/src/main.blood#L352) · 290 instruction bytes · 2 alignment bytes

```text

release/src/main.blood  ·  L352   fn off_screen() needs { Chip } {
1060  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L353   let last_active = Chip.now()
1063  65 19 00     call8 0x40380e84            Call now_us using an eight-register window shift.  [target 0x11F8]
1066  4D 0A        mov.n a4, a10               Copy a10 to a4.
1068  5D 0B        mov.n a5, a11               Copy a11 to a5.

release/src/main.blood  ·  L354   let next_check = last_active
106A  7D 04        mov.n a7, a4                Copy a4 to a7.
106C  6D 05        mov.n a6, a5                Copy a5 to a6.

release/src/main.blood  ·  L355   while Chip.read(LIVE+20) == 2 {
106E  21 C2 FC     l32r a2, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a2.  [constant at 0x0378]
1071  C0 20 00     memw                        Order earlier memory accesses before later ones.
1074  82 A1 14     movi a8, 0x114              Set a8 to 276.
1077  8A 82        add.n a8, a2, a8            Add a2 and a8 into a8.
1079  28 08        l32i.n a2, a8, 0            Load 32 bits from a8 into a2.
107B  0C 23        movi.n a3, 2                Set a3 to 2.
107D  37 12 02     beq a2, a3, 0x40380d0f      Jump to 0x40380d0f if a2 equals a3.  [target 0x1083]
1080  06 3F 00     j 0x40380e0c                Jump to 0x40380e0c.  [target 0x1180]

release/src/main.blood  ·  L356   poll()
1083  25 98 FF     call8 0x40380690            Call release__poll using an eight-register window shift.  [target 0x0A04]

release/src/main.blood  ·  L357   if Chip.read(LIVE+20) != 2 { return }
1086  21 BC FC     l32r a2, 0x40380004         Load the 32-bit constant 0x3fcb0000 into a2.  [constant at 0x0378]
1089  C0 20 00     memw                        Order earlier memory accesses before later ones.
108C  82 A1 14     movi a8, 0x114              Set a8 to 276.
108F  8A 82        add.n a8, a2, a8            Add a2 and a8 into a8.
1091  28 08        l32i.n a2, a8, 0            Load 32 bits from a8 into a2.
1093  0C 23        movi.n a3, 2                Set a3 to 2.
1095  37 12 01     beq a2, a3, 0x40380d26      Jump to 0x40380d26 if a2 equals a3.  [target 0x109A]
1098  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L358   let t = Chip.now()
109A  E5 15 00     call8 0x40380e84            Call now_us using an eight-register window shift.  [target 0x11F8]
109D  2D 0A        mov.n a2, a10               Copy a10 to a2.
109F  3D 0B        mov.n a3, a11               Copy a11 to a3.

release/src/main.blood  ·  L359   if rtc_inputs() != 0 {
10A1  25 A9 FF     call8 0x403807c0            Call release__rtc_inputs using an eight-register window shift.  [target 0x0B34]
10A4  16 6A 00     beqz a10, 0x40380d3a        Jump to 0x40380d3a if a10 is zero.  [target 0x10AE]

release/src/main.blood  ·  L360   last_active = t
10A7  4D 02        mov.n a4, a2                Copy a2 to a4.
10A9  5D 03        mov.n a5, a3                Copy a3 to a5.

release/src/main.blood  ·  L359   if rtc_inputs() != 0 {
10AB  06 32 00     j 0x40380e03                Jump to 0x40380e03.  [target 0x1177]

release/src/main.blood  ·  L361   } else if t >= last_active && t-last_active >= 12000 && t >= next_check {
10AE  0C 0A        movi.n a10, 0               Set a10 to 0.
10B0  47 32 01     bltu a2, a4, 0x40380d41     Jump to 0x40380d41 if a2 is less than a4 (unsigned).  [target 0x10B5]
10B3  0C 1A        movi.n a10, 1               Set a10 to 1.
10B5  0C 0B        movi.n a11, 0               Set a11 to 0.
10B7  57 93 01     bne a3, a5, 0x40380d48      Jump to 0x40380d48 if a3 differs from a5.  [target 0x10BC]
10BA  0C 1B        movi.n a11, 1               Set a11 to 1.
10BC  0C 0C        movi.n a12, 0               Set a12 to 0.
10BE  37 B5 01     bgeu a5, a3, 0x40380d4f     Jump to 0x40380d4f if a5 is at least a3 (unsigned).  [target 0x10C3]
10C1  0C 1C        movi.n a12, 1               Set a12 to 1.
10C3  A0 AB 10     and a10, a11, a10           Set a10 to the bitwise AND of a11 and a10.
10C6  A0 AC 20     or a10, a12, a10            Set a10 to the bitwise OR of a12 and a10.
10C9  16 AA 0A     beqz a10, 0x40380e03        Jump to 0x40380e03 if a10 is zero.  [target 0x1177]
10CC  40 B2 C0     sub a11, a2, a4             Subtract a4 from a2 into a11.
10CF  0C 0A        movi.n a10, 0               Set a10 to 0.
10D1  47 B2 01     bgeu a2, a4, 0x40380d62     Jump to 0x40380d62 if a2 is at least a4 (unsigned).  [target 0x10D6]
10D4  0C 1A        movi.n a10, 1               Set a10 to 1.
10D6  50 C3 C0     sub a12, a3, a5             Subtract a5 from a3 into a12.
10D9  A0 AC C0     sub a10, a12, a10           Subtract a10 from a12 into a10.
10DC  C1 ED FC     l32r a12, 0x4038011c        Load the 32-bit constant 0x00002ee0 into a12.  [constant at 0x0490]
10DF  0C 0D        movi.n a13, 0               Set a13 to 0.
10E1  C7 BB 04     bgeu a11, a12, 0x40380d75   Jump to 0x40380d75 if a11 is at least a12 (unsigned).  [target 0x10E9]
10E4  0C 0B        movi.n a11, 0               Set a11 to 0.
10E6  46 00 00     j 0x40380d77                Jump to 0x40380d77.  [target 0x10EB]
10E9  0C 1B        movi.n a11, 1               Set a11 to 1.
10EB  0C 0C        movi.n a12, 0               Set a12 to 0.
10ED  56 1A 00     bnez a10, 0x40380d7e        Jump to 0x40380d7e if a10 is nonzero.  [target 0x10F2]
10F0  0C 1C        movi.n a12, 1               Set a12 to 1.
10F2  A7 3D 04     bltu a13, a10, 0x40380d86   Jump to 0x40380d86 if a13 is less than a10 (unsigned).  [target 0x10FA]
10F5  0C 0A        movi.n a10, 0               Set a10 to 0.
10F7  46 00 00     j 0x40380d88                Jump to 0x40380d88.  [target 0x10FC]
10FA  0C 1A        movi.n a10, 1               Set a10 to 1.
10FC  B0 BC 10     and a11, a12, a11           Set a11 to the bitwise AND of a12 and a11.
10FF  B0 AA 20     or a10, a10, a11            Set a10 to the bitwise OR of a10 and a11.
1102  16 1A 07     beqz a10, 0x40380e03        Jump to 0x40380e03 if a10 is zero.  [target 0x1177]
1105  0C 0A        movi.n a10, 0               Set a10 to 0.
1107  77 32 01     bltu a2, a7, 0x40380d98     Jump to 0x40380d98 if a2 is less than a7 (unsigned).  [target 0x110C]
110A  0C 1A        movi.n a10, 1               Set a10 to 1.
110C  0C 0B        movi.n a11, 0               Set a11 to 0.
110E  67 93 01     bne a3, a6, 0x40380d9f      Jump to 0x40380d9f if a3 differs from a6.  [target 0x1113]
1111  0C 1B        movi.n a11, 1               Set a11 to 1.
1113  0C 0C        movi.n a12, 0               Set a12 to 0.
1115  37 B6 01     bgeu a6, a3, 0x40380da6     Jump to 0x40380da6 if a6 is at least a3 (unsigned).  [target 0x111A]
1118  0C 1C        movi.n a12, 1               Set a12 to 1.
111A  A0 AB 10     and a10, a11, a10           Set a10 to the bitwise AND of a11 and a10.
111D  A0 AC 20     or a10, a12, a10            Set a10 to the bitwise OR of a12 and a10.
1120  16 3A 05     beqz a10, 0x40380e03        Jump to 0x40380e03 if a10 is zero.  [target 0x1177]

release/src/main.blood  ·  L363   if Chip.supply() == 1 && rtc_inputs() == 0 {
1123  E5 56 01     call8 0x4038231c            Call battery_only using an eight-register window shift.  [target 0x2690]
1126  0C 16        movi.n a6, 1                Set a6 to 1.
1128  67 9A 3A     bne a10, a6, 0x40380df2     Jump to 0x40380df2 if a10 differs from a6.  [target 0x1166]
112B  A5 A0 FF     call8 0x403807c0            Call release__rtc_inputs using an eight-register window shift.  [target 0x0B34]
112E  56 4A 03     bnez a10, 0x40380df2        Jump to 0x40380df2 if a10 is nonzero.  [target 0x1166]

release/src/main.blood  ·  L364   let event = rtc_light(81920)
1131  A1 C5 FC     l32r a10, 0x403800d4        Load the 32-bit constant 0x00014000 into a10.  [constant at 0x0448]
1134  25 C4 FF     call8 0x40380a04            Call release__rtc_light using an eight-register window shift.  [target 0x0D78]
1137  2D 0A        mov.n a2, a10               Copy a10 to a2.

release/src/main.blood  ·  L365   poll()
1139  A5 8C FF     call8 0x40380690            Call release__poll using an eight-register window shift.  [target 0x0A04]

release/src/main.blood  ·  L366   let returned = Chip.now()
113C  A5 0B 00     call8 0x40380e84            Call now_us using an eight-register window shift.  [target 0x11F8]
113F  7D 0A        mov.n a7, a10               Copy a10 to a7.
1141  6D 0B        mov.n a6, a11               Copy a11 to a6.

release/src/main.blood  ·  L367   last_active = returned
1143  4D 07        mov.n a4, a7                Copy a7 to a4.
1145  5D 06        mov.n a5, a6                Copy a6 to a5.

release/src/main.blood  ·  L368   if event & 224 != 0 { next_check = returned+250000 }
1147  32 A0 E0     movi a3, 224                Set a3 to 224.
114A  30 22 10     and a2, a2, a3              Set a2 to the bitwise AND of a2 and a3.
114D  16 22 01     beqz a2, 0x40380def         Jump to 0x40380def if a2 is zero.  [target 0x1163]
1150  21 D1 FC     l32r a2, 0x40380120         Load the 32-bit constant 0x0003d090 into a2.  [constant at 0x0494]
1153  2A 27        add.n a2, a7, a2            Add a7 and a2 into a2.
1155  0C 03        movi.n a3, 0                Set a3 to 0.
1157  77 B2 01     bgeu a2, a7, 0x40380de8     Jump to 0x40380de8 if a2 is at least a7 (unsigned).  [target 0x115C]
115A  0C 13        movi.n a3, 1                Set a3 to 1.
115C  3A 66        add.n a6, a6, a3            Add a6 and a3 into a6.
115E  7D 02        mov.n a7, a2                Copy a2 to a7.
1160  C6 FF FF     j 0x40380def                Jump to 0x40380def.  [target 0x1163]

release/src/main.blood  ·  L363   if Chip.supply() == 1 && rtc_inputs() == 0 {
1163  06 04 00     j 0x40380e03                Jump to 0x40380e03.  [target 0x1177]

release/src/main.blood  ·  L371   next_check = t+250000
1166  61 CB FC     l32r a6, 0x40380120         Load the 32-bit constant 0x0003d090 into a6.  [constant at 0x0494]
1169  6A 72        add.n a7, a2, a6            Add a2 and a6 into a7.
116B  27 37 04     bltu a7, a2, 0x40380dff     Jump to 0x40380dff if a7 is less than a2 (unsigned).  [target 0x1173]
116E  0C 02        movi.n a2, 0                Set a2 to 0.
1170  46 00 00     j 0x40380e01                Jump to 0x40380e01.  [target 0x1175]
1173  0C 12        movi.n a2, 1                Set a2 to 1.
1175  2A 63        add.n a6, a3, a2            Add a3 and a2 into a6.

release/src/main.blood  ·  L374   Chip.delay_us(200)
1177  A2 A0 C8     movi a10, 200               Set a10 to 200.
117A  A5 11 00     call8 0x40380f20            Call delay_us using an eight-register window shift.  [target 0x1294]

release/src/main.blood  ·  L355   while Chip.read(LIVE+20) == 2 {
117D  46 BB FF     j 0x40380cfa                Jump to 0x40380cfa.  [target 0x106E]

release/src/main.blood  ·  L352   fn off_screen() needs { Chip } {
1180  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1182  00           Function alignment          Zero padding for four-byte function alignment.
1183  00           Function alignment          Zero padding for four-byte function alignment.
```

## release__disconnect_irqs

[release/src/main.blood · line 381](../../source/firmware/release/src/main.blood#L381) · 77 instruction bytes · 3 alignment bytes

```text

release/src/main.blood  ·  L381   fn disconnect_irqs() -> bool needs { Chip } {
1184  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

release/src/main.blood  ·  L382   for source in 0..99u32 {
1187  42 A0 63     movi a4, 99                 Set a4 to 99.
118A  0C 02        movi.n a2, 0                Set a2 to 0.
118C  47 B2 3D     bgeu a2, a4, 0x40380e59     Jump to 0x40380e59 if a2 is at least a4 (unsigned).  [target 0x11CD]

release/src/main.blood  ·  L383   if source != 15 && source != 23 && source != 33 && source != 34 && source != 46 {
118F  0C F3        movi.n a3, 15               Set a3 to 15.
1191  37 12 33     beq a2, a3, 0x40380e54      Jump to 0x40380e54 if a2 equals a3.  [target 0x11C8]
1194  1C 73        movi.n a3, 23               Set a3 to 23.
1196  37 12 2E     beq a2, a3, 0x40380e54      Jump to 0x40380e54 if a2 equals a3.  [target 0x11C8]
1199  2C 13        movi.n a3, 33               Set a3 to 33.
119B  37 12 29     beq a2, a3, 0x40380e54      Jump to 0x40380e54 if a2 equals a3.  [target 0x11C8]
119E  2C 23        movi.n a3, 34               Set a3 to 34.
11A0  37 12 24     beq a2, a3, 0x40380e54      Jump to 0x40380e54 if a2 equals a3.  [target 0x11C8]
11A3  2C E3        movi.n a3, 46               Set a3 to 46.
11A5  37 12 1F     beq a2, a3, 0x40380e54      Jump to 0x40380e54 if a2 equals a3.  [target 0x11C8]

release/src/main.blood  ·  L384   let addr = 0x600c2000u32 + source*4
11A8  31 BC FC     l32r a3, 0x40380124         Load the 32-bit constant 0x600c2000 into a3.  [constant at 0x0498]
11AB  E0 52 11     slli a5, a2, 2              Shift a2 left by 2 bits into a5, filling with zeros.
11AE  5A 33        add.n a3, a3, a5            Add a3 and a5 into a3.

release/src/main.blood  ·  L385   Chip.write(addr,16)
11B0  1C 05        movi.n a5, 16               Set a5 to 16.
11B2  C0 20 00     memw                        Order earlier memory accesses before later ones.
11B5  59 03        s32i.n a5, a3, 0            Store the 32 bits of a5 at a3.

release/src/main.blood  ·  L386   if Chip.read(addr) & 31 != 16 { return false }
11B7  C0 20 00     memw                        Order earlier memory accesses before later ones.
11BA  38 03        l32i.n a3, a3, 0            Load 32 bits from a3 into a3.
11BC  30 30 44     extui a3, a3, 0, 5          Extract bits 0 through 4 of a3 into a3 and zero-fill the high bits.
11BF  1C 05        movi.n a5, 16               Set a5 to 16.
11C1  57 13 03     beq a3, a5, 0x40380e54      Jump to 0x40380e54 if a3 equals a5.  [target 0x11C8]
11C4  0C 02        movi.n a2, 0                Set a2 to 0.
11C6  1D F0        retw.n                      Return to the caller and restore its register window.

release/src/main.blood  ·  L382   for source in 0..99u32 {
11C8  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
11CA  86 EF FF     j 0x40380e18                Jump to 0x40380e18.  [target 0x118C]

release/src/main.blood  ·  L389   true
11CD  0C 12        movi.n a2, 1                Set a2 to 1.

release/src/main.blood  ·  L381   fn disconnect_irqs() -> bool needs { Chip } {
11CF  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
11D1  00           Function alignment          Zero padding for four-byte function alignment.
11D2  00           Function alignment          Zero padding for four-byte function alignment.
11D3  00           Function alignment          Zero padding for four-byte function alignment.
```

[Back to the firmware map](../bytes.md)
