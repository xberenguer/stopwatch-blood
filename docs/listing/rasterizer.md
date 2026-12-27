# Font rasterizer

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x2704` through `0x2C73`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[standard/src/main.blood](../../source/standard/src/main.blood)

## font__stroke

[standard/src/main.blood · line 15](../../source/standard/src/main.blood#L15) · 976 instruction bytes · 0 alignment bytes

```text

standard/src/main.blood  ·  L15   fn stroke(out:u32,w:u32,h:u32,r:u32,points:u32) needs { Memory } {
2704  36 01 03     entry a1, 0x180             Rotate the register window and reserve 0x180 stack bytes using a1.
2707  22 61 16     s32i a2, a1, 88             Store the 32 bits of a2 at the stack at a1 + 88.
270A  CD 03        mov.n a12, a3               Copy a3 to a12.
270C  FD 04        mov.n a15, a4               Copy a4 to a15.

standard/src/main.blood  ·  L16   let a = 0u32
270E  0C 02        movi.n a2, 0                Set a2 to 0.

standard/src/main.blood  ·  L17   let b = 0u32
2710  0C 03        movi.n a3, 0                Set a3 to 0.

standard/src/main.blood  ·  L18   let rr = r.wrapping_add(8).wrapping_mul(r.wrapping_add(8))
2712  8B 45        addi.n a4, a5, 8            Add 8 to a5 and store in a4.
2714  8B 75        addi.n a7, a5, 8            Add 8 to a5 and store in a7.
2716  70 44 82     mull a4, a4, a7             Keep the low 32 bits of a4 times a7 in a4.
2719  8D 04        mov.n a8, a4                Copy a4 to a8.
271B  89 41        s32i.n a8, a1, 16           Store the 32 bits of a8 at the stack at a1 + 16.

standard/src/main.blood  ·  L20   let end = points.wrapping_add(Memory.byte(points)<<1)
271D  42 06 00     l8ui a4, a6, 0              Load 8 bits from a6 into a4, zero-extending to 32 bits.
2720  F0 44 11     slli a4, a4, 1              Shift a4 left by 1 bit into a4, filling with zeros.
2723  4A 46        add.n a4, a6, a4            Add a6 and a4 into a4.
2725  8D 04        mov.n a8, a4                Copy a4 to a8.
2727  82 61 17     s32i a8, a1, 92             Store the 32 bits of a8 at the stack at a1 + 92.

standard/src/main.blood  ·  L21   let p = points
272A  AD 06        mov.n a10, a6               Copy a6 to a10.

standard/src/main.blood  ·  L22   while p < end {
272C  92 21 17     l32i a9, a1, 92             Load 32 bits from the stack at a1 + 92 into a9.
272F  97 3A 02     bltu a10, a9, 0x403823c1    Jump to 0x403823c1 if a10 is less than a9 (unsigned).  [target 0x2735]
2732  06 E7 00     j 0x4038275e                Jump to 0x4038275e.  [target 0x2AD2]

standard/src/main.blood  ·  L23   p=p.wrapping_add(2)
2735  2B AA        addi.n a10, a10, 2          Add 2 to a10 and store in a10.

standard/src/main.blood  ·  L24   let yflag = Memory.byte(p)
2737  72 0A 00     l8ui a7, a10, 0             Load 8 bits from a10 into a7, zero-extending to 32 bits.

standard/src/main.blood  ·  L25   let x = (Memory.byte(p.wrapping_sub(1)).wrapping_mul(w).wrapping_add(8))>>4
273A  0B 4A        addi.n a4, a10, -1          Subtract 1 from a10 and store in a4.
273C  42 04 00     l8ui a4, a4, 0              Load 8 bits from a4 into a4, zero-extending to 32 bits.
273F  C0 44 82     mull a4, a4, a12            Keep the low 32 bits of a4 times a12 in a4.
2742  8B 44        addi.n a4, a4, 8            Add 8 to a4 and store in a4.
2744  40 44 41     srli a4, a4, 4              Shift a4 right by 4 bits into a4, filling with zeros.

standard/src/main.blood  ·  L26   let y = ((yflag&127).wrapping_mul(h).wrapping_add(4))>>3
2747  70 60 64     extui a6, a7, 0, 7          Extract bits 0 through 6 of a7 into a6 and zero-fill the high bits.
274A  F0 66 82     mull a6, a6, a15            Keep the low 32 bits of a6 times a15 in a6.
274D  4B 66        addi.n a6, a6, 4            Add 4 to a6 and store in a6.
274F  60 63 41     srli a6, a6, 3              Shift a6 right by 3 bits into a6, filling with zeros.

standard/src/main.blood  ·  L27   if yflag < 128 {
2752  B2 A0 80     movi a11, 128               Set a11 to 128.
2755  B7 37 02     bltu a7, a11, 0x403823e7    Jump to 0x403823e7 if a7 is less than a11 (unsigned).  [target 0x275B]
2758  C6 DB 00     j 0x40382757                Jump to 0x40382757.  [target 0x2ACB]

standard/src/main.blood  ·  L28   let dx = x.wrapping_sub(a)
275B  20 D4 C0     sub a13, a4, a2             Subtract a2 from a4 into a13.

standard/src/main.blood  ·  L29   let dy = y.wrapping_sub(b)
275E  30 E6 C0     sub a14, a6, a3             Subtract a3 from a6 into a14.

standard/src/main.blood  ·  L30   let length = dx.wrapping_mul(dx).wrapping_add(dy.wrapping_mul(dy))
2761  D0 7D 82     mull a7, a13, a13           Keep the low 32 bits of a13 times a13 in a7.
2764  E0 BE 82     mull a11, a14, a14          Keep the low 32 bits of a14 times a14 in a11.
2767  BA 77        add.n a7, a7, a11           Add a7 and a11 into a7.
2769  8D 07        mov.n a8, a7                Copy a7 to a8.
276B  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

standard/src/main.blood  ·  L31   let lowy = std.num.max(std.num.min(y,b),r).wrapping_sub(r)>>4
276D  0C 0B        movi.n a11, 0               Set a11 to 0.
276F  37 B6 01     bgeu a6, a3, 0x40382400     Jump to 0x40382400 if a6 is at least a3 (unsigned).  [target 0x2774]
2772  0C 1B        movi.n a11, 1               Set a11 to 1.
2774  7D 06        mov.n a7, a6                Copy a6 to a7.
2776  56 1B 00     bnez a11, 0x40382407        Jump to 0x40382407 if a11 is nonzero.  [target 0x277B]
2779  7D 03        mov.n a7, a3                Copy a3 to a7.
277B  0C 0B        movi.n a11, 0               Set a11 to 0.
277D  57 37 01     bltu a7, a5, 0x4038240e     Jump to 0x4038240e if a7 is less than a5 (unsigned).  [target 0x2782]
2780  0C 1B        movi.n a11, 1               Set a11 to 1.
2782  56 1B 00     bnez a11, 0x40382413        Jump to 0x40382413 if a11 is nonzero.  [target 0x2787]
2785  7D 05        mov.n a7, a5                Copy a5 to a7.
2787  50 77 C0     sub a7, a7, a5              Subtract a5 from a7 into a7.
278A  70 74 41     srli a7, a7, 4              Shift a7 right by 4 bits into a7, filling with zeros.
278D  8D 07        mov.n a8, a7                Copy a7 to a8.
278F  82 61 18     s32i a8, a1, 96             Store the 32 bits of a8 at the stack at a1 + 96.

standard/src/main.blood  ·  L32   let lowx = std.num.max(std.num.min(x,a),r).wrapping_sub(r)>>4
2792  0C 0B        movi.n a11, 0               Set a11 to 0.
2794  27 B4 01     bgeu a4, a2, 0x40382425     Jump to 0x40382425 if a4 is at least a2 (unsigned).  [target 0x2799]
2797  0C 1B        movi.n a11, 1               Set a11 to 1.
2799  7D 04        mov.n a7, a4                Copy a4 to a7.
279B  56 1B 00     bnez a11, 0x4038242c        Jump to 0x4038242c if a11 is nonzero.  [target 0x27A0]
279E  7D 02        mov.n a7, a2                Copy a2 to a7.
27A0  0C 0B        movi.n a11, 0               Set a11 to 0.
27A2  57 37 01     bltu a7, a5, 0x40382433     Jump to 0x40382433 if a7 is less than a5 (unsigned).  [target 0x27A7]
27A5  0C 1B        movi.n a11, 1               Set a11 to 1.
27A7  56 1B 00     bnez a11, 0x40382438        Jump to 0x40382438 if a11 is nonzero.  [target 0x27AC]
27AA  7D 05        mov.n a7, a5                Copy a5 to a7.
27AC  50 77 C0     sub a7, a7, a5              Subtract a5 from a7 into a7.
27AF  70 74 41     srli a7, a7, 4              Shift a7 right by 4 bits into a7, filling with zeros.
27B2  8D 07        mov.n a8, a7                Copy a7 to a8.
27B4  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.

standard/src/main.blood  ·  L33   let highy = std.num.min(h,(std.num.max(y,b).wrapping_add(r)>>4)+1)
27B6  0C 0B        movi.n a11, 0               Set a11 to 0.
27B8  37 36 01     bltu a6, a3, 0x40382449     Jump to 0x40382449 if a6 is less than a3 (unsigned).  [target 0x27BD]
27BB  0C 1B        movi.n a11, 1               Set a11 to 1.
27BD  7D 06        mov.n a7, a6                Copy a6 to a7.
27BF  56 1B 00     bnez a11, 0x40382450        Jump to 0x40382450 if a11 is nonzero.  [target 0x27C4]
27C2  7D 03        mov.n a7, a3                Copy a3 to a7.
27C4  5A 77        add.n a7, a7, a5            Add a7 and a5 into a7.
27C6  70 74 41     srli a7, a7, 4              Shift a7 right by 4 bits into a7, filling with zeros.
27C9  1B 77        addi.n a7, a7, 1            Add 1 to a7 and store in a7.
27CB  0C 08        movi.n a8, 0                Set a8 to 0.
27CD  77 BF 01     bgeu a15, a7, 0x4038245e    Jump to 0x4038245e if a15 is at least a7 (unsigned).  [target 0x27D2]
27D0  0C 18        movi.n a8, 1                Set a8 to 1.
27D2  82 61 19     s32i a8, a1, 100            Store the 32 bits of a8 at the stack at a1 + 100.
27D5  BD 0F        mov.n a11, a15              Copy a15 to a11.
27D7  82 21 19     l32i a8, a1, 100            Load 32 bits from the stack at a1 + 100 into a8.
27DA  56 18 00     bnez a8, 0x4038246b         Jump to 0x4038246b if a8 is nonzero.  [target 0x27DF]
27DD  BD 07        mov.n a11, a7               Copy a7 to a11.
27DF  8D 0B        mov.n a8, a11               Copy a11 to a8.
27E1  82 61 1A     s32i a8, a1, 104            Store the 32 bits of a8 at the stack at a1 + 104.

standard/src/main.blood  ·  L34   let highx = std.num.min(w,(std.num.max(x,a).wrapping_add(r)>>4)+1)
27E4  0C 0B        movi.n a11, 0               Set a11 to 0.
27E6  27 34 01     bltu a4, a2, 0x40382477     Jump to 0x40382477 if a4 is less than a2 (unsigned).  [target 0x27EB]
27E9  0C 1B        movi.n a11, 1               Set a11 to 1.
27EB  7D 04        mov.n a7, a4                Copy a4 to a7.
27ED  56 1B 00     bnez a11, 0x4038247e        Jump to 0x4038247e if a11 is nonzero.  [target 0x27F2]
27F0  7D 02        mov.n a7, a2                Copy a2 to a7.
27F2  5A 77        add.n a7, a7, a5            Add a7 and a5 into a7.
27F4  70 74 41     srli a7, a7, 4              Shift a7 right by 4 bits into a7, filling with zeros.
27F7  1B 77        addi.n a7, a7, 1            Add 1 to a7 and store in a7.
27F9  0C 08        movi.n a8, 0                Set a8 to 0.
27FB  77 BC 01     bgeu a12, a7, 0x4038248c    Jump to 0x4038248c if a12 is at least a7 (unsigned).  [target 0x2800]
27FE  0C 18        movi.n a8, 1                Set a8 to 1.
2800  82 61 1B     s32i a8, a1, 108            Store the 32 bits of a8 at the stack at a1 + 108.
2803  BD 0C        mov.n a11, a12              Copy a12 to a11.
2805  82 21 1B     l32i a8, a1, 108            Load 32 bits from the stack at a1 + 108 into a8.
2808  56 18 00     bnez a8, 0x40382499         Jump to 0x40382499 if a8 is nonzero.  [target 0x280D]
280B  BD 07        mov.n a11, a7               Copy a7 to a11.
280D  8D 0B        mov.n a8, a11               Copy a11 to a8.
280F  89 51        s32i.n a8, a1, 20           Store the 32 bits of a8 at the stack at a1 + 20.

standard/src/main.blood  ·  L36   let v = lowy
2811  82 21 18     l32i a8, a1, 96             Load 32 bits from the stack at a1 + 96 into a8.
2814  BD 08        mov.n a11, a8               Copy a8 to a11.

standard/src/main.blood  ·  L37   let u = lowx
2816  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
2818  7D 08        mov.n a7, a8                Copy a8 to a7.

standard/src/main.blood  ·  L38   while lowx < highx && v < highy {
281A  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
281C  98 51        l32i.n a9, a1, 20           Load 32 bits from the stack at a1 + 20 into a9.
281E  97 38 02     bltu a8, a9, 0x403824b0     Jump to 0x403824b0 if a8 is less than a9 (unsigned).  [target 0x2824]
2821  86 A9 00     j 0x40382757                Jump to 0x40382757.  [target 0x2ACB]
2824  92 21 1A     l32i a9, a1, 104            Load 32 bits from the stack at a1 + 104 into a9.
2827  97 3B 02     bltu a11, a9, 0x403824b9    Jump to 0x403824b9 if a11 is less than a9 (unsigned).  [target 0x282D]
282A  46 A7 00     j 0x40382757                Jump to 0x40382757.  [target 0x2ACB]

standard/src/main.blood  ·  L39   let px = (u<<4).wrapping_add(8)
282D  C0 87 11     slli a8, a7, 4              Shift a7 left by 4 bits into a8, filling with zeros.
2830  82 61 1E     s32i a8, a1, 120            Store the 32 bits of a8 at the stack at a1 + 120.
2833  82 21 1E     l32i a8, a1, 120            Load 32 bits from the stack at a1 + 120 into a8.
2836  8B 88        addi.n a8, a8, 8            Add 8 to a8 and store in a8.
2838  82 61 1F     s32i a8, a1, 124            Store the 32 bits of a8 at the stack at a1 + 124.
283B  82 21 1F     l32i a8, a1, 124            Load 32 bits from the stack at a1 + 124 into a8.
283E  89 61        s32i.n a8, a1, 24           Store the 32 bits of a8 at the stack at a1 + 24.

standard/src/main.blood  ·  L40   let py = (v<<4).wrapping_add(8)
2840  C0 8B 11     slli a8, a11, 4             Shift a11 left by 4 bits into a8, filling with zeros.
2843  82 61 20     s32i a8, a1, 128            Store the 32 bits of a8 at the stack at a1 + 128.
2846  82 21 20     l32i a8, a1, 128            Load 32 bits from the stack at a1 + 128 into a8.
2849  8B 88        addi.n a8, a8, 8            Add 8 to a8 and store in a8.
284B  82 61 21     s32i a8, a1, 132            Store the 32 bits of a8 at the stack at a1 + 132.
284E  82 21 21     l32i a8, a1, 132            Load 32 bits from the stack at a1 + 132 into a8.
2851  89 71        s32i.n a8, a1, 28           Store the 32 bits of a8 at the stack at a1 + 28.

standard/src/main.blood  ·  L41   let dot = dx.wrapping_mul(px.wrapping_sub(a)).wrapping_add(dy.wrapping_mul(py.wrapping_sub(b)))
2853  88 61        l32i.n a8, a1, 24           Load 32 bits from the stack at a1 + 24 into a8.
2855  20 88 C0     sub a8, a8, a2              Subtract a2 from a8 into a8.
2858  82 61 22     s32i a8, a1, 136            Store the 32 bits of a8 at the stack at a1 + 136.
285B  92 21 22     l32i a9, a1, 136            Load 32 bits from the stack at a1 + 136 into a9.
285E  90 8D 82     mull a8, a13, a9            Keep the low 32 bits of a13 times a9 in a8.
2861  82 61 23     s32i a8, a1, 140            Store the 32 bits of a8 at the stack at a1 + 140.
2864  88 71        l32i.n a8, a1, 28           Load 32 bits from the stack at a1 + 28 into a8.
2866  30 88 C0     sub a8, a8, a3              Subtract a3 from a8 into a8.
2869  82 61 24     s32i a8, a1, 144            Store the 32 bits of a8 at the stack at a1 + 144.
286C  92 21 24     l32i a9, a1, 144            Load 32 bits from the stack at a1 + 144 into a9.
286F  90 8E 82     mull a8, a14, a9            Keep the low 32 bits of a14 times a9 in a8.
2872  82 61 25     s32i a8, a1, 148            Store the 32 bits of a8 at the stack at a1 + 148.
2875  82 21 23     l32i a8, a1, 140            Load 32 bits from the stack at a1 + 140 into a8.
2878  92 21 25     l32i a9, a1, 148            Load 32 bits from the stack at a1 + 148 into a9.
287B  9A 88        add.n a8, a8, a9            Add a8 and a9 into a8.
287D  82 61 26     s32i a8, a1, 152            Store the 32 bits of a8 at the stack at a1 + 152.
2880  82 21 26     l32i a8, a1, 152            Load 32 bits from the stack at a1 + 152 into a8.
2883  89 21        s32i.n a8, a1, 8            Store the 32 bits of a8 at the stack at a1 + 8.

standard/src/main.blood  ·  L42   let t = if dot>=0x80000000 { 0u32 } else { (std.num.min(dot,length)<<8)/(length|1) }
2885  81 C8 F6     l32r a8, 0x40380034         Load the 32-bit constant 0x80000000 into a8.  [constant at 0x03A8]
2888  82 61 27     s32i a8, a1, 156            Store the 32 bits of a8 at the stack at a1 + 156.
288B  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
288D  92 21 27     l32i a9, a1, 156            Load 32 bits from the stack at a1 + 156 into a9.
2890  97 38 06     bltu a8, a9, 0x40382526     Jump to 0x40382526 if a8 is less than a9 (unsigned).  [target 0x289A]
2893  0C 08        movi.n a8, 0                Set a8 to 0.
2895  89 81        s32i.n a8, a1, 32           Store the 32 bits of a8 at the stack at a1 + 32.
2897  C6 11 00     j 0x4038256e                Jump to 0x4038256e.  [target 0x28E2]
289A  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
289C  98 01        l32i.n a9, a1, 0            Load 32 bits from the stack at a1 into a9.
289E  97 38 04     bltu a8, a9, 0x40382532     Jump to 0x40382532 if a8 is less than a9 (unsigned).  [target 0x28A6]
28A1  0C 08        movi.n a8, 0                Set a8 to 0.
28A3  46 00 00     j 0x40382534                Jump to 0x40382534.  [target 0x28A8]
28A6  0C 18        movi.n a8, 1                Set a8 to 1.
28A8  82 61 29     s32i a8, a1, 164            Store the 32 bits of a8 at the stack at a1 + 164.
28AB  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
28AD  89 91        s32i.n a8, a1, 36           Store the 32 bits of a8 at the stack at a1 + 36.
28AF  82 21 29     l32i a8, a1, 164            Load 32 bits from the stack at a1 + 164 into a8.
28B2  56 38 00     bnez a8, 0x40382545         Jump to 0x40382545 if a8 is nonzero.  [target 0x28B9]
28B5  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
28B7  89 91        s32i.n a8, a1, 36           Store the 32 bits of a8 at the stack at a1 + 36.
28B9  88 91        l32i.n a8, a1, 36           Load 32 bits from the stack at a1 + 36 into a8.
28BB  80 88 11     slli a8, a8, 8              Shift a8 left by 8 bits into a8, filling with zeros.
28BE  82 61 2A     s32i a8, a1, 168            Store the 32 bits of a8 at the stack at a1 + 168.
28C1  0C 18        movi.n a8, 1                Set a8 to 1.
28C3  82 61 2B     s32i a8, a1, 172            Store the 32 bits of a8 at the stack at a1 + 172.
28C6  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
28C8  92 21 2B     l32i a9, a1, 172            Load 32 bits from the stack at a1 + 172 into a9.
28CB  90 88 20     or a8, a8, a9               Set a8 to the bitwise OR of a8 and a9.
28CE  82 61 2C     s32i a8, a1, 176            Store the 32 bits of a8 at the stack at a1 + 176.
28D1  82 21 2A     l32i a8, a1, 168            Load 32 bits from the stack at a1 + 168 into a8.
28D4  92 21 2C     l32i a9, a1, 176            Load 32 bits from the stack at a1 + 176 into a9.
28D7  90 88 C2     quou a8, a8, a9             Divide unsigned a8 by a9 and put the quotient in a8.
28DA  82 61 2D     s32i a8, a1, 180            Store the 32 bits of a8 at the stack at a1 + 180.
28DD  82 21 2D     l32i a8, a1, 180            Load 32 bits from the stack at a1 + 180 into a8.
28E0  89 81        s32i.n a8, a1, 32           Store the 32 bits of a8 at the stack at a1 + 32.
28E2  88 81        l32i.n a8, a1, 32           Load 32 bits from the stack at a1 + 32 into a8.
28E4  89 A1        s32i.n a8, a1, 40           Store the 32 bits of a8 at the stack at a1 + 40.

standard/src/main.blood  ·  L43   let tx = px.wrapping_sub(a).wrapping_sub((dx.wrapping_mul(t).wrapping_add(128))>>8)
28E6  88 61        l32i.n a8, a1, 24           Load 32 bits from the stack at a1 + 24 into a8.
28E8  20 88 C0     sub a8, a8, a2              Subtract a2 from a8 into a8.
28EB  82 61 2E     s32i a8, a1, 184            Store the 32 bits of a8 at the stack at a1 + 184.
28EE  98 A1        l32i.n a9, a1, 40           Load 32 bits from the stack at a1 + 40 into a9.
28F0  90 8D 82     mull a8, a13, a9            Keep the low 32 bits of a13 times a9 in a8.
28F3  82 61 2F     s32i a8, a1, 188            Store the 32 bits of a8 at the stack at a1 + 188.
28F6  82 A0 80     movi a8, 128                Set a8 to 128.
28F9  82 61 30     s32i a8, a1, 192            Store the 32 bits of a8 at the stack at a1 + 192.
28FC  82 21 2F     l32i a8, a1, 188            Load 32 bits from the stack at a1 + 188 into a8.
28FF  92 21 30     l32i a9, a1, 192            Load 32 bits from the stack at a1 + 192 into a9.
2902  9A 88        add.n a8, a8, a9            Add a8 and a9 into a8.
2904  82 61 31     s32i a8, a1, 196            Store the 32 bits of a8 at the stack at a1 + 196.
2907  82 21 31     l32i a8, a1, 196            Load 32 bits from the stack at a1 + 196 into a8.
290A  80 88 41     srli a8, a8, 8              Shift a8 right by 8 bits into a8, filling with zeros.
290D  82 61 32     s32i a8, a1, 200            Store the 32 bits of a8 at the stack at a1 + 200.
2910  82 21 2E     l32i a8, a1, 184            Load 32 bits from the stack at a1 + 184 into a8.
2913  92 21 32     l32i a9, a1, 200            Load 32 bits from the stack at a1 + 200 into a9.
2916  90 88 C0     sub a8, a8, a9              Subtract a9 from a8 into a8.
2919  82 61 33     s32i a8, a1, 204            Store the 32 bits of a8 at the stack at a1 + 204.
291C  82 21 33     l32i a8, a1, 204            Load 32 bits from the stack at a1 + 204 into a8.
291F  89 B1        s32i.n a8, a1, 44           Store the 32 bits of a8 at the stack at a1 + 44.

standard/src/main.blood  ·  L44   let ty = py.wrapping_sub(b).wrapping_sub((dy.wrapping_mul(t).wrapping_add(128))>>8)
2921  88 71        l32i.n a8, a1, 28           Load 32 bits from the stack at a1 + 28 into a8.
2923  30 88 C0     sub a8, a8, a3              Subtract a3 from a8 into a8.
2926  82 61 34     s32i a8, a1, 208            Store the 32 bits of a8 at the stack at a1 + 208.
2929  98 A1        l32i.n a9, a1, 40           Load 32 bits from the stack at a1 + 40 into a9.
292B  90 8E 82     mull a8, a14, a9            Keep the low 32 bits of a14 times a9 in a8.
292E  82 61 35     s32i a8, a1, 212            Store the 32 bits of a8 at the stack at a1 + 212.
2931  82 A0 80     movi a8, 128                Set a8 to 128.
2934  82 61 36     s32i a8, a1, 216            Store the 32 bits of a8 at the stack at a1 + 216.
2937  82 21 35     l32i a8, a1, 212            Load 32 bits from the stack at a1 + 212 into a8.
293A  92 21 36     l32i a9, a1, 216            Load 32 bits from the stack at a1 + 216 into a9.
293D  9A 88        add.n a8, a8, a9            Add a8 and a9 into a8.
293F  82 61 37     s32i a8, a1, 220            Store the 32 bits of a8 at the stack at a1 + 220.
2942  82 21 37     l32i a8, a1, 220            Load 32 bits from the stack at a1 + 220 into a8.
2945  80 88 41     srli a8, a8, 8              Shift a8 right by 8 bits into a8, filling with zeros.
2948  82 61 38     s32i a8, a1, 224            Store the 32 bits of a8 at the stack at a1 + 224.
294B  82 21 34     l32i a8, a1, 208            Load 32 bits from the stack at a1 + 208 into a8.
294E  92 21 38     l32i a9, a1, 224            Load 32 bits from the stack at a1 + 224 into a9.
2951  90 88 C0     sub a8, a8, a9              Subtract a9 from a8 into a8.
2954  82 61 39     s32i a8, a1, 228            Store the 32 bits of a8 at the stack at a1 + 228.
2957  82 21 39     l32i a8, a1, 228            Load 32 bits from the stack at a1 + 228 into a8.
295A  89 C1        s32i.n a8, a1, 48           Store the 32 bits of a8 at the stack at a1 + 48.

standard/src/main.blood  ·  L45   let d = tx.wrapping_mul(tx).wrapping_add(ty.wrapping_mul(ty)) & 0xffffff
295C  88 B1        l32i.n a8, a1, 44           Load 32 bits from the stack at a1 + 44 into a8.
295E  98 B1        l32i.n a9, a1, 44           Load 32 bits from the stack at a1 + 44 into a9.
2960  90 88 82     mull a8, a8, a9             Keep the low 32 bits of a8 times a9 in a8.
2963  82 61 3A     s32i a8, a1, 232            Store the 32 bits of a8 at the stack at a1 + 232.
2966  88 C1        l32i.n a8, a1, 48           Load 32 bits from the stack at a1 + 48 into a8.
2968  98 C1        l32i.n a9, a1, 48           Load 32 bits from the stack at a1 + 48 into a9.
296A  90 88 82     mull a8, a8, a9             Keep the low 32 bits of a8 times a9 in a8.
296D  82 61 3B     s32i a8, a1, 236            Store the 32 bits of a8 at the stack at a1 + 236.
2970  82 21 3A     l32i a8, a1, 232            Load 32 bits from the stack at a1 + 232 into a8.
2973  92 21 3B     l32i a9, a1, 236            Load 32 bits from the stack at a1 + 236 into a9.
2976  9A 88        add.n a8, a8, a9            Add a8 and a9 into a8.
2978  82 61 3C     s32i a8, a1, 240            Store the 32 bits of a8 at the stack at a1 + 240.
297B  81 FA F6     l32r a8, 0x403801f0         Load the 32-bit constant 0x00ffffff into a8.  [constant at 0x0564]
297E  82 61 3D     s32i a8, a1, 244            Store the 32 bits of a8 at the stack at a1 + 244.
2981  82 21 3C     l32i a8, a1, 240            Load 32 bits from the stack at a1 + 240 into a8.
2984  92 21 3D     l32i a9, a1, 244            Load 32 bits from the stack at a1 + 244 into a9.
2987  90 88 10     and a8, a8, a9              Set a8 to the bitwise AND of a8 and a9.
298A  82 61 3E     s32i a8, a1, 248            Store the 32 bits of a8 at the stack at a1 + 248.
298D  82 21 3E     l32i a8, a1, 248            Load 32 bits from the stack at a1 + 248 into a8.
2990  89 D1        s32i.n a8, a1, 52           Store the 32 bits of a8 at the stack at a1 + 52.

standard/src/main.blood  ·  L46   if d < rr {
2992  88 D1        l32i.n a8, a1, 52           Load 32 bits from the stack at a1 + 52 into a8.
2994  98 41        l32i.n a9, a1, 16           Load 32 bits from the stack at a1 + 16 into a9.
2996  97 38 02     bltu a8, a9, 0x40382628     Jump to 0x40382628 if a8 is less than a9 (unsigned).  [target 0x299C]
2999  86 47 00     j 0x40382747                Jump to 0x40382747.  [target 0x2ABB]

standard/src/main.blood  ·  L47   let alpha = std.num.min((rr-d)/(r<<1),15u32)
299C  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
299E  98 D1        l32i.n a9, a1, 52           Load 32 bits from the stack at a1 + 52 into a9.
29A0  90 88 C0     sub a8, a8, a9              Subtract a9 from a8 into a8.
29A3  82 61 40     s32i a8, a1, 0x100          Store the 32 bits of a8 at the stack at a1 + 256.
29A6  F0 85 11     slli a8, a5, 1              Shift a5 left by 1 bit into a8, filling with zeros.
29A9  82 61 41     s32i a8, a1, 0x104          Store the 32 bits of a8 at the stack at a1 + 260.
29AC  82 21 40     l32i a8, a1, 0x100          Load 32 bits from the stack at a1 + 256 into a8.
29AF  92 21 41     l32i a9, a1, 0x104          Load 32 bits from the stack at a1 + 260 into a9.
29B2  90 88 C2     quou a8, a8, a9             Divide unsigned a8 by a9 and put the quotient in a8.
29B5  89 E1        s32i.n a8, a1, 56           Store the 32 bits of a8 at the stack at a1 + 56.
29B7  0C F8        movi.n a8, 15               Set a8 to 15.
29B9  82 61 42     s32i a8, a1, 0x108          Store the 32 bits of a8 at the stack at a1 + 264.
29BC  88 E1        l32i.n a8, a1, 56           Load 32 bits from the stack at a1 + 56 into a8.
29BE  92 21 42     l32i a9, a1, 0x108          Load 32 bits from the stack at a1 + 264 into a9.
29C1  97 38 04     bltu a8, a9, 0x40382655     Jump to 0x40382655 if a8 is less than a9 (unsigned).  [target 0x29C9]
29C4  0C 08        movi.n a8, 0                Set a8 to 0.
29C6  46 00 00     j 0x40382657                Jump to 0x40382657.  [target 0x29CB]
29C9  0C 18        movi.n a8, 1                Set a8 to 1.
29CB  82 61 43     s32i a8, a1, 0x10c          Store the 32 bits of a8 at the stack at a1 + 268.
29CE  88 E1        l32i.n a8, a1, 56           Load 32 bits from the stack at a1 + 56 into a8.
29D0  89 F1        s32i.n a8, a1, 60           Store the 32 bits of a8 at the stack at a1 + 60.
29D2  82 21 43     l32i a8, a1, 0x10c          Load 32 bits from the stack at a1 + 268 into a8.
29D5  56 38 00     bnez a8, 0x40382668         Jump to 0x40382668 if a8 is nonzero.  [target 0x29DC]
29D8  0C F8        movi.n a8, 15               Set a8 to 15.
29DA  89 F1        s32i.n a8, a1, 60           Store the 32 bits of a8 at the stack at a1 + 60.
29DC  88 F1        l32i.n a8, a1, 60           Load 32 bits from the stack at a1 + 60 into a8.
29DE  82 61 10     s32i a8, a1, 64             Store the 32 bits of a8 at the stack at a1 + 64.

standard/src/main.blood  ·  L48   let idx = v.wrapping_mul(w).wrapping_add(u)
29E1  C0 8B 82     mull a8, a11, a12           Keep the low 32 bits of a11 times a12 in a8.
29E4  82 61 44     s32i a8, a1, 0x110          Store the 32 bits of a8 at the stack at a1 + 272.
29E7  82 21 44     l32i a8, a1, 0x110          Load 32 bits from the stack at a1 + 272 into a8.
29EA  7A 88        add.n a8, a8, a7            Add a8 and a7 into a8.
29EC  82 61 45     s32i a8, a1, 0x114          Store the 32 bits of a8 at the stack at a1 + 276.
29EF  82 21 45     l32i a8, a1, 0x114          Load 32 bits from the stack at a1 + 276 into a8.
29F2  82 61 11     s32i a8, a1, 68             Store the 32 bits of a8 at the stack at a1 + 68.

standard/src/main.blood  ·  L49   let addr = out.wrapping_add(idx>>1)
29F5  82 21 11     l32i a8, a1, 68             Load 32 bits from the stack at a1 + 68 into a8.
29F8  80 81 41     srli a8, a8, 1              Shift a8 right by 1 bit into a8, filling with zeros.
29FB  82 61 46     s32i a8, a1, 0x118          Store the 32 bits of a8 at the stack at a1 + 280.
29FE  82 21 16     l32i a8, a1, 88             Load 32 bits from the stack at a1 + 88 into a8.
2A01  92 21 46     l32i a9, a1, 0x118          Load 32 bits from the stack at a1 + 280 into a9.
2A04  9A 88        add.n a8, a8, a9            Add a8 and a9 into a8.
2A06  82 61 47     s32i a8, a1, 0x11c          Store the 32 bits of a8 at the stack at a1 + 284.
2A09  82 21 47     l32i a8, a1, 0x11c          Load 32 bits from the stack at a1 + 284 into a8.
2A0C  82 61 12     s32i a8, a1, 72             Store the 32 bits of a8 at the stack at a1 + 72.

standard/src/main.blood  ·  L50   let shift = ((idx^1)&1)<<2
2A0F  0C 18        movi.n a8, 1                Set a8 to 1.
2A11  82 61 48     s32i a8, a1, 0x120          Store the 32 bits of a8 at the stack at a1 + 288.
2A14  82 21 11     l32i a8, a1, 68             Load 32 bits from the stack at a1 + 68 into a8.
2A17  92 21 48     l32i a9, a1, 0x120          Load 32 bits from the stack at a1 + 288 into a9.
2A1A  90 88 30     xor a8, a8, a9              Set a8 to the bitwise XOR of a8 and a9.
2A1D  82 61 49     s32i a8, a1, 0x124          Store the 32 bits of a8 at the stack at a1 + 292.
2A20  82 21 49     l32i a8, a1, 0x124          Load 32 bits from the stack at a1 + 292 into a8.
2A23  80 80 04     extui a8, a8, 0, 1          Extract bit 0 of a8 into a8 and zero-fill the high bits.
2A26  82 61 4A     s32i a8, a1, 0x128          Store the 32 bits of a8 at the stack at a1 + 296.
2A29  82 21 4A     l32i a8, a1, 0x128          Load 32 bits from the stack at a1 + 296 into a8.
2A2C  E0 88 11     slli a8, a8, 2              Shift a8 left by 2 bits into a8, filling with zeros.
2A2F  82 61 4B     s32i a8, a1, 0x12c          Store the 32 bits of a8 at the stack at a1 + 300.
2A32  82 21 4B     l32i a8, a1, 0x12c          Load 32 bits from the stack at a1 + 300 into a8.
2A35  82 61 13     s32i a8, a1, 76             Store the 32 bits of a8 at the stack at a1 + 76.

standard/src/main.blood  ·  L51   let old = Memory.byte(addr)
2A38  82 21 12     l32i a8, a1, 72             Load 32 bits from the stack at a1 + 72 into a8.
2A3B  82 08 00     l8ui a8, a8, 0              Load 8 bits from a8 into a8, zero-extending to 32 bits.
2A3E  82 61 4C     s32i a8, a1, 0x130          Store the 32 bits of a8 at the stack at a1 + 304.
2A41  82 21 4C     l32i a8, a1, 0x130          Load 32 bits from the stack at a1 + 304 into a8.
2A44  82 61 14     s32i a8, a1, 80             Store the 32 bits of a8 at the stack at a1 + 80.

standard/src/main.blood  ·  L54   let prior = (old>>shift)&15
2A47  82 21 14     l32i a8, a1, 80             Load 32 bits from the stack at a1 + 80 into a8.
2A4A  92 21 13     l32i a9, a1, 76             Load 32 bits from the stack at a1 + 76 into a9.
2A4D  00 09 40     ssr a9                      Set the right shift amount from the low five bits of a9.
2A50  80 80 91     srl a8, a8                  Shift a8 right by the prepared shift amount into a8, filling with zeros.
2A53  82 61 4D     s32i a8, a1, 0x134          Store the 32 bits of a8 at the stack at a1 + 308.
2A56  82 21 4D     l32i a8, a1, 0x134          Load 32 bits from the stack at a1 + 308 into a8.
2A59  80 80 34     extui a8, a8, 0, 4          Extract bits 0 through 3 of a8 into a8 and zero-fill the high bits.
2A5C  82 61 4E     s32i a8, a1, 0x138          Store the 32 bits of a8 at the stack at a1 + 312.
2A5F  82 21 4E     l32i a8, a1, 0x138          Load 32 bits from the stack at a1 + 312 into a8.
2A62  89 31        s32i.n a8, a1, 12           Store the 32 bits of a8 at the stack at a1 + 12.

standard/src/main.blood  ·  L55   let delta = std.num.max(prior,alpha).wrapping_sub(prior)
2A64  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
2A66  92 21 10     l32i a9, a1, 64             Load 32 bits from the stack at a1 + 64 into a9.
2A69  97 B8 04     bgeu a8, a9, 0x403826fd     Jump to 0x403826fd if a8 is at least a9 (unsigned).  [target 0x2A71]
2A6C  0C 08        movi.n a8, 0                Set a8 to 0.
2A6E  46 00 00     j 0x403826ff                Jump to 0x403826ff.  [target 0x2A73]
2A71  0C 18        movi.n a8, 1                Set a8 to 1.
2A73  82 61 4F     s32i a8, a1, 0x13c          Store the 32 bits of a8 at the stack at a1 + 316.
2A76  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
2A78  82 61 15     s32i a8, a1, 84             Store the 32 bits of a8 at the stack at a1 + 84.
2A7B  82 21 4F     l32i a8, a1, 0x13c          Load 32 bits from the stack at a1 + 316 into a8.
2A7E  56 58 00     bnez a8, 0x40382713         Jump to 0x40382713 if a8 is nonzero.  [target 0x2A87]
2A81  82 21 10     l32i a8, a1, 64             Load 32 bits from the stack at a1 + 64 into a8.
2A84  82 61 15     s32i a8, a1, 84             Store the 32 bits of a8 at the stack at a1 + 84.
2A87  82 21 15     l32i a8, a1, 84             Load 32 bits from the stack at a1 + 84 into a8.
2A8A  98 31        l32i.n a9, a1, 12           Load 32 bits from the stack at a1 + 12 into a9.
2A8C  90 88 C0     sub a8, a8, a9              Subtract a9 from a8 into a8.
2A8F  82 61 50     s32i a8, a1, 0x140          Store the 32 bits of a8 at the stack at a1 + 320.
2A92  82 21 50     l32i a8, a1, 0x140          Load 32 bits from the stack at a1 + 320 into a8.
2A95  82 61 51     s32i a8, a1, 0x144          Store the 32 bits of a8 at the stack at a1 + 324.

standard/src/main.blood  ·  L56   Memory.put(addr,old.wrapping_add(delta<<shift))
2A98  82 21 51     l32i a8, a1, 0x144          Load 32 bits from the stack at a1 + 324 into a8.
2A9B  92 21 13     l32i a9, a1, 76             Load 32 bits from the stack at a1 + 76 into a9.
2A9E  00 19 40     ssl a9                      Set the left shift amount from the low five bits of a9.
2AA1  00 88 A1     sll a8, a8                  Shift a8 left by the prepared shift amount into a8, filling with zeros.
2AA4  82 61 52     s32i a8, a1, 0x148          Store the 32 bits of a8 at the stack at a1 + 328.
2AA7  82 21 14     l32i a8, a1, 80             Load 32 bits from the stack at a1 + 80 into a8.
2AAA  92 21 52     l32i a9, a1, 0x148          Load 32 bits from the stack at a1 + 328 into a9.
2AAD  9A 88        add.n a8, a8, a9            Add a8 and a9 into a8.
2AAF  82 61 53     s32i a8, a1, 0x14c          Store the 32 bits of a8 at the stack at a1 + 332.
2AB2  82 21 12     l32i a8, a1, 72             Load 32 bits from the stack at a1 + 72 into a8.
2AB5  92 21 53     l32i a9, a1, 0x14c          Load 32 bits from the stack at a1 + 332 into a9.
2AB8  92 48 00     s8i a9, a8, 0               Store the low 8 bits of a9 at a8.

standard/src/main.blood  ·  L58   u=u.wrapping_add(1)
2ABB  1B 77        addi.n a7, a7, 1            Add 1 to a7 and store in a7.

standard/src/main.blood  ·  L59   if u>=highx {
2ABD  98 51        l32i.n a9, a1, 20           Load 32 bits from the stack at a1 + 20 into a9.
2ABF  97 37 05     bltu a7, a9, 0x40382754     Jump to 0x40382754 if a7 is less than a9 (unsigned).  [target 0x2AC8]

standard/src/main.blood  ·  L60   u=lowx
2AC2  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
2AC4  7D 08        mov.n a7, a8                Copy a8 to a7.

standard/src/main.blood  ·  L61   v=v.wrapping_add(1)
2AC6  1B BB        addi.n a11, a11, 1          Add 1 to a11 and store in a11.

standard/src/main.blood  ·  L38   while lowx < highx && v < highy {
2AC8  86 53 FF     j 0x403824a6                Jump to 0x403824a6.  [target 0x281A]

standard/src/main.blood  ·  L65   a=x
2ACB  2D 04        mov.n a2, a4                Copy a4 to a2.

standard/src/main.blood  ·  L66   b=y
2ACD  3D 06        mov.n a3, a6                Copy a6 to a3.

standard/src/main.blood  ·  L22   while p < end {
2ACF  46 16 FF     j 0x403823b8                Jump to 0x403823b8.  [target 0x272C]

standard/src/main.blood  ·  L15   fn stroke(out:u32,w:u32,h:u32,r:u32,points:u32) needs { Memory } {
2AD2  1D F0        retw.n                      Return to the caller and restore its register window.
```

## inflate_masks

[standard/src/main.blood · line 71](../../source/standard/src/main.blood#L71) · 416 instruction bytes · 0 alignment bytes

```text

standard/src/main.blood  ·  L71   pub fn inflate_masks(dest:u32,cap:u32,src:u32,size:u32,flags:u32) -> u32 needs { Memory } {
2AD4  36 81 00     entry a1, 64                Rotate the register window and reserve 64 stack bytes using a1.
2AD7  29 11        s32i.n a2, a1, 4            Store the 32 bits of a2 at the stack at a1 + 4.

standard/src/main.blood  ·  L72   if dest!=0x3fca0000 || cap!=OUTPUT || src!=0x3fc98000 || size!=SIZE || flags!=0 { return 0 }
2AD9  21 28 F6     l32r a2, 0x40380008         Load the 32-bit constant 0x3fca0000 into a2.  [constant at 0x037C]
2ADC  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
2ADE  27 98 14     bne a8, a2, 0x40382782      Jump to 0x40382782 if a8 differs from a2.  [target 0x2AF6]

standard/src/main.blood  ·  L9   priv const OUTPUT:u32 = 47259
2AE1  21 27 F6     l32r a2, 0x4038000c         Load the 32-bit constant 0x0000b89b into a2.  [constant at 0x0380]

standard/src/main.blood  ·  L72   if dest!=0x3fca0000 || cap!=OUTPUT || src!=0x3fc98000 || size!=SIZE || flags!=0 { return 0 }
2AE4  27 93 0E     bne a3, a2, 0x40382782      Jump to 0x40382782 if a3 differs from a2.  [target 0x2AF6]
2AE7  21 27 F6     l32r a2, 0x40380010         Load the 32-bit constant 0x3fc98000 into a2.  [constant at 0x0384]
2AEA  27 94 08     bne a4, a2, 0x40382782      Jump to 0x40382782 if a4 differs from a2.  [target 0x2AF6]

standard/src/main.blood  ·  L7   priv const SIZE:u32 = 824
2AED  22 A3 38     movi a2, 0x338              Set a2 to 824.

standard/src/main.blood  ·  L72   if dest!=0x3fca0000 || cap!=OUTPUT || src!=0x3fc98000 || size!=SIZE || flags!=0 { return 0 }
2AF0  27 95 02     bne a5, a2, 0x40382782      Jump to 0x40382782 if a5 differs from a2.  [target 0x2AF6]
2AF3  16 36 00     beqz a6, 0x40382786         Jump to 0x40382786 if a6 is zero.  [target 0x2AFA]
2AF6  0C 02        movi.n a2, 0                Set a2 to 0.
2AF8  1D F0        retw.n                      Return to the caller and restore its register window.

standard/src/main.blood  ·  L73   let hash=0u32
2AFA  0C 03        movi.n a3, 0                Set a3 to 0.

standard/src/main.blood  ·  L7   priv const SIZE:u32 = 824
2AFC  22 A3 38     movi a2, 0x338              Set a2 to 824.

standard/src/main.blood  ·  L74   for a in src..src.wrapping_add(SIZE) { hash=hash.wrapping_mul(31)^Memory.byte(a) }
2AFF  2A 54        add.n a5, a4, a2            Add a4 and a2 into a5.
2B01  2D 04        mov.n a2, a4                Copy a4 to a2.
2B03  57 B2 0F     bgeu a2, a5, 0x403827a2     Jump to 0x403827a2 if a2 is at least a5 (unsigned).  [target 0x2B16]
2B06  1C F6        movi.n a6, 31               Set a6 to 31.
2B08  60 33 82     mull a3, a3, a6             Keep the low 32 bits of a3 times a6 in a3.
2B0B  62 02 00     l8ui a6, a2, 0              Load 8 bits from a2 into a6, zero-extending to 32 bits.
2B0E  60 33 30     xor a3, a3, a6              Set a3 to the bitwise XOR of a3 and a6.
2B11  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
2B13  06 FB FF     j 0x4038278f                Jump to 0x4038278f.  [target 0x2B03]

standard/src/main.blood  ·  L8   priv const CHECK:u32 = 0xc310a52c
2B16  21 94 F6     l32r a2, 0x403801f4         Load the 32-bit constant 0xc310a52c into a2.  [constant at 0x0568]

standard/src/main.blood  ·  L75   if hash!=CHECK { return 0 }
2B19  27 13 03     beq a3, a2, 0x403827ac      Jump to 0x403827ac if a3 equals a2.  [target 0x2B20]
2B1C  0C 02        movi.n a2, 0                Set a2 to 0.
2B1E  1D F0        retw.n                      Return to the caller and restore its register window.

standard/src/main.blood  ·  L9   priv const OUTPUT:u32 = 47259
2B20  21 18 F6     l32r a2, 0x4038000c         Load the 32-bit constant 0x0000b89b into a2.  [constant at 0x0380]

standard/src/main.blood  ·  L76   for a in dest..dest.wrapping_add(OUTPUT) { Memory.put(a,0) }
2B23  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
2B25  2A 38        add.n a3, a8, a2            Add a8 and a2 into a3.
2B27  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
2B29  2D 08        mov.n a2, a8                Copy a8 to a2.
2B2B  37 B2 09     bgeu a2, a3, 0x403827c4     Jump to 0x403827c4 if a2 is at least a3 (unsigned).  [target 0x2B38]
2B2E  0C 05        movi.n a5, 0                Set a5 to 0.
2B30  52 42 00     s8i a5, a2, 0               Store the low 8 bits of a5 at a2.
2B33  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.
2B35  86 FC FF     j 0x403827b7                Jump to 0x403827b7.  [target 0x2B2B]

standard/src/main.blood  ·  L77   let input=src
2B38  2D 04        mov.n a2, a4                Copy a4 to a2.

standard/src/main.blood  ·  L79   while input < src+199 {
2B3A  32 A0 C7     movi a3, 199                Set a3 to 199.
2B3D  3A 34        add.n a3, a4, a3            Add a4 and a3 into a3.
2B3F  37 32 02     bltu a2, a3, 0x403827d1     Jump to 0x403827d1 if a2 is less than a3 (unsigned).  [target 0x2B45]
2B42  46 4A 00     j 0x403828fb                Jump to 0x403828fb.  [target 0x2C6F]

standard/src/main.blood  ·  L80   let header=dest+Memory.byte(input)+(Memory.byte(input.wrapping_add(1))<<8)
2B45  32 02 00     l8ui a3, a2, 0              Load 8 bits from a2 into a3, zero-extending to 32 bits.
2B48  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
2B4A  3A 38        add.n a3, a8, a3            Add a8 and a3 into a3.
2B4C  1B 52        addi.n a5, a2, 1            Add 1 to a2 and store in a5.
2B4E  52 05 00     l8ui a5, a5, 0              Load 8 bits from a5 into a5, zero-extending to 32 bits.
2B51  80 55 11     slli a5, a5, 8              Shift a5 left by 8 bits into a5, filling with zeros.
2B54  5A 33        add.n a3, a3, a5            Add a3 and a5 into a3.
2B56  8D 03        mov.n a8, a3                Copy a3 to a8.
2B58  89 31        s32i.n a8, a1, 12           Store the 32 bits of a8 at the stack at a1 + 12.

standard/src/main.blood  ·  L81   let count=Memory.byte(input.wrapping_add(2))
2B5A  2B 32        addi.n a3, a2, 2            Add 2 to a2 and store in a3.
2B5C  32 03 00     l8ui a3, a3, 0              Load 8 bits from a3 into a3, zero-extending to 32 bits.
2B5F  8D 03        mov.n a8, a3                Copy a3 to a8.
2B61  89 41        s32i.n a8, a1, 16           Store the 32 bits of a8 at the stack at a1 + 16.

standard/src/main.blood  ·  L82   let used=Memory.byte(input.wrapping_add(3))
2B63  3B 32        addi.n a3, a2, 3            Add 3 to a2 and store in a3.
2B65  32 03 00     l8ui a3, a3, 0              Load 8 bits from a3 into a3, zero-extending to 32 bits.
2B68  8D 03        mov.n a8, a3                Copy a3 to a8.
2B6A  89 51        s32i.n a8, a1, 20           Store the 32 bits of a8 at the stack at a1 + 20.

standard/src/main.blood  ·  L83   let base=input.wrapping_add(4)
2B6C  4B 22        addi.n a2, a2, 4            Add 4 to a2 and store in a2.
2B6E  8D 02        mov.n a8, a2                Copy a2 to a8.
2B70  89 21        s32i.n a8, a1, 8            Store the 32 bits of a8 at the stack at a1 + 8.

standard/src/main.blood  ·  L84   input=base.wrapping_add(3)
2B72  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
2B74  3B 28        addi.n a2, a8, 3            Add 3 to a8 and store in a2.

standard/src/main.blood  ·  L85   Memory.put(header,count)
2B76  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
2B78  98 41        l32i.n a9, a1, 16           Load 32 bits from the stack at a1 + 16 into a9.
2B7A  92 48 00     s8i a9, a8, 0               Store the low 8 bits of a9 at a8.

standard/src/main.blood  ·  L86   let offset=0u32
2B7D  0C 06        movi.n a6, 0                Set a6 to 0.

standard/src/main.blood  ·  L87   let ptr=src+199
2B7F  32 A0 C7     movi a3, 199                Set a3 to 199.
2B82  3A 74        add.n a7, a4, a3            Add a4 and a3 into a7.

standard/src/main.blood  ·  L88   for i in 0..used {
2B84  0C 03        movi.n a3, 0                Set a3 to 0.
2B86  98 51        l32i.n a9, a1, 20           Load 32 bits from the stack at a1 + 20 into a9.
2B88  97 33 02     bltu a3, a9, 0x4038281a     Jump to 0x4038281a if a3 is less than a9 (unsigned).  [target 0x2B8E]
2B8B  46 37 00     j 0x403828f8                Jump to 0x403828f8.  [target 0x2C6C]

standard/src/main.blood  ·  L89   if i==10 && count!=11 { ptr=src+666 }
2B8E  0C A5        movi.n a5, 10               Set a5 to 10.
2B90  57 93 0B     bne a3, a5, 0x4038282b      Jump to 0x4038282b if a3 differs from a5.  [target 0x2B9F]
2B93  0C B5        movi.n a5, 11               Set a5 to 11.
2B95  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
2B97  57 18 04     beq a8, a5, 0x4038282b      Jump to 0x4038282b if a8 equals a5.  [target 0x2B9F]
2B9A  52 A2 9A     movi a5, 0x29a              Set a5 to 666.
2B9D  5A 74        add.n a7, a4, a5            Add a4 and a5 into a7.

standard/src/main.blood  ·  L90   let at=header.wrapping_add(1).wrapping_add(i.wrapping_mul(7))
2B9F  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
2BA1  1B 58        addi.n a5, a8, 1            Add 1 to a8 and store in a5.
2BA3  0C 7A        movi.n a10, 7               Set a10 to 7.
2BA5  A0 A3 82     mull a10, a3, a10           Keep the low 32 bits of a3 times a10 in a10.
2BA8  AA A5        add.n a10, a5, a10          Add a5 and a10 into a10.

standard/src/main.blood  ·  L91   let w=0u32
2BAA  0C 08        movi.n a8, 0                Set a8 to 0.
2BAC  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

standard/src/main.blood  ·  L92   let h=0u32
2BAE  0C 05        movi.n a5, 0                Set a5 to 0.

standard/src/main.blood  ·  L93   let r=0u32
2BB0  0C 0D        movi.n a13, 0               Set a13 to 0.

standard/src/main.blood  ·  L94   if i<10 {
2BB2  0C A5        movi.n a5, 10               Set a5 to 10.
2BB4  57 B3 46     bgeu a3, a5, 0x4038288a     Jump to 0x4038288a if a3 is at least a5 (unsigned).  [target 0x2BFE]

standard/src/main.blood  ·  L95   let m=Memory.byte(input)
2BB7  B2 02 00     l8ui a11, a2, 0             Load 8 bits from a2 into a11, zero-extending to 32 bits.

standard/src/main.blood  ·  L96   input=input.wrapping_add(1)
2BBA  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.

standard/src/main.blood  ·  L97   w=Memory.byte(base)
2BBC  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
2BBE  52 08 00     l8ui a5, a8, 0              Load 8 bits from a8 into a5, zero-extending to 32 bits.
2BC1  8D 05        mov.n a8, a5                Copy a5 to a8.
2BC3  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

standard/src/main.blood  ·  L98   h=m&63
2BC5  B0 50 54     extui a5, a11, 0, 6         Extract bits 0 through 5 of a11 into a5 and zero-fill the high bits.

standard/src/main.blood  ·  L99   r=Memory.byte(base.wrapping_add(2))
2BC8  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
2BCA  2B C8        addi.n a12, a8, 2           Add 2 to a8 and store in a12.
2BCC  D2 0C 00     l8ui a13, a12, 0            Load 8 bits from a12 into a13, zero-extending to 32 bits.

standard/src/main.blood  ·  L100   Memory.put(at,48+i)
2BCF  C2 C3 30     addi a12, a3, 48            Add 48 to a3 and store in a12.
2BD2  C2 4A 00     s8i a12, a10, 0             Store the low 8 bits of a12 at a10.

standard/src/main.blood  ·  L101   Memory.put(at.wrapping_add(1),w)
2BD5  1B CA        addi.n a12, a10, 1          Add 1 to a10 and store in a12.
2BD7  98 01        l32i.n a9, a1, 0            Load 32 bits from the stack at a1 into a9.
2BD9  92 4C 00     s8i a9, a12, 0              Store the low 8 bits of a9 at a12.

standard/src/main.blood  ·  L102   Memory.put(at.wrapping_add(2),h)
2BDC  2B CA        addi.n a12, a10, 2          Add 2 to a10 and store in a12.
2BDE  52 4C 00     s8i a5, a12, 0              Store the low 8 bits of a5 at a12.

standard/src/main.blood  ·  L103   Memory.put(at.wrapping_add(3),Memory.byte(base.wrapping_add(1)))
2BE1  3B CA        addi.n a12, a10, 3          Add 3 to a10 and store in a12.
2BE3  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
2BE5  1B E8        addi.n a14, a8, 1           Add 1 to a8 and store in a14.
2BE7  E2 0E 00     l8ui a14, a14, 0            Load 8 bits from a14 into a14, zero-extending to 32 bits.
2BEA  E2 4C 00     s8i a14, a12, 0             Store the low 8 bits of a14 at a12.

standard/src/main.blood  ·  L104   Memory.put(at.wrapping_add(4),(m>>6).wrapping_sub(h)&255)
2BED  4B CA        addi.n a12, a10, 4          Add 4 to a10 and store in a12.
2BEF  B0 B6 41     srli a11, a11, 6            Shift a11 right by 6 bits into a11, filling with zeros.
2BF2  50 BB C0     sub a11, a11, a5            Subtract a5 from a11 into a11.
2BF5  B0 B0 74     extui a11, a11, 0, 8        Extract bits 0 through 7 of a11 into a11 and zero-fill the high bits.
2BF8  B2 4C 00     s8i a11, a12, 0             Store the low 8 bits of a11 at a12.

standard/src/main.blood  ·  L94   if i<10 {
2BFB  86 0A 00     j 0x403828b5                Jump to 0x403828b5.  [target 0x2C29]

standard/src/main.blood  ·  L106   for k in 0..5u32 { Memory.put(at.wrapping_add(k),Memory.byte(input.wrapping_add(k))) }
2BFE  0C 5B        movi.n a11, 5               Set a11 to 5.
2C00  0C 05        movi.n a5, 0                Set a5 to 0.
2C02  B7 B5 0E     bgeu a5, a11, 0x403828a0    Jump to 0x403828a0 if a5 is at least a11 (unsigned).  [target 0x2C14]
2C05  5A CA        add.n a12, a10, a5          Add a10 and a5 into a12.
2C07  5A D2        add.n a13, a2, a5           Add a2 and a5 into a13.
2C09  D2 0D 00     l8ui a13, a13, 0            Load 8 bits from a13 into a13, zero-extending to 32 bits.
2C0C  D2 4C 00     s8i a13, a12, 0             Store the low 8 bits of a13 at a12.
2C0F  1B 55        addi.n a5, a5, 1            Add 1 to a5 and store in a5.
2C11  46 FB FF     j 0x4038288e                Jump to 0x4038288e.  [target 0x2C02]

standard/src/main.blood  ·  L107   w=Memory.byte(input.wrapping_add(1))
2C14  1B 52        addi.n a5, a2, 1            Add 1 to a2 and store in a5.
2C16  52 05 00     l8ui a5, a5, 0              Load 8 bits from a5 into a5, zero-extending to 32 bits.
2C19  8D 05        mov.n a8, a5                Copy a5 to a8.
2C1B  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

standard/src/main.blood  ·  L108   h=Memory.byte(input.wrapping_add(2))
2C1D  2B 52        addi.n a5, a2, 2            Add 2 to a2 and store in a5.
2C1F  52 05 00     l8ui a5, a5, 0              Load 8 bits from a5 into a5, zero-extending to 32 bits.

standard/src/main.blood  ·  L109   r=Memory.byte(input.wrapping_add(5))
2C22  5B B2        addi.n a11, a2, 5           Add 5 to a2 and store in a11.
2C24  D2 0B 00     l8ui a13, a11, 0            Load 8 bits from a11 into a13, zero-extending to 32 bits.

standard/src/main.blood  ·  L110   input=input.wrapping_add(6)
2C27  6B 22        addi.n a2, a2, 6            Add 6 to a2 and store in a2.

standard/src/main.blood  ·  L112   Memory.put(at.wrapping_add(5),offset&255)
2C29  5B BA        addi.n a11, a10, 5          Add 5 to a10 and store in a11.
2C2B  60 C0 74     extui a12, a6, 0, 8         Extract bits 0 through 7 of a6 into a12 and zero-fill the high bits.
2C2E  C2 4B 00     s8i a12, a11, 0             Store the low 8 bits of a12 at a11.

standard/src/main.blood  ·  L113   Memory.put(at.wrapping_add(6),offset>>8)
2C31  6B AA        addi.n a10, a10, 6          Add 6 to a10 and store in a10.
2C33  60 B8 41     srli a11, a6, 8             Shift a6 right by 8 bits into a11, filling with zeros.
2C36  B2 4A 00     s8i a11, a10, 0             Store the low 8 bits of a11 at a10.

standard/src/main.blood  ·  L114   let out=header.wrapping_add(1).wrapping_add(count.wrapping_mul(7)).wrapping_add(offset)
2C39  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
2C3B  1B A8        addi.n a10, a8, 1           Add 1 to a8 and store in a10.
2C3D  0C 7B        movi.n a11, 7               Set a11 to 7.
2C3F  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
2C41  B0 B8 82     mull a11, a8, a11           Keep the low 32 bits of a8 times a11 in a11.
2C44  BA AA        add.n a10, a10, a11         Add a10 and a11 into a10.
2C46  6A AA        add.n a10, a10, a6          Add a10 and a6 into a10.

standard/src/main.blood  ·  L115   stroke(out,w,h,r,ptr)
2C48  B8 01        l32i.n a11, a1, 0           Load 32 bits from the stack at a1 into a11.
2C4A  CD 05        mov.n a12, a5               Copy a5 to a12.
2C4C  ED 07        mov.n a14, a7               Copy a7 to a14.
2C4E  65 AB FF     call8 0x40382390            Call font__stroke using an eight-register window shift.  [target 0x2704]

standard/src/main.blood  ·  L116   ptr=ptr.wrapping_add(1).wrapping_add(Memory.byte(ptr)<<1)
2C51  1B A7        addi.n a10, a7, 1           Add 1 to a7 and store in a10.
2C53  72 07 00     l8ui a7, a7, 0              Load 8 bits from a7 into a7, zero-extending to 32 bits.
2C56  F0 77 11     slli a7, a7, 1              Shift a7 left by 1 bit into a7, filling with zeros.
2C59  7A 7A        add.n a7, a10, a7           Add a10 and a7 into a7.

standard/src/main.blood  ·  L117   offset=offset.wrapping_add(w.wrapping_mul(h).wrapping_add(1)>>1)
2C5B  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
2C5D  50 58 82     mull a5, a8, a5             Keep the low 32 bits of a8 times a5 in a5.
2C60  1B 55        addi.n a5, a5, 1            Add 1 to a5 and store in a5.
2C62  50 51 41     srli a5, a5, 1              Shift a5 right by 1 bit into a5, filling with zeros.
2C65  5A 66        add.n a6, a6, a5            Add a6 and a5 into a6.

standard/src/main.blood  ·  L88   for i in 0..used {
2C67  1B 33        addi.n a3, a3, 1            Add 1 to a3 and store in a3.
2C69  46 C6 FF     j 0x40382812                Jump to 0x40382812.  [target 0x2B86]

standard/src/main.blood  ·  L79   while input < src+199 {
2C6C  86 B2 FF     j 0x403827c6                Jump to 0x403827c6.  [target 0x2B3A]

standard/src/main.blood  ·  L9   priv const OUTPUT:u32 = 47259
2C6F  21 C4 F5     l32r a2, 0x4038000c         Load the 32-bit constant 0x0000b89b into a2.  [constant at 0x0380]

standard/src/main.blood  ·  L71   pub fn inflate_masks(dest:u32,cap:u32,src:u32,size:u32,flags:u32) -> u32 needs { Memory } {
2C72  1D F0        retw.n                      Return to the caller and restore its register window.
```

[Back to the firmware map](../bytes.md)
