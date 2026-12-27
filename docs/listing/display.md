# Watch face

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x1730` through `0x1D8B`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[roundtiles/src/main.blood](../../source/firmware/roundtiles/src/main.blood) · [native/src/layout.blood](../../native/src/layout.blood)

## roundtiles__clock

[roundtiles/src/main.blood · line 16](../../source/firmware/roundtiles/src/main.blood#L16) · 185 instruction bytes · 3 alignment bytes

```text

roundtiles/src/main.blood  ·  L16   priv fn clock(mut label:Label,us:u64) -> u32 {
1730  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
1733  8D 02        mov.n a8, a2                Copy a2 to a8.
1735  2D 04        mov.n a2, a4                Copy a4 to a2.
1737  4D 08        mov.n a4, a8                Copy a8 to a4.

roundtiles/src/main.blood  ·  L17   let top=(us>>16).to_u32()
1739  00 22 11     slli a2, a2, 16             Shift a2 left by 16 bits into a2, filling with zeros.
173C  30 50 F5     extui a5, a3, 16, 16        Extract bits 16 through 31 of a3 into a5 and zero-fill the high bits.
173F  50 22 20     or a2, a2, a5               Set a2 to the bitwise OR of a2 and a5.

roundtiles/src/main.blood  ·  L18   let low=((top%10000)<<16) | (us&65535).to_u32()
1742  51 5A FB     l32r a5, 0x40380138         Load the 32-bit constant 0x00002710 into a5.  [constant at 0x04AC]
1745  50 52 E2     remu a5, a2, a5             Divide unsigned a2 by a5 and put the remainder in a5.
1748  00 55 11     slli a5, a5, 16             Shift a5 left by 16 bits into a5, filling with zeros.
174B  30 30 F4     extui a3, a3, 0, 16         Extract bits 0 through 15 of a3 into a3 and zero-fill the high bits.
174E  30 35 20     or a3, a5, a3               Set a3 to the bitwise OR of a5 and a3.

roundtiles/src/main.blood  ·  L19   let cs=((top/10000)<<16) | (low/10000)
1751  51 56 FB     l32r a5, 0x40380138         Load the 32-bit constant 0x00002710 into a5.  [constant at 0x04AC]
1754  50 22 C2     quou a2, a2, a5             Divide unsigned a2 by a5 and put the quotient in a2.
1757  00 22 11     slli a2, a2, 16             Shift a2 left by 16 bits into a2, filling with zeros.
175A  51 54 FB     l32r a5, 0x40380138         Load the 32-bit constant 0x00002710 into a5.  [constant at 0x04AC]
175D  50 33 C2     quou a3, a3, a5             Divide unsigned a3 by a5 and put the quotient in a3.
1760  30 52 20     or a5, a2, a3               Set a5 to the bitwise OR of a2 and a3.

roundtiles/src/main.blood  ·  L20   let n=if cs>=360000 { 11u32 } else { 8u32 }
1763  21 53 FB     l32r a2, 0x4038013c         Load the 32-bit constant 0x00057e40 into a2.  [constant at 0x04B0]
1766  27 35 04     bltu a5, a2, 0x403813fa     Jump to 0x403813fa if a5 is less than a2 (unsigned).  [target 0x176E]
1769  0C B3        movi.n a3, 11               Set a3 to 11.
176B  46 00 00     j 0x403813fc                Jump to 0x403813fc.  [target 0x1770]
176E  0C 83        movi.n a3, 8                Set a3 to 8.

roundtiles/src/main.blood  ·  L21   let index=n
1770  2D 03        mov.n a2, a3                Copy a3 to a2.

roundtiles/src/main.blood  ·  L23   while index>0 {
1772  0C 06        movi.n a6, 0                Set a6 to 0.
1774  27 B6 6A     bgeu a6, a2, 0x4038146e     Jump to 0x4038146e if a6 is at least a2 (unsigned).  [target 0x17E2]

roundtiles/src/main.blood  ·  L24   let base=if index==n { 100u32 } else if index==2 { 100u32 } else { 60u32 }
1777  37 92 05     bne a2, a3, 0x4038140c      Jump to 0x4038140c if a2 differs from a3.  [target 0x1780]
177A  62 A0 64     movi a6, 100                Set a6 to 100.
177D  06 03 00     j 0x40381419                Jump to 0x40381419.  [target 0x178D]
1780  0C 26        movi.n a6, 2                Set a6 to 2.
1782  67 92 05     bne a2, a6, 0x40381417      Jump to 0x40381417 if a2 differs from a6.  [target 0x178B]
1785  62 A0 64     movi a6, 100                Set a6 to 100.
1788  46 00 00     j 0x40381419                Jump to 0x40381419.  [target 0x178D]
178B  3C C6        movi.n a6, 60               Set a6 to 60.

roundtiles/src/main.blood  ·  L25   let pair=v%base
178D  60 75 E2     remu a7, a5, a6             Divide unsigned a5 by a6 and put the remainder in a7.

roundtiles/src/main.blood  ·  L26   v=v/base
1790  60 55 C2     quou a5, a5, a6             Divide unsigned a5 by a6 and put the quotient in a5.

roundtiles/src/main.blood  ·  L27   index=index.wrapping_sub(2)
1793  22 C2 FE     addi a2, a2, -2             Subtract 2 from a2 and store in a2.

roundtiles/src/main.blood  ·  L28   label.buf[index.to_u64()]=(pair/10).to_u8()
1796  6D 02        mov.n a6, a2                Copy a2 to a6.
1798  0C EA        movi.n a10, 14              Set a10 to 14.
179A  A7 B6 48     bgeu a6, a10, 0x40381472    Jump to 0x40381472 if a6 is at least a10 (unsigned).  [target 0x17E6]
179D  6A 64        add.n a6, a4, a6            Add a4 and a6 into a6.
179F  0C AA        movi.n a10, 10              Set a10 to 10.
17A1  A0 A7 C2     quou a10, a7, a10           Divide unsigned a7 by a10 and put the quotient in a10.
17A4  A0 A0 74     extui a10, a10, 0, 8        Extract bits 0 through 7 of a10 into a10 and zero-fill the high bits.
17A7  A2 46 00     s8i a10, a6, 0              Store the low 8 bits of a10 at a6.

roundtiles/src/main.blood  ·  L29   label.buf[(index+1).to_u64()]=(pair%10).to_u8()
17AA  1B 62        addi.n a6, a2, 1            Add 1 to a2 and store in a6.
17AC  0C EA        movi.n a10, 14              Set a10 to 14.
17AE  A7 B6 34     bgeu a6, a10, 0x40381472    Jump to 0x40381472 if a6 is at least a10 (unsigned).  [target 0x17E6]
17B1  6A 64        add.n a6, a4, a6            Add a4 and a6 into a6.
17B3  0C AA        movi.n a10, 10              Set a10 to 10.
17B5  A0 77 E2     remu a7, a7, a10            Divide unsigned a7 by a10 and put the remainder in a7.
17B8  70 70 74     extui a7, a7, 0, 8          Extract bits 0 through 7 of a7 into a7 and zero-fill the high bits.
17BB  72 46 00     s8i a7, a6, 0               Store the low 8 bits of a7 at a6.

roundtiles/src/main.blood  ·  L30   if index==0 { break }
17BE  56 22 00     bnez a2, 0x40381450         Jump to 0x40381450 if a2 is nonzero.  [target 0x17C4]
17C1  46 07 00     j 0x4038146e                Jump to 0x4038146e.  [target 0x17E2]

roundtiles/src/main.blood  ·  L31   index=index.wrapping_sub(1)
17C4  0B 22        addi.n a2, a2, -1           Subtract 1 from a2 and store in a2.

roundtiles/src/main.blood  ·  L32   label.buf[index.to_u64()]=if index==n-3 { 11u8 } else { 10u8 }
17C6  6D 02        mov.n a6, a2                Copy a2 to a6.
17C8  0C E7        movi.n a7, 14               Set a7 to 14.
17CA  77 B6 18     bgeu a6, a7, 0x40381472     Jump to 0x40381472 if a6 is at least a7 (unsigned).  [target 0x17E6]
17CD  6A 74        add.n a7, a4, a6            Add a4 and a6 into a7.
17CF  62 C3 FD     addi a6, a3, -3             Subtract 3 from a3 and store in a6.
17D2  67 92 04     bne a2, a6, 0x40381466      Jump to 0x40381466 if a2 differs from a6.  [target 0x17DA]
17D5  0C B6        movi.n a6, 11               Set a6 to 11.
17D7  46 00 00     j 0x40381468                Jump to 0x40381468.  [target 0x17DC]
17DA  0C A6        movi.n a6, 10               Set a6 to 10.
17DC  62 47 00     s8i a6, a7, 0               Store the low 8 bits of a6 at a7.

roundtiles/src/main.blood  ·  L23   while index>0 {
17DF  C6 E3 FF     j 0x403813fe                Jump to 0x403813fe.  [target 0x1772]

roundtiles/src/main.blood  ·  L16   priv fn clock(mut label:Label,us:u64) -> u32 {
17E2  2D 03        mov.n a2, a3                Copy a3 to a2.
17E4  1D F0        retw.n                      Return to the caller and restore its register window.
17E6  00 00 00     ill                         Raise an illegal instruction exception on an out-of-bounds index.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
17E9  00           Function alignment          Zero padding for four-byte function alignment.
17EA  00           Function alignment          Zero padding for four-byte function alignment.
17EB  00           Function alignment          Zero padding for four-byte function alignment.
```

## roundtiles__number

[roundtiles/src/main.blood · line 38](../../source/firmware/roundtiles/src/main.blood#L38) · 122 instruction bytes · 2 alignment bytes

```text

roundtiles/src/main.blood  ·  L38   priv fn number(mut label:Label,value:u32,battery:bool) -> u32 {
17EC  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
17EF  5D 03        mov.n a5, a3                Copy a3 to a5.
17F1  6D 04        mov.n a6, a4                Copy a4 to a6.
17F3  4D 02        mov.n a4, a2                Copy a2 to a4.

roundtiles/src/main.blood  ·  L39   let n=0u32
17F5  0C 02        movi.n a2, 0                Set a2 to 0.

roundtiles/src/main.blood  ·  L40   if !battery {
17F7  56 D6 01     bnez a6, 0x403814a4         Jump to 0x403814a4 if a6 is nonzero.  [target 0x1818]

roundtiles/src/main.blood  ·  L41   label.buf[0]=13
17FA  2D 04        mov.n a2, a4                Copy a4 to a2.
17FC  0C D3        movi.n a3, 13               Set a3 to 13.
17FE  32 42 00     s8i a3, a2, 0               Store the low 8 bits of a3 at a2.

roundtiles/src/main.blood  ·  L42   label.buf[1]=14
1801  1B 24        addi.n a2, a4, 1            Add 1 to a4 and store in a2.
1803  0C E3        movi.n a3, 14               Set a3 to 14.
1805  32 42 00     s8i a3, a2, 0               Store the low 8 bits of a3 at a2.

roundtiles/src/main.blood  ·  L43   label.buf[2]=15
1808  2B 24        addi.n a2, a4, 2            Add 2 to a4 and store in a2.
180A  0C F3        movi.n a3, 15               Set a3 to 15.
180C  32 42 00     s8i a3, a2, 0               Store the low 8 bits of a3 at a2.

roundtiles/src/main.blood  ·  L44   label.buf[3]=12
180F  3B 24        addi.n a2, a4, 3            Add 3 to a4 and store in a2.
1811  0C C3        movi.n a3, 12               Set a3 to 12.
1813  32 42 00     s8i a3, a2, 0               Store the low 8 bits of a3 at a2.

roundtiles/src/main.blood  ·  L45   n=4
1816  0C 42        movi.n a2, 4                Set a2 to 4.

roundtiles/src/main.blood  ·  L47   let pow=1u32
1818  0C 13        movi.n a3, 1                Set a3 to 1.

roundtiles/src/main.blood  ·  L48   while value/pow>=10 { pow=pow.wrapping_mul(10) }
181A  30 75 C2     quou a7, a5, a3             Divide unsigned a5 by a3 and put the quotient in a7.
181D  0C AA        movi.n a10, 10              Set a10 to 10.
181F  A7 37 07     bltu a7, a10, 0x403814b6    Jump to 0x403814b6 if a7 is less than a10 (unsigned).  [target 0x182A]
1822  0C A7        movi.n a7, 10               Set a7 to 10.
1824  70 33 82     mull a3, a3, a7             Keep the low 32 bits of a3 times a7 in a3.
1827  C6 FB FF     j 0x403814a6                Jump to 0x403814a6.  [target 0x181A]

roundtiles/src/main.blood  ·  L49   while pow!=0 {
182A  16 03 02     beqz a3, 0x403814da         Jump to 0x403814da if a3 is zero.  [target 0x184E]

roundtiles/src/main.blood  ·  L50   label.buf[n.to_u64()]=(value/pow%10).to_u8()
182D  7D 02        mov.n a7, a2                Copy a2 to a7.
182F  0C EA        movi.n a10, 14              Set a10 to 14.
1831  A7 B7 2E     bgeu a7, a10, 0x403814ef    Jump to 0x403814ef if a7 is at least a10 (unsigned).  [target 0x1863]
1834  7A 74        add.n a7, a4, a7            Add a4 and a7 into a7.
1836  30 A5 C2     quou a10, a5, a3            Divide unsigned a5 by a3 and put the quotient in a10.
1839  0C AB        movi.n a11, 10              Set a11 to 10.
183B  B0 AA E2     remu a10, a10, a11          Divide unsigned a10 by a11 and put the remainder in a10.
183E  A0 A0 74     extui a10, a10, 0, 8        Extract bits 0 through 7 of a10 into a10 and zero-fill the high bits.
1841  A2 47 00     s8i a10, a7, 0              Store the low 8 bits of a10 at a7.

roundtiles/src/main.blood  ·  L51   n+=1
1844  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.

roundtiles/src/main.blood  ·  L52   pow=pow/10
1846  0C A7        movi.n a7, 10               Set a7 to 10.
1848  70 33 C2     quou a3, a3, a7             Divide unsigned a3 by a7 and put the quotient in a3.

roundtiles/src/main.blood  ·  L49   while pow!=0 {
184B  C6 F6 FF     j 0x403814b6                Jump to 0x403814b6.  [target 0x182A]

roundtiles/src/main.blood  ·  L54   if battery { label.buf[n.to_u64()]=10
184E  16 F6 00     beqz a6, 0x403814ed         Jump to 0x403814ed if a6 is zero.  [target 0x1861]
1851  3D 02        mov.n a3, a2                Copy a2 to a3.
1853  0C E5        movi.n a5, 14               Set a5 to 14.
1855  57 B3 0A     bgeu a3, a5, 0x403814ef     Jump to 0x403814ef if a3 is at least a5 (unsigned).  [target 0x1863]
1858  3A 34        add.n a3, a4, a3            Add a4 and a3 into a3.
185A  0C A4        movi.n a4, 10               Set a4 to 10.
185C  42 43 00     s8i a4, a3, 0               Store the low 8 bits of a4 at a3.

roundtiles/src/main.blood  ·  L55   n+=1 }
185F  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.

roundtiles/src/main.blood  ·  L38   priv fn number(mut label:Label,value:u32,battery:bool) -> u32 {
1861  1D F0        retw.n                      Return to the caller and restore its register window.
1863  00 00 00     ill                         Raise an illegal instruction exception on an out-of-bounds index.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1866  00           Function alignment          Zero padding for four-byte function alignment.
1867  00           Function alignment          Zero padding for four-byte function alignment.
```

## dirty_tiles

[roundtiles/src/main.blood · line 60](../../source/firmware/roundtiles/src/main.blood#L60) · 165 instruction bytes · 3 alignment bytes

```text

roundtiles/src/main.blood  ·  L60   pub fn dirty_tiles(previous:Sample,current:Sample) -> u32 {
1868  36 81 00     entry a1, 64                Rotate the register window and reserve 64 stack bytes using a1.
186B  6D 03        mov.n a6, a3                Copy a3 to a6.
186D  3D 02        mov.n a3, a2                Copy a2 to a3.

roundtiles/src/main.blood  ·  L61   let old=Label {}
186F  4D 01        mov.n a4, a1                Copy a1 to a4.
1871  0C 02        movi.n a2, 0                Set a2 to 0.
1873  29 04        s32i.n a2, a4, 0            Store the 32 bits of a2 at a4.
1875  29 14        s32i.n a2, a4, 4            Store the 32 bits of a2 at a4 + 4.
1877  29 24        s32i.n a2, a4, 8            Store the 32 bits of a2 at a4 + 8.
1879  29 34        s32i.n a2, a4, 12           Store the 32 bits of a2 at a4 + 12.

roundtiles/src/main.blood  ·  L62   let new=Label {}
187B  52 C1 10     addi a5, a1, 16             Add 16 to a1 and store in a5.
187E  0C 02        movi.n a2, 0                Set a2 to 0.
1880  29 05        s32i.n a2, a5, 0            Store the 32 bits of a2 at a5.
1882  29 15        s32i.n a2, a5, 4            Store the 32 bits of a2 at a5 + 4.
1884  29 25        s32i.n a2, a5, 8            Store the 32 bits of a2 at a5 + 8.
1886  29 35        s32i.n a2, a5, 12           Store the 32 bits of a2 at a5 + 12.

roundtiles/src/main.blood  ·  L63   let n=clock(mut new,current.total)
1888  B8 06        l32i.n a11, a6, 0           Load 32 bits from a6 into a11.
188A  C8 16        l32i.n a12, a6, 4           Load 32 bits from a6 + 4 into a12.
188C  AD 05        mov.n a10, a5               Copy a5 to a10.
188E  25 EA FF     call8 0x403813bc            Call roundtiles__clock using an eight-register window shift.  [target 0x1730]
1891  2D 0A        mov.n a2, a10               Copy a10 to a2.

roundtiles/src/main.blood  ·  L64   if n!=clock(mut old,previous.total) { return 0x1fffff0 }
1893  B8 03        l32i.n a11, a3, 0           Load 32 bits from a3 into a11.
1895  C8 13        l32i.n a12, a3, 4           Load 32 bits from a3 + 4 into a12.
1897  AD 04        mov.n a10, a4               Copy a4 to a10.
1899  65 E9 FF     call8 0x403813bc            Call roundtiles__clock using an eight-register window shift.  [target 0x1730]
189C  A7 12 04     beq a2, a10, 0x40381530     Jump to 0x40381530 if a2 equals a10.  [target 0x18A4]
189F  21 E1 FA     l32r a2, 0x403800b0         Load the 32-bit constant 0x01fffff0 into a2.  [constant at 0x0424]
18A2  1D F0        retw.n                      Return to the caller and restore its register window.

roundtiles/src/main.blood  ·  L67   let codes:[u8]=if n==11 { "DF I, OQ TV" } else { "dg kn ru" }
18A4  0C B3        movi.n a3, 11               Set a3 to 11.
18A6  37 92 07     bne a2, a3, 0x4038153d      Jump to 0x4038153d if a2 differs from a3.  [target 0x18B1]
18A9  31 02 FB     l32r a3, 0x40380140         Load the 32-bit constant 0x3fc98338 into a3.  [constant at 0x04B4]
18AC  0C B6        movi.n a6, 11               Set a6 to 11.
18AE  06 01 00     j 0x40381542                Jump to 0x40381542.  [target 0x18B6]
18B1  31 01 FB     l32r a3, 0x40380144         Load the 32-bit constant 0x3fc98343 into a3.  [constant at 0x04B8]
18B4  0C 86        movi.n a6, 8                Set a6 to 8.
18B6  AD 03        mov.n a10, a3               Copy a3 to a10.
18B8  BD 06        mov.n a11, a6               Copy a6 to a11.

roundtiles/src/main.blood  ·  L68   let result=0u32
18BA  0C 06        movi.n a6, 0                Set a6 to 0.

roundtiles/src/main.blood  ·  L69   for i in 0..n {
18BC  0C 03        movi.n a3, 0                Set a3 to 0.
18BE  27 B3 44     bgeu a3, a2, 0x40381592     Jump to 0x40381592 if a3 is at least a2 (unsigned).  [target 0x1906]

roundtiles/src/main.blood  ·  L70   if new.buf[i.to_u64()]!=old.buf[i.to_u64()] {
18C1  7D 03        mov.n a7, a3                Copy a3 to a7.
18C3  0C EC        movi.n a12, 14              Set a12 to 14.
18C5  C7 B7 41     bgeu a7, a12, 0x40381596    Jump to 0x40381596 if a7 is at least a12 (unsigned).  [target 0x190A]
18C8  7A 75        add.n a7, a5, a7            Add a5 and a7 into a7.
18CA  C2 07 00     l8ui a12, a7, 0             Load 8 bits from a7 into a12, zero-extending to 32 bits.
18CD  7D 03        mov.n a7, a3                Copy a3 to a7.
18CF  0C ED        movi.n a13, 14              Set a13 to 14.
18D1  D7 B7 35     bgeu a7, a13, 0x40381596    Jump to 0x40381596 if a7 is at least a13 (unsigned).  [target 0x190A]
18D4  7A 74        add.n a7, a4, a7            Add a4 and a7 into a7.
18D6  72 07 00     l8ui a7, a7, 0              Load 8 bits from a7 into a7, zero-extending to 32 bits.
18D9  77 1C 24     beq a12, a7, 0x4038158d     Jump to 0x4038158d if a12 equals a7.  [target 0x1901]

roundtiles/src/main.blood  ·  L71   let v=codes[i.to_u64()].to_u32()
18DC  7D 03        mov.n a7, a3                Copy a3 to a7.
18DE  B7 B7 28     bgeu a7, a11, 0x40381596    Jump to 0x40381596 if a7 is at least a11 (unsigned).  [target 0x190A]
18E1  7A 7A        add.n a7, a10, a7           Add a10 and a7 into a7.
18E3  72 07 00     l8ui a7, a7, 0              Load 8 bits from a7 into a7, zero-extending to 32 bits.

roundtiles/src/main.blood  ·  L72   result=result | (((1u32<<((v>>5)+1))-1)<<(v&31))
18E6  0C 1C        movi.n a12, 1               Set a12 to 1.
18E8  70 D5 41     srli a13, a7, 5             Shift a7 right by 5 bits into a13, filling with zeros.
18EB  1B DD        addi.n a13, a13, 1          Add 1 to a13 and store in a13.
18ED  00 1D 40     ssl a13                     Set the left shift amount from the low five bits of a13.
18F0  00 CC A1     sll a12, a12                Shift a12 left by the prepared shift amount into a12, filling with zeros.
18F3  0B CC        addi.n a12, a12, -1         Subtract 1 from a12 and store in a12.
18F5  70 70 44     extui a7, a7, 0, 5          Extract bits 0 through 4 of a7 into a7 and zero-fill the high bits.
18F8  00 17 40     ssl a7                      Set the left shift amount from the low five bits of a7.
18FB  00 7C A1     sll a7, a12                 Shift a12 left by the prepared shift amount into a7, filling with zeros.
18FE  70 66 20     or a6, a6, a7               Set a6 to the bitwise OR of a6 and a7.

roundtiles/src/main.blood  ·  L69   for i in 0..n {
1901  1B 33        addi.n a3, a3, 1            Add 1 to a3 and store in a3.
1903  C6 ED FF     j 0x4038154a                Jump to 0x4038154a.  [target 0x18BE]

roundtiles/src/main.blood  ·  L60   pub fn dirty_tiles(previous:Sample,current:Sample) -> u32 {
1906  2D 06        mov.n a2, a6                Copy a6 to a2.
1908  1D F0        retw.n                      Return to the caller and restore its register window.
190A  00 00 00     ill                         Raise an illegal instruction exception on an out-of-bounds index.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
190D  00           Function alignment          Zero padding for four-byte function alignment.
190E  00           Function alignment          Zero padding for four-byte function alignment.
190F  00           Function alignment          Zero padding for four-byte function alignment.
```

## roundtiles__literal

[roundtiles/src/main.blood · line 79](../../source/firmware/roundtiles/src/main.blood#L79) · 43 instruction bytes · 1 alignment bytes

```text

roundtiles/src/main.blood  ·  L79   priv fn literal(mut label:Label,code:u32) -> u32 {
1910  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.
1913  5D 02        mov.n a5, a2                Copy a2 to a5.

roundtiles/src/main.blood  ·  L80   let n=0u32
1915  0C 02        movi.n a2, 0                Set a2 to 0.

roundtiles/src/main.blood  ·  L82   while v>0 {
1917  0C 04        movi.n a4, 0                Set a4 to 0.
1919  37 B4 19     bgeu a4, a3, 0x403815c2     Jump to 0x403815c2 if a4 is at least a3 (unsigned).  [target 0x1936]

roundtiles/src/main.blood  ·  L83   label.buf[n.to_u64()]=(v&31).to_u8()
191C  4D 02        mov.n a4, a2                Copy a2 to a4.
191E  0C E6        movi.n a6, 14               Set a6 to 14.
1920  67 B4 14     bgeu a4, a6, 0x403815c4     Jump to 0x403815c4 if a4 is at least a6 (unsigned).  [target 0x1938]
1923  4A 45        add.n a4, a5, a4            Add a5 and a4 into a4.
1925  30 60 44     extui a6, a3, 0, 5          Extract bits 0 through 4 of a3 into a6 and zero-fill the high bits.
1928  60 60 74     extui a6, a6, 0, 8          Extract bits 0 through 7 of a6 into a6 and zero-fill the high bits.
192B  62 44 00     s8i a6, a4, 0               Store the low 8 bits of a6 at a4.

roundtiles/src/main.blood  ·  L84   n+=1
192E  1B 22        addi.n a2, a2, 1            Add 1 to a2 and store in a2.

roundtiles/src/main.blood  ·  L85   v=v>>5
1930  30 35 41     srli a3, a3, 5              Shift a3 right by 5 bits into a3, filling with zeros.

roundtiles/src/main.blood  ·  L82   while v>0 {
1933  06 F8 FF     j 0x403815a3                Jump to 0x403815a3.  [target 0x1917]

roundtiles/src/main.blood  ·  L79   priv fn literal(mut label:Label,code:u32) -> u32 {
1936  1D F0        retw.n                      Return to the caller and restore its register window.
1938  00 00 00     ill                         Raise an illegal instruction exception on an out-of-bounds index.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
193B  00           Function alignment          Zero padding for four-byte function alignment.
```

## roundtiles__text

[roundtiles/src/main.blood · line 91](../../source/firmware/roundtiles/src/main.blood#L91) · 610 instruction bytes · 2 alignment bytes

```text

roundtiles/src/main.blood  ·  L91   priv fn text(mut tile:Tile,fonts:Fonts,geometry:u32,value:Label,n:u32,layout:u32) {
193C  36 41 01     entry a1, 160               Rotate the register window and reserve 160 stack bytes using a1.
193F  29 41        s32i.n a2, a1, 16           Store the 32 bits of a2 at the stack at a1 + 16.
1941  ED 05        mov.n a14, a5               Copy a5 to a14.
1943  FD 06        mov.n a15, a6               Copy a6 to a15.

roundtiles/src/main.blood  ·  L92   let base=geometry & 65535
1945  40 60 F4     extui a6, a4, 0, 16         Extract bits 0 through 15 of a4 into a6 and zero-fill the high bits.

roundtiles/src/main.blood  ·  L93   let origin=geometry>>16
1948  40 20 F5     extui a2, a4, 16, 16        Extract bits 16 through 31 of a4 into a2 and zero-fill the high bits.

roundtiles/src/main.blood  ·  L94   let tone=layout>>19
194B  70 43 C5     extui a4, a7, 19, 13        Extract bits 19 through 31 of a7 into a4 and zero-fill the high bits.
194E  8D 04        mov.n a8, a4                Copy a4 to a8.
1950  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

roundtiles/src/main.blood  ·  L95   let baseline=(layout>>10)&511
1952  70 4A 41     srli a4, a7, 10             Shift a7 right by 10 bits into a4, filling with zeros.
1955  40 40 84     extui a4, a4, 0, 9          Extract bits 0 through 8 of a4 into a4 and zero-fill the high bits.
1958  8D 04        mov.n a8, a4                Copy a4 to a8.
195A  89 51        s32i.n a8, a1, 20           Store the 32 bits of a8 at the stack at a1 + 20.

roundtiles/src/main.blood  ·  L96   let center=layout&1023
195C  70 40 94     extui a4, a7, 0, 10         Extract bits 0 through 9 of a7 into a4 and zero-fill the high bits.
195F  AD 04        mov.n a10, a4               Copy a4 to a10.

roundtiles/src/main.blood  ·  L97   let width=0u32
1961  0C 05        movi.n a5, 0                Set a5 to 0.

roundtiles/src/main.blood  ·  L98   for i in 0..n {
1963  0C 04        movi.n a4, 0                Set a4 to 0.
1965  F7 B4 2C     bgeu a4, a15, 0x40381621    Jump to 0x40381621 if a4 is at least a15 (unsigned).  [target 0x1995]

roundtiles/src/main.blood  ·  L99   let m=base.wrapping_add(value.buf[i.to_u64()].to_u32()*7)
1968  7D 04        mov.n a7, a4                Copy a4 to a7.
196A  0C EB        movi.n a11, 14              Set a11 to 14.
196C  B7 37 02     bltu a7, a11, 0x403815fe    Jump to 0x403815fe if a7 is less than a11 (unsigned).  [target 0x1972]
196F  06 8A 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
1972  7A 7E        add.n a7, a14, a7           Add a14 and a7 into a7.
1974  72 07 00     l8ui a7, a7, 0              Load 8 bits from a7 into a7, zero-extending to 32 bits.
1977  0C 7B        movi.n a11, 7               Set a11 to 7.
1979  B0 77 82     mull a7, a7, a11            Keep the low 32 bits of a7 times a11 in a7.
197C  7A 76        add.n a7, a6, a7            Add a6 and a7 into a7.

roundtiles/src/main.blood  ·  L100   width=width.wrapping_add(fonts.bytes[m.wrapping_add(4).to_u64()].to_u32())
197E  4B 77        addi.n a7, a7, 4            Add 4 to a7 and store in a7.
1980  B1 80 FA     l32r a11, 0x4038000c        Load the 32-bit constant 0x0000b89b into a11.  [constant at 0x0380]
1983  B7 37 02     bltu a7, a11, 0x40381615    Jump to 0x40381615 if a7 is less than a11 (unsigned).  [target 0x1989]
1986  46 84 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
1989  7A 73        add.n a7, a3, a7            Add a3 and a7 into a7.
198B  72 07 00     l8ui a7, a7, 0              Load 8 bits from a7 into a7, zero-extending to 32 bits.
198E  7A 55        add.n a5, a5, a7            Add a5 and a7 into a5.

roundtiles/src/main.blood  ·  L98   for i in 0..n {
1990  1B 44        addi.n a4, a4, 1            Add 1 to a4 and store in a4.
1992  C6 F3 FF     j 0x403815f1                Jump to 0x403815f1.  [target 0x1965]

roundtiles/src/main.blood  ·  L102   let left=center.wrapping_sub(width>>1)
1995  50 41 41     srli a4, a5, 1              Shift a5 right by 1 bit into a4, filling with zeros.
1998  40 7A C0     sub a7, a10, a4             Subtract a4 from a10 into a7.

roundtiles/src/main.blood  ·  L103   let shade=tone
199B  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
199D  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.

roundtiles/src/main.blood  ·  L104   let masks=base.wrapping_add(if base==0 { 78u32 } else { 155u32 })
199F  56 46 00     bnez a6, 0x40381633         Jump to 0x40381633 if a6 is nonzero.  [target 0x19A7]
19A2  4C E4        movi.n a4, 78               Set a4 to 78.
19A4  86 00 00     j 0x40381636                Jump to 0x40381636.  [target 0x19AA]
19A7  42 A0 9B     movi a4, 155                Set a4 to 155.
19AA  4A 46        add.n a4, a6, a4            Add a6 and a4 into a4.
19AC  8D 04        mov.n a8, a4                Copy a4 to a8.
19AE  89 61        s32i.n a8, a1, 24           Store the 32 bits of a8 at the stack at a1 + 24.

roundtiles/src/main.blood  ·  L105   for i in 0..n {
19B0  0C 0A        movi.n a10, 0               Set a10 to 0.
19B2  F7 3A 02     bltu a10, a15, 0x40381644   Jump to 0x40381644 if a10 is less than a15 (unsigned).  [target 0x19B8]
19B5  06 78 00     j 0x40381825                Jump to 0x40381825.  [target 0x1B99]

roundtiles/src/main.blood  ·  L106   let glyph=value.buf[i.to_u64()].to_u32()
19B8  4D 0A        mov.n a4, a10               Copy a10 to a4.
19BA  0C E5        movi.n a5, 14               Set a5 to 14.
19BC  57 34 02     bltu a4, a5, 0x4038164e     Jump to 0x4038164e if a4 is less than a5 (unsigned).  [target 0x19C2]
19BF  06 76 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
19C2  4A 4E        add.n a4, a14, a4           Add a14 and a4 into a4.
19C4  B2 04 00     l8ui a11, a4, 0             Load 8 bits from a4 into a11, zero-extending to 32 bits.

roundtiles/src/main.blood  ·  L107   let m=base.wrapping_add(glyph*7)
19C7  0C 74        movi.n a4, 7                Set a4 to 7.
19C9  40 4B 82     mull a4, a11, a4            Keep the low 32 bits of a11 times a4 in a4.
19CC  4A 46        add.n a4, a6, a4            Add a6 and a4 into a4.

roundtiles/src/main.blood  ·  L108   let start=left
19CE  5D 07        mov.n a5, a7                Copy a7 to a5.

roundtiles/src/main.blood  ·  L109   left=left.wrapping_add(fonts.bytes[m.wrapping_add(4).to_u64()].to_u32())
19D0  4B C4        addi.n a12, a4, 4           Add 4 to a4 and store in a12.
19D2  D1 6B FA     l32r a13, 0x4038000c        Load the 32-bit constant 0x0000b89b into a13.  [constant at 0x0380]
19D5  D7 3C 02     bltu a12, a13, 0x40381667   Jump to 0x40381667 if a12 is less than a13 (unsigned).  [target 0x19DB]
19D8  C6 6F 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
19DB  CA C3        add.n a12, a3, a12          Add a3 and a12 into a12.
19DD  C2 0C 00     l8ui a12, a12, 0            Load 8 bits from a12 into a12, zero-extending to 32 bits.
19E0  CA 77        add.n a7, a7, a12           Add a7 and a12 into a7.

roundtiles/src/main.blood  ·  L110   if glyph==11 && tone==242 { shade=148 }
19E2  0C BC        movi.n a12, 11              Set a12 to 11.
19E4  C7 9B 0C     bne a11, a12, 0x40381680    Jump to 0x40381680 if a11 differs from a12.  [target 0x19F4]
19E7  C2 A0 F2     movi a12, 242               Set a12 to 242.
19EA  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
19EC  C7 98 04     bne a8, a12, 0x40381680     Jump to 0x40381680 if a8 differs from a12.  [target 0x19F4]
19EF  82 A0 94     movi a8, 148                Set a8 to 148.
19F2  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.

roundtiles/src/main.blood  ·  L111   if start>=origin.wrapping_add(16) || left<=origin || glyph==12 { continue }
19F4  C2 C2 10     addi a12, a2, 16            Add 16 to a2 and store in a12.
19F7  C7 B5 07     bgeu a5, a12, 0x4038168e    Jump to 0x4038168e if a5 is at least a12 (unsigned).  [target 0x1A02]
19FA  77 B2 04     bgeu a2, a7, 0x4038168e     Jump to 0x4038168e if a2 is at least a7 (unsigned).  [target 0x1A02]
19FD  0C CC        movi.n a12, 12              Set a12 to 12.
19FF  C7 9B 02     bne a11, a12, 0x40381691    Jump to 0x40381691 if a11 differs from a12.  [target 0x1A05]
1A02  86 63 00     j 0x40381820                Jump to 0x40381820.  [target 0x1B94]

roundtiles/src/main.blood  ·  L112   let w=fonts.bytes[m.wrapping_add(2).to_u64()].to_u32()
1A05  2B B4        addi.n a11, a4, 2           Add 2 to a4 and store in a11.
1A07  C1 5E FA     l32r a12, 0x4038000c        Load the 32-bit constant 0x0000b89b into a12.  [constant at 0x0380]
1A0A  C7 3B 02     bltu a11, a12, 0x4038169c   Jump to 0x4038169c if a11 is less than a12 (unsigned).  [target 0x1A10]
1A0D  86 62 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
1A10  BA B3        add.n a11, a3, a11          Add a3 and a11 into a11.
1A12  B2 0B 00     l8ui a11, a11, 0            Load 8 bits from a11 into a11, zero-extending to 32 bits.
1A15  8D 0B        mov.n a8, a11               Copy a11 to a8.
1A17  89 21        s32i.n a8, a1, 8            Store the 32 bits of a8 at the stack at a1 + 8.

roundtiles/src/main.blood  ·  L113   let h=fonts.bytes[m.wrapping_add(3).to_u64()].to_u32()
1A19  3B B4        addi.n a11, a4, 3           Add 3 to a4 and store in a11.
1A1B  C1 59 FA     l32r a12, 0x4038000c        Load the 32-bit constant 0x0000b89b into a12.  [constant at 0x0380]
1A1E  C7 3B 02     bltu a11, a12, 0x403816b0   Jump to 0x403816b0 if a11 is less than a12 (unsigned).  [target 0x1A24]
1A21  86 5D 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
1A24  BA B3        add.n a11, a3, a11          Add a3 and a11 into a11.
1A26  B2 0B 00     l8ui a11, a11, 0            Load 8 bits from a11 into a11, zero-extending to 32 bits.
1A29  8D 0B        mov.n a8, a11               Copy a11 to a8.
1A2B  89 71        s32i.n a8, a1, 28           Store the 32 bits of a8 at the stack at a1 + 28.

roundtiles/src/main.blood  ·  L114   let top=fonts.bytes[m.wrapping_add(5).to_u64()].to_u32()
1A2D  5B B4        addi.n a11, a4, 5           Add 5 to a4 and store in a11.
1A2F  C1 54 FA     l32r a12, 0x4038000c        Load the 32-bit constant 0x0000b89b into a12.  [constant at 0x0380]
1A32  C7 3B 02     bltu a11, a12, 0x403816c4   Jump to 0x403816c4 if a11 is less than a12 (unsigned).  [target 0x1A38]
1A35  86 58 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
1A38  BA B3        add.n a11, a3, a11          Add a3 and a11 into a11.
1A3A  B2 0B 00     l8ui a11, a11, 0            Load 8 bits from a11 into a11, zero-extending to 32 bits.
1A3D  8D 0B        mov.n a8, a11               Copy a11 to a8.
1A3F  89 81        s32i.n a8, a1, 32           Store the 32 bits of a8 at the stack at a1 + 32.

roundtiles/src/main.blood  ·  L115   let data=masks.wrapping_add(fonts.bytes[m.wrapping_add(6).to_u64()].to_u32()).wrapping_add(fonts.bytes[m.wrapping_add(7).to_u64()].to_u32()<<8)
1A41  6B B4        addi.n a11, a4, 6           Add 6 to a4 and store in a11.
1A43  C1 4F FA     l32r a12, 0x4038000c        Load the 32-bit constant 0x0000b89b into a12.  [constant at 0x0380]
1A46  C7 3B 02     bltu a11, a12, 0x403816d8   Jump to 0x403816d8 if a11 is less than a12 (unsigned).  [target 0x1A4C]
1A49  86 53 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
1A4C  BA B3        add.n a11, a3, a11          Add a3 and a11 into a11.
1A4E  B2 0B 00     l8ui a11, a11, 0            Load 8 bits from a11 into a11, zero-extending to 32 bits.
1A51  88 61        l32i.n a8, a1, 24           Load 32 bits from the stack at a1 + 24 into a8.
1A53  BA B8        add.n a11, a8, a11          Add a8 and a11 into a11.
1A55  7B 44        addi.n a4, a4, 7            Add 7 to a4 and store in a4.
1A57  C1 4A FA     l32r a12, 0x4038000c        Load the 32-bit constant 0x0000b89b into a12.  [constant at 0x0380]
1A5A  C7 34 02     bltu a4, a12, 0x403816ec    Jump to 0x403816ec if a4 is less than a12 (unsigned).  [target 0x1A60]
1A5D  86 4E 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
1A60  4A 43        add.n a4, a3, a4            Add a3 and a4 into a4.
1A62  42 04 00     l8ui a4, a4, 0              Load 8 bits from a4 into a4, zero-extending to 32 bits.
1A65  80 44 11     slli a4, a4, 8              Shift a4 left by 8 bits into a4, filling with zeros.
1A68  4A 4B        add.n a4, a11, a4           Add a11 and a4 into a4.
1A6A  8D 04        mov.n a8, a4                Copy a4 to a8.
1A6C  89 91        s32i.n a8, a1, 36           Store the 32 bits of a8 at the stack at a1 + 36.

roundtiles/src/main.blood  ·  L116   let first=std.num.max(start,origin)
1A6E  0C 0B        movi.n a11, 0               Set a11 to 0.
1A70  27 35 01     bltu a5, a2, 0x40381701     Jump to 0x40381701 if a5 is less than a2 (unsigned).  [target 0x1A75]
1A73  0C 1B        movi.n a11, 1               Set a11 to 1.
1A75  4D 05        mov.n a4, a5                Copy a5 to a4.
1A77  56 1B 00     bnez a11, 0x40381708        Jump to 0x40381708 if a11 is nonzero.  [target 0x1A7C]
1A7A  4D 02        mov.n a4, a2                Copy a2 to a4.
1A7C  CD 04        mov.n a12, a4               Copy a4 to a12.

roundtiles/src/main.blood  ·  L117   let end=std.num.min(start.wrapping_add(w),origin.wrapping_add(16))
1A7E  98 21        l32i.n a9, a1, 8            Load 32 bits from the stack at a1 + 8 into a9.
1A80  9A 45        add.n a4, a5, a9            Add a5 and a9 into a4.
1A82  B2 C2 10     addi a11, a2, 16            Add 16 to a2 and store in a11.
1A85  0C 0D        movi.n a13, 0               Set a13 to 0.
1A87  B7 B4 01     bgeu a4, a11, 0x40381718    Jump to 0x40381718 if a4 is at least a11 (unsigned).  [target 0x1A8C]
1A8A  0C 1D        movi.n a13, 1               Set a13 to 1.
1A8C  56 1D 00     bnez a13, 0x4038171d        Jump to 0x4038171d if a13 is nonzero.  [target 0x1A91]
1A8F  4D 0B        mov.n a4, a11               Copy a11 to a4.
1A91  8D 04        mov.n a8, a4                Copy a4 to a8.
1A93  89 A1        s32i.n a8, a1, 40           Store the 32 bits of a8 at the stack at a1 + 40.

roundtiles/src/main.blood  ·  L118   for x in first..end {
1A95  4D 0C        mov.n a4, a12               Copy a12 to a4.
1A97  98 A1        l32i.n a9, a1, 40           Load 32 bits from the stack at a1 + 40 into a9.
1A99  97 34 02     bltu a4, a9, 0x4038172b     Jump to 0x4038172b if a4 is less than a9 (unsigned).  [target 0x1A9F]
1A9C  06 3D 00     j 0x40381820                Jump to 0x40381820.  [target 0x1B94]

roundtiles/src/main.blood  ·  L119   let row=x.wrapping_sub(origin).wrapping_mul(466)
1A9F  20 B4 C0     sub a11, a4, a2             Subtract a2 from a4 into a11.
1AA2  C2 A1 D2     movi a12, 0x1d2             Set a12 to 466.
1AA5  C0 BB 82     mull a11, a11, a12          Keep the low 32 bits of a11 times a12 in a11.

roundtiles/src/main.blood  ·  L120   let dst=row.wrapping_add(721).wrapping_sub(baseline).wrapping_sub(top)
1AA8  C2 A2 D1     movi a12, 0x2d1             Set a12 to 721.
1AAB  CA BB        add.n a11, a11, a12         Add a11 and a12 into a11.
1AAD  98 51        l32i.n a9, a1, 20           Load 32 bits from the stack at a1 + 20 into a9.
1AAF  90 BB C0     sub a11, a11, a9            Subtract a9 from a11 into a11.
1AB2  98 81        l32i.n a9, a1, 32           Load 32 bits from the stack at a1 + 32 into a9.
1AB4  90 BB C0     sub a11, a11, a9            Subtract a9 from a11 into a11.
1AB7  8D 0B        mov.n a8, a11               Copy a11 to a8.
1AB9  89 B1        s32i.n a8, a1, 44           Store the 32 bits of a8 at the stack at a1 + 44.

roundtiles/src/main.blood  ·  L121   let idx=x.wrapping_sub(start)
1ABB  50 B4 C0     sub a11, a4, a5             Subtract a5 from a4 into a11.

roundtiles/src/main.blood  ·  L122   for y in 0..h {
1ABE  0C 0C        movi.n a12, 0               Set a12 to 0.
1AC0  98 71        l32i.n a9, a1, 28           Load 32 bits from the stack at a1 + 28 into a9.
1AC2  97 3C 02     bltu a12, a9, 0x40381754    Jump to 0x40381754 if a12 is less than a9 (unsigned).  [target 0x1AC8]
1AC5  86 31 00     j 0x4038181b                Jump to 0x4038181b.  [target 0x1B8F]

roundtiles/src/main.blood  ·  L123   let packed=fonts.bytes[data.wrapping_add(idx>>1).to_u64()].to_u32()
1AC8  B0 D1 41     srli a13, a11, 1            Shift a11 right by 1 bit into a13, filling with zeros.
1ACB  88 91        l32i.n a8, a1, 36           Load 32 bits from the stack at a1 + 36 into a8.
1ACD  DA D8        add.n a13, a8, a13          Add a8 and a13 into a13.
1ACF  81 2C FA     l32r a8, 0x4038000c         Load the 32-bit constant 0x0000b89b into a8.  [constant at 0x0380]
1AD2  89 C1        s32i.n a8, a1, 48           Store the 32 bits of a8 at the stack at a1 + 48.
1AD4  98 C1        l32i.n a9, a1, 48           Load 32 bits from the stack at a1 + 48 into a9.
1AD6  97 3D 02     bltu a13, a9, 0x40381768    Jump to 0x40381768 if a13 is less than a9 (unsigned).  [target 0x1ADC]
1AD9  86 2F 00     j 0x40381827                Jump to 0x40381827.  [target 0x1B9B]
1ADC  DA D3        add.n a13, a3, a13          Add a3 and a13 into a13.
1ADE  D2 0D 00     l8ui a13, a13, 0            Load 8 bits from a13 into a13, zero-extending to 32 bits.

roundtiles/src/main.blood  ·  L124   let alpha=if idx&1==0 { packed>>4 } else { packed&15 }
1AE1  B0 80 04     extui a8, a11, 0, 1         Extract bit 0 of a11 into a8 and zero-fill the high bits.
1AE4  89 E1        s32i.n a8, a1, 56           Store the 32 bits of a8 at the stack at a1 + 56.
1AE6  88 E1        l32i.n a8, a1, 56           Load 32 bits from the stack at a1 + 56 into a8.
1AE8  56 58 00     bnez a8, 0x4038177d         Jump to 0x4038177d if a8 is nonzero.  [target 0x1AF1]
1AEB  D0 D4 41     srli a13, a13, 4            Shift a13 right by 4 bits into a13, filling with zeros.
1AEE  86 00 00     j 0x40381780                Jump to 0x40381780.  [target 0x1AF4]
1AF1  D0 D0 34     extui a13, a13, 0, 4        Extract bits 0 through 3 of a13 into a13 and zero-fill the high bits.

roundtiles/src/main.blood  ·  L125   let l=shade.wrapping_mul(alpha)/15
1AF4  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
1AF6  D0 D8 82     mull a13, a8, a13           Keep the low 32 bits of a8 times a13 in a13.
1AF9  0C F8        movi.n a8, 15               Set a8 to 15.
1AFB  82 61 10     s32i a8, a1, 64             Store the 32 bits of a8 at the stack at a1 + 64.
1AFE  92 21 10     l32i a9, a1, 64             Load 32 bits from the stack at a1 + 64 into a9.
1B01  90 DD C2     quou a13, a13, a9           Divide unsigned a13 by a9 and put the quotient in a13.

roundtiles/src/main.blood  ·  L126   let rgb=((l>>3)<<11) | ((l>>2)<<5) | (l>>3)
1B04  D0 83 41     srli a8, a13, 3             Shift a13 right by 3 bits into a8, filling with zeros.
1B07  82 61 11     s32i a8, a1, 68             Store the 32 bits of a8 at the stack at a1 + 68.
1B0A  82 21 11     l32i a8, a1, 68             Load 32 bits from the stack at a1 + 68 into a8.
1B0D  50 88 11     slli a8, a8, 11             Shift a8 left by 11 bits into a8, filling with zeros.
1B10  82 61 12     s32i a8, a1, 72             Store the 32 bits of a8 at the stack at a1 + 72.
1B13  D0 82 41     srli a8, a13, 2             Shift a13 right by 2 bits into a8, filling with zeros.
1B16  82 61 13     s32i a8, a1, 76             Store the 32 bits of a8 at the stack at a1 + 76.
1B19  82 21 13     l32i a8, a1, 76             Load 32 bits from the stack at a1 + 76 into a8.
1B1C  B0 88 11     slli a8, a8, 5              Shift a8 left by 5 bits into a8, filling with zeros.
1B1F  82 61 14     s32i a8, a1, 80             Store the 32 bits of a8 at the stack at a1 + 80.
1B22  82 21 12     l32i a8, a1, 72             Load 32 bits from the stack at a1 + 72 into a8.
1B25  92 21 14     l32i a9, a1, 80             Load 32 bits from the stack at a1 + 80 into a9.
1B28  90 88 20     or a8, a8, a9               Set a8 to the bitwise OR of a8 and a9.
1B2B  82 61 15     s32i a8, a1, 84             Store the 32 bits of a8 at the stack at a1 + 84.
1B2E  D0 D3 41     srli a13, a13, 3            Shift a13 right by 3 bits into a13, filling with zeros.
1B31  82 21 15     l32i a8, a1, 84             Load 32 bits from the stack at a1 + 84 into a8.
1B34  D0 D8 20     or a13, a8, a13             Set a13 to the bitwise OR of a8 and a13.
1B37  8D 0D        mov.n a8, a13               Copy a13 to a8.
1B39  89 31        s32i.n a8, a1, 12           Store the 32 bits of a8 at the stack at a1 + 12.

roundtiles/src/main.blood  ·  L127   tile.words[dst.wrapping_sub(y).to_u64()]=((rgb>>8)|((rgb&255)<<8)).to_u16()
1B3B  88 B1        l32i.n a8, a1, 44           Load 32 bits from the stack at a1 + 44 into a8.
1B3D  C0 D8 C0     sub a13, a8, a12            Subtract a12 from a8 into a13.
1B40  81 36 FA     l32r a8, 0x403800a4         Load the 32-bit constant 0x00001d20 into a8.  [constant at 0x0418]
1B43  82 61 16     s32i a8, a1, 88             Store the 32 bits of a8 at the stack at a1 + 88.
1B46  92 21 16     l32i a9, a1, 88             Load 32 bits from the stack at a1 + 88 into a9.
1B49  97 BD 4E     bgeu a13, a9, 0x40381827    Jump to 0x40381827 if a13 is at least a9 (unsigned).  [target 0x1B9B]
1B4C  DA DD        add.n a13, a13, a13         Add a13 and a13 into a13.
1B4E  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
1B50  DA D8        add.n a13, a8, a13          Add a8 and a13 into a13.
1B52  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
1B54  80 88 41     srli a8, a8, 8              Shift a8 right by 8 bits into a8, filling with zeros.
1B57  82 61 18     s32i a8, a1, 96             Store the 32 bits of a8 at the stack at a1 + 96.
1B5A  88 31        l32i.n a8, a1, 12           Load 32 bits from the stack at a1 + 12 into a8.
1B5C  80 80 74     extui a8, a8, 0, 8          Extract bits 0 through 7 of a8 into a8 and zero-fill the high bits.
1B5F  82 61 19     s32i a8, a1, 100            Store the 32 bits of a8 at the stack at a1 + 100.
1B62  82 21 19     l32i a8, a1, 100            Load 32 bits from the stack at a1 + 100 into a8.
1B65  80 88 11     slli a8, a8, 8              Shift a8 left by 8 bits into a8, filling with zeros.
1B68  82 61 1A     s32i a8, a1, 104            Store the 32 bits of a8 at the stack at a1 + 104.
1B6B  82 21 18     l32i a8, a1, 96             Load 32 bits from the stack at a1 + 96 into a8.
1B6E  92 21 1A     l32i a9, a1, 104            Load 32 bits from the stack at a1 + 104 into a9.
1B71  90 88 20     or a8, a8, a9               Set a8 to the bitwise OR of a8 and a9.
1B74  82 61 1B     s32i a8, a1, 108            Store the 32 bits of a8 at the stack at a1 + 108.
1B77  82 21 1B     l32i a8, a1, 108            Load 32 bits from the stack at a1 + 108 into a8.
1B7A  80 80 F4     extui a8, a8, 0, 16         Extract bits 0 through 15 of a8 into a8 and zero-fill the high bits.
1B7D  82 61 1C     s32i a8, a1, 112            Store the 32 bits of a8 at the stack at a1 + 112.
1B80  92 21 1C     l32i a9, a1, 112            Load 32 bits from the stack at a1 + 112 into a9.
1B83  92 5D 00     s16i a9, a13, 0             Store the low 16 bits of a9 at a13.

roundtiles/src/main.blood  ·  L128   idx=idx.wrapping_add(w)
1B86  98 21        l32i.n a9, a1, 8            Load 32 bits from the stack at a1 + 8 into a9.
1B88  9A BB        add.n a11, a11, a9          Add a11 and a9 into a11.

roundtiles/src/main.blood  ·  L122   for y in 0..h {
1B8A  1B CC        addi.n a12, a12, 1          Add 1 to a12 and store in a12.
1B8C  06 CC FF     j 0x4038174c                Jump to 0x4038174c.  [target 0x1AC0]

roundtiles/src/main.blood  ·  L118   for x in first..end {
1B8F  1B 44        addi.n a4, a4, 1            Add 1 to a4 and store in a4.
1B91  86 C0 FF     j 0x40381723                Jump to 0x40381723.  [target 0x1A97]

roundtiles/src/main.blood  ·  L105   for i in 0..n {
1B94  1B AA        addi.n a10, a10, 1          Add 1 to a10 and store in a10.
1B96  06 86 FF     j 0x4038163e                Jump to 0x4038163e.  [target 0x19B2]

roundtiles/src/main.blood  ·  L91   priv fn text(mut tile:Tile,fonts:Fonts,geometry:u32,value:Label,n:u32,layout:u32) {
1B99  1D F0        retw.n                      Return to the caller and restore its register window.
1B9B  00 00 00     ill                         Raise an illegal instruction exception on an out-of-bounds index.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1B9E  00           Function alignment          Zero padding for four-byte function alignment.
1B9F  00           Function alignment          Zero padding for four-byte function alignment.
```

## paint_window

[roundtiles/src/main.blood · line 135](../../source/firmware/roundtiles/src/main.blood#L135) · 490 instruction bytes · 2 alignment bytes

```text

roundtiles/src/main.blood  ·  L135   pub fn paint_window(rows:Rows,mut tile:Tile,fonts:Fonts,sample:Sample,battery:i32) {
1BA0  36 81 00     entry a1, 64                Rotate the register window and reserve 64 stack bytes using a1.
1BA3  AD 02        mov.n a10, a2               Copy a2 to a10.
1BA5  BD 06        mov.n a11, a6               Copy a6 to a11.
1BA7  6D 04        mov.n a6, a4                Copy a4 to a6.
1BA9  4D 03        mov.n a4, a3                Copy a3 to a4.

roundtiles/src/main.blood  ·  L136   for block in 0..3728u32 {
1BAB  C1 44 FA     l32r a12, 0x40380148        Load the 32-bit constant 0x00000e90 into a12.  [constant at 0x04BC]
1BAE  0C 03        movi.n a3, 0                Set a3 to 0.
1BB0  C7 B3 3A     bgeu a3, a12, 0x4038187a    Jump to 0x4038187a if a3 is at least a12 (unsigned).  [target 0x1BEE]

roundtiles/src/main.blood  ·  L137   let offset=(block<<1).to_u64()
1BB3  F0 23 11     slli a2, a3, 1              Shift a3 left by 1 bit into a2, filling with zeros.

roundtiles/src/main.blood  ·  L138   tile.words[offset]=0
1BB6  71 18 FA     l32r a7, 0x403800a4         Load the 32-bit constant 0x00001d20 into a7.  [constant at 0x0418]
1BB9  77 32 02     bltu a2, a7, 0x4038184b     Jump to 0x4038184b if a2 is less than a7 (unsigned).  [target 0x1BBF]
1BBC  C6 71 00     j 0x40381a13                Jump to 0x40381a13.  [target 0x1D87]
1BBF  2A 72        add.n a7, a2, a2            Add a2 and a2 into a7.
1BC1  7A 74        add.n a7, a4, a7            Add a4 and a7 into a7.
1BC3  0C 0D        movi.n a13, 0               Set a13 to 0.
1BC5  D2 57 00     s16i a13, a7, 0             Store the low 16 bits of a13 at a7.

roundtiles/src/main.blood  ·  L139   tile.words[offset+1]=0
1BC8  1B 72        addi.n a7, a2, 1            Add 1 to a2 and store in a7.
1BCA  27 37 04     bltu a7, a2, 0x4038185e     Jump to 0x4038185e if a7 is less than a2 (unsigned).  [target 0x1BD2]
1BCD  0C 02        movi.n a2, 0                Set a2 to 0.
1BCF  46 00 00     j 0x40381860                Jump to 0x40381860.  [target 0x1BD4]
1BD2  0C 12        movi.n a2, 1                Set a2 to 1.
1BD4  D1 11 FA     l32r a13, 0x403800a4        Load the 32-bit constant 0x00001d20 into a13.  [constant at 0x0418]
1BD7  56 C2 1A     bnez a2, 0x40381a13         Jump to 0x40381a13 if a2 is nonzero.  [target 0x1D87]
1BDA  D7 37 02     bltu a7, a13, 0x4038186c    Jump to 0x4038186c if a7 is less than a13 (unsigned).  [target 0x1BE0]
1BDD  86 69 00     j 0x40381a13                Jump to 0x40381a13.  [target 0x1D87]
1BE0  7A 27        add.n a2, a7, a7            Add a7 and a7 into a2.
1BE2  2A 24        add.n a2, a4, a2            Add a4 and a2 into a2.
1BE4  0C 07        movi.n a7, 0                Set a7 to 0.
1BE6  72 52 00     s16i a7, a2, 0              Store the low 16 bits of a7 at a2.

roundtiles/src/main.blood  ·  L136   for block in 0..3728u32 {
1BE9  1B 33        addi.n a3, a3, 1            Add 1 to a3 and store in a3.
1BEB  46 F0 FF     j 0x4038183c                Jump to 0x4038183c.  [target 0x1BB0]

roundtiles/src/main.blood  ·  L141   if rows.window>=30 { return }
1BEE  21 34 FA     l32r a2, 0x4038014c         Load the 32-bit constant 0x00000800 into a2.  [constant at 0x04C0]
1BF1  2A 2A        add.n a2, a10, a2           Add a10 and a2 into a2.
1BF3  28 02        l32i.n a2, a2, 0            Load 32 bits from a2 into a2.
1BF5  1C E3        movi.n a3, 30               Set a3 to 30.
1BF7  37 32 01     bltu a2, a3, 0x40381888     Jump to 0x40381888 if a2 is less than a3 (unsigned).  [target 0x1BFC]
1BFA  1D F0        retw.n                      Return to the caller and restore its register window.

roundtiles/src/main.blood  ·  L142   let origin=rows.window<<4
1BFC  21 31 FA     l32r a2, 0x4038014c         Load the 32-bit constant 0x00000800 into a2.  [constant at 0x04C0]
1BFF  2A 2A        add.n a2, a10, a2           Add a10 and a2 into a2.
1C01  28 02        l32i.n a2, a2, 0            Load 32 bits from a2 into a2.
1C03  C0 32 11     slli a3, a2, 4              Shift a2 left by 4 bits into a3, filling with zeros.

roundtiles/src/main.blood  ·  L143   let window=origin<<16
1C06  00 73 11     slli a7, a3, 16             Shift a3 left by 16 bits into a7, filling with zeros.

roundtiles/src/main.blood  ·  L144   let label=Label {}
1C09  2D 01        mov.n a2, a1                Copy a1 to a2.
1C0B  0C 0A        movi.n a10, 0               Set a10 to 0.
1C0D  A9 02        s32i.n a10, a2, 0           Store the 32 bits of a10 at a2.
1C0F  A9 12        s32i.n a10, a2, 4           Store the 32 bits of a10 at a2 + 4.
1C11  A9 22        s32i.n a10, a2, 8           Store the 32 bits of a10 at a2 + 8.
1C13  A9 32        s32i.n a10, a2, 12          Store the 32 bits of a10 at a2 + 12.

roundtiles/src/main.blood  ·  L145   if battery>=0 {
1C15  0C 0A        movi.n a10, 0               Set a10 to 0.
1C17  A7 2B 24     blt a11, a10, 0x403818cb    Jump to 0x403818cb if a11 is less than a10 (signed).  [target 0x1C3F]

roundtiles/src/main.blood  ·  L146   if origin>=144 && origin<=320 {
1C1A  52 A0 90     movi a5, 144                Set a5 to 144.
1C1D  57 33 1C     bltu a3, a5, 0x403818c9     Jump to 0x403818c9 if a3 is less than a5 (unsigned).  [target 0x1C3D]
1C20  52 A1 40     movi a5, 0x140              Set a5 to 320.
1C23  37 35 16     bltu a5, a3, 0x403818c9     Jump to 0x403818c9 if a5 is less than a3 (unsigned).  [target 0x1C3D]

roundtiles/src/main.blood  ·  L147   let n=number(mut label,battery.to_u32(),true)
1C26  0C 1C        movi.n a12, 1               Set a12 to 1.
1C28  AD 02        mov.n a10, a2               Copy a2 to a10.
1C2A  25 BC FF     call8 0x40381478            Call roundtiles__number using an eight-register window shift.  [target 0x17EC]

roundtiles/src/main.blood  ·  L148   text(mut tile,fonts,window,label,n,(58u32<<19)|(244u32<<10)|233)
1C2D  F1 25 FA     l32r a15, 0x40380150        Load the 32-bit constant 0x01d3d0e9 into a15.  [constant at 0x04C4]
1C30  BD 06        mov.n a11, a6               Copy a6 to a11.
1C32  CD 07        mov.n a12, a7               Copy a7 to a12.
1C34  DD 02        mov.n a13, a2               Copy a2 to a13.
1C36  ED 0A        mov.n a14, a10              Copy a10 to a14.
1C38  AD 04        mov.n a10, a4               Copy a4 to a10.
1C3A  25 D0 FF     call8 0x403815c8            Call roundtiles__text using an eight-register window shift.  [target 0x193C]

roundtiles/src/main.blood  ·  L150   return
1C3D  1D F0        retw.n                      Return to the caller and restore its register window.

roundtiles/src/main.blood  ·  L152   let n=clock(mut label,sample.total)
1C3F  B8 05        l32i.n a11, a5, 0           Load 32 bits from a5 into a11.
1C41  C8 15        l32i.n a12, a5, 4           Load 32 bits from a5 + 4 into a12.
1C43  AD 02        mov.n a10, a2               Copy a2 to a10.
1C45  A5 AE FF     call8 0x403813bc            Call roundtiles__clock using an eight-register window shift.  [target 0x1730]
1C48  ED 0A        mov.n a14, a10              Copy a10 to a14.

roundtiles/src/main.blood  ·  L153   let compact=n==11
1C4A  0C BA        movi.n a10, 11              Set a10 to 11.
1C4C  A7 1E 04     beq a14, a10, 0x403818e0    Jump to 0x403818e0 if a14 equals a10.  [target 0x1C54]
1C4F  0C 0A        movi.n a10, 0               Set a10 to 0.
1C51  46 00 00     j 0x403818e2                Jump to 0x403818e2.  [target 0x1C56]
1C54  0C 1A        movi.n a10, 1               Set a10 to 1.

roundtiles/src/main.blood  ·  L154   text(mut tile,fonts,window|(if compact { 2676u32 } else { 17747u32 }),label,n,(242u32<<19)|(if compact { 253u32<<10 } else { 262u32<<10 })|233)
1C56  16 5A 00     beqz a10, 0x403818eb        Jump to 0x403818eb if a10 is zero.  [target 0x1C5F]
1C59  B1 1B FA     l32r a11, 0x40380154        Load the 32-bit constant 0x00000a74 into a11.  [constant at 0x04C8]
1C5C  86 00 00     j 0x403818ee                Jump to 0x403818ee.  [target 0x1C62]
1C5F  B1 1B FA     l32r a11, 0x40380158        Load the 32-bit constant 0x00004553 into a11.  [constant at 0x04CC]
1C62  B0 C7 20     or a12, a7, a11             Set a12 to the bitwise OR of a7 and a11.
1C65  B1 1A FA     l32r a11, 0x4038015c        Load the 32-bit constant 0x07900000 into a11.  [constant at 0x04D0]
1C68  16 5A 00     beqz a10, 0x403818fd        Jump to 0x403818fd if a10 is zero.  [target 0x1C71]
1C6B  A1 1A FA     l32r a10, 0x40380160        Load the 32-bit constant 0x0003f400 into a10.  [constant at 0x04D4]
1C6E  86 00 00     j 0x40381900                Jump to 0x40381900.  [target 0x1C74]
1C71  A1 19 FA     l32r a10, 0x40380164        Load the 32-bit constant 0x00041800 into a10.  [constant at 0x04D8]
1C74  A0 AB 20     or a10, a11, a10            Set a10 to the bitwise OR of a11 and a10.
1C77  B2 A0 E9     movi a11, 233               Set a11 to 233.
1C7A  B0 FA 20     or a15, a10, a11            Set a15 to the bitwise OR of a10 and a11.
1C7D  AD 04        mov.n a10, a4               Copy a4 to a10.
1C7F  BD 06        mov.n a11, a6               Copy a6 to a11.
1C81  DD 02        mov.n a13, a2               Copy a2 to a13.
1C83  A5 CB FF     call8 0x403815c8            Call roundtiles__text using an eight-register window shift.  [target 0x193C]

roundtiles/src/main.blood  ·  L155   let running=sample.flags&1!=0
1C86  A8 55        l32i.n a10, a5, 20          Load 32 bits from a5 + 20 into a10.
1C88  A0 A0 04     extui a10, a10, 0, 1        Extract bit 0 of a10 into a10 and zero-fill the high bits.
1C8B  56 4A 00     bnez a10, 0x4038191f        Jump to 0x4038191f if a10 is nonzero.  [target 0x1C93]
1C8E  0C 0A        movi.n a10, 0               Set a10 to 0.
1C90  46 00 00     j 0x40381921                Jump to 0x40381921.  [target 0x1C95]
1C93  0C 1A        movi.n a10, 1               Set a10 to 1.
1C95  8D 0A        mov.n a8, a10               Copy a10 to a8.
1C97  89 41        s32i.n a8, a1, 16           Store the 32 bits of a8 at the stack at a1 + 16.

roundtiles/src/main.blood  ·  L156   let zero=sample.total==0
1C99  A8 05        l32i.n a10, a5, 0           Load 32 bits from a5 into a10.
1C9B  B8 15        l32i.n a11, a5, 4           Load 32 bits from a5 + 4 into a11.
1C9D  B0 AA 20     or a10, a10, a11            Set a10 to the bitwise OR of a10 and a11.
1CA0  16 4A 00     beqz a10, 0x40381934        Jump to 0x40381934 if a10 is zero.  [target 0x1CA8]
1CA3  0C 0A        movi.n a10, 0               Set a10 to 0.
1CA5  46 00 00     j 0x40381936                Jump to 0x40381936.  [target 0x1CAA]
1CA8  0C 1A        movi.n a10, 1               Set a10 to 1.
1CAA  8D 0A        mov.n a8, a10               Copy a10 to a8.
1CAC  89 51        s32i.n a8, a1, 20           Store the 32 bits of a8 at the stack at a1 + 20.

roundtiles/src/main.blood  ·  L157   if origin>=80 && origin<224 {
1CAE  5C 0A        movi.n a10, 80              Set a10 to 80.
1CB0  A7 33 39     bltu a3, a10, 0x40381979    Jump to 0x40381979 if a3 is less than a10 (unsigned).  [target 0x1CED]
1CB3  A2 A0 E0     movi a10, 224               Set a10 to 224.
1CB6  A7 B3 33     bgeu a3, a10, 0x40381979    Jump to 0x40381979 if a3 is at least a10 (unsigned).  [target 0x1CED]

roundtiles/src/main.blood  ·  L159   let action=if running { 0x11951cfu32 } else if zero { 0x1383a72u32 } else { 0x235a4a30u32 }
1CB9  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
1CBB  16 58 00     beqz a8, 0x40381950         Jump to 0x40381950 if a8 is zero.  [target 0x1CC4]
1CBE  A1 07 FA     l32r a10, 0x40380168        Load the 32-bit constant 0x011951cf into a10.  [constant at 0x04DC]
1CC1  46 03 00     j 0x4038195e                Jump to 0x4038195e.  [target 0x1CD2]
1CC4  88 51        l32i.n a8, a1, 20           Load 32 bits from the stack at a1 + 20 into a8.
1CC6  16 58 00     beqz a8, 0x4038195b         Jump to 0x4038195b if a8 is zero.  [target 0x1CCF]
1CC9  A1 05 FA     l32r a10, 0x4038016c        Load the 32-bit constant 0x01383a72 into a10.  [constant at 0x04E0]
1CCC  86 00 00     j 0x4038195e                Jump to 0x4038195e.  [target 0x1CD2]
1CCF  A1 05 FA     l32r a10, 0x40380170        Load the 32-bit constant 0x235a4a30 into a10.  [constant at 0x04E4]

roundtiles/src/main.blood  ·  L160   let k=literal(mut label,action)
1CD2  BD 0A        mov.n a11, a10              Copy a10 to a11.
1CD4  AD 02        mov.n a10, a2               Copy a2 to a10.
1CD6  A5 C3 FF     call8 0x4038159c            Call roundtiles__literal using an eight-register window shift.  [target 0x1910]

roundtiles/src/main.blood  ·  L161   text(mut tile,fonts,window|16458,label,k,(108u32<<19)|(118u32<<10)|155)
1CD9  B1 03 FA     l32r a11, 0x40380174        Load the 32-bit constant 0x0000404a into a11.  [constant at 0x04E8]
1CDC  B0 C7 20     or a12, a7, a11             Set a12 to the bitwise OR of a7 and a11.
1CDF  F1 03 FA     l32r a15, 0x40380178        Load the 32-bit constant 0x0361d89b into a15.  [constant at 0x04EC]
1CE2  BD 06        mov.n a11, a6               Copy a6 to a11.
1CE4  DD 02        mov.n a13, a2               Copy a2 to a13.
1CE6  ED 0A        mov.n a14, a10              Copy a10 to a14.
1CE8  AD 04        mov.n a10, a4               Copy a4 to a10.
1CEA  25 C5 FF     call8 0x403815c8            Call roundtiles__text using an eight-register window shift.  [target 0x193C]

roundtiles/src/main.blood  ·  L163   if origin>=224 && origin<384 {
1CED  A2 A0 E0     movi a10, 224               Set a10 to 224.
1CF0  A7 33 47     bltu a3, a10, 0x403819c7    Jump to 0x403819c7 if a3 is less than a10 (unsigned).  [target 0x1D3B]
1CF3  A2 A1 80     movi a10, 0x180             Set a10 to 384.
1CF6  A7 B3 41     bgeu a3, a10, 0x403819c7    Jump to 0x403819c7 if a3 is at least a10 (unsigned).  [target 0x1D3B]

roundtiles/src/main.blood  ·  L165   let secondary=if running { 0x3dcdu32 } else { 0x138ca30u32 }
1CF9  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
1CFB  16 58 00     beqz a8, 0x40381990         Jump to 0x40381990 if a8 is zero.  [target 0x1D04]
1CFE  A1 FC F9     l32r a10, 0x4038017c        Load the 32-bit constant 0x00003dcd into a10.  [constant at 0x04F0]
1D01  86 00 00     j 0x40381993                Jump to 0x40381993.  [target 0x1D07]
1D04  A1 FC F9     l32r a10, 0x40380180        Load the 32-bit constant 0x0138ca30 into a10.  [constant at 0x04F4]

roundtiles/src/main.blood  ·  L166   let k=literal(mut label,secondary)
1D07  BD 0A        mov.n a11, a10              Copy a10 to a11.
1D09  AD 02        mov.n a10, a2               Copy a2 to a10.
1D0B  65 C0 FF     call8 0x4038159c            Call roundtiles__literal using an eight-register window shift.  [target 0x1910]
1D0E  ED 0A        mov.n a14, a10              Copy a10 to a14.

roundtiles/src/main.blood  ·  L167   text(mut tile,fonts,window|16458,label,k,((if zero { 58u32 } else { 108u32 })<<19)|(118u32<<10)|311)
1D10  A1 F6 F9     l32r a10, 0x40380174        Load the 32-bit constant 0x0000404a into a10.  [constant at 0x04E8]
1D13  A0 C7 20     or a12, a7, a10             Set a12 to the bitwise OR of a7 and a10.
1D16  88 51        l32i.n a8, a1, 20           Load 32 bits from the stack at a1 + 20 into a8.
1D18  16 48 00     beqz a8, 0x403819ac         Jump to 0x403819ac if a8 is zero.  [target 0x1D20]
1D1B  3C AA        movi.n a10, 58              Set a10 to 58.
1D1D  86 00 00     j 0x403819af                Jump to 0x403819af.  [target 0x1D23]
1D20  A2 A0 6C     movi a10, 108               Set a10 to 108.
1D23  D0 AA 01     slli a10, a10, 19           Shift a10 left by 19 bits into a10, filling with zeros.
1D26  B1 F4 F9     l32r a11, 0x40380184        Load the 32-bit constant 0x0001d800 into a11.  [constant at 0x04F8]
1D29  B0 AA 20     or a10, a10, a11            Set a10 to the bitwise OR of a10 and a11.
1D2C  B2 A1 37     movi a11, 0x137             Set a11 to 311.
1D2F  B0 FA 20     or a15, a10, a11            Set a15 to the bitwise OR of a10 and a11.
1D32  AD 04        mov.n a10, a4               Copy a4 to a10.
1D34  BD 06        mov.n a11, a6               Copy a6 to a11.
1D36  DD 02        mov.n a13, a2               Copy a2 to a13.
1D38  25 C0 FF     call8 0x403815c8            Call roundtiles__text using an eight-register window shift.  [target 0x193C]

roundtiles/src/main.blood  ·  L169   if sample.laps!=0 && origin>=64 && origin<400 {
1D3B  A8 45        l32i.n a10, a5, 16          Load 32 bits from a5 + 16 into a10.
1D3D  16 4A 04     beqz a10, 0x40381a11        Jump to 0x40381a11 if a10 is zero.  [target 0x1D85]
1D40  4C 0A        movi.n a10, 64              Set a10 to 64.
1D42  A7 33 3F     bltu a3, a10, 0x40381a11    Jump to 0x40381a11 if a3 is less than a10 (unsigned).  [target 0x1D85]
1D45  A2 A1 90     movi a10, 0x190             Set a10 to 400.
1D48  A7 B3 39     bgeu a3, a10, 0x40381a11    Jump to 0x40381a11 if a3 is at least a10 (unsigned).  [target 0x1D85]

roundtiles/src/main.blood  ·  L170   let count=number(mut label,sample.laps,false)
1D4B  B8 45        l32i.n a11, a5, 16          Load 32 bits from a5 + 16 into a11.
1D4D  0C 0C        movi.n a12, 0               Set a12 to 0.
1D4F  AD 02        mov.n a10, a2               Copy a2 to a10.
1D51  A5 A9 FF     call8 0x40381478            Call roundtiles__number using an eight-register window shift.  [target 0x17EC]

roundtiles/src/main.blood  ·  L171   text(mut tile,fonts,window|16458,label,count,(88u32<<19)|(325u32<<10)|233)
1D54  31 E5 F9     l32r a3, 0x40380174         Load the 32-bit constant 0x0000404a into a3.  [constant at 0x04E8]
1D57  30 C7 20     or a12, a7, a3              Set a12 to the bitwise OR of a7 and a3.
1D5A  F1 E8 F9     l32r a15, 0x40380188        Load the 32-bit constant 0x02c514e9 into a15.  [constant at 0x04FC]
1D5D  BD 06        mov.n a11, a6               Copy a6 to a11.
1D5F  DD 02        mov.n a13, a2               Copy a2 to a13.
1D61  ED 0A        mov.n a14, a10              Copy a10 to a14.
1D63  AD 04        mov.n a10, a4               Copy a4 to a10.
1D65  65 BD FF     call8 0x403815c8            Call roundtiles__text using an eight-register window shift.  [target 0x193C]

roundtiles/src/main.blood  ·  L172   let lap=clock(mut label,sample.lap)
1D68  B8 25        l32i.n a11, a5, 8           Load 32 bits from a5 + 8 into a11.
1D6A  C8 35        l32i.n a12, a5, 12          Load 32 bits from a5 + 12 into a12.
1D6C  AD 02        mov.n a10, a2               Copy a2 to a10.
1D6E  25 9C FF     call8 0x403813bc            Call roundtiles__clock using an eight-register window shift.  [target 0x1730]

roundtiles/src/main.blood  ·  L173   text(mut tile,fonts,window|44791,label,lap,(158u32<<19)|(356u32<<10)|233)
1D71  31 E3 F9     l32r a3, 0x4038018c         Load the 32-bit constant 0x0000aef7 into a3.  [constant at 0x0500]
1D74  30 C7 20     or a12, a7, a3              Set a12 to the bitwise OR of a7 and a3.
1D77  F1 E3 F9     l32r a15, 0x40380190        Load the 32-bit constant 0x04f590e9 into a15.  [constant at 0x0504]
1D7A  BD 06        mov.n a11, a6               Copy a6 to a11.
1D7C  DD 02        mov.n a13, a2               Copy a2 to a13.
1D7E  ED 0A        mov.n a14, a10              Copy a10 to a14.
1D80  AD 04        mov.n a10, a4               Copy a4 to a10.
1D82  A5 BB FF     call8 0x403815c8            Call roundtiles__text using an eight-register window shift.  [target 0x193C]

roundtiles/src/main.blood  ·  L135   pub fn paint_window(rows:Rows,mut tile:Tile,fonts:Fonts,sample:Sample,battery:i32) {
1D85  1D F0        retw.n                      Return to the caller and restore its register window.
1D87  00 00 00     ill                         Raise an illegal instruction exception on an out-of-bounds index.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
1D8A  00           Function alignment          Zero padding for four-byte function alignment.
1D8B  00           Function alignment          Zero padding for four-byte function alignment.
```

[Back to the firmware map](../bytes.md)
