# Buttons, timing and the watch face

← [Startup and sleep](02-startup.md) · [Key](README.md#reading-a-row) · [AMOLED and battery drivers](04-drivers.md) →

**`11D4–1D8B`** · Open **Buttons and clock** → **buttons** for the [eight-byte GPIO read](../../README.md#from-a-blood-line-to-eight-bytes). Then follow **step** in **Stopwatch logic** to see how a press changes the time.

<details>
<summary><code>11D4–12BB</code> &nbsp; <strong>Buttons and clock</strong> &nbsp; · &nbsp; 232 B · 4 functions</summary>

<details>
<summary><code>11D4–11F7</code> &nbsp; <strong>buttons</strong> &nbsp; · &nbsp; 36 B</summary>

[io/io.blood · L11](../../source/firmware/io/src/io.blood#L11) · 12 instructions

```
L11  pub fn buttons() -> u32 needs { Reg } {
11D4  36 41 00  entry a1, 32  | Stack 32 B

L12  let gpio = Reg.read(0x6000403c)
11D7  21 85 FC  l32r a2, 0x40380078  | a2=0x60004000 @03EC
11DA  C0 20 00  memw  | Memory barrier
11DD  28 F2     l32i.n a2, a2, 60  | Read both GPIO pins

L14  ((gpio >> 3) & 1) | (((gpio ^ 1) & 1) << 1)
11DF  20 33 41  srli a3, a2, 3  | a3=a2>>3
11E2  30 30 04  extui a3, a3, 0, 1  | a3=a3 bit 0
11E5  0C 14     movi.n a4, 1  | a4=1
11E7  40 22 30  xor a2, a2, a4  | a2=a2^a4
11EA  20 20 04  extui a2, a2, 0, 1  | a2=a2 bit 0
11ED  F0 22 11  slli a2, a2, 1  | a2=a2<<1
11F0  20 23 20  or a2, a3, a2  | a2=a3|a2

L11  pub fn buttons() -> u32 needs { Reg } {
11F3  1D F0     retw.n  | Return

11F5  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>11F8–1257</code> &nbsp; <strong>now_us</strong> &nbsp; · &nbsp; 96 B</summary>

[io/io.blood · L18](../../source/firmware/io/src/io.blood#L18) · 34 instructions

```
L18  pub fn now_us() -> u64 needs { Reg } {
11F8  36 41 00  entry a1, 32  | Stack 32 B

L21  Reg.write(0x60023004,0x40000000)
11FB  21 65 FC  l32r a2, 0x4038001c  | a2=0x60023000 @0390
11FE  31 65 FC  l32r a3, 0x40380020  | a3=0x40000000 @0394
1201  C0 20 00  memw  | Memory barrier
1204  39 12     s32i.n a3, a2, 4  | u32[a2+4]=a3

L22  while Reg.read(0x60023004) & 0x20000000 == 0 {}
1206  21 62 FC  l32r a2, 0x4038001c  | a2=0x60023000 @0390
1209  C0 20 00  memw  | Memory barrier
120C  28 12     l32i.n a2, a2, 4  | a2=u32[a2+4]
120E  31 62 FC  l32r a3, 0x40380024  | a3=0x20000000 @0398
1211  30 22 10  and a2, a2, a3  | a2=a2&a3
1214  56 22 00  bnez a2, 0x40380ea6  | If a2!=0 go 121A
1217  C6 FA FF  j 0x40380e92  | Jump 1206

L23  let lo = Reg.read(0x60023044)
121A  21 5D FC  l32r a2, 0x4038001c  | a2=0x60023000 @0390
121D  C0 20 00  memw  | Memory barrier
1220  22 22 11  l32i a2, a2, 68  | a2=u32[a2+68]

L25  let hi = Reg.read(0x60023040)
1223  31 5B FC  l32r a3, 0x4038001c  | a3=0x60023000 @0390
1226  C0 20 00  memw  | Memory barrier
1229  32 23 10  l32i a3, a3, 64  | a3=u32[a3+64]
122C  4D 03     mov.n a4, a3  | a4=a3

L26  let again = Reg.read(0x60023044)
122E  31 58 FC  l32r a3, 0x4038001c  | a3=0x60023000 @0390
1231  C0 20 00  memw  | Memory barrier
1234  32 23 11  l32i a3, a3, 68  | a3=u32[a3+68]

L27  if lo == again { return ((hi.to_u64() << 32) | lo.to_u64()) >> 4 }
1237  37 92 13  bne a2, a3, 0x40380eda  | If a2!=a3 go 124E
123A  3D 02     mov.n a3, a2  | a3=a2
123C  2D 04     mov.n a2, a4  | a2=a4
123E  20 44 41  srli a4, a2, 4  | a4=a2>>4
1241  40 22 01  slli a2, a2, 28  | a2=a2<<28
1244  30 34 41  srli a3, a3, 4  | a3=a3>>4
1247  30 22 20  or a2, a2, a3  | a2=a2|a3
124A  3D 04     mov.n a3, a4  | a3=a4
124C  1D F0     retw.n  | Return

L28  lo = again
124E  2D 03     mov.n a2, a3  | a2=a3

L24  loop {
1250  C6 F3 FF  j 0x40380eaf  | Jump 1223

L18  pub fn now_us() -> u64 needs { Reg } {
1253  00 00 00  ill  | Trap

1256  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1258–1293</code> &nbsp; <strong>timer_low</strong> &nbsp; · &nbsp; 60 B</summary>

[io/delay.blood · L6](../../source/firmware/io/src/delay.blood#L6) · 22 instructions

```
L6  fn timer_low() -> u32 needs { Reg } {
1258  36 41 00  entry a1, 32  | Stack 32 B

L7  Reg.write(0x60023004,0x40000000)
125B  21 4D FC  l32r a2, 0x4038001c  | a2=0x60023000 @0390
125E  31 4D FC  l32r a3, 0x40380020  | a3=0x40000000 @0394
1261  C0 20 00  memw  | Memory barrier
1264  39 12     s32i.n a3, a2, 4  | u32[a2+4]=a3

L8  for trial in 0..256u32 {
1266  32 A1 00  movi a3, 0x100  | a3=256
1269  0C 02     movi.n a2, 0  | a2=0
126B  37 B2 20  bgeu a2, a3, 0x40380f1b  | If a2>=a3 unsigned go 128F

L9  if Reg.read(0x60023004) & 0x20000000 != 0 {
126E  41 48 FC  l32r a4, 0x4038001c  | a4=0x60023000 @0390
1271  C0 20 00  memw  | Memory barrier
1274  48 14     l32i.n a4, a4, 4  | a4=u32[a4+4]
1276  51 48 FC  l32r a5, 0x40380024  | a5=0x20000000 @0398
1279  50 44 10  and a4, a4, a5  | a4=a4&a5
127C  16 A4 00  beqz a4, 0x40380f16  | If a4==0 go 128A

L10  return Reg.read(0x60023044)
127F  21 44 FC  l32r a2, 0x4038001c  | a2=0x60023000 @0390
1282  C0 20 00  memw  | Memory barrier
1285  22 22 11  l32i a2, a2, 68  | a2=u32[a2+68]
1288  1D F0     retw.n  | Return

L8  for trial in 0..256u32 {
128A  1B 22     addi.n a2, a2, 1  | a2=a2+1
128C  C6 F6 FF  j 0x40380ef7  | Jump 126B

L13  0
128F  0C 02     movi.n a2, 0  | a2=0

L6  fn timer_low() -> u32 needs { Reg } {
1291  1D F0     retw.n  | Return

1293  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>1294–12BB</code> &nbsp; <strong>delay_us</strong> &nbsp; · &nbsp; 40 B</summary>

[io/delay.blood · L17](../../source/firmware/io/src/delay.blood#L17) · 15 instructions

```
L17  pub fn delay_us(us:u32) needs { Reg } {
1294  36 41 00  entry a1, 32  | Stack 32 B

L18  let first = timer_low()
1297  25 FC FF  call8 0x40380ee4  | Call timer_low 1258
129A  4D 0A     mov.n a4, a10  | a4=a10

L19  let ticks = us << 4
129C  C0 32 11  slli a3, a2, 4  | a3=a2<<4

L20  for spin in 0..(ticks+256) {
129F  22 A1 00  movi a2, 0x100  | a2=256
12A2  2A 53     add.n a5, a3, a2  | a5=a3+a2
12A4  0C 02     movi.n a2, 0  | a2=0
12A6  57 B2 0F  bgeu a2, a5, 0x40380f45  | If a2>=a5 unsigned go 12B9

L21  if timer_low().wrapping_sub(first) >= ticks { return }
12A9  E5 FA FF  call8 0x40380ee4  | Call timer_low 1258
12AC  40 6A C0  sub a6, a10, a4  | a6=a10-a4
12AF  37 36 01  bltu a6, a3, 0x40380f40  | If a6<a3 unsigned go 12B4
12B2  1D F0     retw.n  | Return

L20  for spin in 0..(ticks+256) {
12B4  1B 22     addi.n a2, a2, 1  | a2=a2+1
12B6  06 FB FF  j 0x40380f32  | Jump 12A6

L17  pub fn delay_us(us:u32) needs { Reg } {
12B9  1D F0     retw.n  | Return

12BB  00        Align next function to 4 bytes
```

</details>

</details>


<details>
<summary><code>12BC–172F</code> &nbsp; <strong>Stopwatch logic</strong> &nbsp; · &nbsp; 1,140 B · 4 functions</summary>

<details>
<summary><code>12BC–1353</code> &nbsp; <strong>edge</strong> &nbsp; · &nbsp; 152 B</summary>

[controls/step.blood · L18](../../source/firmware/controls/src/step.blood#L18) · 62 instructions

```
L18  fn edge(mut k:Key, down:u32, now:u64) -> bool {
12BC  36 41 00  entry a1, 32  | Stack 32 B

L20  if k.raw != down {
12BF  68 22     l32i.n a6, a2, 8  | a6=u32[a2+8]
12C1  37 16 0C  beq a6, a3, 0x40380f5d  | If a6==a3 go 12D1

L21  if k.stable == 0 { k.stable = down }
12C4  68 32     l32i.n a6, a2, 12  | a6=u32[a2+12]
12C6  56 16 00  bnez a6, 0x40380f57  | If a6!=0 go 12CB
12C9  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L22  k.raw = down
12CB  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3

L23  k.changed = now
12CD  49 02     s32i.n a4, a2, 0  | u32[a2]=a4
12CF  59 12     s32i.n a5, a2, 4  | u32[a2+4]=a5

L25  if k.raw != k.stable && now >= k.changed && now-k.changed >= 12000 {
12D1  68 22     l32i.n a6, a2, 8  | a6=u32[a2+8]
12D3  78 32     l32i.n a7, a2, 12  | a7=u32[a2+12]
12D5  77 16 77  beq a6, a7, 0x40380fdc  | If a6==a7 go 1350
12D8  78 02     l32i.n a7, a2, 0  | a7=u32[a2]
12DA  68 12     l32i.n a6, a2, 4  | a6=u32[a2+4]
12DC  77 B4 04  bgeu a4, a7, 0x40380f70  | If a4>=a7 unsigned go 12E4
12DF  0C 07     movi.n a7, 0  | a7=0
12E1  46 00 00  j 0x40380f72  | Jump 12E6
12E4  0C 17     movi.n a7, 1  | a7=1
12E6  0C 0A     movi.n a10, 0  | a10=0
12E8  67 95 01  bne a5, a6, 0x40380f79  | If a5!=a6 go 12ED
12EB  0C 1A     movi.n a10, 1  | a10=1
12ED  57 36 04  bltu a6, a5, 0x40380f81  | If a6<a5 unsigned go 12F5
12F0  0C 06     movi.n a6, 0  | a6=0
12F2  46 00 00  j 0x40380f83  | Jump 12F7
12F5  0C 16     movi.n a6, 1  | a6=1
12F7  70 7A 10  and a7, a10, a7  | a7=a10&a7
12FA  70 66 20  or a6, a6, a7  | a6=a6|a7
12FD  16 F6 04  beqz a6, 0x40380fdc  | If a6==0 go 1350
1300  68 02     l32i.n a6, a2, 0  | a6=u32[a2]
1302  78 12     l32i.n a7, a2, 4  | a7=u32[a2+4]
1304  60 A4 C0  sub a10, a4, a6  | a10=a4-a6
1307  67 34 04  bltu a4, a6, 0x40380f9b  | If a4<a6 unsigned go 130F
130A  0C 04     movi.n a4, 0  | a4=0
130C  46 00 00  j 0x40380f9d  | Jump 1311
130F  0C 14     movi.n a4, 1  | a4=1
1311  70 55 C0  sub a5, a5, a7  | a5=a5-a7
1314  40 45 C0  sub a4, a5, a4  | a4=a5-a4
1317  51 5E FC  l32r a5, 0x4038011c  | a5=0x2EE0 @0490
131A  0C 06     movi.n a6, 0  | a6=0
131C  57 BA 04  bgeu a10, a5, 0x40380fb0  | If a10>=a5 unsigned go 1324
131F  0C 05     movi.n a5, 0  | a5=0
1321  46 00 00  j 0x40380fb2  | Jump 1326
1324  0C 15     movi.n a5, 1  | a5=1
1326  0C 07     movi.n a7, 0  | a7=0
1328  56 14 00  bnez a4, 0x40380fb9  | If a4!=0 go 132D
132B  0C 17     movi.n a7, 1  | a7=1
132D  47 36 04  bltu a6, a4, 0x40380fc1  | If a6<a4 unsigned go 1335
1330  0C 04     movi.n a4, 0  | a4=0
1332  46 00 00  j 0x40380fc3  | Jump 1337
1335  0C 14     movi.n a4, 1  | a4=1
1337  50 57 10  and a5, a7, a5  | a5=a7&a5
133A  50 44 20  or a4, a4, a5  | a4=a4|a5
133D  16 F4 00  beqz a4, 0x40380fdc  | If a4==0 go 1350

L26  k.stable = down
1340  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L27  return down == 2
1342  0C 22     movi.n a2, 2  | a2=2
1344  27 13 04  beq a3, a2, 0x40380fd8  | If a3==a2 go 134C
1347  0C 02     movi.n a2, 0  | a2=0
1349  46 00 00  j 0x40380fda  | Jump 134E
134C  0C 12     movi.n a2, 1  | a2=1
134E  1D F0     retw.n  | Return

L29  false
1350  0C 02     movi.n a2, 0  | a2=0

L18  fn edge(mut k:Key, down:u32, now:u64) -> bool {
1352  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1354–140F</code> &nbsp; <strong>elapsed</strong> &nbsp; · &nbsp; 188 B</summary>

[controls/step.blood · L33](../../source/firmware/controls/src/step.blood#L33) · 77 instructions

```
L33  fn elapsed(mut s:State, t:u64) -> u64 {
1354  36 41 00  entry a1, 32  | Stack 32 B

L34  if s.running == 0 || t < s.start { return s.bank }
1357  52 22 14  l32i a5, a2, 80  | a5=u32[a2+80]
135A  16 75 02  beqz a5, 0x40381011  | If a5==0 go 1385
135D  68 A2     l32i.n a6, a2, 40  | a6=u32[a2+40]
135F  58 B2     l32i.n a5, a2, 44  | a5=u32[a2+44]
1361  67 33 04  bltu a3, a6, 0x40380ff5  | If a3<a6 unsigned go 1369
1364  0C 06     movi.n a6, 0  | a6=0
1366  46 00 00  j 0x40380ff7  | Jump 136B
1369  0C 16     movi.n a6, 1  | a6=1
136B  0C 07     movi.n a7, 0  | a7=0
136D  57 94 01  bne a4, a5, 0x40380ffe  | If a4!=a5 go 1372
1370  0C 17     movi.n a7, 1  | a7=1
1372  57 34 04  bltu a4, a5, 0x40381006  | If a4<a5 unsigned go 137A
1375  0C 05     movi.n a5, 0  | a5=0
1377  46 00 00  j 0x40381008  | Jump 137C
137A  0C 15     movi.n a5, 1  | a5=1
137C  60 67 10  and a6, a7, a6  | a6=a7&a6
137F  60 55 20  or a5, a5, a6  | a5=a5|a6
1382  16 B5 00  beqz a5, 0x4038101d  | If a5==0 go 1391
1385  38 82     l32i.n a3, a2, 32  | a3=u32[a2+32]
1387  28 92     l32i.n a2, a2, 36  | a2=u32[a2+36]
1389  8D 03     mov.n a8, a3  | a8=a3
138B  3D 02     mov.n a3, a2  | a3=a2
138D  2D 08     mov.n a2, a8  | a2=a8
138F  1D F0     retw.n  | Return

L35  let delta = t-s.start
1391  58 A2     l32i.n a5, a2, 40  | a5=u32[a2+40]
1393  68 B2     l32i.n a6, a2, 44  | a6=u32[a2+44]
1395  50 73 C0  sub a7, a3, a5  | a7=a3-a5
1398  57 33 04  bltu a3, a5, 0x4038102c  | If a3<a5 unsigned go 13A0
139B  0C 03     movi.n a3, 0  | a3=0
139D  46 00 00  j 0x4038102e  | Jump 13A2
13A0  0C 13     movi.n a3, 1  | a3=1
13A2  60 44 C0  sub a4, a4, a6  | a4=a4-a6
13A5  30 34 C0  sub a3, a4, a3  | a3=a4-a3
13A8  4D 07     mov.n a4, a7  | a4=a7

L15  priv const CAP:u64 = 359999990000
13AA  51 3C FC  l32r a5, 0x40380128  | a5=0xD1ABE8F0 @049C
13AD  5C 37     movi.n a7, 83  | a7=83

L36  if delta < CAP-s.bank { return s.bank+delta }
13AF  68 82     l32i.n a6, a2, 32  | a6=u32[a2+32]
13B1  A8 92     l32i.n a10, a2, 36  | a10=u32[a2+36]
13B3  60 B5 C0  sub a11, a5, a6  | a11=a5-a6
13B6  67 35 04  bltu a5, a6, 0x4038104a  | If a5<a6 unsigned go 13BE
13B9  0C 05     movi.n a5, 0  | a5=0
13BB  46 00 00  j 0x4038104c  | Jump 13C0
13BE  0C 15     movi.n a5, 1  | a5=1
13C0  A0 67 C0  sub a6, a7, a10  | a6=a7-a10
13C3  50 56 C0  sub a5, a6, a5  | a5=a6-a5
13C6  0C 06     movi.n a6, 0  | a6=0
13C8  B7 B4 01  bgeu a4, a11, 0x40381059  | If a4>=a11 unsigned go 13CD
13CB  0C 16     movi.n a6, 1  | a6=1
13CD  0C 07     movi.n a7, 0  | a7=0
13CF  57 93 01  bne a3, a5, 0x40381060  | If a3!=a5 go 13D4
13D2  0C 17     movi.n a7, 1  | a7=1
13D4  57 33 04  bltu a3, a5, 0x40381068  | If a3<a5 unsigned go 13DC
13D7  0C 05     movi.n a5, 0  | a5=0
13D9  46 00 00  j 0x4038106a  | Jump 13DE
13DC  0C 15     movi.n a5, 1  | a5=1
13DE  60 67 10  and a6, a7, a6  | a6=a7&a6
13E1  60 55 20  or a5, a5, a6  | a5=a5|a6
13E4  16 25 01  beqz a5, 0x40381086  | If a5==0 go 13FA
13E7  58 82     l32i.n a5, a2, 32  | a5=u32[a2+32]
13E9  68 92     l32i.n a6, a2, 36  | a6=u32[a2+36]
13EB  4A 25     add.n a2, a5, a4  | a2=a5+a4
13ED  0C 04     movi.n a4, 0  | a4=0
13EF  57 B2 01  bgeu a2, a5, 0x40381080  | If a2>=a5 unsigned go 13F4
13F2  0C 14     movi.n a4, 1  | a4=1
13F4  3A 36     add.n a3, a6, a3  | a3=a6+a3
13F6  4A 33     add.n a3, a3, a4  | a3=a3+a4
13F8  1D F0     retw.n  | Return

L37  s.running = 0
13FA  0C 03     movi.n a3, 0  | a3=0
13FC  32 62 14  s32i a3, a2, 80  | u32[a2+80]=a3

L15  priv const CAP:u64 = 359999990000
13FF  31 27 FC  l32r a3, 0x40380128  | a3=0xD1ABE8F0 @049C
1402  5C 34     movi.n a4, 83  | a4=83

L38  s.bank = CAP
1404  39 82     s32i.n a3, a2, 32  | u32[a2+32]=a3
1406  49 92     s32i.n a4, a2, 36  | u32[a2+36]=a4

L15  priv const CAP:u64 = 359999990000
1408  21 25 FC  l32r a2, 0x40380128  | a2=0xD1ABE8F0 @049C
140B  5C 33     movi.n a3, 83  | a3=83

L33  fn elapsed(mut s:State, t:u64) -> u64 {
140D  1D F0     retw.n  | Return

140F  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>1410–151B</code> &nbsp; <strong>press</strong> &nbsp; · &nbsp; 268 B</summary>

[controls/step.blood · L43](../../source/firmware/controls/src/step.blood#L43) · 108 instructions

```
L43  fn press(mut s:State, large:bool, t:u64) {
1410  36 41 00  entry a1, 32  | Stack 32 B

L44  if s.screen != 0 {
1413  62 22 15  l32i a6, a2, 84  | a6=u32[a2+84]
1416  16 96 00  beqz a6, 0x403810af  | If a6==0 go 1423

L45  s.screen = 0
1419  0C 06     movi.n a6, 0  | a6=0
141B  62 62 15  s32i a6, a2, 84  | u32[a2+84]=a6

L46  if !large { return }
141E  56 13 00  bnez a3, 0x403810af  | If a3!=0 go 1423
1421  1D F0     retw.n  | Return

L48  let time = elapsed(mut s,t)
1423  AD 02     mov.n a10, a2  | a10=a2
1425  BD 04     mov.n a11, a4  | a11=a4
1427  CD 05     mov.n a12, a5  | a12=a5
1429  A5 F2 FF  call8 0x40380fe0  | Call elapsed 1354
142C  7D 0A     mov.n a7, a10  | a7=a10
142E  6D 0B     mov.n a6, a11  | a6=a11

L49  s.holding = 0
1430  0C 0A     movi.n a10, 0  | a10=0
1432  A2 62 16  s32i a10, a2, 88  | u32[a2+88]=a10

L50  if large {
1435  16 63 04  beqz a3, 0x4038110b  | If a3==0 go 147F

L51  if s.running != 0 {
1438  32 22 14  l32i a3, a2, 80  | a3=u32[a2+80]
143B  16 B3 00  beqz a3, 0x403810d6  | If a3==0 go 144A

L52  s.bank = time
143E  79 82     s32i.n a7, a2, 32  | u32[a2+32]=a7
1440  69 92     s32i.n a6, a2, 36  | u32[a2+36]=a6

L53  s.running = 0
1442  0C 03     movi.n a3, 0  | a3=0
1444  32 62 14  s32i a3, a2, 80  | u32[a2+80]=a3

L51  if s.running != 0 {
1447  46 0C 00  j 0x40381108  | Jump 147C

L15  priv const CAP:u64 = 359999990000
144A  A1 14 FC  l32r a10, 0x40380128  | a10=0xD1ABE8F0 @049C
144D  5C 33     movi.n a3, 83  | a3=83

L54  } else if time < CAP {
144F  A7 37 04  bltu a7, a10, 0x403810e3  | If a7<a10 unsigned go 1457
1452  0C 07     movi.n a7, 0  | a7=0
1454  46 00 00  j 0x403810e5  | Jump 1459
1457  0C 17     movi.n a7, 1  | a7=1
1459  0C 0A     movi.n a10, 0  | a10=0
145B  37 96 01  bne a6, a3, 0x403810ec  | If a6!=a3 go 1460
145E  0C 1A     movi.n a10, 1  | a10=1
1460  37 36 04  bltu a6, a3, 0x403810f4  | If a6<a3 unsigned go 1468
1463  0C 03     movi.n a3, 0  | a3=0
1465  46 00 00  j 0x403810f6  | Jump 146A
1468  0C 13     movi.n a3, 1  | a3=1
146A  70 6A 10  and a6, a10, a7  | a6=a10&a7
146D  60 33 20  or a3, a3, a6  | a3=a3|a6
1470  16 83 00  beqz a3, 0x40381108  | If a3==0 go 147C

L55  s.start = t
1473  49 A2     s32i.n a4, a2, 40  | u32[a2+40]=a4
1475  59 B2     s32i.n a5, a2, 44  | u32[a2+44]=a5

L56  s.running = 1
1477  0C 13     movi.n a3, 1  | a3=1
1479  32 62 14  s32i a3, a2, 80  | u32[a2+80]=a3

L50  if large {
147C  46 26 00  j 0x403811a5  | Jump 1519

L58  } else if s.running != 0 {
147F  32 22 14  l32i a3, a2, 80  | a3=u32[a2+80]
1482  16 23 06  beqz a3, 0x40381174  | If a3==0 go 14E8

L59  s.lap = if time > s.split { time-s.split } else { 0 }
1485  48 E2     l32i.n a4, a2, 56  | a4=u32[a2+56]
1487  38 F2     l32i.n a3, a2, 60  | a3=u32[a2+60]
1489  77 34 04  bltu a4, a7, 0x4038111d  | If a4<a7 unsigned go 1491
148C  0C 04     movi.n a4, 0  | a4=0
148E  46 00 00  j 0x4038111f  | Jump 1493
1491  0C 14     movi.n a4, 1  | a4=1
1493  0C 05     movi.n a5, 0  | a5=0
1495  67 93 01  bne a3, a6, 0x40381126  | If a3!=a6 go 149A
1498  0C 15     movi.n a5, 1  | a5=1
149A  67 33 04  bltu a3, a6, 0x4038112e  | If a3<a6 unsigned go 14A2
149D  0C 03     movi.n a3, 0  | a3=0
149F  46 00 00  j 0x40381130  | Jump 14A4
14A2  0C 13     movi.n a3, 1  | a3=1
14A4  40 45 10  and a4, a5, a4  | a4=a5&a4
14A7  40 33 20  or a3, a3, a4  | a3=a3|a4
14AA  16 B3 01  beqz a3, 0x40381155  | If a3==0 go 14C9
14AD  38 E2     l32i.n a3, a2, 56  | a3=u32[a2+56]
14AF  48 F2     l32i.n a4, a2, 60  | a4=u32[a2+60]
14B1  30 57 C0  sub a5, a7, a3  | a5=a7-a3
14B4  37 37 04  bltu a7, a3, 0x40381148  | If a7<a3 unsigned go 14BC
14B7  0C 03     movi.n a3, 0  | a3=0
14B9  46 00 00  j 0x4038114a  | Jump 14BE
14BC  0C 13     movi.n a3, 1  | a3=1
14BE  40 46 C0  sub a4, a6, a4  | a4=a6-a4
14C1  30 44 C0  sub a4, a4, a3  | a4=a4-a3
14C4  3D 05     mov.n a3, a5  | a3=a5
14C6  C6 00 00  j 0x40381159  | Jump 14CD
14C9  0C 03     movi.n a3, 0  | a3=0
14CB  0C 04     movi.n a4, 0  | a4=0
14CD  39 C2     s32i.n a3, a2, 48  | u32[a2+48]=a3
14CF  49 D2     s32i.n a4, a2, 52  | u32[a2+52]=a4

L60  s.split = time
14D1  79 E2     s32i.n a7, a2, 56  | u32[a2+56]=a7
14D3  69 F2     s32i.n a6, a2, 60  | u32[a2+60]=a6

L61  if s.laps < 0xffffffff { s.laps += 1 }
14D5  32 22 17  l32i a3, a2, 92  | a3=u32[a2+92]
14D8  7C F4     movi.n a4, -1  | a4=-1
14DA  47 B3 07  bgeu a3, a4, 0x40381171  | If a3>=a4 unsigned go 14E5
14DD  32 22 17  l32i a3, a2, 92  | a3=u32[a2+92]
14E0  1B 33     addi.n a3, a3, 1  | a3=a3+1
14E2  32 62 17  s32i a3, a2, 92  | u32[a2+92]=a3

L58  } else if s.running != 0 {
14E5  06 0C 00  j 0x403811a5  | Jump 1519

L62  } else if time != 0 {
14E8  60 37 20  or a3, a7, a6  | a3=a7|a6
14EB  16 F3 01  beqz a3, 0x4038119a  | If a3==0 go 150E

L63  s.bank = 0
14EE  0C 03     movi.n a3, 0  | a3=0
14F0  0C 04     movi.n a4, 0  | a4=0
14F2  39 82     s32i.n a3, a2, 32  | u32[a2+32]=a3
14F4  49 92     s32i.n a4, a2, 36  | u32[a2+36]=a4

L64  s.lap = 0
14F6  0C 03     movi.n a3, 0  | a3=0
14F8  0C 04     movi.n a4, 0  | a4=0
14FA  39 C2     s32i.n a3, a2, 48  | u32[a2+48]=a3
14FC  49 D2     s32i.n a4, a2, 52  | u32[a2+52]=a4

L65  s.split = 0
14FE  0C 03     movi.n a3, 0  | a3=0
1500  0C 04     movi.n a4, 0  | a4=0
1502  39 E2     s32i.n a3, a2, 56  | u32[a2+56]=a3
1504  49 F2     s32i.n a4, a2, 60  | u32[a2+60]=a4

L66  s.laps = 0
1506  0C 03     movi.n a3, 0  | a3=0
1508  32 62 17  s32i a3, a2, 92  | u32[a2+92]=a3

L62  } else if time != 0 {
150B  86 02 00  j 0x403811a5  | Jump 1519

L68  s.holding = 1
150E  0C 13     movi.n a3, 1  | a3=1
1510  32 62 16  s32i a3, a2, 88  | u32[a2+88]=a3

L69  s.held = t
1513  42 62 10  s32i a4, a2, 64  | u32[a2+64]=a4
1516  52 62 11  s32i a5, a2, 68  | u32[a2+68]=a5

L43  fn press(mut s:State, large:bool, t:u64) {
1519  1D F0     retw.n  | Return

151B  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>151C–172F</code> &nbsp; <strong>step</strong> &nbsp; · &nbsp; 532 B</summary>

[controls/step.blood · L74](../../source/firmware/controls/src/step.blood#L74) · 213 instructions

```
L74  pub fn step(mut s:State, now:u64, mask:u64, mut out:Sample) {
151C  36 81 00  entry a1, 64  | Stack 64 B

L75  let small = ((mask >> 1) & 1).to_u32()
151F  10 66 01  slli a6, a6, 31  | a6=a6<<31
1522  50 A1 41  srli a10, a5, 1  | a10=a5>>1
1525  A0 66 20  or a6, a6, a10  | a6=a6|a10
1528  60 60 04  extui a6, a6, 0, 1  | a6=a6 bit 0
152B  8D 06     mov.n a8, a6  | a8=a6
152D  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L76  let a = edge(mut s.left,(mask & 1).to_u32()+1,now)
152F  50 50 04  extui a5, a5, 0, 1  | a5=a5 bit 0
1532  1B B5     addi.n a11, a5, 1  | a11=a5+1
1534  AD 02     mov.n a10, a2  | a10=a2
1536  CD 03     mov.n a12, a3  | a12=a3
1538  DD 04     mov.n a13, a4  | a13=a4
153A  25 D8 FF  call8 0x40380f48  | Call edge 12BC
153D  8D 0A     mov.n a8, a10  | a8=a10
153F  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8

L77  let b = edge(mut s.right,small+1,now)
1541  A2 C2 10  addi a10, a2, 16  | a10=a2+16
1544  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
1546  1B B8     addi.n a11, a8, 1  | a11=a8+1
1548  CD 03     mov.n a12, a3  | a12=a3
154A  DD 04     mov.n a13, a4  | a13=a4
154C  E5 D6 FF  call8 0x40380f48  | Call edge 12BC
154F  8D 0A     mov.n a8, a10  | a8=a10
1551  89 41     s32i.n a8, a1, 16  | u32[a1+16]=a8

L78  let l = s.left.changed
1553  58 02     l32i.n a5, a2, 0  | a5=u32[a2]
1555  68 12     l32i.n a6, a2, 4  | a6=u32[a2+4]
1557  8D 05     mov.n a8, a5  | a8=a5
1559  89 31     s32i.n a8, a1, 12  | u32[a1+12]=a8

L79  let r = s.right.changed
155B  52 C2 10  addi a5, a2, 16  | a5=a2+16
155E  A8 05     l32i.n a10, a5, 0  | a10=u32[a5]
1560  58 15     l32i.n a5, a5, 4  | a5=u32[a5+4]
1562  8D 0A     mov.n a8, a10  | a8=a10
1564  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L80  if b && (!a || r < l) { press(mut s,false,r) }
1566  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
1568  16 18 03  beqz a8, 0x40381229  | If a8==0 go 159D
156B  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
156D  16 18 02  beqz a8, 0x4038121e  | If a8==0 go 1592
1570  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
1572  98 31     l32i.n a9, a1, 12  | a9=u32[a1+12]
1574  0C 0A     movi.n a10, 0  | a10=0
1576  97 B8 01  bgeu a8, a9, 0x40381207  | If a8>=a9 unsigned go 157B
1579  0C 1A     movi.n a10, 1  | a10=1
157B  0C 0B     movi.n a11, 0  | a11=0
157D  67 95 01  bne a5, a6, 0x4038120e  | If a5!=a6 go 1582
1580  0C 1B     movi.n a11, 1  | a11=1
1582  0C 0C     movi.n a12, 0  | a12=0
1584  67 B5 01  bgeu a5, a6, 0x40381215  | If a5>=a6 unsigned go 1589
1587  0C 1C     movi.n a12, 1  | a12=1
1589  A0 AB 10  and a10, a11, a10  | a10=a11&a10
158C  A0 AC 20  or a10, a12, a10  | a10=a12|a10
158F  16 AA 00  beqz a10, 0x40381229  | If a10==0 go 159D
1592  0C 0B     movi.n a11, 0  | a11=0
1594  AD 02     mov.n a10, a2  | a10=a2
1596  C8 01     l32i.n a12, a1, 0  | a12=u32[a1]
1598  DD 05     mov.n a13, a5  | a13=a5
159A  65 E7 FF  call8 0x4038109c  | Call press 1410

L81  if a { press(mut s,true,l) }
159D  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
159F  16 A8 00  beqz a8, 0x40381239  | If a8==0 go 15AD
15A2  0C 1B     movi.n a11, 1  | a11=1
15A4  AD 02     mov.n a10, a2  | a10=a2
15A6  C8 31     l32i.n a12, a1, 12  | a12=u32[a1+12]
15A8  DD 06     mov.n a13, a6  | a13=a6
15AA  65 E6 FF  call8 0x4038109c  | Call press 1410

L82  if a && b && r >= l { press(mut s,false,r) }
15AD  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
15AF  16 48 03  beqz a8, 0x40381273  | If a8==0 go 15E7
15B2  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
15B4  16 F8 02  beqz a8, 0x40381273  | If a8==0 go 15E7
15B7  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
15B9  98 31     l32i.n a9, a1, 12  | a9=u32[a1+12]
15BB  0C 0A     movi.n a10, 0  | a10=0
15BD  97 38 01  bltu a8, a9, 0x4038124e  | If a8<a9 unsigned go 15C2
15C0  0C 1A     movi.n a10, 1  | a10=1
15C2  0C 0B     movi.n a11, 0  | a11=0
15C4  67 95 01  bne a5, a6, 0x40381255  | If a5!=a6 go 15C9
15C7  0C 1B     movi.n a11, 1  | a11=1
15C9  57 36 04  bltu a6, a5, 0x4038125d  | If a6<a5 unsigned go 15D1
15CC  0C 06     movi.n a6, 0  | a6=0
15CE  46 00 00  j 0x4038125f  | Jump 15D3
15D1  0C 16     movi.n a6, 1  | a6=1
15D3  A0 AB 10  and a10, a11, a10  | a10=a11&a10
15D6  A0 66 20  or a6, a6, a10  | a6=a6|a10
15D9  16 A6 00  beqz a6, 0x40381273  | If a6==0 go 15E7
15DC  0C 0B     movi.n a11, 0  | a11=0
15DE  AD 02     mov.n a10, a2  | a10=a2
15E0  C8 01     l32i.n a12, a1, 0  | a12=u32[a1]
15E2  DD 05     mov.n a13, a5  | a13=a5
15E4  A5 E2 FF  call8 0x4038109c  | Call press 1410

L83  if s.screen == 0 {
15E7  52 22 15  l32i a5, a2, 84  | a5=u32[a2+84]
15EA  56 65 0D  bnez a5, 0x40381350  | If a5!=0 go 16C4

L84  if small == 0 { s.holding = 0 }
15ED  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
15EF  56 78 00  bnez a8, 0x40381286  | If a8!=0 go 15FA
15F2  0C 05     movi.n a5, 0  | a5=0
15F4  52 62 16  s32i a5, a2, 88  | u32[a2+88]=a5
15F7  86 31 00  j 0x4038134d  | Jump 16C1

L85  else if s.holding != 0 && now >= s.held && now-s.held >= 600000 {
15FA  52 22 16  l32i a5, a2, 88  | a5=u32[a2+88]
15FD  16 05 0C  beqz a5, 0x4038134d  | If a5==0 go 16C1
1600  62 22 10  l32i a6, a2, 64  | a6=u32[a2+64]
1603  52 22 11  l32i a5, a2, 68  | a5=u32[a2+68]
1606  67 B3 04  bgeu a3, a6, 0x4038129a  | If a3>=a6 unsigned go 160E
1609  0C 06     movi.n a6, 0  | a6=0
160B  46 00 00  j 0x4038129c  | Jump 1610
160E  0C 16     movi.n a6, 1  | a6=1
1610  0C 0A     movi.n a10, 0  | a10=0
1612  57 94 01  bne a4, a5, 0x403812a3  | If a4!=a5 go 1617
1615  0C 1A     movi.n a10, 1  | a10=1
1617  47 35 04  bltu a5, a4, 0x403812ab  | If a5<a4 unsigned go 161F
161A  0C 05     movi.n a5, 0  | a5=0
161C  46 00 00  j 0x403812ad  | Jump 1621
161F  0C 15     movi.n a5, 1  | a5=1
1621  60 6A 10  and a6, a10, a6  | a6=a10&a6
1624  60 55 20  or a5, a5, a6  | a5=a5|a6
1627  16 65 09  beqz a5, 0x4038134d  | If a5==0 go 16C1
162A  52 22 10  l32i a5, a2, 64  | a5=u32[a2+64]
162D  62 22 11  l32i a6, a2, 68  | a6=u32[a2+68]
1630  50 A3 C0  sub a10, a3, a5  | a10=a3-a5
1633  57 33 04  bltu a3, a5, 0x403812c7  | If a3<a5 unsigned go 163B
1636  0C 05     movi.n a5, 0  | a5=0
1638  46 00 00  j 0x403812c9  | Jump 163D
163B  0C 15     movi.n a5, 1  | a5=1
163D  60 64 C0  sub a6, a4, a6  | a6=a4-a6
1640  50 56 C0  sub a5, a6, a5  | a5=a6-a5
1643  61 97 FB  l32r a6, 0x4038012c  | a6=0x927C0 @04A0
1646  0C 0B     movi.n a11, 0  | a11=0
1648  67 BA 04  bgeu a10, a6, 0x403812dc  | If a10>=a6 unsigned go 1650
164B  0C 06     movi.n a6, 0  | a6=0
164D  46 00 00  j 0x403812de  | Jump 1652
1650  0C 16     movi.n a6, 1  | a6=1
1652  0C 0A     movi.n a10, 0  | a10=0
1654  56 15 00  bnez a5, 0x403812e5  | If a5!=0 go 1659
1657  0C 1A     movi.n a10, 1  | a10=1
1659  57 3B 04  bltu a11, a5, 0x403812ed  | If a11<a5 unsigned go 1661
165C  0C 05     movi.n a5, 0  | a5=0
165E  46 00 00  j 0x403812ef  | Jump 1663
1661  0C 15     movi.n a5, 1  | a5=1
1663  60 6A 10  and a6, a10, a6  | a6=a10&a6
1666  60 55 20  or a5, a5, a6  | a5=a5|a6
1669  16 45 05  beqz a5, 0x4038134d  | If a5==0 go 16C1

L86  s.holding = 0
166C  0C 05     movi.n a5, 0  | a5=0
166E  52 62 16  s32i a5, a2, 88  | u32[a2+88]=a5

L87  s.screen = 4
1671  0C 45     movi.n a5, 4  | a5=4
1673  52 62 15  s32i a5, a2, 84  | u32[a2+84]=a5

L88  s.deadline = std.num.min(s.held,18446744073708351615u64)+1200000
1676  62 22 10  l32i a6, a2, 64  | a6=u32[a2+64]
1679  52 22 11  l32i a5, a2, 68  | a5=u32[a2+68]
167C  B1 8A FB  l32r a11, 0x40380130  | a11=0xFFEDB07F @04A4
167F  7C FA     movi.n a10, -1  | a10=-1
1681  B7 36 04  bltu a6, a11, 0x40381315  | If a6<a11 unsigned go 1689
1684  0C 0B     movi.n a11, 0  | a11=0
1686  46 00 00  j 0x40381317  | Jump 168B
1689  0C 1B     movi.n a11, 1  | a11=1
168B  0C 0C     movi.n a12, 0  | a12=0
168D  A7 95 01  bne a5, a10, 0x4038131e  | If a5!=a10 go 1692
1690  0C 1C     movi.n a12, 1  | a12=1
1692  A7 35 04  bltu a5, a10, 0x40381326  | If a5<a10 unsigned go 169A
1695  0C 0A     movi.n a10, 0  | a10=0
1697  46 00 00  j 0x40381328  | Jump 169C
169A  0C 1A     movi.n a10, 1  | a10=1
169C  B0 BC 10  and a11, a12, a11  | a11=a12&a11
169F  B0 AA 20  or a10, a10, a11  | a10=a10|a11
16A2  56 4A 00  bnez a10, 0x40381336  | If a10!=0 go 16AA
16A5  61 7F FB  l32r a6, 0x40380130  | a6=0xFFEDB07F @04A4
16A8  7C F5     movi.n a5, -1  | a5=-1
16AA  A1 7F FB  l32r a10, 0x40380134  | a10=0x124F80 @04A8
16AD  AA A6     add.n a10, a6, a10  | a10=a6+a10
16AF  67 3A 04  bltu a10, a6, 0x40381343  | If a10<a6 unsigned go 16B7
16B2  0C 06     movi.n a6, 0  | a6=0
16B4  46 00 00  j 0x40381345  | Jump 16B9
16B7  0C 16     movi.n a6, 1  | a6=1
16B9  6A 55     add.n a5, a5, a6  | a5=a5+a6
16BB  A2 62 12  s32i a10, a2, 72  | u32[a2+72]=a10
16BE  52 62 13  s32i a5, a2, 76  | u32[a2+76]=a5

L83  if s.screen == 0 {
16C1  C6 10 00  j 0x40381394  | Jump 1708

L90  } else if small == 0 { s.screen = 2 }
16C4  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
16C6  56 78 00  bnez a8, 0x4038135d  | If a8!=0 go 16D1
16C9  0C 25     movi.n a5, 2  | a5=2
16CB  52 62 15  s32i a5, a2, 84  | u32[a2+84]=a5
16CE  86 0D 00  j 0x40381394  | Jump 1708

L91  else if s.screen == 4 && now >= s.deadline { s.screen = 6 }
16D1  52 22 15  l32i a5, a2, 84  | a5=u32[a2+84]
16D4  0C 46     movi.n a6, 4  | a6=4
16D6  67 95 2E  bne a5, a6, 0x40381394  | If a5!=a6 go 1708
16D9  62 22 12  l32i a6, a2, 72  | a6=u32[a2+72]
16DC  52 22 13  l32i a5, a2, 76  | a5=u32[a2+76]
16DF  67 B3 04  bgeu a3, a6, 0x40381373  | If a3>=a6 unsigned go 16E7
16E2  0C 06     movi.n a6, 0  | a6=0
16E4  46 00 00  j 0x40381375  | Jump 16E9
16E7  0C 16     movi.n a6, 1  | a6=1
16E9  0C 0A     movi.n a10, 0  | a10=0
16EB  57 94 01  bne a4, a5, 0x4038137c  | If a4!=a5 go 16F0
16EE  0C 1A     movi.n a10, 1  | a10=1
16F0  47 35 04  bltu a5, a4, 0x40381384  | If a5<a4 unsigned go 16F8
16F3  0C 05     movi.n a5, 0  | a5=0
16F5  46 00 00  j 0x40381386  | Jump 16FA
16F8  0C 15     movi.n a5, 1  | a5=1
16FA  60 6A 10  and a6, a10, a6  | a6=a10&a6
16FD  60 55 20  or a5, a5, a6  | a5=a5|a6
1700  16 45 00  beqz a5, 0x40381394  | If a5==0 go 1708
1703  0C 65     movi.n a5, 6  | a5=6
1705  52 62 15  s32i a5, a2, 84  | u32[a2+84]=a5

L92  out.total = elapsed(mut s,now)
1708  AD 02     mov.n a10, a2  | a10=a2
170A  BD 03     mov.n a11, a3  | a11=a3
170C  CD 04     mov.n a12, a4  | a12=a4
170E  65 C4 FF  call8 0x40380fe0  | Call elapsed 1354
1711  A9 07     s32i.n a10, a7, 0  | u32[a7]=a10
1713  B9 17     s32i.n a11, a7, 4  | u32[a7+4]=a11

L93  out.lap = s.lap
1715  38 C2     l32i.n a3, a2, 48  | a3=u32[a2+48]
1717  48 D2     l32i.n a4, a2, 52  | a4=u32[a2+52]
1719  39 27     s32i.n a3, a7, 8  | u32[a7+8]=a3
171B  49 37     s32i.n a4, a7, 12  | u32[a7+12]=a4

L94  out.laps = s.laps
171D  32 22 17  l32i a3, a2, 92  | a3=u32[a2+92]
1720  39 47     s32i.n a3, a7, 16  | u32[a7+16]=a3

L95  out.flags = s.running | s.screen
1722  32 22 14  l32i a3, a2, 80  | a3=u32[a2+80]
1725  22 22 15  l32i a2, a2, 84  | a2=u32[a2+84]
1728  20 23 20  or a2, a3, a2  | a2=a3|a2
172B  29 57     s32i.n a2, a7, 20  | u32[a7+20]=a2

L74  pub fn step(mut s:State, now:u64, mask:u64, mut out:Sample) {
172D  1D F0     retw.n  | Return

172F  00        Align next function to 4 bytes
```

</details>

</details>


<details>
<summary><code>1730–1D8B</code> &nbsp; <strong>Time and lap display</strong> &nbsp; · &nbsp; 1,628 B · 6 functions</summary>

<details>
<summary><code>1730–17EB</code> &nbsp; <strong>clock</strong> &nbsp; · &nbsp; 188 B</summary>

[roundtiles/main.blood · L16](../../source/firmware/roundtiles/src/main.blood#L16) · 70 instructions

```
L16  priv fn clock(mut label:Label,us:u64) -> u32 {
1730  36 41 00  entry a1, 32  | Stack 32 B
1733  8D 02     mov.n a8, a2  | a8=a2
1735  2D 04     mov.n a2, a4  | a2=a4
1737  4D 08     mov.n a4, a8  | a4=a8

L17  let top=(us>>16).to_u32()
1739  00 22 11  slli a2, a2, 16  | a2=a2<<16
173C  30 50 F5  extui a5, a3, 16, 16  | a5=a3 bits 16..31
173F  50 22 20  or a2, a2, a5  | a2=a2|a5

L18  let low=((top%10000)<<16) | (us&65535).to_u32()
1742  51 5A FB  l32r a5, 0x40380138  | a5=0x2710 @04AC
1745  50 52 E2  remu a5, a2, a5  | a5=a2%a5
1748  00 55 11  slli a5, a5, 16  | a5=a5<<16
174B  30 30 F4  extui a3, a3, 0, 16  | a3=a3 bits 0..15
174E  30 35 20  or a3, a5, a3  | a3=a5|a3

L19  let cs=((top/10000)<<16) | (low/10000)
1751  51 56 FB  l32r a5, 0x40380138  | a5=0x2710 @04AC
1754  50 22 C2  quou a2, a2, a5  | a2=a2/a5
1757  00 22 11  slli a2, a2, 16  | a2=a2<<16
175A  51 54 FB  l32r a5, 0x40380138  | a5=0x2710 @04AC
175D  50 33 C2  quou a3, a3, a5  | a3=a3/a5
1760  30 52 20  or a5, a2, a3  | a5=a2|a3

L20  let n=if cs>=360000 { 11u32 } else { 8u32 }
1763  21 53 FB  l32r a2, 0x4038013c  | a2=0x57E40 @04B0
1766  27 35 04  bltu a5, a2, 0x403813fa  | If a5<a2 unsigned go 176E
1769  0C B3     movi.n a3, 11  | a3=11
176B  46 00 00  j 0x403813fc  | Jump 1770
176E  0C 83     movi.n a3, 8  | a3=8

L21  let index=n
1770  2D 03     mov.n a2, a3  | a2=a3

L23  while index>0 {
1772  0C 06     movi.n a6, 0  | a6=0
1774  27 B6 6A  bgeu a6, a2, 0x4038146e  | If a6>=a2 unsigned go 17E2

L24  let base=if index==n { 100u32 } else if index==2 { 100u32 } else { 60u32 }
1777  37 92 05  bne a2, a3, 0x4038140c  | If a2!=a3 go 1780
177A  62 A0 64  movi a6, 100  | a6=100
177D  06 03 00  j 0x40381419  | Jump 178D
1780  0C 26     movi.n a6, 2  | a6=2
1782  67 92 05  bne a2, a6, 0x40381417  | If a2!=a6 go 178B
1785  62 A0 64  movi a6, 100  | a6=100
1788  46 00 00  j 0x40381419  | Jump 178D
178B  3C C6     movi.n a6, 60  | a6=60

L25  let pair=v%base
178D  60 75 E2  remu a7, a5, a6  | a7=a5%a6

L26  v=v/base
1790  60 55 C2  quou a5, a5, a6  | a5=a5/a6

L27  index=index.wrapping_sub(2)
1793  22 C2 FE  addi a2, a2, -2  | a2=a2-2

L28  label.buf[index.to_u64()]=(pair/10).to_u8()
1796  6D 02     mov.n a6, a2  | a6=a2
1798  0C EA     movi.n a10, 14  | a10=14
179A  A7 B6 48  bgeu a6, a10, 0x40381472  | If a6>=a10 unsigned go 17E6
179D  6A 64     add.n a6, a4, a6  | a6=a4+a6
179F  0C AA     movi.n a10, 10  | a10=10
17A1  A0 A7 C2  quou a10, a7, a10  | a10=a7/a10
17A4  A0 A0 74  extui a10, a10, 0, 8  | a10=a10 bits 0..7
17A7  A2 46 00  s8i a10, a6, 0  | u8[a6]=a10

L29  label.buf[(index+1).to_u64()]=(pair%10).to_u8()
17AA  1B 62     addi.n a6, a2, 1  | a6=a2+1
17AC  0C EA     movi.n a10, 14  | a10=14
17AE  A7 B6 34  bgeu a6, a10, 0x40381472  | If a6>=a10 unsigned go 17E6
17B1  6A 64     add.n a6, a4, a6  | a6=a4+a6
17B3  0C AA     movi.n a10, 10  | a10=10
17B5  A0 77 E2  remu a7, a7, a10  | a7=a7%a10
17B8  70 70 74  extui a7, a7, 0, 8  | a7=a7 bits 0..7
17BB  72 46 00  s8i a7, a6, 0  | u8[a6]=a7

L30  if index==0 { break }
17BE  56 22 00  bnez a2, 0x40381450  | If a2!=0 go 17C4
17C1  46 07 00  j 0x4038146e  | Jump 17E2

L31  index=index.wrapping_sub(1)
17C4  0B 22     addi.n a2, a2, -1  | a2=a2-1

L32  label.buf[index.to_u64()]=if index==n-3 { 11u8 } else { 10u8 }
17C6  6D 02     mov.n a6, a2  | a6=a2
17C8  0C E7     movi.n a7, 14  | a7=14
17CA  77 B6 18  bgeu a6, a7, 0x40381472  | If a6>=a7 unsigned go 17E6
17CD  6A 74     add.n a7, a4, a6  | a7=a4+a6
17CF  62 C3 FD  addi a6, a3, -3  | a6=a3-3
17D2  67 92 04  bne a2, a6, 0x40381466  | If a2!=a6 go 17DA
17D5  0C B6     movi.n a6, 11  | a6=11
17D7  46 00 00  j 0x40381468  | Jump 17DC
17DA  0C A6     movi.n a6, 10  | a6=10
17DC  62 47 00  s8i a6, a7, 0  | u8[a7]=a6

L23  while index>0 {
17DF  C6 E3 FF  j 0x403813fe  | Jump 1772

L16  priv fn clock(mut label:Label,us:u64) -> u32 {
17E2  2D 03     mov.n a2, a3  | a2=a3
17E4  1D F0     retw.n  | Return
17E6  00 00 00  ill  | Trap

17E9  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>17EC–1867</code> &nbsp; <strong>number</strong> &nbsp; · &nbsp; 124 B</summary>

[roundtiles/main.blood · L38](../../source/firmware/roundtiles/src/main.blood#L38) · 50 instructions

```
L38  priv fn number(mut label:Label,value:u32,battery:bool) -> u32 {
17EC  36 41 00  entry a1, 32  | Stack 32 B
17EF  5D 03     mov.n a5, a3  | a5=a3
17F1  6D 04     mov.n a6, a4  | a6=a4
17F3  4D 02     mov.n a4, a2  | a4=a2

L39  let n=0u32
17F5  0C 02     movi.n a2, 0  | a2=0

L40  if !battery {
17F7  56 D6 01  bnez a6, 0x403814a4  | If a6!=0 go 1818

L41  label.buf[0]=13
17FA  2D 04     mov.n a2, a4  | a2=a4
17FC  0C D3     movi.n a3, 13  | a3=13
17FE  32 42 00  s8i a3, a2, 0  | u8[a2]=a3

L42  label.buf[1]=14
1801  1B 24     addi.n a2, a4, 1  | a2=a4+1
1803  0C E3     movi.n a3, 14  | a3=14
1805  32 42 00  s8i a3, a2, 0  | u8[a2]=a3

L43  label.buf[2]=15
1808  2B 24     addi.n a2, a4, 2  | a2=a4+2
180A  0C F3     movi.n a3, 15  | a3=15
180C  32 42 00  s8i a3, a2, 0  | u8[a2]=a3

L44  label.buf[3]=12
180F  3B 24     addi.n a2, a4, 3  | a2=a4+3
1811  0C C3     movi.n a3, 12  | a3=12
1813  32 42 00  s8i a3, a2, 0  | u8[a2]=a3

L45  n=4
1816  0C 42     movi.n a2, 4  | a2=4

L47  let pow=1u32
1818  0C 13     movi.n a3, 1  | a3=1

L48  while value/pow>=10 { pow=pow.wrapping_mul(10) }
181A  30 75 C2  quou a7, a5, a3  | a7=a5/a3
181D  0C AA     movi.n a10, 10  | a10=10
181F  A7 37 07  bltu a7, a10, 0x403814b6  | If a7<a10 unsigned go 182A
1822  0C A7     movi.n a7, 10  | a7=10
1824  70 33 82  mull a3, a3, a7  | a3=a3*a7
1827  C6 FB FF  j 0x403814a6  | Jump 181A

L49  while pow!=0 {
182A  16 03 02  beqz a3, 0x403814da  | If a3==0 go 184E

L50  label.buf[n.to_u64()]=(value/pow%10).to_u8()
182D  7D 02     mov.n a7, a2  | a7=a2
182F  0C EA     movi.n a10, 14  | a10=14
1831  A7 B7 2E  bgeu a7, a10, 0x403814ef  | If a7>=a10 unsigned go 1863
1834  7A 74     add.n a7, a4, a7  | a7=a4+a7
1836  30 A5 C2  quou a10, a5, a3  | a10=a5/a3
1839  0C AB     movi.n a11, 10  | a11=10
183B  B0 AA E2  remu a10, a10, a11  | a10=a10%a11
183E  A0 A0 74  extui a10, a10, 0, 8  | a10=a10 bits 0..7
1841  A2 47 00  s8i a10, a7, 0  | u8[a7]=a10

L51  n+=1
1844  1B 22     addi.n a2, a2, 1  | a2=a2+1

L52  pow=pow/10
1846  0C A7     movi.n a7, 10  | a7=10
1848  70 33 C2  quou a3, a3, a7  | a3=a3/a7

L49  while pow!=0 {
184B  C6 F6 FF  j 0x403814b6  | Jump 182A

L54  if battery { label.buf[n.to_u64()]=10
184E  16 F6 00  beqz a6, 0x403814ed  | If a6==0 go 1861
1851  3D 02     mov.n a3, a2  | a3=a2
1853  0C E5     movi.n a5, 14  | a5=14
1855  57 B3 0A  bgeu a3, a5, 0x403814ef  | If a3>=a5 unsigned go 1863
1858  3A 34     add.n a3, a4, a3  | a3=a4+a3
185A  0C A4     movi.n a4, 10  | a4=10
185C  42 43 00  s8i a4, a3, 0  | u8[a3]=a4

L55  n+=1 }
185F  1B 22     addi.n a2, a2, 1  | a2=a2+1

L38  priv fn number(mut label:Label,value:u32,battery:bool) -> u32 {
1861  1D F0     retw.n  | Return
1863  00 00 00  ill  | Trap

1866  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1868–190F</code> &nbsp; <strong>dirty_tiles</strong> &nbsp; · &nbsp; 168 B</summary>

[roundtiles/main.blood · L60](../../source/firmware/roundtiles/src/main.blood#L60) · 69 instructions

```
L60  pub fn dirty_tiles(previous:Sample,current:Sample) -> u32 {
1868  36 81 00  entry a1, 64  | Stack 64 B
186B  6D 03     mov.n a6, a3  | a6=a3
186D  3D 02     mov.n a3, a2  | a3=a2

L61  let old=Label {}
186F  4D 01     mov.n a4, a1  | a4=a1
1871  0C 02     movi.n a2, 0  | a2=0
1873  29 04     s32i.n a2, a4, 0  | u32[a4]=a2
1875  29 14     s32i.n a2, a4, 4  | u32[a4+4]=a2
1877  29 24     s32i.n a2, a4, 8  | u32[a4+8]=a2
1879  29 34     s32i.n a2, a4, 12  | u32[a4+12]=a2

L62  let new=Label {}
187B  52 C1 10  addi a5, a1, 16  | a5=a1+16
187E  0C 02     movi.n a2, 0  | a2=0
1880  29 05     s32i.n a2, a5, 0  | u32[a5]=a2
1882  29 15     s32i.n a2, a5, 4  | u32[a5+4]=a2
1884  29 25     s32i.n a2, a5, 8  | u32[a5+8]=a2
1886  29 35     s32i.n a2, a5, 12  | u32[a5+12]=a2

L63  let n=clock(mut new,current.total)
1888  B8 06     l32i.n a11, a6, 0  | a11=u32[a6]
188A  C8 16     l32i.n a12, a6, 4  | a12=u32[a6+4]
188C  AD 05     mov.n a10, a5  | a10=a5
188E  25 EA FF  call8 0x403813bc  | Call clock 1730
1891  2D 0A     mov.n a2, a10  | a2=a10

L64  if n!=clock(mut old,previous.total) { return 0x1fffff0 }
1893  B8 03     l32i.n a11, a3, 0  | a11=u32[a3]
1895  C8 13     l32i.n a12, a3, 4  | a12=u32[a3+4]
1897  AD 04     mov.n a10, a4  | a10=a4
1899  65 E9 FF  call8 0x403813bc  | Call clock 1730
189C  A7 12 04  beq a2, a10, 0x40381530  | If a2==a10 go 18A4
189F  21 E1 FA  l32r a2, 0x403800b0  | a2=0x1FFFFF0 @0424
18A2  1D F0     retw.n  | Return

L67  let codes:[u8]=if n==11 { "DF I, OQ TV" } else { "dg kn ru" }
18A4  0C B3     movi.n a3, 11  | a3=11
18A6  37 92 07  bne a2, a3, 0x4038153d  | If a2!=a3 go 18B1
18A9  31 02 FB  l32r a3, 0x40380140  | a3=0x3FC98338 @04B4
18AC  0C B6     movi.n a6, 11  | a6=11
18AE  06 01 00  j 0x40381542  | Jump 18B6
18B1  31 01 FB  l32r a3, 0x40380144  | a3=0x3FC98343 @04B8
18B4  0C 86     movi.n a6, 8  | a6=8
18B6  AD 03     mov.n a10, a3  | a10=a3
18B8  BD 06     mov.n a11, a6  | a11=a6

L68  let result=0u32
18BA  0C 06     movi.n a6, 0  | a6=0

L69  for i in 0..n {
18BC  0C 03     movi.n a3, 0  | a3=0
18BE  27 B3 44  bgeu a3, a2, 0x40381592  | If a3>=a2 unsigned go 1906

L70  if new.buf[i.to_u64()]!=old.buf[i.to_u64()] {
18C1  7D 03     mov.n a7, a3  | a7=a3
18C3  0C EC     movi.n a12, 14  | a12=14
18C5  C7 B7 41  bgeu a7, a12, 0x40381596  | If a7>=a12 unsigned go 190A
18C8  7A 75     add.n a7, a5, a7  | a7=a5+a7
18CA  C2 07 00  l8ui a12, a7, 0  | a12=u8[a7]
18CD  7D 03     mov.n a7, a3  | a7=a3
18CF  0C ED     movi.n a13, 14  | a13=14
18D1  D7 B7 35  bgeu a7, a13, 0x40381596  | If a7>=a13 unsigned go 190A
18D4  7A 74     add.n a7, a4, a7  | a7=a4+a7
18D6  72 07 00  l8ui a7, a7, 0  | a7=u8[a7]
18D9  77 1C 24  beq a12, a7, 0x4038158d  | If a12==a7 go 1901

L71  let v=codes[i.to_u64()].to_u32()
18DC  7D 03     mov.n a7, a3  | a7=a3
18DE  B7 B7 28  bgeu a7, a11, 0x40381596  | If a7>=a11 unsigned go 190A
18E1  7A 7A     add.n a7, a10, a7  | a7=a10+a7
18E3  72 07 00  l8ui a7, a7, 0  | a7=u8[a7]

L72  result=result | (((1u32<<((v>>5)+1))-1)<<(v&31))
18E6  0C 1C     movi.n a12, 1  | a12=1
18E8  70 D5 41  srli a13, a7, 5  | a13=a7>>5
18EB  1B DD     addi.n a13, a13, 1  | a13=a13+1
18ED  00 1D 40  ssl a13  | Set left shift to a13&31
18F0  00 CC A1  sll a12, a12  | a12=a12<<shift
18F3  0B CC     addi.n a12, a12, -1  | a12=a12-1
18F5  70 70 44  extui a7, a7, 0, 5  | a7=a7 bits 0..4
18F8  00 17 40  ssl a7  | Set left shift to a7&31
18FB  00 7C A1  sll a7, a12  | a7=a12<<shift
18FE  70 66 20  or a6, a6, a7  | a6=a6|a7

L69  for i in 0..n {
1901  1B 33     addi.n a3, a3, 1  | a3=a3+1
1903  C6 ED FF  j 0x4038154a  | Jump 18BE

L60  pub fn dirty_tiles(previous:Sample,current:Sample) -> u32 {
1906  2D 06     mov.n a2, a6  | a2=a6
1908  1D F0     retw.n  | Return
190A  00 00 00  ill  | Trap

190D  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1910–193B</code> &nbsp; <strong>literal</strong> &nbsp; · &nbsp; 44 B</summary>

[roundtiles/main.blood · L79](../../source/firmware/roundtiles/src/main.blood#L79) · 17 instructions

```
L79  priv fn literal(mut label:Label,code:u32) -> u32 {
1910  36 41 00  entry a1, 32  | Stack 32 B
1913  5D 02     mov.n a5, a2  | a5=a2

L80  let n=0u32
1915  0C 02     movi.n a2, 0  | a2=0

L82  while v>0 {
1917  0C 04     movi.n a4, 0  | a4=0
1919  37 B4 19  bgeu a4, a3, 0x403815c2  | If a4>=a3 unsigned go 1936

L83  label.buf[n.to_u64()]=(v&31).to_u8()
191C  4D 02     mov.n a4, a2  | a4=a2
191E  0C E6     movi.n a6, 14  | a6=14
1920  67 B4 14  bgeu a4, a6, 0x403815c4  | If a4>=a6 unsigned go 1938
1923  4A 45     add.n a4, a5, a4  | a4=a5+a4
1925  30 60 44  extui a6, a3, 0, 5  | a6=a3 bits 0..4
1928  60 60 74  extui a6, a6, 0, 8  | a6=a6 bits 0..7
192B  62 44 00  s8i a6, a4, 0  | u8[a4]=a6

L84  n+=1
192E  1B 22     addi.n a2, a2, 1  | a2=a2+1

L85  v=v>>5
1930  30 35 41  srli a3, a3, 5  | a3=a3>>5

L82  while v>0 {
1933  06 F8 FF  j 0x403815a3  | Jump 1917

L79  priv fn literal(mut label:Label,code:u32) -> u32 {
1936  1D F0     retw.n  | Return
1938  00 00 00  ill  | Trap

193B  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>193C–1B9F</code> &nbsp; <strong>text</strong> &nbsp; · &nbsp; 612 B</summary>

[roundtiles/main.blood · L91](../../source/firmware/roundtiles/src/main.blood#L91) · 238 instructions

```
L91  priv fn text(mut tile:Tile,fonts:Fonts,geometry:u32,value:Label,n:u32,layout:u32) {
193C  36 41 01  entry a1, 160  | Stack 160 B
193F  29 41     s32i.n a2, a1, 16  | u32[a1+16]=a2
1941  ED 05     mov.n a14, a5  | a14=a5
1943  FD 06     mov.n a15, a6  | a15=a6

L92  let base=geometry & 65535
1945  40 60 F4  extui a6, a4, 0, 16  | a6=a4 bits 0..15

L93  let origin=geometry>>16
1948  40 20 F5  extui a2, a4, 16, 16  | a2=a4 bits 16..31

L94  let tone=layout>>19
194B  70 43 C5  extui a4, a7, 19, 13  | a4=a7 bits 19..31
194E  8D 04     mov.n a8, a4  | a8=a4
1950  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L95  let baseline=(layout>>10)&511
1952  70 4A 41  srli a4, a7, 10  | a4=a7>>10
1955  40 40 84  extui a4, a4, 0, 9  | a4=a4 bits 0..8
1958  8D 04     mov.n a8, a4  | a8=a4
195A  89 51     s32i.n a8, a1, 20  | u32[a1+20]=a8

L96  let center=layout&1023
195C  70 40 94  extui a4, a7, 0, 10  | a4=a7 bits 0..9
195F  AD 04     mov.n a10, a4  | a10=a4

L97  let width=0u32
1961  0C 05     movi.n a5, 0  | a5=0

L98  for i in 0..n {
1963  0C 04     movi.n a4, 0  | a4=0
1965  F7 B4 2C  bgeu a4, a15, 0x40381621  | If a4>=a15 unsigned go 1995

L99  let m=base.wrapping_add(value.buf[i.to_u64()].to_u32()*7)
1968  7D 04     mov.n a7, a4  | a7=a4
196A  0C EB     movi.n a11, 14  | a11=14
196C  B7 37 02  bltu a7, a11, 0x403815fe  | If a7<a11 unsigned go 1972
196F  06 8A 00  j 0x40381827  | Jump 1B9B
1972  7A 7E     add.n a7, a14, a7  | a7=a14+a7
1974  72 07 00  l8ui a7, a7, 0  | a7=u8[a7]
1977  0C 7B     movi.n a11, 7  | a11=7
1979  B0 77 82  mull a7, a7, a11  | a7=a7*a11
197C  7A 76     add.n a7, a6, a7  | a7=a6+a7

L100  width=width.wrapping_add(fonts.bytes[m.wrapping_add(4).to_u64()].to_u32())
197E  4B 77     addi.n a7, a7, 4  | a7=a7+4
1980  B1 80 FA  l32r a11, 0x4038000c  | a11=0xB89B @0380
1983  B7 37 02  bltu a7, a11, 0x40381615  | If a7<a11 unsigned go 1989
1986  46 84 00  j 0x40381827  | Jump 1B9B
1989  7A 73     add.n a7, a3, a7  | a7=a3+a7
198B  72 07 00  l8ui a7, a7, 0  | a7=u8[a7]
198E  7A 55     add.n a5, a5, a7  | a5=a5+a7

L98  for i in 0..n {
1990  1B 44     addi.n a4, a4, 1  | a4=a4+1
1992  C6 F3 FF  j 0x403815f1  | Jump 1965

L102  let left=center.wrapping_sub(width>>1)
1995  50 41 41  srli a4, a5, 1  | a4=a5>>1
1998  40 7A C0  sub a7, a10, a4  | a7=a10-a4

L103  let shade=tone
199B  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
199D  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L104  let masks=base.wrapping_add(if base==0 { 78u32 } else { 155u32 })
199F  56 46 00  bnez a6, 0x40381633  | If a6!=0 go 19A7
19A2  4C E4     movi.n a4, 78  | a4=78
19A4  86 00 00  j 0x40381636  | Jump 19AA
19A7  42 A0 9B  movi a4, 155  | a4=155
19AA  4A 46     add.n a4, a6, a4  | a4=a6+a4
19AC  8D 04     mov.n a8, a4  | a8=a4
19AE  89 61     s32i.n a8, a1, 24  | u32[a1+24]=a8

L105  for i in 0..n {
19B0  0C 0A     movi.n a10, 0  | a10=0
19B2  F7 3A 02  bltu a10, a15, 0x40381644  | If a10<a15 unsigned go 19B8
19B5  06 78 00  j 0x40381825  | Jump 1B99

L106  let glyph=value.buf[i.to_u64()].to_u32()
19B8  4D 0A     mov.n a4, a10  | a4=a10
19BA  0C E5     movi.n a5, 14  | a5=14
19BC  57 34 02  bltu a4, a5, 0x4038164e  | If a4<a5 unsigned go 19C2
19BF  06 76 00  j 0x40381827  | Jump 1B9B
19C2  4A 4E     add.n a4, a14, a4  | a4=a14+a4
19C4  B2 04 00  l8ui a11, a4, 0  | a11=u8[a4]

L107  let m=base.wrapping_add(glyph*7)
19C7  0C 74     movi.n a4, 7  | a4=7
19C9  40 4B 82  mull a4, a11, a4  | a4=a11*a4
19CC  4A 46     add.n a4, a6, a4  | a4=a6+a4

L108  let start=left
19CE  5D 07     mov.n a5, a7  | a5=a7

L109  left=left.wrapping_add(fonts.bytes[m.wrapping_add(4).to_u64()].to_u32())
19D0  4B C4     addi.n a12, a4, 4  | a12=a4+4
19D2  D1 6B FA  l32r a13, 0x4038000c  | a13=0xB89B @0380
19D5  D7 3C 02  bltu a12, a13, 0x40381667  | If a12<a13 unsigned go 19DB
19D8  C6 6F 00  j 0x40381827  | Jump 1B9B
19DB  CA C3     add.n a12, a3, a12  | a12=a3+a12
19DD  C2 0C 00  l8ui a12, a12, 0  | a12=u8[a12]
19E0  CA 77     add.n a7, a7, a12  | a7=a7+a12

L110  if glyph==11 && tone==242 { shade=148 }
19E2  0C BC     movi.n a12, 11  | a12=11
19E4  C7 9B 0C  bne a11, a12, 0x40381680  | If a11!=a12 go 19F4
19E7  C2 A0 F2  movi a12, 242  | a12=242
19EA  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
19EC  C7 98 04  bne a8, a12, 0x40381680  | If a8!=a12 go 19F4
19EF  82 A0 94  movi a8, 148  | a8=148
19F2  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L111  if start>=origin.wrapping_add(16) || left<=origin || glyph==12 { continue }
19F4  C2 C2 10  addi a12, a2, 16  | a12=a2+16
19F7  C7 B5 07  bgeu a5, a12, 0x4038168e  | If a5>=a12 unsigned go 1A02
19FA  77 B2 04  bgeu a2, a7, 0x4038168e  | If a2>=a7 unsigned go 1A02
19FD  0C CC     movi.n a12, 12  | a12=12
19FF  C7 9B 02  bne a11, a12, 0x40381691  | If a11!=a12 go 1A05
1A02  86 63 00  j 0x40381820  | Jump 1B94

L112  let w=fonts.bytes[m.wrapping_add(2).to_u64()].to_u32()
1A05  2B B4     addi.n a11, a4, 2  | a11=a4+2
1A07  C1 5E FA  l32r a12, 0x4038000c  | a12=0xB89B @0380
1A0A  C7 3B 02  bltu a11, a12, 0x4038169c  | If a11<a12 unsigned go 1A10
1A0D  86 62 00  j 0x40381827  | Jump 1B9B
1A10  BA B3     add.n a11, a3, a11  | a11=a3+a11
1A12  B2 0B 00  l8ui a11, a11, 0  | a11=u8[a11]
1A15  8D 0B     mov.n a8, a11  | a8=a11
1A17  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8

L113  let h=fonts.bytes[m.wrapping_add(3).to_u64()].to_u32()
1A19  3B B4     addi.n a11, a4, 3  | a11=a4+3
1A1B  C1 59 FA  l32r a12, 0x4038000c  | a12=0xB89B @0380
1A1E  C7 3B 02  bltu a11, a12, 0x403816b0  | If a11<a12 unsigned go 1A24
1A21  86 5D 00  j 0x40381827  | Jump 1B9B
1A24  BA B3     add.n a11, a3, a11  | a11=a3+a11
1A26  B2 0B 00  l8ui a11, a11, 0  | a11=u8[a11]
1A29  8D 0B     mov.n a8, a11  | a8=a11
1A2B  89 71     s32i.n a8, a1, 28  | u32[a1+28]=a8

L114  let top=fonts.bytes[m.wrapping_add(5).to_u64()].to_u32()
1A2D  5B B4     addi.n a11, a4, 5  | a11=a4+5
1A2F  C1 54 FA  l32r a12, 0x4038000c  | a12=0xB89B @0380
1A32  C7 3B 02  bltu a11, a12, 0x403816c4  | If a11<a12 unsigned go 1A38
1A35  86 58 00  j 0x40381827  | Jump 1B9B
1A38  BA B3     add.n a11, a3, a11  | a11=a3+a11
1A3A  B2 0B 00  l8ui a11, a11, 0  | a11=u8[a11]
1A3D  8D 0B     mov.n a8, a11  | a8=a11
1A3F  89 81     s32i.n a8, a1, 32  | u32[a1+32]=a8

L115  let data=masks.wrapping_add(fonts.bytes[m.wrapping_add(6).to_u64()].to_u32()).wrapping_add(fonts.bytes[m.wrapping_add(7).to_u64()].to_u32()<<8)
1A41  6B B4     addi.n a11, a4, 6  | a11=a4+6
1A43  C1 4F FA  l32r a12, 0x4038000c  | a12=0xB89B @0380
1A46  C7 3B 02  bltu a11, a12, 0x403816d8  | If a11<a12 unsigned go 1A4C
1A49  86 53 00  j 0x40381827  | Jump 1B9B
1A4C  BA B3     add.n a11, a3, a11  | a11=a3+a11
1A4E  B2 0B 00  l8ui a11, a11, 0  | a11=u8[a11]
1A51  88 61     l32i.n a8, a1, 24  | a8=u32[a1+24]
1A53  BA B8     add.n a11, a8, a11  | a11=a8+a11
1A55  7B 44     addi.n a4, a4, 7  | a4=a4+7
1A57  C1 4A FA  l32r a12, 0x4038000c  | a12=0xB89B @0380
1A5A  C7 34 02  bltu a4, a12, 0x403816ec  | If a4<a12 unsigned go 1A60
1A5D  86 4E 00  j 0x40381827  | Jump 1B9B
1A60  4A 43     add.n a4, a3, a4  | a4=a3+a4
1A62  42 04 00  l8ui a4, a4, 0  | a4=u8[a4]
1A65  80 44 11  slli a4, a4, 8  | a4=a4<<8
1A68  4A 4B     add.n a4, a11, a4  | a4=a11+a4
1A6A  8D 04     mov.n a8, a4  | a8=a4
1A6C  89 91     s32i.n a8, a1, 36  | u32[a1+36]=a8

L116  let first=std.num.max(start,origin)
1A6E  0C 0B     movi.n a11, 0  | a11=0
1A70  27 35 01  bltu a5, a2, 0x40381701  | If a5<a2 unsigned go 1A75
1A73  0C 1B     movi.n a11, 1  | a11=1
1A75  4D 05     mov.n a4, a5  | a4=a5
1A77  56 1B 00  bnez a11, 0x40381708  | If a11!=0 go 1A7C
1A7A  4D 02     mov.n a4, a2  | a4=a2
1A7C  CD 04     mov.n a12, a4  | a12=a4

L117  let end=std.num.min(start.wrapping_add(w),origin.wrapping_add(16))
1A7E  98 21     l32i.n a9, a1, 8  | a9=u32[a1+8]
1A80  9A 45     add.n a4, a5, a9  | a4=a5+a9
1A82  B2 C2 10  addi a11, a2, 16  | a11=a2+16
1A85  0C 0D     movi.n a13, 0  | a13=0
1A87  B7 B4 01  bgeu a4, a11, 0x40381718  | If a4>=a11 unsigned go 1A8C
1A8A  0C 1D     movi.n a13, 1  | a13=1
1A8C  56 1D 00  bnez a13, 0x4038171d  | If a13!=0 go 1A91
1A8F  4D 0B     mov.n a4, a11  | a4=a11
1A91  8D 04     mov.n a8, a4  | a8=a4
1A93  89 A1     s32i.n a8, a1, 40  | u32[a1+40]=a8

L118  for x in first..end {
1A95  4D 0C     mov.n a4, a12  | a4=a12
1A97  98 A1     l32i.n a9, a1, 40  | a9=u32[a1+40]
1A99  97 34 02  bltu a4, a9, 0x4038172b  | If a4<a9 unsigned go 1A9F
1A9C  06 3D 00  j 0x40381820  | Jump 1B94

L119  let row=x.wrapping_sub(origin).wrapping_mul(466)
1A9F  20 B4 C0  sub a11, a4, a2  | a11=a4-a2
1AA2  C2 A1 D2  movi a12, 0x1d2  | a12=466
1AA5  C0 BB 82  mull a11, a11, a12  | a11=a11*a12

L120  let dst=row.wrapping_add(721).wrapping_sub(baseline).wrapping_sub(top)
1AA8  C2 A2 D1  movi a12, 0x2d1  | a12=721
1AAB  CA BB     add.n a11, a11, a12  | a11=a11+a12
1AAD  98 51     l32i.n a9, a1, 20  | a9=u32[a1+20]
1AAF  90 BB C0  sub a11, a11, a9  | a11=a11-a9
1AB2  98 81     l32i.n a9, a1, 32  | a9=u32[a1+32]
1AB4  90 BB C0  sub a11, a11, a9  | a11=a11-a9
1AB7  8D 0B     mov.n a8, a11  | a8=a11
1AB9  89 B1     s32i.n a8, a1, 44  | u32[a1+44]=a8

L121  let idx=x.wrapping_sub(start)
1ABB  50 B4 C0  sub a11, a4, a5  | a11=a4-a5

L122  for y in 0..h {
1ABE  0C 0C     movi.n a12, 0  | a12=0
1AC0  98 71     l32i.n a9, a1, 28  | a9=u32[a1+28]
1AC2  97 3C 02  bltu a12, a9, 0x40381754  | If a12<a9 unsigned go 1AC8
1AC5  86 31 00  j 0x4038181b  | Jump 1B8F

L123  let packed=fonts.bytes[data.wrapping_add(idx>>1).to_u64()].to_u32()
1AC8  B0 D1 41  srli a13, a11, 1  | a13=a11>>1
1ACB  88 91     l32i.n a8, a1, 36  | a8=u32[a1+36]
1ACD  DA D8     add.n a13, a8, a13  | a13=a8+a13
1ACF  81 2C FA  l32r a8, 0x4038000c  | a8=0xB89B @0380
1AD2  89 C1     s32i.n a8, a1, 48  | u32[a1+48]=a8
1AD4  98 C1     l32i.n a9, a1, 48  | a9=u32[a1+48]
1AD6  97 3D 02  bltu a13, a9, 0x40381768  | If a13<a9 unsigned go 1ADC
1AD9  86 2F 00  j 0x40381827  | Jump 1B9B
1ADC  DA D3     add.n a13, a3, a13  | a13=a3+a13
1ADE  D2 0D 00  l8ui a13, a13, 0  | a13=u8[a13]

L124  let alpha=if idx&1==0 { packed>>4 } else { packed&15 }
1AE1  B0 80 04  extui a8, a11, 0, 1  | a8=a11 bit 0
1AE4  89 E1     s32i.n a8, a1, 56  | u32[a1+56]=a8
1AE6  88 E1     l32i.n a8, a1, 56  | a8=u32[a1+56]
1AE8  56 58 00  bnez a8, 0x4038177d  | If a8!=0 go 1AF1
1AEB  D0 D4 41  srli a13, a13, 4  | a13=a13>>4
1AEE  86 00 00  j 0x40381780  | Jump 1AF4
1AF1  D0 D0 34  extui a13, a13, 0, 4  | a13=a13 bits 0..3

L125  let l=shade.wrapping_mul(alpha)/15
1AF4  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
1AF6  D0 D8 82  mull a13, a8, a13  | a13=a8*a13
1AF9  0C F8     movi.n a8, 15  | a8=15
1AFB  82 61 10  s32i a8, a1, 64  | u32[a1+64]=a8
1AFE  92 21 10  l32i a9, a1, 64  | a9=u32[a1+64]
1B01  90 DD C2  quou a13, a13, a9  | a13=a13/a9

L126  let rgb=((l>>3)<<11) | ((l>>2)<<5) | (l>>3)
1B04  D0 83 41  srli a8, a13, 3  | a8=a13>>3
1B07  82 61 11  s32i a8, a1, 68  | u32[a1+68]=a8
1B0A  82 21 11  l32i a8, a1, 68  | a8=u32[a1+68]
1B0D  50 88 11  slli a8, a8, 11  | a8=a8<<11
1B10  82 61 12  s32i a8, a1, 72  | u32[a1+72]=a8
1B13  D0 82 41  srli a8, a13, 2  | a8=a13>>2
1B16  82 61 13  s32i a8, a1, 76  | u32[a1+76]=a8
1B19  82 21 13  l32i a8, a1, 76  | a8=u32[a1+76]
1B1C  B0 88 11  slli a8, a8, 5  | a8=a8<<5
1B1F  82 61 14  s32i a8, a1, 80  | u32[a1+80]=a8
1B22  82 21 12  l32i a8, a1, 72  | a8=u32[a1+72]
1B25  92 21 14  l32i a9, a1, 80  | a9=u32[a1+80]
1B28  90 88 20  or a8, a8, a9  | a8=a8|a9
1B2B  82 61 15  s32i a8, a1, 84  | u32[a1+84]=a8
1B2E  D0 D3 41  srli a13, a13, 3  | a13=a13>>3
1B31  82 21 15  l32i a8, a1, 84  | a8=u32[a1+84]
1B34  D0 D8 20  or a13, a8, a13  | a13=a8|a13
1B37  8D 0D     mov.n a8, a13  | a8=a13
1B39  89 31     s32i.n a8, a1, 12  | u32[a1+12]=a8

L127  tile.words[dst.wrapping_sub(y).to_u64()]=((rgb>>8)|((rgb&255)<<8)).to_u16()
1B3B  88 B1     l32i.n a8, a1, 44  | a8=u32[a1+44]
1B3D  C0 D8 C0  sub a13, a8, a12  | a13=a8-a12
1B40  81 36 FA  l32r a8, 0x403800a4  | a8=0x1D20 @0418
1B43  82 61 16  s32i a8, a1, 88  | u32[a1+88]=a8
1B46  92 21 16  l32i a9, a1, 88  | a9=u32[a1+88]
1B49  97 BD 4E  bgeu a13, a9, 0x40381827  | If a13>=a9 unsigned go 1B9B
1B4C  DA DD     add.n a13, a13, a13  | a13=a13+a13
1B4E  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
1B50  DA D8     add.n a13, a8, a13  | a13=a8+a13
1B52  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
1B54  80 88 41  srli a8, a8, 8  | a8=a8>>8
1B57  82 61 18  s32i a8, a1, 96  | u32[a1+96]=a8
1B5A  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
1B5C  80 80 74  extui a8, a8, 0, 8  | a8=a8 bits 0..7
1B5F  82 61 19  s32i a8, a1, 100  | u32[a1+100]=a8
1B62  82 21 19  l32i a8, a1, 100  | a8=u32[a1+100]
1B65  80 88 11  slli a8, a8, 8  | a8=a8<<8
1B68  82 61 1A  s32i a8, a1, 104  | u32[a1+104]=a8
1B6B  82 21 18  l32i a8, a1, 96  | a8=u32[a1+96]
1B6E  92 21 1A  l32i a9, a1, 104  | a9=u32[a1+104]
1B71  90 88 20  or a8, a8, a9  | a8=a8|a9
1B74  82 61 1B  s32i a8, a1, 108  | u32[a1+108]=a8
1B77  82 21 1B  l32i a8, a1, 108  | a8=u32[a1+108]
1B7A  80 80 F4  extui a8, a8, 0, 16  | a8=a8 bits 0..15
1B7D  82 61 1C  s32i a8, a1, 112  | u32[a1+112]=a8
1B80  92 21 1C  l32i a9, a1, 112  | a9=u32[a1+112]
1B83  92 5D 00  s16i a9, a13, 0  | u16[a13]=a9

L128  idx=idx.wrapping_add(w)
1B86  98 21     l32i.n a9, a1, 8  | a9=u32[a1+8]
1B88  9A BB     add.n a11, a11, a9  | a11=a11+a9

L122  for y in 0..h {
1B8A  1B CC     addi.n a12, a12, 1  | a12=a12+1
1B8C  06 CC FF  j 0x4038174c  | Jump 1AC0

L118  for x in first..end {
1B8F  1B 44     addi.n a4, a4, 1  | a4=a4+1
1B91  86 C0 FF  j 0x40381723  | Jump 1A97

L105  for i in 0..n {
1B94  1B AA     addi.n a10, a10, 1  | a10=a10+1
1B96  06 86 FF  j 0x4038163e  | Jump 19B2

L91  priv fn text(mut tile:Tile,fonts:Fonts,geometry:u32,value:Label,n:u32,layout:u32) {
1B99  1D F0     retw.n  | Return
1B9B  00 00 00  ill  | Trap

1B9E  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1BA0–1D8B</code> &nbsp; <strong>paint_window</strong> &nbsp; · &nbsp; 492 B</summary>

[roundtiles/main.blood · L135](../../source/firmware/roundtiles/src/main.blood#L135) · 194 instructions

```
L135  pub fn paint_window(rows:Rows,mut tile:Tile,fonts:Fonts,sample:Sample,battery:i32) {
1BA0  36 81 00  entry a1, 64  | Stack 64 B
1BA3  AD 02     mov.n a10, a2  | a10=a2
1BA5  BD 06     mov.n a11, a6  | a11=a6
1BA7  6D 04     mov.n a6, a4  | a6=a4
1BA9  4D 03     mov.n a4, a3  | a4=a3

L136  for block in 0..3728u32 {
1BAB  C1 44 FA  l32r a12, 0x40380148  | a12=0xE90 @04BC
1BAE  0C 03     movi.n a3, 0  | a3=0
1BB0  C7 B3 3A  bgeu a3, a12, 0x4038187a  | If a3>=a12 unsigned go 1BEE

L137  let offset=(block<<1).to_u64()
1BB3  F0 23 11  slli a2, a3, 1  | a2=a3<<1

L138  tile.words[offset]=0
1BB6  71 18 FA  l32r a7, 0x403800a4  | a7=0x1D20 @0418
1BB9  77 32 02  bltu a2, a7, 0x4038184b  | If a2<a7 unsigned go 1BBF
1BBC  C6 71 00  j 0x40381a13  | Jump 1D87
1BBF  2A 72     add.n a7, a2, a2  | a7=a2+a2
1BC1  7A 74     add.n a7, a4, a7  | a7=a4+a7
1BC3  0C 0D     movi.n a13, 0  | a13=0
1BC5  D2 57 00  s16i a13, a7, 0  | u16[a7]=a13

L139  tile.words[offset+1]=0
1BC8  1B 72     addi.n a7, a2, 1  | a7=a2+1
1BCA  27 37 04  bltu a7, a2, 0x4038185e  | If a7<a2 unsigned go 1BD2
1BCD  0C 02     movi.n a2, 0  | a2=0
1BCF  46 00 00  j 0x40381860  | Jump 1BD4
1BD2  0C 12     movi.n a2, 1  | a2=1
1BD4  D1 11 FA  l32r a13, 0x403800a4  | a13=0x1D20 @0418
1BD7  56 C2 1A  bnez a2, 0x40381a13  | If a2!=0 go 1D87
1BDA  D7 37 02  bltu a7, a13, 0x4038186c  | If a7<a13 unsigned go 1BE0
1BDD  86 69 00  j 0x40381a13  | Jump 1D87
1BE0  7A 27     add.n a2, a7, a7  | a2=a7+a7
1BE2  2A 24     add.n a2, a4, a2  | a2=a4+a2
1BE4  0C 07     movi.n a7, 0  | a7=0
1BE6  72 52 00  s16i a7, a2, 0  | u16[a2]=a7

L136  for block in 0..3728u32 {
1BE9  1B 33     addi.n a3, a3, 1  | a3=a3+1
1BEB  46 F0 FF  j 0x4038183c  | Jump 1BB0

L141  if rows.window>=30 { return }
1BEE  21 34 FA  l32r a2, 0x4038014c  | a2=0x800 @04C0
1BF1  2A 2A     add.n a2, a10, a2  | a2=a10+a2
1BF3  28 02     l32i.n a2, a2, 0  | a2=u32[a2]
1BF5  1C E3     movi.n a3, 30  | a3=30
1BF7  37 32 01  bltu a2, a3, 0x40381888  | If a2<a3 unsigned go 1BFC
1BFA  1D F0     retw.n  | Return

L142  let origin=rows.window<<4
1BFC  21 31 FA  l32r a2, 0x4038014c  | a2=0x800 @04C0
1BFF  2A 2A     add.n a2, a10, a2  | a2=a10+a2
1C01  28 02     l32i.n a2, a2, 0  | a2=u32[a2]
1C03  C0 32 11  slli a3, a2, 4  | a3=a2<<4

L143  let window=origin<<16
1C06  00 73 11  slli a7, a3, 16  | a7=a3<<16

L144  let label=Label {}
1C09  2D 01     mov.n a2, a1  | a2=a1
1C0B  0C 0A     movi.n a10, 0  | a10=0
1C0D  A9 02     s32i.n a10, a2, 0  | u32[a2]=a10
1C0F  A9 12     s32i.n a10, a2, 4  | u32[a2+4]=a10
1C11  A9 22     s32i.n a10, a2, 8  | u32[a2+8]=a10
1C13  A9 32     s32i.n a10, a2, 12  | u32[a2+12]=a10

L145  if battery>=0 {
1C15  0C 0A     movi.n a10, 0  | a10=0
1C17  A7 2B 24  blt a11, a10, 0x403818cb  | If a11<a10 signed go 1C3F

L146  if origin>=144 && origin<=320 {
1C1A  52 A0 90  movi a5, 144  | a5=144
1C1D  57 33 1C  bltu a3, a5, 0x403818c9  | If a3<a5 unsigned go 1C3D
1C20  52 A1 40  movi a5, 0x140  | a5=320
1C23  37 35 16  bltu a5, a3, 0x403818c9  | If a5<a3 unsigned go 1C3D

L147  let n=number(mut label,battery.to_u32(),true)
1C26  0C 1C     movi.n a12, 1  | a12=1
1C28  AD 02     mov.n a10, a2  | a10=a2
1C2A  25 BC FF  call8 0x40381478  | Call number 17EC

L148  text(mut tile,fonts,window,label,n,(58u32<<19)|(244u32<<10)|233)
1C2D  F1 25 FA  l32r a15, 0x40380150  | a15=0x1D3D0E9 @04C4
1C30  BD 06     mov.n a11, a6  | a11=a6
1C32  CD 07     mov.n a12, a7  | a12=a7
1C34  DD 02     mov.n a13, a2  | a13=a2
1C36  ED 0A     mov.n a14, a10  | a14=a10
1C38  AD 04     mov.n a10, a4  | a10=a4
1C3A  25 D0 FF  call8 0x403815c8  | Call text 193C

L150  return
1C3D  1D F0     retw.n  | Return

L152  let n=clock(mut label,sample.total)
1C3F  B8 05     l32i.n a11, a5, 0  | a11=u32[a5]
1C41  C8 15     l32i.n a12, a5, 4  | a12=u32[a5+4]
1C43  AD 02     mov.n a10, a2  | a10=a2
1C45  A5 AE FF  call8 0x403813bc  | Call clock 1730
1C48  ED 0A     mov.n a14, a10  | a14=a10

L153  let compact=n==11
1C4A  0C BA     movi.n a10, 11  | a10=11
1C4C  A7 1E 04  beq a14, a10, 0x403818e0  | If a14==a10 go 1C54
1C4F  0C 0A     movi.n a10, 0  | a10=0
1C51  46 00 00  j 0x403818e2  | Jump 1C56
1C54  0C 1A     movi.n a10, 1  | a10=1

L154  text(mut tile,fonts,window|(if compact { 2676u32 } else { 17747u32 }),label,n,(242u32<<19)|(if compact { 253u32<<10 } else { 262u32<<10 })|233)
1C56  16 5A 00  beqz a10, 0x403818eb  | If a10==0 go 1C5F
1C59  B1 1B FA  l32r a11, 0x40380154  | a11=0xA74 @04C8
1C5C  86 00 00  j 0x403818ee  | Jump 1C62
1C5F  B1 1B FA  l32r a11, 0x40380158  | a11=0x4553 @04CC
1C62  B0 C7 20  or a12, a7, a11  | a12=a7|a11
1C65  B1 1A FA  l32r a11, 0x4038015c  | a11=0x7900000 @04D0
1C68  16 5A 00  beqz a10, 0x403818fd  | If a10==0 go 1C71
1C6B  A1 1A FA  l32r a10, 0x40380160  | a10=0x3F400 @04D4
1C6E  86 00 00  j 0x40381900  | Jump 1C74
1C71  A1 19 FA  l32r a10, 0x40380164  | a10=0x41800 @04D8
1C74  A0 AB 20  or a10, a11, a10  | a10=a11|a10
1C77  B2 A0 E9  movi a11, 233  | a11=233
1C7A  B0 FA 20  or a15, a10, a11  | a15=a10|a11
1C7D  AD 04     mov.n a10, a4  | a10=a4
1C7F  BD 06     mov.n a11, a6  | a11=a6
1C81  DD 02     mov.n a13, a2  | a13=a2
1C83  A5 CB FF  call8 0x403815c8  | Call text 193C

L155  let running=sample.flags&1!=0
1C86  A8 55     l32i.n a10, a5, 20  | a10=u32[a5+20]
1C88  A0 A0 04  extui a10, a10, 0, 1  | a10=a10 bit 0
1C8B  56 4A 00  bnez a10, 0x4038191f  | If a10!=0 go 1C93
1C8E  0C 0A     movi.n a10, 0  | a10=0
1C90  46 00 00  j 0x40381921  | Jump 1C95
1C93  0C 1A     movi.n a10, 1  | a10=1
1C95  8D 0A     mov.n a8, a10  | a8=a10
1C97  89 41     s32i.n a8, a1, 16  | u32[a1+16]=a8

L156  let zero=sample.total==0
1C99  A8 05     l32i.n a10, a5, 0  | a10=u32[a5]
1C9B  B8 15     l32i.n a11, a5, 4  | a11=u32[a5+4]
1C9D  B0 AA 20  or a10, a10, a11  | a10=a10|a11
1CA0  16 4A 00  beqz a10, 0x40381934  | If a10==0 go 1CA8
1CA3  0C 0A     movi.n a10, 0  | a10=0
1CA5  46 00 00  j 0x40381936  | Jump 1CAA
1CA8  0C 1A     movi.n a10, 1  | a10=1
1CAA  8D 0A     mov.n a8, a10  | a8=a10
1CAC  89 51     s32i.n a8, a1, 20  | u32[a1+20]=a8

L157  if origin>=80 && origin<224 {
1CAE  5C 0A     movi.n a10, 80  | a10=80
1CB0  A7 33 39  bltu a3, a10, 0x40381979  | If a3<a10 unsigned go 1CED
1CB3  A2 A0 E0  movi a10, 224  | a10=224
1CB6  A7 B3 33  bgeu a3, a10, 0x40381979  | If a3>=a10 unsigned go 1CED

L159  let action=if running { 0x11951cfu32 } else if zero { 0x1383a72u32 } else { 0x235a4a30u32 }
1CB9  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
1CBB  16 58 00  beqz a8, 0x40381950  | If a8==0 go 1CC4
1CBE  A1 07 FA  l32r a10, 0x40380168  | a10=0x11951CF @04DC
1CC1  46 03 00  j 0x4038195e  | Jump 1CD2
1CC4  88 51     l32i.n a8, a1, 20  | a8=u32[a1+20]
1CC6  16 58 00  beqz a8, 0x4038195b  | If a8==0 go 1CCF
1CC9  A1 05 FA  l32r a10, 0x4038016c  | a10=0x1383A72 @04E0
1CCC  86 00 00  j 0x4038195e  | Jump 1CD2
1CCF  A1 05 FA  l32r a10, 0x40380170  | a10=0x235A4A30 @04E4

L160  let k=literal(mut label,action)
1CD2  BD 0A     mov.n a11, a10  | a11=a10
1CD4  AD 02     mov.n a10, a2  | a10=a2
1CD6  A5 C3 FF  call8 0x4038159c  | Call literal 1910

L161  text(mut tile,fonts,window|16458,label,k,(108u32<<19)|(118u32<<10)|155)
1CD9  B1 03 FA  l32r a11, 0x40380174  | a11=0x404A @04E8
1CDC  B0 C7 20  or a12, a7, a11  | a12=a7|a11
1CDF  F1 03 FA  l32r a15, 0x40380178  | a15=0x361D89B @04EC
1CE2  BD 06     mov.n a11, a6  | a11=a6
1CE4  DD 02     mov.n a13, a2  | a13=a2
1CE6  ED 0A     mov.n a14, a10  | a14=a10
1CE8  AD 04     mov.n a10, a4  | a10=a4
1CEA  25 C5 FF  call8 0x403815c8  | Call text 193C

L163  if origin>=224 && origin<384 {
1CED  A2 A0 E0  movi a10, 224  | a10=224
1CF0  A7 33 47  bltu a3, a10, 0x403819c7  | If a3<a10 unsigned go 1D3B
1CF3  A2 A1 80  movi a10, 0x180  | a10=384
1CF6  A7 B3 41  bgeu a3, a10, 0x403819c7  | If a3>=a10 unsigned go 1D3B

L165  let secondary=if running { 0x3dcdu32 } else { 0x138ca30u32 }
1CF9  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
1CFB  16 58 00  beqz a8, 0x40381990  | If a8==0 go 1D04
1CFE  A1 FC F9  l32r a10, 0x4038017c  | a10=0x3DCD @04F0
1D01  86 00 00  j 0x40381993  | Jump 1D07
1D04  A1 FC F9  l32r a10, 0x40380180  | a10=0x138CA30 @04F4

L166  let k=literal(mut label,secondary)
1D07  BD 0A     mov.n a11, a10  | a11=a10
1D09  AD 02     mov.n a10, a2  | a10=a2
1D0B  65 C0 FF  call8 0x4038159c  | Call literal 1910
1D0E  ED 0A     mov.n a14, a10  | a14=a10

L167  text(mut tile,fonts,window|16458,label,k,((if zero { 58u32 } else { 108u32 })<<19)|(118u32<<10)|311)
1D10  A1 F6 F9  l32r a10, 0x40380174  | a10=0x404A @04E8
1D13  A0 C7 20  or a12, a7, a10  | a12=a7|a10
1D16  88 51     l32i.n a8, a1, 20  | a8=u32[a1+20]
1D18  16 48 00  beqz a8, 0x403819ac  | If a8==0 go 1D20
1D1B  3C AA     movi.n a10, 58  | a10=58
1D1D  86 00 00  j 0x403819af  | Jump 1D23
1D20  A2 A0 6C  movi a10, 108  | a10=108
1D23  D0 AA 01  slli a10, a10, 19  | a10=a10<<19
1D26  B1 F4 F9  l32r a11, 0x40380184  | a11=0x1D800 @04F8
1D29  B0 AA 20  or a10, a10, a11  | a10=a10|a11
1D2C  B2 A1 37  movi a11, 0x137  | a11=311
1D2F  B0 FA 20  or a15, a10, a11  | a15=a10|a11
1D32  AD 04     mov.n a10, a4  | a10=a4
1D34  BD 06     mov.n a11, a6  | a11=a6
1D36  DD 02     mov.n a13, a2  | a13=a2
1D38  25 C0 FF  call8 0x403815c8  | Call text 193C

L169  if sample.laps!=0 && origin>=64 && origin<400 {
1D3B  A8 45     l32i.n a10, a5, 16  | a10=u32[a5+16]
1D3D  16 4A 04  beqz a10, 0x40381a11  | If a10==0 go 1D85
1D40  4C 0A     movi.n a10, 64  | a10=64
1D42  A7 33 3F  bltu a3, a10, 0x40381a11  | If a3<a10 unsigned go 1D85
1D45  A2 A1 90  movi a10, 0x190  | a10=400
1D48  A7 B3 39  bgeu a3, a10, 0x40381a11  | If a3>=a10 unsigned go 1D85

L170  let count=number(mut label,sample.laps,false)
1D4B  B8 45     l32i.n a11, a5, 16  | a11=u32[a5+16]
1D4D  0C 0C     movi.n a12, 0  | a12=0
1D4F  AD 02     mov.n a10, a2  | a10=a2
1D51  A5 A9 FF  call8 0x40381478  | Call number 17EC

L171  text(mut tile,fonts,window|16458,label,count,(88u32<<19)|(325u32<<10)|233)
1D54  31 E5 F9  l32r a3, 0x40380174  | a3=0x404A @04E8
1D57  30 C7 20  or a12, a7, a3  | a12=a7|a3
1D5A  F1 E8 F9  l32r a15, 0x40380188  | a15=0x2C514E9 @04FC
1D5D  BD 06     mov.n a11, a6  | a11=a6
1D5F  DD 02     mov.n a13, a2  | a13=a2
1D61  ED 0A     mov.n a14, a10  | a14=a10
1D63  AD 04     mov.n a10, a4  | a10=a4
1D65  65 BD FF  call8 0x403815c8  | Call text 193C

L172  let lap=clock(mut label,sample.lap)
1D68  B8 25     l32i.n a11, a5, 8  | a11=u32[a5+8]
1D6A  C8 35     l32i.n a12, a5, 12  | a12=u32[a5+12]
1D6C  AD 02     mov.n a10, a2  | a10=a2
1D6E  25 9C FF  call8 0x403813bc  | Call clock 1730

L173  text(mut tile,fonts,window|44791,label,lap,(158u32<<19)|(356u32<<10)|233)
1D71  31 E3 F9  l32r a3, 0x4038018c  | a3=0xAEF7 @0500
1D74  30 C7 20  or a12, a7, a3  | a12=a7|a3
1D77  F1 E3 F9  l32r a15, 0x40380190  | a15=0x4F590E9 @0504
1D7A  BD 06     mov.n a11, a6  | a11=a6
1D7C  DD 02     mov.n a13, a2  | a13=a2
1D7E  ED 0A     mov.n a14, a10  | a14=a10
1D80  AD 04     mov.n a10, a4  | a10=a4
1D82  A5 BB FF  call8 0x403815c8  | Call text 193C

L135  pub fn paint_window(rows:Rows,mut tile:Tile,fonts:Fonts,sample:Sample,battery:i32) {
1D85  1D F0     retw.n  | Return
1D87  00 00 00  ill  | Trap

1D8A  00 00     Align next function to 4 bytes
```

</details>

</details>

← [Startup and sleep](02-startup.md) · [Key](README.md#reading-a-row) · [AMOLED and battery drivers](04-drivers.md) →

[Back to the explorer](../../README.md#firmware-explorer) · [Back to the watch](../../README.md#stopwatch-in-blood)
