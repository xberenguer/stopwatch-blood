# Stopwatch logic

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x12BC` through `0x172F`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[controls/src/step.blood](../../source/firmware/controls/src/step.blood) · [native/src/layout.blood](../../native/src/layout.blood)

## controls__edge

[controls/src/step.blood · line 18](../../source/firmware/controls/src/step.blood#L18) · 152 instruction bytes · 0 alignment bytes

```text

controls/src/step.blood  ·  L18   fn edge(mut k:Key, down:u32, now:u64) -> bool {
12BC  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

controls/src/step.blood  ·  L20   if k.raw != down {
12BF  68 22        l32i.n a6, a2, 8            Load 32 bits from a2 + 8 into a6.
12C1  37 16 0C     beq a6, a3, 0x40380f5d      Jump to 0x40380f5d if a6 equals a3.  [target 0x12D1]

controls/src/step.blood  ·  L21   if k.stable == 0 { k.stable = down }
12C4  68 32        l32i.n a6, a2, 12           Load 32 bits from a2 + 12 into a6.
12C6  56 16 00     bnez a6, 0x40380f57         Jump to 0x40380f57 if a6 is nonzero.  [target 0x12CB]
12C9  39 32        s32i.n a3, a2, 12           Store the 32 bits of a3 at a2 + 12.

controls/src/step.blood  ·  L22   k.raw = down
12CB  39 22        s32i.n a3, a2, 8            Store the 32 bits of a3 at a2 + 8.

controls/src/step.blood  ·  L23   k.changed = now
12CD  49 02        s32i.n a4, a2, 0            Store the 32 bits of a4 at a2.
12CF  59 12        s32i.n a5, a2, 4            Store the 32 bits of a5 at a2 + 4.

controls/src/step.blood  ·  L25   if k.raw != k.stable && now >= k.changed && now-k.changed >= 12000 {
12D1  68 22        l32i.n a6, a2, 8            Load 32 bits from a2 + 8 into a6.
12D3  78 32        l32i.n a7, a2, 12           Load 32 bits from a2 + 12 into a7.
12D5  77 16 77     beq a6, a7, 0x40380fdc      Jump to 0x40380fdc if a6 equals a7.  [target 0x1350]
12D8  78 02        l32i.n a7, a2, 0            Load 32 bits from a2 into a7.
12DA  68 12        l32i.n a6, a2, 4            Load 32 bits from a2 + 4 into a6.
12DC  77 B4 04     bgeu a4, a7, 0x40380f70     Jump to 0x40380f70 if a4 is at least a7 (unsigned).  [target 0x12E4]
12DF  0C 07        movi.n a7, 0                Set a7 to 0.
12E1  46 00 00     j 0x40380f72                Jump to 0x40380f72.  [target 0x12E6]
12E4  0C 17        movi.n a7, 1                Set a7 to 1.
12E6  0C 0A        movi.n a10, 0               Set a10 to 0.
12E8  67 95 01     bne a5, a6, 0x40380f79      Jump to 0x40380f79 if a5 differs from a6.  [target 0x12ED]
12EB  0C 1A        movi.n a10, 1               Set a10 to 1.
12ED  57 36 04     bltu a6, a5, 0x40380f81     Jump to 0x40380f81 if a6 is less than a5 (unsigned).  [target 0x12F5]
12F0  0C 06        movi.n a6, 0                Set a6 to 0.
12F2  46 00 00     j 0x40380f83                Jump to 0x40380f83.  [target 0x12F7]
12F5  0C 16        movi.n a6, 1                Set a6 to 1.
12F7  70 7A 10     and a7, a10, a7             Set a7 to the bitwise AND of a10 and a7.
12FA  70 66 20     or a6, a6, a7               Set a6 to the bitwise OR of a6 and a7.
12FD  16 F6 04     beqz a6, 0x40380fdc         Jump to 0x40380fdc if a6 is zero.  [target 0x1350]
1300  68 02        l32i.n a6, a2, 0            Load 32 bits from a2 into a6.
1302  78 12        l32i.n a7, a2, 4            Load 32 bits from a2 + 4 into a7.
1304  60 A4 C0     sub a10, a4, a6             Subtract a6 from a4 into a10.
1307  67 34 04     bltu a4, a6, 0x40380f9b     Jump to 0x40380f9b if a4 is less than a6 (unsigned).  [target 0x130F]
130A  0C 04        movi.n a4, 0                Set a4 to 0.
130C  46 00 00     j 0x40380f9d                Jump to 0x40380f9d.  [target 0x1311]
130F  0C 14        movi.n a4, 1                Set a4 to 1.
1311  70 55 C0     sub a5, a5, a7              Subtract a7 from a5 into a5.
1314  40 45 C0     sub a4, a5, a4              Subtract a4 from a5 into a4.
1317  51 5E FC     l32r a5, 0x4038011c         Load the 32-bit constant 0x00002ee0 into a5.  [constant at 0x0490]
131A  0C 06        movi.n a6, 0                Set a6 to 0.
131C  57 BA 04     bgeu a10, a5, 0x40380fb0    Jump to 0x40380fb0 if a10 is at least a5 (unsigned).  [target 0x1324]
131F  0C 05        movi.n a5, 0                Set a5 to 0.
1321  46 00 00     j 0x40380fb2                Jump to 0x40380fb2.  [target 0x1326]
1324  0C 15        movi.n a5, 1                Set a5 to 1.
1326  0C 07        movi.n a7, 0                Set a7 to 0.
1328  56 14 00     bnez a4, 0x40380fb9         Jump to 0x40380fb9 if a4 is nonzero.  [target 0x132D]
132B  0C 17        movi.n a7, 1                Set a7 to 1.
132D  47 36 04     bltu a6, a4, 0x40380fc1     Jump to 0x40380fc1 if a6 is less than a4 (unsigned).  [target 0x1335]
1330  0C 04        movi.n a4, 0                Set a4 to 0.
1332  46 00 00     j 0x40380fc3                Jump to 0x40380fc3.  [target 0x1337]
1335  0C 14        movi.n a4, 1                Set a4 to 1.
1337  50 57 10     and a5, a7, a5              Set a5 to the bitwise AND of a7 and a5.
133A  50 44 20     or a4, a4, a5               Set a4 to the bitwise OR of a4 and a5.
133D  16 F4 00     beqz a4, 0x40380fdc         Jump to 0x40380fdc if a4 is zero.  [target 0x1350]

controls/src/step.blood  ·  L26   k.stable = down
1340  39 32        s32i.n a3, a2, 12           Store the 32 bits of a3 at a2 + 12.

controls/src/step.blood  ·  L27   return down == 2
1342  0C 22        movi.n a2, 2                Set a2 to 2.
1344  27 13 04     beq a3, a2, 0x40380fd8      Jump to 0x40380fd8 if a3 equals a2.  [target 0x134C]
1347  0C 02        movi.n a2, 0                Set a2 to 0.
1349  46 00 00     j 0x40380fda                Jump to 0x40380fda.  [target 0x134E]
134C  0C 12        movi.n a2, 1                Set a2 to 1.
134E  1D F0        retw.n                      Return to the caller and restore its register window.

controls/src/step.blood  ·  L29   false
1350  0C 02        movi.n a2, 0                Set a2 to 0.

controls/src/step.blood  ·  L18   fn edge(mut k:Key, down:u32, now:u64) -> bool {
1352  1D F0        retw.n                      Return to the caller and restore its register window.
```

## controls__elapsed

[controls/src/step.blood · line 33](../../source/firmware/controls/src/step.blood#L33) · 187 instruction bytes · 1 alignment bytes

```text

controls/src/step.blood  ·  L33   fn elapsed(mut s:State, t:u64) -> u64 {
1354  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

controls/src/step.blood  ·  L34   if s.running == 0 || t < s.start { return s.bank }
1357  52 22 14     l32i a5, a2, 80             Load 32 bits from a2 + 80 into a5.
135A  16 75 02     beqz a5, 0x40381011         Jump to 0x40381011 if a5 is zero.  [target 0x1385]
135D  68 A2        l32i.n a6, a2, 40           Load 32 bits from a2 + 40 into a6.
135F  58 B2        l32i.n a5, a2, 44           Load 32 bits from a2 + 44 into a5.
1361  67 33 04     bltu a3, a6, 0x40380ff5     Jump to 0x40380ff5 if a3 is less than a6 (unsigned).  [target 0x1369]
1364  0C 06        movi.n a6, 0                Set a6 to 0.
1366  46 00 00     j 0x40380ff7                Jump to 0x40380ff7.  [target 0x136B]
1369  0C 16        movi.n a6, 1                Set a6 to 1.
136B  0C 07        movi.n a7, 0                Set a7 to 0.
136D  57 94 01     bne a4, a5, 0x40380ffe      Jump to 0x40380ffe if a4 differs from a5.  [target 0x1372]
1370  0C 17        movi.n a7, 1                Set a7 to 1.
1372  57 34 04     bltu a4, a5, 0x40381006     Jump to 0x40381006 if a4 is less than a5 (unsigned).  [target 0x137A]
1375  0C 05        movi.n a5, 0                Set a5 to 0.
1377  46 00 00     j 0x40381008                Jump to 0x40381008.  [target 0x137C]
137A  0C 15        movi.n a5, 1                Set a5 to 1.
137C  60 67 10     and a6, a7, a6              Set a6 to the bitwise AND of a7 and a6.
137F  60 55 20     or a5, a5, a6               Set a5 to the bitwise OR of a5 and a6.
1382  16 B5 00     beqz a5, 0x4038101d         Jump to 0x4038101d if a5 is zero.  [target 0x1391]
1385  38 82        l32i.n a3, a2, 32           Load 32 bits from a2 + 32 into a3.
1387  28 92        l32i.n a2, a2, 36           Load 32 bits from a2 + 36 into a2.
1389  8D 03        mov.n a8, a3                Copy a3 to a8.
138B  3D 02        mov.n a3, a2                Copy a2 to a3.
138D  2D 08        mov.n a2, a8                Copy a8 to a2.
138F  1D F0        retw.n                      Return to the caller and restore its register window.

controls/src/step.blood  ·  L35   let delta = t-s.start
1391  58 A2        l32i.n a5, a2, 40           Load 32 bits from a2 + 40 into a5.
1393  68 B2        l32i.n a6, a2, 44           Load 32 bits from a2 + 44 into a6.
1395  50 73 C0     sub a7, a3, a5              Subtract a5 from a3 into a7.
1398  57 33 04     bltu a3, a5, 0x4038102c     Jump to 0x4038102c if a3 is less than a5 (unsigned).  [target 0x13A0]
139B  0C 03        movi.n a3, 0                Set a3 to 0.
139D  46 00 00     j 0x4038102e                Jump to 0x4038102e.  [target 0x13A2]
13A0  0C 13        movi.n a3, 1                Set a3 to 1.
13A2  60 44 C0     sub a4, a4, a6              Subtract a6 from a4 into a4.
13A5  30 34 C0     sub a3, a4, a3              Subtract a3 from a4 into a3.
13A8  4D 07        mov.n a4, a7                Copy a7 to a4.

controls/src/step.blood  ·  L15   priv const CAP:u64 = 359999990000
13AA  51 3C FC     l32r a5, 0x40380128         Load the 32-bit constant 0xd1abe8f0 into a5.  [constant at 0x049C]
13AD  5C 37        movi.n a7, 83               Set a7 to 83.

controls/src/step.blood  ·  L36   if delta < CAP-s.bank { return s.bank+delta }
13AF  68 82        l32i.n a6, a2, 32           Load 32 bits from a2 + 32 into a6.
13B1  A8 92        l32i.n a10, a2, 36          Load 32 bits from a2 + 36 into a10.
13B3  60 B5 C0     sub a11, a5, a6             Subtract a6 from a5 into a11.
13B6  67 35 04     bltu a5, a6, 0x4038104a     Jump to 0x4038104a if a5 is less than a6 (unsigned).  [target 0x13BE]
13B9  0C 05        movi.n a5, 0                Set a5 to 0.
13BB  46 00 00     j 0x4038104c                Jump to 0x4038104c.  [target 0x13C0]
13BE  0C 15        movi.n a5, 1                Set a5 to 1.
13C0  A0 67 C0     sub a6, a7, a10             Subtract a10 from a7 into a6.
13C3  50 56 C0     sub a5, a6, a5              Subtract a5 from a6 into a5.
13C6  0C 06        movi.n a6, 0                Set a6 to 0.
13C8  B7 B4 01     bgeu a4, a11, 0x40381059    Jump to 0x40381059 if a4 is at least a11 (unsigned).  [target 0x13CD]
13CB  0C 16        movi.n a6, 1                Set a6 to 1.
13CD  0C 07        movi.n a7, 0                Set a7 to 0.
13CF  57 93 01     bne a3, a5, 0x40381060      Jump to 0x40381060 if a3 differs from a5.  [target 0x13D4]
13D2  0C 17        movi.n a7, 1                Set a7 to 1.
13D4  57 33 04     bltu a3, a5, 0x40381068     Jump to 0x40381068 if a3 is less than a5 (unsigned).  [target 0x13DC]
13D7  0C 05        movi.n a5, 0                Set a5 to 0.
13D9  46 00 00     j 0x4038106a                Jump to 0x4038106a.  [target 0x13DE]
13DC  0C 15        movi.n a5, 1                Set a5 to 1.
13DE  60 67 10     and a6, a7, a6              Set a6 to the bitwise AND of a7 and a6.
13E1  60 55 20     or a5, a5, a6               Set a5 to the bitwise OR of a5 and a6.
13E4  16 25 01     beqz a5, 0x40381086         Jump to 0x40381086 if a5 is zero.  [target 0x13FA]
13E7  58 82        l32i.n a5, a2, 32           Load 32 bits from a2 + 32 into a5.
13E9  68 92        l32i.n a6, a2, 36           Load 32 bits from a2 + 36 into a6.
13EB  4A 25        add.n a2, a5, a4            Add a5 and a4 into a2.
13ED  0C 04        movi.n a4, 0                Set a4 to 0.
13EF  57 B2 01     bgeu a2, a5, 0x40381080     Jump to 0x40381080 if a2 is at least a5 (unsigned).  [target 0x13F4]
13F2  0C 14        movi.n a4, 1                Set a4 to 1.
13F4  3A 36        add.n a3, a6, a3            Add a6 and a3 into a3.
13F6  4A 33        add.n a3, a3, a4            Add a3 and a4 into a3.
13F8  1D F0        retw.n                      Return to the caller and restore its register window.

controls/src/step.blood  ·  L37   s.running = 0
13FA  0C 03        movi.n a3, 0                Set a3 to 0.
13FC  32 62 14     s32i a3, a2, 80             Store the 32 bits of a3 at a2 + 80.

controls/src/step.blood  ·  L15   priv const CAP:u64 = 359999990000
13FF  31 27 FC     l32r a3, 0x40380128         Load the 32-bit constant 0xd1abe8f0 into a3.  [constant at 0x049C]
1402  5C 34        movi.n a4, 83               Set a4 to 83.

controls/src/step.blood  ·  L38   s.bank = CAP
1404  39 82        s32i.n a3, a2, 32           Store the 32 bits of a3 at a2 + 32.
1406  49 92        s32i.n a4, a2, 36           Store the 32 bits of a4 at a2 + 36.

controls/src/step.blood  ·  L15   priv const CAP:u64 = 359999990000
1408  21 25 FC     l32r a2, 0x40380128         Load the 32-bit constant 0xd1abe8f0 into a2.  [constant at 0x049C]
140B  5C 33        movi.n a3, 83               Set a3 to 83.

controls/src/step.blood  ·  L33   fn elapsed(mut s:State, t:u64) -> u64 {
140D  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
140F  00           Function alignment          Zero padding for four-byte function alignment.
```

## controls__press

[controls/src/step.blood · line 43](../../source/firmware/controls/src/step.blood#L43) · 267 instruction bytes · 1 alignment bytes

```text

controls/src/step.blood  ·  L43   fn press(mut s:State, large:bool, t:u64) {
1410  36 41 00     entry a1, 32                Rotate the register window and reserve 32 stack bytes using a1.

controls/src/step.blood  ·  L44   if s.screen != 0 {
1413  62 22 15     l32i a6, a2, 84             Load 32 bits from a2 + 84 into a6.
1416  16 96 00     beqz a6, 0x403810af         Jump to 0x403810af if a6 is zero.  [target 0x1423]

controls/src/step.blood  ·  L45   s.screen = 0
1419  0C 06        movi.n a6, 0                Set a6 to 0.
141B  62 62 15     s32i a6, a2, 84             Store the 32 bits of a6 at a2 + 84.

controls/src/step.blood  ·  L46   if !large { return }
141E  56 13 00     bnez a3, 0x403810af         Jump to 0x403810af if a3 is nonzero.  [target 0x1423]
1421  1D F0        retw.n                      Return to the caller and restore its register window.

controls/src/step.blood  ·  L48   let time = elapsed(mut s,t)
1423  AD 02        mov.n a10, a2               Copy a2 to a10.
1425  BD 04        mov.n a11, a4               Copy a4 to a11.
1427  CD 05        mov.n a12, a5               Copy a5 to a12.
1429  A5 F2 FF     call8 0x40380fe0            Call controls__elapsed using an eight-register window shift.  [target 0x1354]
142C  7D 0A        mov.n a7, a10               Copy a10 to a7.
142E  6D 0B        mov.n a6, a11               Copy a11 to a6.

controls/src/step.blood  ·  L49   s.holding = 0
1430  0C 0A        movi.n a10, 0               Set a10 to 0.
1432  A2 62 16     s32i a10, a2, 88            Store the 32 bits of a10 at a2 + 88.

controls/src/step.blood  ·  L50   if large {
1435  16 63 04     beqz a3, 0x4038110b         Jump to 0x4038110b if a3 is zero.  [target 0x147F]

controls/src/step.blood  ·  L51   if s.running != 0 {
1438  32 22 14     l32i a3, a2, 80             Load 32 bits from a2 + 80 into a3.
143B  16 B3 00     beqz a3, 0x403810d6         Jump to 0x403810d6 if a3 is zero.  [target 0x144A]

controls/src/step.blood  ·  L52   s.bank = time
143E  79 82        s32i.n a7, a2, 32           Store the 32 bits of a7 at a2 + 32.
1440  69 92        s32i.n a6, a2, 36           Store the 32 bits of a6 at a2 + 36.

controls/src/step.blood  ·  L53   s.running = 0
1442  0C 03        movi.n a3, 0                Set a3 to 0.
1444  32 62 14     s32i a3, a2, 80             Store the 32 bits of a3 at a2 + 80.

controls/src/step.blood  ·  L51   if s.running != 0 {
1447  46 0C 00     j 0x40381108                Jump to 0x40381108.  [target 0x147C]

controls/src/step.blood  ·  L15   priv const CAP:u64 = 359999990000
144A  A1 14 FC     l32r a10, 0x40380128        Load the 32-bit constant 0xd1abe8f0 into a10.  [constant at 0x049C]
144D  5C 33        movi.n a3, 83               Set a3 to 83.

controls/src/step.blood  ·  L54   } else if time < CAP {
144F  A7 37 04     bltu a7, a10, 0x403810e3    Jump to 0x403810e3 if a7 is less than a10 (unsigned).  [target 0x1457]
1452  0C 07        movi.n a7, 0                Set a7 to 0.
1454  46 00 00     j 0x403810e5                Jump to 0x403810e5.  [target 0x1459]
1457  0C 17        movi.n a7, 1                Set a7 to 1.
1459  0C 0A        movi.n a10, 0               Set a10 to 0.
145B  37 96 01     bne a6, a3, 0x403810ec      Jump to 0x403810ec if a6 differs from a3.  [target 0x1460]
145E  0C 1A        movi.n a10, 1               Set a10 to 1.
1460  37 36 04     bltu a6, a3, 0x403810f4     Jump to 0x403810f4 if a6 is less than a3 (unsigned).  [target 0x1468]
1463  0C 03        movi.n a3, 0                Set a3 to 0.
1465  46 00 00     j 0x403810f6                Jump to 0x403810f6.  [target 0x146A]
1468  0C 13        movi.n a3, 1                Set a3 to 1.
146A  70 6A 10     and a6, a10, a7             Set a6 to the bitwise AND of a10 and a7.
146D  60 33 20     or a3, a3, a6               Set a3 to the bitwise OR of a3 and a6.
1470  16 83 00     beqz a3, 0x40381108         Jump to 0x40381108 if a3 is zero.  [target 0x147C]

controls/src/step.blood  ·  L55   s.start = t
1473  49 A2        s32i.n a4, a2, 40           Store the 32 bits of a4 at a2 + 40.
1475  59 B2        s32i.n a5, a2, 44           Store the 32 bits of a5 at a2 + 44.

controls/src/step.blood  ·  L56   s.running = 1
1477  0C 13        movi.n a3, 1                Set a3 to 1.
1479  32 62 14     s32i a3, a2, 80             Store the 32 bits of a3 at a2 + 80.

controls/src/step.blood  ·  L50   if large {
147C  46 26 00     j 0x403811a5                Jump to 0x403811a5.  [target 0x1519]

controls/src/step.blood  ·  L58   } else if s.running != 0 {
147F  32 22 14     l32i a3, a2, 80             Load 32 bits from a2 + 80 into a3.
1482  16 23 06     beqz a3, 0x40381174         Jump to 0x40381174 if a3 is zero.  [target 0x14E8]

controls/src/step.blood  ·  L59   s.lap = if time > s.split { time-s.split } else { 0 }
1485  48 E2        l32i.n a4, a2, 56           Load 32 bits from a2 + 56 into a4.
1487  38 F2        l32i.n a3, a2, 60           Load 32 bits from a2 + 60 into a3.
1489  77 34 04     bltu a4, a7, 0x4038111d     Jump to 0x4038111d if a4 is less than a7 (unsigned).  [target 0x1491]
148C  0C 04        movi.n a4, 0                Set a4 to 0.
148E  46 00 00     j 0x4038111f                Jump to 0x4038111f.  [target 0x1493]
1491  0C 14        movi.n a4, 1                Set a4 to 1.
1493  0C 05        movi.n a5, 0                Set a5 to 0.
1495  67 93 01     bne a3, a6, 0x40381126      Jump to 0x40381126 if a3 differs from a6.  [target 0x149A]
1498  0C 15        movi.n a5, 1                Set a5 to 1.
149A  67 33 04     bltu a3, a6, 0x4038112e     Jump to 0x4038112e if a3 is less than a6 (unsigned).  [target 0x14A2]
149D  0C 03        movi.n a3, 0                Set a3 to 0.
149F  46 00 00     j 0x40381130                Jump to 0x40381130.  [target 0x14A4]
14A2  0C 13        movi.n a3, 1                Set a3 to 1.
14A4  40 45 10     and a4, a5, a4              Set a4 to the bitwise AND of a5 and a4.
14A7  40 33 20     or a3, a3, a4               Set a3 to the bitwise OR of a3 and a4.
14AA  16 B3 01     beqz a3, 0x40381155         Jump to 0x40381155 if a3 is zero.  [target 0x14C9]
14AD  38 E2        l32i.n a3, a2, 56           Load 32 bits from a2 + 56 into a3.
14AF  48 F2        l32i.n a4, a2, 60           Load 32 bits from a2 + 60 into a4.
14B1  30 57 C0     sub a5, a7, a3              Subtract a3 from a7 into a5.
14B4  37 37 04     bltu a7, a3, 0x40381148     Jump to 0x40381148 if a7 is less than a3 (unsigned).  [target 0x14BC]
14B7  0C 03        movi.n a3, 0                Set a3 to 0.
14B9  46 00 00     j 0x4038114a                Jump to 0x4038114a.  [target 0x14BE]
14BC  0C 13        movi.n a3, 1                Set a3 to 1.
14BE  40 46 C0     sub a4, a6, a4              Subtract a4 from a6 into a4.
14C1  30 44 C0     sub a4, a4, a3              Subtract a3 from a4 into a4.
14C4  3D 05        mov.n a3, a5                Copy a5 to a3.
14C6  C6 00 00     j 0x40381159                Jump to 0x40381159.  [target 0x14CD]
14C9  0C 03        movi.n a3, 0                Set a3 to 0.
14CB  0C 04        movi.n a4, 0                Set a4 to 0.
14CD  39 C2        s32i.n a3, a2, 48           Store the 32 bits of a3 at a2 + 48.
14CF  49 D2        s32i.n a4, a2, 52           Store the 32 bits of a4 at a2 + 52.

controls/src/step.blood  ·  L60   s.split = time
14D1  79 E2        s32i.n a7, a2, 56           Store the 32 bits of a7 at a2 + 56.
14D3  69 F2        s32i.n a6, a2, 60           Store the 32 bits of a6 at a2 + 60.

controls/src/step.blood  ·  L61   if s.laps < 0xffffffff { s.laps += 1 }
14D5  32 22 17     l32i a3, a2, 92             Load 32 bits from a2 + 92 into a3.
14D8  7C F4        movi.n a4, -1               Set a4 to -1.
14DA  47 B3 07     bgeu a3, a4, 0x40381171     Jump to 0x40381171 if a3 is at least a4 (unsigned).  [target 0x14E5]
14DD  32 22 17     l32i a3, a2, 92             Load 32 bits from a2 + 92 into a3.
14E0  1B 33        addi.n a3, a3, 1            Add 1 to a3 and store in a3.
14E2  32 62 17     s32i a3, a2, 92             Store the 32 bits of a3 at a2 + 92.

controls/src/step.blood  ·  L58   } else if s.running != 0 {
14E5  06 0C 00     j 0x403811a5                Jump to 0x403811a5.  [target 0x1519]

controls/src/step.blood  ·  L62   } else if time != 0 {
14E8  60 37 20     or a3, a7, a6               Set a3 to the bitwise OR of a7 and a6.
14EB  16 F3 01     beqz a3, 0x4038119a         Jump to 0x4038119a if a3 is zero.  [target 0x150E]

controls/src/step.blood  ·  L63   s.bank = 0
14EE  0C 03        movi.n a3, 0                Set a3 to 0.
14F0  0C 04        movi.n a4, 0                Set a4 to 0.
14F2  39 82        s32i.n a3, a2, 32           Store the 32 bits of a3 at a2 + 32.
14F4  49 92        s32i.n a4, a2, 36           Store the 32 bits of a4 at a2 + 36.

controls/src/step.blood  ·  L64   s.lap = 0
14F6  0C 03        movi.n a3, 0                Set a3 to 0.
14F8  0C 04        movi.n a4, 0                Set a4 to 0.
14FA  39 C2        s32i.n a3, a2, 48           Store the 32 bits of a3 at a2 + 48.
14FC  49 D2        s32i.n a4, a2, 52           Store the 32 bits of a4 at a2 + 52.

controls/src/step.blood  ·  L65   s.split = 0
14FE  0C 03        movi.n a3, 0                Set a3 to 0.
1500  0C 04        movi.n a4, 0                Set a4 to 0.
1502  39 E2        s32i.n a3, a2, 56           Store the 32 bits of a3 at a2 + 56.
1504  49 F2        s32i.n a4, a2, 60           Store the 32 bits of a4 at a2 + 60.

controls/src/step.blood  ·  L66   s.laps = 0
1506  0C 03        movi.n a3, 0                Set a3 to 0.
1508  32 62 17     s32i a3, a2, 92             Store the 32 bits of a3 at a2 + 92.

controls/src/step.blood  ·  L62   } else if time != 0 {
150B  86 02 00     j 0x403811a5                Jump to 0x403811a5.  [target 0x1519]

controls/src/step.blood  ·  L68   s.holding = 1
150E  0C 13        movi.n a3, 1                Set a3 to 1.
1510  32 62 16     s32i a3, a2, 88             Store the 32 bits of a3 at a2 + 88.

controls/src/step.blood  ·  L69   s.held = t
1513  42 62 10     s32i a4, a2, 64             Store the 32 bits of a4 at a2 + 64.
1516  52 62 11     s32i a5, a2, 68             Store the 32 bits of a5 at a2 + 68.

controls/src/step.blood  ·  L43   fn press(mut s:State, large:bool, t:u64) {
1519  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
151B  00           Function alignment          Zero padding for four-byte function alignment.
```

## step

[controls/src/step.blood · line 74](../../source/firmware/controls/src/step.blood#L74) · 531 instruction bytes · 1 alignment bytes

```text

controls/src/step.blood  ·  L74   pub fn step(mut s:State, now:u64, mask:u64, mut out:Sample) {
151C  36 81 00     entry a1, 64                Rotate the register window and reserve 64 stack bytes using a1.

controls/src/step.blood  ·  L75   let small = ((mask >> 1) & 1).to_u32()
151F  10 66 01     slli a6, a6, 31             Shift a6 left by 31 bits into a6, filling with zeros.
1522  50 A1 41     srli a10, a5, 1             Shift a5 right by 1 bit into a10, filling with zeros.
1525  A0 66 20     or a6, a6, a10              Set a6 to the bitwise OR of a6 and a10.
1528  60 60 04     extui a6, a6, 0, 1          Extract bit 0 of a6 into a6 and zero-fill the high bits.
152B  8D 06        mov.n a8, a6                Copy a6 to a8.
152D  89 11        s32i.n a8, a1, 4            Store the 32 bits of a8 at the stack at a1 + 4.

controls/src/step.blood  ·  L76   let a = edge(mut s.left,(mask & 1).to_u32()+1,now)
152F  50 50 04     extui a5, a5, 0, 1          Extract bit 0 of a5 into a5 and zero-fill the high bits.
1532  1B B5        addi.n a11, a5, 1           Add 1 to a5 and store in a11.
1534  AD 02        mov.n a10, a2               Copy a2 to a10.
1536  CD 03        mov.n a12, a3               Copy a3 to a12.
1538  DD 04        mov.n a13, a4               Copy a4 to a13.
153A  25 D8 FF     call8 0x40380f48            Call controls__edge using an eight-register window shift.  [target 0x12BC]
153D  8D 0A        mov.n a8, a10               Copy a10 to a8.
153F  89 21        s32i.n a8, a1, 8            Store the 32 bits of a8 at the stack at a1 + 8.

controls/src/step.blood  ·  L77   let b = edge(mut s.right,small+1,now)
1541  A2 C2 10     addi a10, a2, 16            Add 16 to a2 and store in a10.
1544  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
1546  1B B8        addi.n a11, a8, 1           Add 1 to a8 and store in a11.
1548  CD 03        mov.n a12, a3               Copy a3 to a12.
154A  DD 04        mov.n a13, a4               Copy a4 to a13.
154C  E5 D6 FF     call8 0x40380f48            Call controls__edge using an eight-register window shift.  [target 0x12BC]
154F  8D 0A        mov.n a8, a10               Copy a10 to a8.
1551  89 41        s32i.n a8, a1, 16           Store the 32 bits of a8 at the stack at a1 + 16.

controls/src/step.blood  ·  L78   let l = s.left.changed
1553  58 02        l32i.n a5, a2, 0            Load 32 bits from a2 into a5.
1555  68 12        l32i.n a6, a2, 4            Load 32 bits from a2 + 4 into a6.
1557  8D 05        mov.n a8, a5                Copy a5 to a8.
1559  89 31        s32i.n a8, a1, 12           Store the 32 bits of a8 at the stack at a1 + 12.

controls/src/step.blood  ·  L79   let r = s.right.changed
155B  52 C2 10     addi a5, a2, 16             Add 16 to a2 and store in a5.
155E  A8 05        l32i.n a10, a5, 0           Load 32 bits from a5 into a10.
1560  58 15        l32i.n a5, a5, 4            Load 32 bits from a5 + 4 into a5.
1562  8D 0A        mov.n a8, a10               Copy a10 to a8.
1564  89 01        s32i.n a8, a1, 0            Store the 32 bits of a8 at the stack at a1.

controls/src/step.blood  ·  L80   if b && (!a || r < l) { press(mut s,false,r) }
1566  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
1568  16 18 03     beqz a8, 0x40381229         Jump to 0x40381229 if a8 is zero.  [target 0x159D]
156B  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
156D  16 18 02     beqz a8, 0x4038121e         Jump to 0x4038121e if a8 is zero.  [target 0x1592]
1570  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
1572  98 31        l32i.n a9, a1, 12           Load 32 bits from the stack at a1 + 12 into a9.
1574  0C 0A        movi.n a10, 0               Set a10 to 0.
1576  97 B8 01     bgeu a8, a9, 0x40381207     Jump to 0x40381207 if a8 is at least a9 (unsigned).  [target 0x157B]
1579  0C 1A        movi.n a10, 1               Set a10 to 1.
157B  0C 0B        movi.n a11, 0               Set a11 to 0.
157D  67 95 01     bne a5, a6, 0x4038120e      Jump to 0x4038120e if a5 differs from a6.  [target 0x1582]
1580  0C 1B        movi.n a11, 1               Set a11 to 1.
1582  0C 0C        movi.n a12, 0               Set a12 to 0.
1584  67 B5 01     bgeu a5, a6, 0x40381215     Jump to 0x40381215 if a5 is at least a6 (unsigned).  [target 0x1589]
1587  0C 1C        movi.n a12, 1               Set a12 to 1.
1589  A0 AB 10     and a10, a11, a10           Set a10 to the bitwise AND of a11 and a10.
158C  A0 AC 20     or a10, a12, a10            Set a10 to the bitwise OR of a12 and a10.
158F  16 AA 00     beqz a10, 0x40381229        Jump to 0x40381229 if a10 is zero.  [target 0x159D]
1592  0C 0B        movi.n a11, 0               Set a11 to 0.
1594  AD 02        mov.n a10, a2               Copy a2 to a10.
1596  C8 01        l32i.n a12, a1, 0           Load 32 bits from the stack at a1 into a12.
1598  DD 05        mov.n a13, a5               Copy a5 to a13.
159A  65 E7 FF     call8 0x4038109c            Call controls__press using an eight-register window shift.  [target 0x1410]

controls/src/step.blood  ·  L81   if a { press(mut s,true,l) }
159D  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
159F  16 A8 00     beqz a8, 0x40381239         Jump to 0x40381239 if a8 is zero.  [target 0x15AD]
15A2  0C 1B        movi.n a11, 1               Set a11 to 1.
15A4  AD 02        mov.n a10, a2               Copy a2 to a10.
15A6  C8 31        l32i.n a12, a1, 12          Load 32 bits from the stack at a1 + 12 into a12.
15A8  DD 06        mov.n a13, a6               Copy a6 to a13.
15AA  65 E6 FF     call8 0x4038109c            Call controls__press using an eight-register window shift.  [target 0x1410]

controls/src/step.blood  ·  L82   if a && b && r >= l { press(mut s,false,r) }
15AD  88 21        l32i.n a8, a1, 8            Load 32 bits from the stack at a1 + 8 into a8.
15AF  16 48 03     beqz a8, 0x40381273         Jump to 0x40381273 if a8 is zero.  [target 0x15E7]
15B2  88 41        l32i.n a8, a1, 16           Load 32 bits from the stack at a1 + 16 into a8.
15B4  16 F8 02     beqz a8, 0x40381273         Jump to 0x40381273 if a8 is zero.  [target 0x15E7]
15B7  88 01        l32i.n a8, a1, 0            Load 32 bits from the stack at a1 into a8.
15B9  98 31        l32i.n a9, a1, 12           Load 32 bits from the stack at a1 + 12 into a9.
15BB  0C 0A        movi.n a10, 0               Set a10 to 0.
15BD  97 38 01     bltu a8, a9, 0x4038124e     Jump to 0x4038124e if a8 is less than a9 (unsigned).  [target 0x15C2]
15C0  0C 1A        movi.n a10, 1               Set a10 to 1.
15C2  0C 0B        movi.n a11, 0               Set a11 to 0.
15C4  67 95 01     bne a5, a6, 0x40381255      Jump to 0x40381255 if a5 differs from a6.  [target 0x15C9]
15C7  0C 1B        movi.n a11, 1               Set a11 to 1.
15C9  57 36 04     bltu a6, a5, 0x4038125d     Jump to 0x4038125d if a6 is less than a5 (unsigned).  [target 0x15D1]
15CC  0C 06        movi.n a6, 0                Set a6 to 0.
15CE  46 00 00     j 0x4038125f                Jump to 0x4038125f.  [target 0x15D3]
15D1  0C 16        movi.n a6, 1                Set a6 to 1.
15D3  A0 AB 10     and a10, a11, a10           Set a10 to the bitwise AND of a11 and a10.
15D6  A0 66 20     or a6, a6, a10              Set a6 to the bitwise OR of a6 and a10.
15D9  16 A6 00     beqz a6, 0x40381273         Jump to 0x40381273 if a6 is zero.  [target 0x15E7]
15DC  0C 0B        movi.n a11, 0               Set a11 to 0.
15DE  AD 02        mov.n a10, a2               Copy a2 to a10.
15E0  C8 01        l32i.n a12, a1, 0           Load 32 bits from the stack at a1 into a12.
15E2  DD 05        mov.n a13, a5               Copy a5 to a13.
15E4  A5 E2 FF     call8 0x4038109c            Call controls__press using an eight-register window shift.  [target 0x1410]

controls/src/step.blood  ·  L83   if s.screen == 0 {
15E7  52 22 15     l32i a5, a2, 84             Load 32 bits from a2 + 84 into a5.
15EA  56 65 0D     bnez a5, 0x40381350         Jump to 0x40381350 if a5 is nonzero.  [target 0x16C4]

controls/src/step.blood  ·  L84   if small == 0 { s.holding = 0 }
15ED  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
15EF  56 78 00     bnez a8, 0x40381286         Jump to 0x40381286 if a8 is nonzero.  [target 0x15FA]
15F2  0C 05        movi.n a5, 0                Set a5 to 0.
15F4  52 62 16     s32i a5, a2, 88             Store the 32 bits of a5 at a2 + 88.
15F7  86 31 00     j 0x4038134d                Jump to 0x4038134d.  [target 0x16C1]

controls/src/step.blood  ·  L85   else if s.holding != 0 && now >= s.held && now-s.held >= 600000 {
15FA  52 22 16     l32i a5, a2, 88             Load 32 bits from a2 + 88 into a5.
15FD  16 05 0C     beqz a5, 0x4038134d         Jump to 0x4038134d if a5 is zero.  [target 0x16C1]
1600  62 22 10     l32i a6, a2, 64             Load 32 bits from a2 + 64 into a6.
1603  52 22 11     l32i a5, a2, 68             Load 32 bits from a2 + 68 into a5.
1606  67 B3 04     bgeu a3, a6, 0x4038129a     Jump to 0x4038129a if a3 is at least a6 (unsigned).  [target 0x160E]
1609  0C 06        movi.n a6, 0                Set a6 to 0.
160B  46 00 00     j 0x4038129c                Jump to 0x4038129c.  [target 0x1610]
160E  0C 16        movi.n a6, 1                Set a6 to 1.
1610  0C 0A        movi.n a10, 0               Set a10 to 0.
1612  57 94 01     bne a4, a5, 0x403812a3      Jump to 0x403812a3 if a4 differs from a5.  [target 0x1617]
1615  0C 1A        movi.n a10, 1               Set a10 to 1.
1617  47 35 04     bltu a5, a4, 0x403812ab     Jump to 0x403812ab if a5 is less than a4 (unsigned).  [target 0x161F]
161A  0C 05        movi.n a5, 0                Set a5 to 0.
161C  46 00 00     j 0x403812ad                Jump to 0x403812ad.  [target 0x1621]
161F  0C 15        movi.n a5, 1                Set a5 to 1.
1621  60 6A 10     and a6, a10, a6             Set a6 to the bitwise AND of a10 and a6.
1624  60 55 20     or a5, a5, a6               Set a5 to the bitwise OR of a5 and a6.
1627  16 65 09     beqz a5, 0x4038134d         Jump to 0x4038134d if a5 is zero.  [target 0x16C1]
162A  52 22 10     l32i a5, a2, 64             Load 32 bits from a2 + 64 into a5.
162D  62 22 11     l32i a6, a2, 68             Load 32 bits from a2 + 68 into a6.
1630  50 A3 C0     sub a10, a3, a5             Subtract a5 from a3 into a10.
1633  57 33 04     bltu a3, a5, 0x403812c7     Jump to 0x403812c7 if a3 is less than a5 (unsigned).  [target 0x163B]
1636  0C 05        movi.n a5, 0                Set a5 to 0.
1638  46 00 00     j 0x403812c9                Jump to 0x403812c9.  [target 0x163D]
163B  0C 15        movi.n a5, 1                Set a5 to 1.
163D  60 64 C0     sub a6, a4, a6              Subtract a6 from a4 into a6.
1640  50 56 C0     sub a5, a6, a5              Subtract a5 from a6 into a5.
1643  61 97 FB     l32r a6, 0x4038012c         Load the 32-bit constant 0x000927c0 into a6.  [constant at 0x04A0]
1646  0C 0B        movi.n a11, 0               Set a11 to 0.
1648  67 BA 04     bgeu a10, a6, 0x403812dc    Jump to 0x403812dc if a10 is at least a6 (unsigned).  [target 0x1650]
164B  0C 06        movi.n a6, 0                Set a6 to 0.
164D  46 00 00     j 0x403812de                Jump to 0x403812de.  [target 0x1652]
1650  0C 16        movi.n a6, 1                Set a6 to 1.
1652  0C 0A        movi.n a10, 0               Set a10 to 0.
1654  56 15 00     bnez a5, 0x403812e5         Jump to 0x403812e5 if a5 is nonzero.  [target 0x1659]
1657  0C 1A        movi.n a10, 1               Set a10 to 1.
1659  57 3B 04     bltu a11, a5, 0x403812ed    Jump to 0x403812ed if a11 is less than a5 (unsigned).  [target 0x1661]
165C  0C 05        movi.n a5, 0                Set a5 to 0.
165E  46 00 00     j 0x403812ef                Jump to 0x403812ef.  [target 0x1663]
1661  0C 15        movi.n a5, 1                Set a5 to 1.
1663  60 6A 10     and a6, a10, a6             Set a6 to the bitwise AND of a10 and a6.
1666  60 55 20     or a5, a5, a6               Set a5 to the bitwise OR of a5 and a6.
1669  16 45 05     beqz a5, 0x4038134d         Jump to 0x4038134d if a5 is zero.  [target 0x16C1]

controls/src/step.blood  ·  L86   s.holding = 0
166C  0C 05        movi.n a5, 0                Set a5 to 0.
166E  52 62 16     s32i a5, a2, 88             Store the 32 bits of a5 at a2 + 88.

controls/src/step.blood  ·  L87   s.screen = 4
1671  0C 45        movi.n a5, 4                Set a5 to 4.
1673  52 62 15     s32i a5, a2, 84             Store the 32 bits of a5 at a2 + 84.

controls/src/step.blood  ·  L88   s.deadline = std.num.min(s.held,18446744073708351615u64)+1200000
1676  62 22 10     l32i a6, a2, 64             Load 32 bits from a2 + 64 into a6.
1679  52 22 11     l32i a5, a2, 68             Load 32 bits from a2 + 68 into a5.
167C  B1 8A FB     l32r a11, 0x40380130        Load the 32-bit constant 0xffedb07f into a11.  [constant at 0x04A4]
167F  7C FA        movi.n a10, -1              Set a10 to -1.
1681  B7 36 04     bltu a6, a11, 0x40381315    Jump to 0x40381315 if a6 is less than a11 (unsigned).  [target 0x1689]
1684  0C 0B        movi.n a11, 0               Set a11 to 0.
1686  46 00 00     j 0x40381317                Jump to 0x40381317.  [target 0x168B]
1689  0C 1B        movi.n a11, 1               Set a11 to 1.
168B  0C 0C        movi.n a12, 0               Set a12 to 0.
168D  A7 95 01     bne a5, a10, 0x4038131e     Jump to 0x4038131e if a5 differs from a10.  [target 0x1692]
1690  0C 1C        movi.n a12, 1               Set a12 to 1.
1692  A7 35 04     bltu a5, a10, 0x40381326    Jump to 0x40381326 if a5 is less than a10 (unsigned).  [target 0x169A]
1695  0C 0A        movi.n a10, 0               Set a10 to 0.
1697  46 00 00     j 0x40381328                Jump to 0x40381328.  [target 0x169C]
169A  0C 1A        movi.n a10, 1               Set a10 to 1.
169C  B0 BC 10     and a11, a12, a11           Set a11 to the bitwise AND of a12 and a11.
169F  B0 AA 20     or a10, a10, a11            Set a10 to the bitwise OR of a10 and a11.
16A2  56 4A 00     bnez a10, 0x40381336        Jump to 0x40381336 if a10 is nonzero.  [target 0x16AA]
16A5  61 7F FB     l32r a6, 0x40380130         Load the 32-bit constant 0xffedb07f into a6.  [constant at 0x04A4]
16A8  7C F5        movi.n a5, -1               Set a5 to -1.
16AA  A1 7F FB     l32r a10, 0x40380134        Load the 32-bit constant 0x00124f80 into a10.  [constant at 0x04A8]
16AD  AA A6        add.n a10, a6, a10          Add a6 and a10 into a10.
16AF  67 3A 04     bltu a10, a6, 0x40381343    Jump to 0x40381343 if a10 is less than a6 (unsigned).  [target 0x16B7]
16B2  0C 06        movi.n a6, 0                Set a6 to 0.
16B4  46 00 00     j 0x40381345                Jump to 0x40381345.  [target 0x16B9]
16B7  0C 16        movi.n a6, 1                Set a6 to 1.
16B9  6A 55        add.n a5, a5, a6            Add a5 and a6 into a5.
16BB  A2 62 12     s32i a10, a2, 72            Store the 32 bits of a10 at a2 + 72.
16BE  52 62 13     s32i a5, a2, 76             Store the 32 bits of a5 at a2 + 76.

controls/src/step.blood  ·  L83   if s.screen == 0 {
16C1  C6 10 00     j 0x40381394                Jump to 0x40381394.  [target 0x1708]

controls/src/step.blood  ·  L90   } else if small == 0 { s.screen = 2 }
16C4  88 11        l32i.n a8, a1, 4            Load 32 bits from the stack at a1 + 4 into a8.
16C6  56 78 00     bnez a8, 0x4038135d         Jump to 0x4038135d if a8 is nonzero.  [target 0x16D1]
16C9  0C 25        movi.n a5, 2                Set a5 to 2.
16CB  52 62 15     s32i a5, a2, 84             Store the 32 bits of a5 at a2 + 84.
16CE  86 0D 00     j 0x40381394                Jump to 0x40381394.  [target 0x1708]

controls/src/step.blood  ·  L91   else if s.screen == 4 && now >= s.deadline { s.screen = 6 }
16D1  52 22 15     l32i a5, a2, 84             Load 32 bits from a2 + 84 into a5.
16D4  0C 46        movi.n a6, 4                Set a6 to 4.
16D6  67 95 2E     bne a5, a6, 0x40381394      Jump to 0x40381394 if a5 differs from a6.  [target 0x1708]
16D9  62 22 12     l32i a6, a2, 72             Load 32 bits from a2 + 72 into a6.
16DC  52 22 13     l32i a5, a2, 76             Load 32 bits from a2 + 76 into a5.
16DF  67 B3 04     bgeu a3, a6, 0x40381373     Jump to 0x40381373 if a3 is at least a6 (unsigned).  [target 0x16E7]
16E2  0C 06        movi.n a6, 0                Set a6 to 0.
16E4  46 00 00     j 0x40381375                Jump to 0x40381375.  [target 0x16E9]
16E7  0C 16        movi.n a6, 1                Set a6 to 1.
16E9  0C 0A        movi.n a10, 0               Set a10 to 0.
16EB  57 94 01     bne a4, a5, 0x4038137c      Jump to 0x4038137c if a4 differs from a5.  [target 0x16F0]
16EE  0C 1A        movi.n a10, 1               Set a10 to 1.
16F0  47 35 04     bltu a5, a4, 0x40381384     Jump to 0x40381384 if a5 is less than a4 (unsigned).  [target 0x16F8]
16F3  0C 05        movi.n a5, 0                Set a5 to 0.
16F5  46 00 00     j 0x40381386                Jump to 0x40381386.  [target 0x16FA]
16F8  0C 15        movi.n a5, 1                Set a5 to 1.
16FA  60 6A 10     and a6, a10, a6             Set a6 to the bitwise AND of a10 and a6.
16FD  60 55 20     or a5, a5, a6               Set a5 to the bitwise OR of a5 and a6.
1700  16 45 00     beqz a5, 0x40381394         Jump to 0x40381394 if a5 is zero.  [target 0x1708]
1703  0C 65        movi.n a5, 6                Set a5 to 6.
1705  52 62 15     s32i a5, a2, 84             Store the 32 bits of a5 at a2 + 84.

controls/src/step.blood  ·  L92   out.total = elapsed(mut s,now)
1708  AD 02        mov.n a10, a2               Copy a2 to a10.
170A  BD 03        mov.n a11, a3               Copy a3 to a11.
170C  CD 04        mov.n a12, a4               Copy a4 to a12.
170E  65 C4 FF     call8 0x40380fe0            Call controls__elapsed using an eight-register window shift.  [target 0x1354]
1711  A9 07        s32i.n a10, a7, 0           Store the 32 bits of a10 at a7.
1713  B9 17        s32i.n a11, a7, 4           Store the 32 bits of a11 at a7 + 4.

controls/src/step.blood  ·  L93   out.lap = s.lap
1715  38 C2        l32i.n a3, a2, 48           Load 32 bits from a2 + 48 into a3.
1717  48 D2        l32i.n a4, a2, 52           Load 32 bits from a2 + 52 into a4.
1719  39 27        s32i.n a3, a7, 8            Store the 32 bits of a3 at a7 + 8.
171B  49 37        s32i.n a4, a7, 12           Store the 32 bits of a4 at a7 + 12.

controls/src/step.blood  ·  L94   out.laps = s.laps
171D  32 22 17     l32i a3, a2, 92             Load 32 bits from a2 + 92 into a3.
1720  39 47        s32i.n a3, a7, 16           Store the 32 bits of a3 at a7 + 16.

controls/src/step.blood  ·  L95   out.flags = s.running | s.screen
1722  32 22 14     l32i a3, a2, 80             Load 32 bits from a2 + 80 into a3.
1725  22 22 15     l32i a2, a2, 84             Load 32 bits from a2 + 84 into a2.
1728  20 23 20     or a2, a3, a2               Set a2 to the bitwise OR of a3 and a2.
172B  29 57        s32i.n a2, a7, 20           Store the 32 bits of a2 at a7 + 20.

controls/src/step.blood  ·  L74   pub fn step(mut s:State, now:u64, mask:u64, mut out:Sample) {
172D  1D F0        retw.n                      Return to the caller and restore its register window.

native/src/layout.blood  ·  L53   while code.len()%4!=0 {code.push_byte(0)}
172F  00           Function alignment          Zero padding for four-byte function alignment.
```

[Back to the firmware map](../bytes.md)
