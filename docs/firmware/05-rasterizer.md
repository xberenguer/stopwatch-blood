# Font rasterizer and image trailer

← [AMOLED and battery drivers](04-drivers.md) · [Key](README.md#reading-a-row) · [Raw hex](06-hex.md) →

**`2704–2C9F`** · The [824-byte typeface](../../README.md#what-fits-into-824-bytes) expands into 47,259 bytes of masks. Open **stroke** and **inflate_masks** under **Font rasterizer** to see how. The checksum and digest close the file.

<details>
<summary><code>2704–2C73</code> &nbsp; <strong>Font rasterizer</strong> &nbsp; · &nbsp; 1,392 B · 2 functions</summary>

<details>
<summary><code>2704–2AD3</code> &nbsp; <strong>stroke</strong> &nbsp; · &nbsp; 976 B</summary>

[standard/main.blood · L15](../../source/standard/src/main.blood#L15) · 370 instructions

```
L15  fn stroke(out:u32,w:u32,h:u32,r:u32,points:u32) needs { Memory } {
2704  36 01 03  entry a1, 0x180  | Stack 0x180 B
2707  22 61 16  s32i a2, a1, 88  | u32[a1+88]=a2
270A  CD 03     mov.n a12, a3  | a12=a3
270C  FD 04     mov.n a15, a4  | a15=a4

L16  let a = 0u32
270E  0C 02     movi.n a2, 0  | a2=0

L17  let b = 0u32
2710  0C 03     movi.n a3, 0  | a3=0

L18  let rr = r.wrapping_add(8).wrapping_mul(r.wrapping_add(8))
2712  8B 45     addi.n a4, a5, 8  | a4=a5+8
2714  8B 75     addi.n a7, a5, 8  | a7=a5+8
2716  70 44 82  mull a4, a4, a7  | a4=a4*a7
2719  8D 04     mov.n a8, a4  | a8=a4
271B  89 41     s32i.n a8, a1, 16  | u32[a1+16]=a8

L20  let end = points.wrapping_add(Memory.byte(points)<<1)
271D  42 06 00  l8ui a4, a6, 0  | a4=u8[a6]
2720  F0 44 11  slli a4, a4, 1  | a4=a4<<1
2723  4A 46     add.n a4, a6, a4  | a4=a6+a4
2725  8D 04     mov.n a8, a4  | a8=a4
2727  82 61 17  s32i a8, a1, 92  | u32[a1+92]=a8

L21  let p = points
272A  AD 06     mov.n a10, a6  | a10=a6

L22  while p < end {
272C  92 21 17  l32i a9, a1, 92  | a9=u32[a1+92]
272F  97 3A 02  bltu a10, a9, 0x403823c1  | If a10<a9 unsigned go 2735
2732  06 E7 00  j 0x4038275e  | Jump 2AD2

L23  p=p.wrapping_add(2)
2735  2B AA     addi.n a10, a10, 2  | a10=a10+2

L24  let yflag = Memory.byte(p)
2737  72 0A 00  l8ui a7, a10, 0  | a7=u8[a10]

L25  let x = (Memory.byte(p.wrapping_sub(1)).wrapping_mul(w).wrapping_add(8))>>4
273A  0B 4A     addi.n a4, a10, -1  | a4=a10-1
273C  42 04 00  l8ui a4, a4, 0  | a4=u8[a4]
273F  C0 44 82  mull a4, a4, a12  | a4=a4*a12
2742  8B 44     addi.n a4, a4, 8  | a4=a4+8
2744  40 44 41  srli a4, a4, 4  | a4=a4>>4

L26  let y = ((yflag&127).wrapping_mul(h).wrapping_add(4))>>3
2747  70 60 64  extui a6, a7, 0, 7  | a6=a7 bits 0..6
274A  F0 66 82  mull a6, a6, a15  | a6=a6*a15
274D  4B 66     addi.n a6, a6, 4  | a6=a6+4
274F  60 63 41  srli a6, a6, 3  | a6=a6>>3

L27  if yflag < 128 {
2752  B2 A0 80  movi a11, 128  | a11=128
2755  B7 37 02  bltu a7, a11, 0x403823e7  | If a7<a11 unsigned go 275B
2758  C6 DB 00  j 0x40382757  | Jump 2ACB

L28  let dx = x.wrapping_sub(a)
275B  20 D4 C0  sub a13, a4, a2  | a13=a4-a2

L29  let dy = y.wrapping_sub(b)
275E  30 E6 C0  sub a14, a6, a3  | a14=a6-a3

L30  let length = dx.wrapping_mul(dx).wrapping_add(dy.wrapping_mul(dy))
2761  D0 7D 82  mull a7, a13, a13  | a7=a13*a13
2764  E0 BE 82  mull a11, a14, a14  | a11=a14*a14
2767  BA 77     add.n a7, a7, a11  | a7=a7+a11
2769  8D 07     mov.n a8, a7  | a8=a7
276B  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L31  let lowy = std.num.max(std.num.min(y,b),r).wrapping_sub(r)>>4
276D  0C 0B     movi.n a11, 0  | a11=0
276F  37 B6 01  bgeu a6, a3, 0x40382400  | If a6>=a3 unsigned go 2774
2772  0C 1B     movi.n a11, 1  | a11=1
2774  7D 06     mov.n a7, a6  | a7=a6
2776  56 1B 00  bnez a11, 0x40382407  | If a11!=0 go 277B
2779  7D 03     mov.n a7, a3  | a7=a3
277B  0C 0B     movi.n a11, 0  | a11=0
277D  57 37 01  bltu a7, a5, 0x4038240e  | If a7<a5 unsigned go 2782
2780  0C 1B     movi.n a11, 1  | a11=1
2782  56 1B 00  bnez a11, 0x40382413  | If a11!=0 go 2787
2785  7D 05     mov.n a7, a5  | a7=a5
2787  50 77 C0  sub a7, a7, a5  | a7=a7-a5
278A  70 74 41  srli a7, a7, 4  | a7=a7>>4
278D  8D 07     mov.n a8, a7  | a8=a7
278F  82 61 18  s32i a8, a1, 96  | u32[a1+96]=a8

L32  let lowx = std.num.max(std.num.min(x,a),r).wrapping_sub(r)>>4
2792  0C 0B     movi.n a11, 0  | a11=0
2794  27 B4 01  bgeu a4, a2, 0x40382425  | If a4>=a2 unsigned go 2799
2797  0C 1B     movi.n a11, 1  | a11=1
2799  7D 04     mov.n a7, a4  | a7=a4
279B  56 1B 00  bnez a11, 0x4038242c  | If a11!=0 go 27A0
279E  7D 02     mov.n a7, a2  | a7=a2
27A0  0C 0B     movi.n a11, 0  | a11=0
27A2  57 37 01  bltu a7, a5, 0x40382433  | If a7<a5 unsigned go 27A7
27A5  0C 1B     movi.n a11, 1  | a11=1
27A7  56 1B 00  bnez a11, 0x40382438  | If a11!=0 go 27AC
27AA  7D 05     mov.n a7, a5  | a7=a5
27AC  50 77 C0  sub a7, a7, a5  | a7=a7-a5
27AF  70 74 41  srli a7, a7, 4  | a7=a7>>4
27B2  8D 07     mov.n a8, a7  | a8=a7
27B4  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L33  let highy = std.num.min(h,(std.num.max(y,b).wrapping_add(r)>>4)+1)
27B6  0C 0B     movi.n a11, 0  | a11=0
27B8  37 36 01  bltu a6, a3, 0x40382449  | If a6<a3 unsigned go 27BD
27BB  0C 1B     movi.n a11, 1  | a11=1
27BD  7D 06     mov.n a7, a6  | a7=a6
27BF  56 1B 00  bnez a11, 0x40382450  | If a11!=0 go 27C4
27C2  7D 03     mov.n a7, a3  | a7=a3
27C4  5A 77     add.n a7, a7, a5  | a7=a7+a5
27C6  70 74 41  srli a7, a7, 4  | a7=a7>>4
27C9  1B 77     addi.n a7, a7, 1  | a7=a7+1
27CB  0C 08     movi.n a8, 0  | a8=0
27CD  77 BF 01  bgeu a15, a7, 0x4038245e  | If a15>=a7 unsigned go 27D2
27D0  0C 18     movi.n a8, 1  | a8=1
27D2  82 61 19  s32i a8, a1, 100  | u32[a1+100]=a8
27D5  BD 0F     mov.n a11, a15  | a11=a15
27D7  82 21 19  l32i a8, a1, 100  | a8=u32[a1+100]
27DA  56 18 00  bnez a8, 0x4038246b  | If a8!=0 go 27DF
27DD  BD 07     mov.n a11, a7  | a11=a7
27DF  8D 0B     mov.n a8, a11  | a8=a11
27E1  82 61 1A  s32i a8, a1, 104  | u32[a1+104]=a8

L34  let highx = std.num.min(w,(std.num.max(x,a).wrapping_add(r)>>4)+1)
27E4  0C 0B     movi.n a11, 0  | a11=0
27E6  27 34 01  bltu a4, a2, 0x40382477  | If a4<a2 unsigned go 27EB
27E9  0C 1B     movi.n a11, 1  | a11=1
27EB  7D 04     mov.n a7, a4  | a7=a4
27ED  56 1B 00  bnez a11, 0x4038247e  | If a11!=0 go 27F2
27F0  7D 02     mov.n a7, a2  | a7=a2
27F2  5A 77     add.n a7, a7, a5  | a7=a7+a5
27F4  70 74 41  srli a7, a7, 4  | a7=a7>>4
27F7  1B 77     addi.n a7, a7, 1  | a7=a7+1
27F9  0C 08     movi.n a8, 0  | a8=0
27FB  77 BC 01  bgeu a12, a7, 0x4038248c  | If a12>=a7 unsigned go 2800
27FE  0C 18     movi.n a8, 1  | a8=1
2800  82 61 1B  s32i a8, a1, 108  | u32[a1+108]=a8
2803  BD 0C     mov.n a11, a12  | a11=a12
2805  82 21 1B  l32i a8, a1, 108  | a8=u32[a1+108]
2808  56 18 00  bnez a8, 0x40382499  | If a8!=0 go 280D
280B  BD 07     mov.n a11, a7  | a11=a7
280D  8D 0B     mov.n a8, a11  | a8=a11
280F  89 51     s32i.n a8, a1, 20  | u32[a1+20]=a8

L36  let v = lowy
2811  82 21 18  l32i a8, a1, 96  | a8=u32[a1+96]
2814  BD 08     mov.n a11, a8  | a11=a8

L37  let u = lowx
2816  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
2818  7D 08     mov.n a7, a8  | a7=a8

L38  while lowx < highx && v < highy {
281A  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
281C  98 51     l32i.n a9, a1, 20  | a9=u32[a1+20]
281E  97 38 02  bltu a8, a9, 0x403824b0  | If a8<a9 unsigned go 2824
2821  86 A9 00  j 0x40382757  | Jump 2ACB
2824  92 21 1A  l32i a9, a1, 104  | a9=u32[a1+104]
2827  97 3B 02  bltu a11, a9, 0x403824b9  | If a11<a9 unsigned go 282D
282A  46 A7 00  j 0x40382757  | Jump 2ACB

L39  let px = (u<<4).wrapping_add(8)
282D  C0 87 11  slli a8, a7, 4  | a8=a7<<4
2830  82 61 1E  s32i a8, a1, 120  | u32[a1+120]=a8
2833  82 21 1E  l32i a8, a1, 120  | a8=u32[a1+120]
2836  8B 88     addi.n a8, a8, 8  | a8=a8+8
2838  82 61 1F  s32i a8, a1, 124  | u32[a1+124]=a8
283B  82 21 1F  l32i a8, a1, 124  | a8=u32[a1+124]
283E  89 61     s32i.n a8, a1, 24  | u32[a1+24]=a8

L40  let py = (v<<4).wrapping_add(8)
2840  C0 8B 11  slli a8, a11, 4  | a8=a11<<4
2843  82 61 20  s32i a8, a1, 128  | u32[a1+128]=a8
2846  82 21 20  l32i a8, a1, 128  | a8=u32[a1+128]
2849  8B 88     addi.n a8, a8, 8  | a8=a8+8
284B  82 61 21  s32i a8, a1, 132  | u32[a1+132]=a8
284E  82 21 21  l32i a8, a1, 132  | a8=u32[a1+132]
2851  89 71     s32i.n a8, a1, 28  | u32[a1+28]=a8

L41  let dot = dx.wrapping_mul(px.wrapping_sub(a)).wrapping_add(dy.wrapping_mul(py.wrapping_sub(b)))
2853  88 61     l32i.n a8, a1, 24  | a8=u32[a1+24]
2855  20 88 C0  sub a8, a8, a2  | a8=a8-a2
2858  82 61 22  s32i a8, a1, 136  | u32[a1+136]=a8
285B  92 21 22  l32i a9, a1, 136  | a9=u32[a1+136]
285E  90 8D 82  mull a8, a13, a9  | a8=a13*a9
2861  82 61 23  s32i a8, a1, 140  | u32[a1+140]=a8
2864  88 71     l32i.n a8, a1, 28  | a8=u32[a1+28]
2866  30 88 C0  sub a8, a8, a3  | a8=a8-a3
2869  82 61 24  s32i a8, a1, 144  | u32[a1+144]=a8
286C  92 21 24  l32i a9, a1, 144  | a9=u32[a1+144]
286F  90 8E 82  mull a8, a14, a9  | a8=a14*a9
2872  82 61 25  s32i a8, a1, 148  | u32[a1+148]=a8
2875  82 21 23  l32i a8, a1, 140  | a8=u32[a1+140]
2878  92 21 25  l32i a9, a1, 148  | a9=u32[a1+148]
287B  9A 88     add.n a8, a8, a9  | a8=a8+a9
287D  82 61 26  s32i a8, a1, 152  | u32[a1+152]=a8
2880  82 21 26  l32i a8, a1, 152  | a8=u32[a1+152]
2883  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8

L42  let t = if dot>=0x80000000 { 0u32 } else { (std.num.min(dot,length)<<8)/(length|1) }
2885  81 C8 F6  l32r a8, 0x40380034  | a8=0x80000000 @03A8
2888  82 61 27  s32i a8, a1, 156  | u32[a1+156]=a8
288B  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
288D  92 21 27  l32i a9, a1, 156  | a9=u32[a1+156]
2890  97 38 06  bltu a8, a9, 0x40382526  | If a8<a9 unsigned go 289A
2893  0C 08     movi.n a8, 0  | a8=0
2895  89 81     s32i.n a8, a1, 32  | u32[a1+32]=a8
2897  C6 11 00  j 0x4038256e  | Jump 28E2
289A  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
289C  98 01     l32i.n a9, a1, 0  | a9=u32[a1]
289E  97 38 04  bltu a8, a9, 0x40382532  | If a8<a9 unsigned go 28A6
28A1  0C 08     movi.n a8, 0  | a8=0
28A3  46 00 00  j 0x40382534  | Jump 28A8
28A6  0C 18     movi.n a8, 1  | a8=1
28A8  82 61 29  s32i a8, a1, 164  | u32[a1+164]=a8
28AB  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
28AD  89 91     s32i.n a8, a1, 36  | u32[a1+36]=a8
28AF  82 21 29  l32i a8, a1, 164  | a8=u32[a1+164]
28B2  56 38 00  bnez a8, 0x40382545  | If a8!=0 go 28B9
28B5  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
28B7  89 91     s32i.n a8, a1, 36  | u32[a1+36]=a8
28B9  88 91     l32i.n a8, a1, 36  | a8=u32[a1+36]
28BB  80 88 11  slli a8, a8, 8  | a8=a8<<8
28BE  82 61 2A  s32i a8, a1, 168  | u32[a1+168]=a8
28C1  0C 18     movi.n a8, 1  | a8=1
28C3  82 61 2B  s32i a8, a1, 172  | u32[a1+172]=a8
28C6  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
28C8  92 21 2B  l32i a9, a1, 172  | a9=u32[a1+172]
28CB  90 88 20  or a8, a8, a9  | a8=a8|a9
28CE  82 61 2C  s32i a8, a1, 176  | u32[a1+176]=a8
28D1  82 21 2A  l32i a8, a1, 168  | a8=u32[a1+168]
28D4  92 21 2C  l32i a9, a1, 176  | a9=u32[a1+176]
28D7  90 88 C2  quou a8, a8, a9  | a8=a8/a9
28DA  82 61 2D  s32i a8, a1, 180  | u32[a1+180]=a8
28DD  82 21 2D  l32i a8, a1, 180  | a8=u32[a1+180]
28E0  89 81     s32i.n a8, a1, 32  | u32[a1+32]=a8
28E2  88 81     l32i.n a8, a1, 32  | a8=u32[a1+32]
28E4  89 A1     s32i.n a8, a1, 40  | u32[a1+40]=a8

L43  let tx = px.wrapping_sub(a).wrapping_sub((dx.wrapping_mul(t).wrapping_add(128))>>8)
28E6  88 61     l32i.n a8, a1, 24  | a8=u32[a1+24]
28E8  20 88 C0  sub a8, a8, a2  | a8=a8-a2
28EB  82 61 2E  s32i a8, a1, 184  | u32[a1+184]=a8
28EE  98 A1     l32i.n a9, a1, 40  | a9=u32[a1+40]
28F0  90 8D 82  mull a8, a13, a9  | a8=a13*a9
28F3  82 61 2F  s32i a8, a1, 188  | u32[a1+188]=a8
28F6  82 A0 80  movi a8, 128  | a8=128
28F9  82 61 30  s32i a8, a1, 192  | u32[a1+192]=a8
28FC  82 21 2F  l32i a8, a1, 188  | a8=u32[a1+188]
28FF  92 21 30  l32i a9, a1, 192  | a9=u32[a1+192]
2902  9A 88     add.n a8, a8, a9  | a8=a8+a9
2904  82 61 31  s32i a8, a1, 196  | u32[a1+196]=a8
2907  82 21 31  l32i a8, a1, 196  | a8=u32[a1+196]
290A  80 88 41  srli a8, a8, 8  | a8=a8>>8
290D  82 61 32  s32i a8, a1, 200  | u32[a1+200]=a8
2910  82 21 2E  l32i a8, a1, 184  | a8=u32[a1+184]
2913  92 21 32  l32i a9, a1, 200  | a9=u32[a1+200]
2916  90 88 C0  sub a8, a8, a9  | a8=a8-a9
2919  82 61 33  s32i a8, a1, 204  | u32[a1+204]=a8
291C  82 21 33  l32i a8, a1, 204  | a8=u32[a1+204]
291F  89 B1     s32i.n a8, a1, 44  | u32[a1+44]=a8

L44  let ty = py.wrapping_sub(b).wrapping_sub((dy.wrapping_mul(t).wrapping_add(128))>>8)
2921  88 71     l32i.n a8, a1, 28  | a8=u32[a1+28]
2923  30 88 C0  sub a8, a8, a3  | a8=a8-a3
2926  82 61 34  s32i a8, a1, 208  | u32[a1+208]=a8
2929  98 A1     l32i.n a9, a1, 40  | a9=u32[a1+40]
292B  90 8E 82  mull a8, a14, a9  | a8=a14*a9
292E  82 61 35  s32i a8, a1, 212  | u32[a1+212]=a8
2931  82 A0 80  movi a8, 128  | a8=128
2934  82 61 36  s32i a8, a1, 216  | u32[a1+216]=a8
2937  82 21 35  l32i a8, a1, 212  | a8=u32[a1+212]
293A  92 21 36  l32i a9, a1, 216  | a9=u32[a1+216]
293D  9A 88     add.n a8, a8, a9  | a8=a8+a9
293F  82 61 37  s32i a8, a1, 220  | u32[a1+220]=a8
2942  82 21 37  l32i a8, a1, 220  | a8=u32[a1+220]
2945  80 88 41  srli a8, a8, 8  | a8=a8>>8
2948  82 61 38  s32i a8, a1, 224  | u32[a1+224]=a8
294B  82 21 34  l32i a8, a1, 208  | a8=u32[a1+208]
294E  92 21 38  l32i a9, a1, 224  | a9=u32[a1+224]
2951  90 88 C0  sub a8, a8, a9  | a8=a8-a9
2954  82 61 39  s32i a8, a1, 228  | u32[a1+228]=a8
2957  82 21 39  l32i a8, a1, 228  | a8=u32[a1+228]
295A  89 C1     s32i.n a8, a1, 48  | u32[a1+48]=a8

L45  let d = tx.wrapping_mul(tx).wrapping_add(ty.wrapping_mul(ty)) & 0xffffff
295C  88 B1     l32i.n a8, a1, 44  | a8=u32[a1+44]
295E  98 B1     l32i.n a9, a1, 44  | a9=u32[a1+44]
2960  90 88 82  mull a8, a8, a9  | a8=a8*a9
2963  82 61 3A  s32i a8, a1, 232  | u32[a1+232]=a8
2966  88 C1     l32i.n a8, a1, 48  | a8=u32[a1+48]
2968  98 C1     l32i.n a9, a1, 48  | a9=u32[a1+48]
296A  90 88 82  mull a8, a8, a9  | a8=a8*a9
296D  82 61 3B  s32i a8, a1, 236  | u32[a1+236]=a8
2970  82 21 3A  l32i a8, a1, 232  | a8=u32[a1+232]
2973  92 21 3B  l32i a9, a1, 236  | a9=u32[a1+236]
2976  9A 88     add.n a8, a8, a9  | a8=a8+a9
2978  82 61 3C  s32i a8, a1, 240  | u32[a1+240]=a8
297B  81 FA F6  l32r a8, 0x403801f0  | a8=0xFFFFFF @0564
297E  82 61 3D  s32i a8, a1, 244  | u32[a1+244]=a8
2981  82 21 3C  l32i a8, a1, 240  | a8=u32[a1+240]
2984  92 21 3D  l32i a9, a1, 244  | a9=u32[a1+244]
2987  90 88 10  and a8, a8, a9  | a8=a8&a9
298A  82 61 3E  s32i a8, a1, 248  | u32[a1+248]=a8
298D  82 21 3E  l32i a8, a1, 248  | a8=u32[a1+248]
2990  89 D1     s32i.n a8, a1, 52  | u32[a1+52]=a8

L46  if d < rr {
2992  88 D1     l32i.n a8, a1, 52  | a8=u32[a1+52]
2994  98 41     l32i.n a9, a1, 16  | a9=u32[a1+16]
2996  97 38 02  bltu a8, a9, 0x40382628  | If a8<a9 unsigned go 299C
2999  86 47 00  j 0x40382747  | Jump 2ABB

L47  let alpha = std.num.min((rr-d)/(r<<1),15u32)
299C  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
299E  98 D1     l32i.n a9, a1, 52  | a9=u32[a1+52]
29A0  90 88 C0  sub a8, a8, a9  | a8=a8-a9
29A3  82 61 40  s32i a8, a1, 0x100  | u32[a1+0x100]=a8
29A6  F0 85 11  slli a8, a5, 1  | a8=a5<<1
29A9  82 61 41  s32i a8, a1, 0x104  | u32[a1+0x104]=a8
29AC  82 21 40  l32i a8, a1, 0x100  | a8=u32[a1+0x100]
29AF  92 21 41  l32i a9, a1, 0x104  | a9=u32[a1+0x104]
29B2  90 88 C2  quou a8, a8, a9  | a8=a8/a9
29B5  89 E1     s32i.n a8, a1, 56  | u32[a1+56]=a8
29B7  0C F8     movi.n a8, 15  | a8=15
29B9  82 61 42  s32i a8, a1, 0x108  | u32[a1+0x108]=a8
29BC  88 E1     l32i.n a8, a1, 56  | a8=u32[a1+56]
29BE  92 21 42  l32i a9, a1, 0x108  | a9=u32[a1+0x108]
29C1  97 38 04  bltu a8, a9, 0x40382655  | If a8<a9 unsigned go 29C9
29C4  0C 08     movi.n a8, 0  | a8=0
29C6  46 00 00  j 0x40382657  | Jump 29CB
29C9  0C 18     movi.n a8, 1  | a8=1
29CB  82 61 43  s32i a8, a1, 0x10c  | u32[a1+0x10c]=a8
29CE  88 E1     l32i.n a8, a1, 56  | a8=u32[a1+56]
29D0  89 F1     s32i.n a8, a1, 60  | u32[a1+60]=a8
29D2  82 21 43  l32i a8, a1, 0x10c  | a8=u32[a1+0x10c]
29D5  56 38 00  bnez a8, 0x40382668  | If a8!=0 go 29DC
29D8  0C F8     movi.n a8, 15  | a8=15
29DA  89 F1     s32i.n a8, a1, 60  | u32[a1+60]=a8
29DC  88 F1     l32i.n a8, a1, 60  | a8=u32[a1+60]
29DE  82 61 10  s32i a8, a1, 64  | u32[a1+64]=a8

L48  let idx = v.wrapping_mul(w).wrapping_add(u)
29E1  C0 8B 82  mull a8, a11, a12  | a8=a11*a12
29E4  82 61 44  s32i a8, a1, 0x110  | u32[a1+0x110]=a8
29E7  82 21 44  l32i a8, a1, 0x110  | a8=u32[a1+0x110]
29EA  7A 88     add.n a8, a8, a7  | a8=a8+a7
29EC  82 61 45  s32i a8, a1, 0x114  | u32[a1+0x114]=a8
29EF  82 21 45  l32i a8, a1, 0x114  | a8=u32[a1+0x114]
29F2  82 61 11  s32i a8, a1, 68  | u32[a1+68]=a8

L49  let addr = out.wrapping_add(idx>>1)
29F5  82 21 11  l32i a8, a1, 68  | a8=u32[a1+68]
29F8  80 81 41  srli a8, a8, 1  | a8=a8>>1
29FB  82 61 46  s32i a8, a1, 0x118  | u32[a1+0x118]=a8
29FE  82 21 16  l32i a8, a1, 88  | a8=u32[a1+88]
2A01  92 21 46  l32i a9, a1, 0x118  | a9=u32[a1+0x118]
2A04  9A 88     add.n a8, a8, a9  | a8=a8+a9
2A06  82 61 47  s32i a8, a1, 0x11c  | u32[a1+0x11c]=a8
2A09  82 21 47  l32i a8, a1, 0x11c  | a8=u32[a1+0x11c]
2A0C  82 61 12  s32i a8, a1, 72  | u32[a1+72]=a8

L50  let shift = ((idx^1)&1)<<2
2A0F  0C 18     movi.n a8, 1  | a8=1
2A11  82 61 48  s32i a8, a1, 0x120  | u32[a1+0x120]=a8
2A14  82 21 11  l32i a8, a1, 68  | a8=u32[a1+68]
2A17  92 21 48  l32i a9, a1, 0x120  | a9=u32[a1+0x120]
2A1A  90 88 30  xor a8, a8, a9  | a8=a8^a9
2A1D  82 61 49  s32i a8, a1, 0x124  | u32[a1+0x124]=a8
2A20  82 21 49  l32i a8, a1, 0x124  | a8=u32[a1+0x124]
2A23  80 80 04  extui a8, a8, 0, 1  | a8=a8 bit 0
2A26  82 61 4A  s32i a8, a1, 0x128  | u32[a1+0x128]=a8
2A29  82 21 4A  l32i a8, a1, 0x128  | a8=u32[a1+0x128]
2A2C  E0 88 11  slli a8, a8, 2  | a8=a8<<2
2A2F  82 61 4B  s32i a8, a1, 0x12c  | u32[a1+0x12c]=a8
2A32  82 21 4B  l32i a8, a1, 0x12c  | a8=u32[a1+0x12c]
2A35  82 61 13  s32i a8, a1, 76  | u32[a1+76]=a8

L51  let old = Memory.byte(addr)
2A38  82 21 12  l32i a8, a1, 72  | a8=u32[a1+72]
2A3B  82 08 00  l8ui a8, a8, 0  | a8=u8[a8]
2A3E  82 61 4C  s32i a8, a1, 0x130  | u32[a1+0x130]=a8
2A41  82 21 4C  l32i a8, a1, 0x130  | a8=u32[a1+0x130]
2A44  82 61 14  s32i a8, a1, 80  | u32[a1+80]=a8

L54  let prior = (old>>shift)&15
2A47  82 21 14  l32i a8, a1, 80  | a8=u32[a1+80]
2A4A  92 21 13  l32i a9, a1, 76  | a9=u32[a1+76]
2A4D  00 09 40  ssr a9  | Set right shift to a9&31
2A50  80 80 91  srl a8, a8  | a8=a8>>shift
2A53  82 61 4D  s32i a8, a1, 0x134  | u32[a1+0x134]=a8
2A56  82 21 4D  l32i a8, a1, 0x134  | a8=u32[a1+0x134]
2A59  80 80 34  extui a8, a8, 0, 4  | a8=a8 bits 0..3
2A5C  82 61 4E  s32i a8, a1, 0x138  | u32[a1+0x138]=a8
2A5F  82 21 4E  l32i a8, a1, 0x138  | a8=u32[a1+0x138]
2A62  89 31     s32i.n a8, a1, 12  | u32[a1+12]=a8

L55  let delta = std.num.max(prior,alpha).wrapping_sub(prior)
2A64  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
2A66  92 21 10  l32i a9, a1, 64  | a9=u32[a1+64]
2A69  97 B8 04  bgeu a8, a9, 0x403826fd  | If a8>=a9 unsigned go 2A71
2A6C  0C 08     movi.n a8, 0  | a8=0
2A6E  46 00 00  j 0x403826ff  | Jump 2A73
2A71  0C 18     movi.n a8, 1  | a8=1
2A73  82 61 4F  s32i a8, a1, 0x13c  | u32[a1+0x13c]=a8
2A76  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
2A78  82 61 15  s32i a8, a1, 84  | u32[a1+84]=a8
2A7B  82 21 4F  l32i a8, a1, 0x13c  | a8=u32[a1+0x13c]
2A7E  56 58 00  bnez a8, 0x40382713  | If a8!=0 go 2A87
2A81  82 21 10  l32i a8, a1, 64  | a8=u32[a1+64]
2A84  82 61 15  s32i a8, a1, 84  | u32[a1+84]=a8
2A87  82 21 15  l32i a8, a1, 84  | a8=u32[a1+84]
2A8A  98 31     l32i.n a9, a1, 12  | a9=u32[a1+12]
2A8C  90 88 C0  sub a8, a8, a9  | a8=a8-a9
2A8F  82 61 50  s32i a8, a1, 0x140  | u32[a1+0x140]=a8
2A92  82 21 50  l32i a8, a1, 0x140  | a8=u32[a1+0x140]
2A95  82 61 51  s32i a8, a1, 0x144  | u32[a1+0x144]=a8

L56  Memory.put(addr,old.wrapping_add(delta<<shift))
2A98  82 21 51  l32i a8, a1, 0x144  | a8=u32[a1+0x144]
2A9B  92 21 13  l32i a9, a1, 76  | a9=u32[a1+76]
2A9E  00 19 40  ssl a9  | Set left shift to a9&31
2AA1  00 88 A1  sll a8, a8  | a8=a8<<shift
2AA4  82 61 52  s32i a8, a1, 0x148  | u32[a1+0x148]=a8
2AA7  82 21 14  l32i a8, a1, 80  | a8=u32[a1+80]
2AAA  92 21 52  l32i a9, a1, 0x148  | a9=u32[a1+0x148]
2AAD  9A 88     add.n a8, a8, a9  | a8=a8+a9
2AAF  82 61 53  s32i a8, a1, 0x14c  | u32[a1+0x14c]=a8
2AB2  82 21 12  l32i a8, a1, 72  | a8=u32[a1+72]
2AB5  92 21 53  l32i a9, a1, 0x14c  | a9=u32[a1+0x14c]
2AB8  92 48 00  s8i a9, a8, 0  | u8[a8]=a9

L58  u=u.wrapping_add(1)
2ABB  1B 77     addi.n a7, a7, 1  | a7=a7+1

L59  if u>=highx {
2ABD  98 51     l32i.n a9, a1, 20  | a9=u32[a1+20]
2ABF  97 37 05  bltu a7, a9, 0x40382754  | If a7<a9 unsigned go 2AC8

L60  u=lowx
2AC2  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
2AC4  7D 08     mov.n a7, a8  | a7=a8

L61  v=v.wrapping_add(1)
2AC6  1B BB     addi.n a11, a11, 1  | a11=a11+1

L38  while lowx < highx && v < highy {
2AC8  86 53 FF  j 0x403824a6  | Jump 281A

L65  a=x
2ACB  2D 04     mov.n a2, a4  | a2=a4

L66  b=y
2ACD  3D 06     mov.n a3, a6  | a3=a6

L22  while p < end {
2ACF  46 16 FF  j 0x403823b8  | Jump 272C

L15  fn stroke(out:u32,w:u32,h:u32,r:u32,points:u32) needs { Memory } {
2AD2  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2AD4–2C73</code> &nbsp; <strong>inflate_masks</strong> &nbsp; · &nbsp; 416 B</summary>

[standard/main.blood · L71](../../source/standard/src/main.blood#L71) · 171 instructions

```
L71  pub fn inflate_masks(dest:u32,cap:u32,src:u32,size:u32,flags:u32) -> u32 needs { Memory } {
2AD4  36 81 00  entry a1, 64  | Stack 64 B
2AD7  29 11     s32i.n a2, a1, 4  | u32[a1+4]=a2

L72  if dest!=0x3fca0000 || cap!=OUTPUT || src!=0x3fc98000 || size!=SIZE || flags!=0 { return 0 }
2AD9  21 28 F6  l32r a2, 0x40380008  | a2=0x3FCA0000 @037C
2ADC  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
2ADE  27 98 14  bne a8, a2, 0x40382782  | If a8!=a2 go 2AF6

L9  priv const OUTPUT:u32 = 47259
2AE1  21 27 F6  l32r a2, 0x4038000c  | a2=0xB89B @0380

L72  if dest!=0x3fca0000 || cap!=OUTPUT || src!=0x3fc98000 || size!=SIZE || flags!=0 { return 0 }
2AE4  27 93 0E  bne a3, a2, 0x40382782  | If a3!=a2 go 2AF6
2AE7  21 27 F6  l32r a2, 0x40380010  | a2=0x3FC98000 @0384
2AEA  27 94 08  bne a4, a2, 0x40382782  | If a4!=a2 go 2AF6

L7  priv const SIZE:u32 = 824
2AED  22 A3 38  movi a2, 0x338  | a2=824

L72  if dest!=0x3fca0000 || cap!=OUTPUT || src!=0x3fc98000 || size!=SIZE || flags!=0 { return 0 }
2AF0  27 95 02  bne a5, a2, 0x40382782  | If a5!=a2 go 2AF6
2AF3  16 36 00  beqz a6, 0x40382786  | If a6==0 go 2AFA
2AF6  0C 02     movi.n a2, 0  | a2=0
2AF8  1D F0     retw.n  | Return

L73  let hash=0u32
2AFA  0C 03     movi.n a3, 0  | a3=0

L7  priv const SIZE:u32 = 824
2AFC  22 A3 38  movi a2, 0x338  | a2=824

L74  for a in src..src.wrapping_add(SIZE) { hash=hash.wrapping_mul(31)^Memory.byte(a) }
2AFF  2A 54     add.n a5, a4, a2  | a5=a4+a2
2B01  2D 04     mov.n a2, a4  | a2=a4
2B03  57 B2 0F  bgeu a2, a5, 0x403827a2  | If a2>=a5 unsigned go 2B16
2B06  1C F6     movi.n a6, 31  | a6=31
2B08  60 33 82  mull a3, a3, a6  | a3=a3*a6
2B0B  62 02 00  l8ui a6, a2, 0  | a6=u8[a2]
2B0E  60 33 30  xor a3, a3, a6  | a3=a3^a6
2B11  1B 22     addi.n a2, a2, 1  | a2=a2+1
2B13  06 FB FF  j 0x4038278f  | Jump 2B03

L8  priv const CHECK:u32 = 0xc310a52c
2B16  21 94 F6  l32r a2, 0x403801f4  | a2=0xC310A52C @0568

L75  if hash!=CHECK { return 0 }
2B19  27 13 03  beq a3, a2, 0x403827ac  | If a3==a2 go 2B20
2B1C  0C 02     movi.n a2, 0  | a2=0
2B1E  1D F0     retw.n  | Return

L9  priv const OUTPUT:u32 = 47259
2B20  21 18 F6  l32r a2, 0x4038000c  | a2=0xB89B @0380

L76  for a in dest..dest.wrapping_add(OUTPUT) { Memory.put(a,0) }
2B23  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
2B25  2A 38     add.n a3, a8, a2  | a3=a8+a2
2B27  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
2B29  2D 08     mov.n a2, a8  | a2=a8
2B2B  37 B2 09  bgeu a2, a3, 0x403827c4  | If a2>=a3 unsigned go 2B38
2B2E  0C 05     movi.n a5, 0  | a5=0
2B30  52 42 00  s8i a5, a2, 0  | u8[a2]=a5
2B33  1B 22     addi.n a2, a2, 1  | a2=a2+1
2B35  86 FC FF  j 0x403827b7  | Jump 2B2B

L77  let input=src
2B38  2D 04     mov.n a2, a4  | a2=a4

L79  while input < src+199 {
2B3A  32 A0 C7  movi a3, 199  | a3=199
2B3D  3A 34     add.n a3, a4, a3  | a3=a4+a3
2B3F  37 32 02  bltu a2, a3, 0x403827d1  | If a2<a3 unsigned go 2B45
2B42  46 4A 00  j 0x403828fb  | Jump 2C6F

L80  let header=dest+Memory.byte(input)+(Memory.byte(input.wrapping_add(1))<<8)
2B45  32 02 00  l8ui a3, a2, 0  | a3=u8[a2]
2B48  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
2B4A  3A 38     add.n a3, a8, a3  | a3=a8+a3
2B4C  1B 52     addi.n a5, a2, 1  | a5=a2+1
2B4E  52 05 00  l8ui a5, a5, 0  | a5=u8[a5]
2B51  80 55 11  slli a5, a5, 8  | a5=a5<<8
2B54  5A 33     add.n a3, a3, a5  | a3=a3+a5
2B56  8D 03     mov.n a8, a3  | a8=a3
2B58  89 31     s32i.n a8, a1, 12  | u32[a1+12]=a8

L81  let count=Memory.byte(input.wrapping_add(2))
2B5A  2B 32     addi.n a3, a2, 2  | a3=a2+2
2B5C  32 03 00  l8ui a3, a3, 0  | a3=u8[a3]
2B5F  8D 03     mov.n a8, a3  | a8=a3
2B61  89 41     s32i.n a8, a1, 16  | u32[a1+16]=a8

L82  let used=Memory.byte(input.wrapping_add(3))
2B63  3B 32     addi.n a3, a2, 3  | a3=a2+3
2B65  32 03 00  l8ui a3, a3, 0  | a3=u8[a3]
2B68  8D 03     mov.n a8, a3  | a8=a3
2B6A  89 51     s32i.n a8, a1, 20  | u32[a1+20]=a8

L83  let base=input.wrapping_add(4)
2B6C  4B 22     addi.n a2, a2, 4  | a2=a2+4
2B6E  8D 02     mov.n a8, a2  | a8=a2
2B70  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8

L84  input=base.wrapping_add(3)
2B72  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
2B74  3B 28     addi.n a2, a8, 3  | a2=a8+3

L85  Memory.put(header,count)
2B76  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
2B78  98 41     l32i.n a9, a1, 16  | a9=u32[a1+16]
2B7A  92 48 00  s8i a9, a8, 0  | u8[a8]=a9

L86  let offset=0u32
2B7D  0C 06     movi.n a6, 0  | a6=0

L87  let ptr=src+199
2B7F  32 A0 C7  movi a3, 199  | a3=199
2B82  3A 74     add.n a7, a4, a3  | a7=a4+a3

L88  for i in 0..used {
2B84  0C 03     movi.n a3, 0  | a3=0
2B86  98 51     l32i.n a9, a1, 20  | a9=u32[a1+20]
2B88  97 33 02  bltu a3, a9, 0x4038281a  | If a3<a9 unsigned go 2B8E
2B8B  46 37 00  j 0x403828f8  | Jump 2C6C

L89  if i==10 && count!=11 { ptr=src+666 }
2B8E  0C A5     movi.n a5, 10  | a5=10
2B90  57 93 0B  bne a3, a5, 0x4038282b  | If a3!=a5 go 2B9F
2B93  0C B5     movi.n a5, 11  | a5=11
2B95  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
2B97  57 18 04  beq a8, a5, 0x4038282b  | If a8==a5 go 2B9F
2B9A  52 A2 9A  movi a5, 0x29a  | a5=666
2B9D  5A 74     add.n a7, a4, a5  | a7=a4+a5

L90  let at=header.wrapping_add(1).wrapping_add(i.wrapping_mul(7))
2B9F  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
2BA1  1B 58     addi.n a5, a8, 1  | a5=a8+1
2BA3  0C 7A     movi.n a10, 7  | a10=7
2BA5  A0 A3 82  mull a10, a3, a10  | a10=a3*a10
2BA8  AA A5     add.n a10, a5, a10  | a10=a5+a10

L91  let w=0u32
2BAA  0C 08     movi.n a8, 0  | a8=0
2BAC  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L92  let h=0u32
2BAE  0C 05     movi.n a5, 0  | a5=0

L93  let r=0u32
2BB0  0C 0D     movi.n a13, 0  | a13=0

L94  if i<10 {
2BB2  0C A5     movi.n a5, 10  | a5=10
2BB4  57 B3 46  bgeu a3, a5, 0x4038288a  | If a3>=a5 unsigned go 2BFE

L95  let m=Memory.byte(input)
2BB7  B2 02 00  l8ui a11, a2, 0  | a11=u8[a2]

L96  input=input.wrapping_add(1)
2BBA  1B 22     addi.n a2, a2, 1  | a2=a2+1

L97  w=Memory.byte(base)
2BBC  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
2BBE  52 08 00  l8ui a5, a8, 0  | a5=u8[a8]
2BC1  8D 05     mov.n a8, a5  | a8=a5
2BC3  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L98  h=m&63
2BC5  B0 50 54  extui a5, a11, 0, 6  | a5=a11 bits 0..5

L99  r=Memory.byte(base.wrapping_add(2))
2BC8  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
2BCA  2B C8     addi.n a12, a8, 2  | a12=a8+2
2BCC  D2 0C 00  l8ui a13, a12, 0  | a13=u8[a12]

L100  Memory.put(at,48+i)
2BCF  C2 C3 30  addi a12, a3, 48  | a12=a3+48
2BD2  C2 4A 00  s8i a12, a10, 0  | u8[a10]=a12

L101  Memory.put(at.wrapping_add(1),w)
2BD5  1B CA     addi.n a12, a10, 1  | a12=a10+1
2BD7  98 01     l32i.n a9, a1, 0  | a9=u32[a1]
2BD9  92 4C 00  s8i a9, a12, 0  | u8[a12]=a9

L102  Memory.put(at.wrapping_add(2),h)
2BDC  2B CA     addi.n a12, a10, 2  | a12=a10+2
2BDE  52 4C 00  s8i a5, a12, 0  | u8[a12]=a5

L103  Memory.put(at.wrapping_add(3),Memory.byte(base.wrapping_add(1)))
2BE1  3B CA     addi.n a12, a10, 3  | a12=a10+3
2BE3  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
2BE5  1B E8     addi.n a14, a8, 1  | a14=a8+1
2BE7  E2 0E 00  l8ui a14, a14, 0  | a14=u8[a14]
2BEA  E2 4C 00  s8i a14, a12, 0  | u8[a12]=a14

L104  Memory.put(at.wrapping_add(4),(m>>6).wrapping_sub(h)&255)
2BED  4B CA     addi.n a12, a10, 4  | a12=a10+4
2BEF  B0 B6 41  srli a11, a11, 6  | a11=a11>>6
2BF2  50 BB C0  sub a11, a11, a5  | a11=a11-a5
2BF5  B0 B0 74  extui a11, a11, 0, 8  | a11=a11 bits 0..7
2BF8  B2 4C 00  s8i a11, a12, 0  | u8[a12]=a11

L94  if i<10 {
2BFB  86 0A 00  j 0x403828b5  | Jump 2C29

L106  for k in 0..5u32 { Memory.put(at.wrapping_add(k),Memory.byte(input.wrapping_add(k))) }
2BFE  0C 5B     movi.n a11, 5  | a11=5
2C00  0C 05     movi.n a5, 0  | a5=0
2C02  B7 B5 0E  bgeu a5, a11, 0x403828a0  | If a5>=a11 unsigned go 2C14
2C05  5A CA     add.n a12, a10, a5  | a12=a10+a5
2C07  5A D2     add.n a13, a2, a5  | a13=a2+a5
2C09  D2 0D 00  l8ui a13, a13, 0  | a13=u8[a13]
2C0C  D2 4C 00  s8i a13, a12, 0  | u8[a12]=a13
2C0F  1B 55     addi.n a5, a5, 1  | a5=a5+1
2C11  46 FB FF  j 0x4038288e  | Jump 2C02

L107  w=Memory.byte(input.wrapping_add(1))
2C14  1B 52     addi.n a5, a2, 1  | a5=a2+1
2C16  52 05 00  l8ui a5, a5, 0  | a5=u8[a5]
2C19  8D 05     mov.n a8, a5  | a8=a5
2C1B  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L108  h=Memory.byte(input.wrapping_add(2))
2C1D  2B 52     addi.n a5, a2, 2  | a5=a2+2
2C1F  52 05 00  l8ui a5, a5, 0  | a5=u8[a5]

L109  r=Memory.byte(input.wrapping_add(5))
2C22  5B B2     addi.n a11, a2, 5  | a11=a2+5
2C24  D2 0B 00  l8ui a13, a11, 0  | a13=u8[a11]

L110  input=input.wrapping_add(6)
2C27  6B 22     addi.n a2, a2, 6  | a2=a2+6

L112  Memory.put(at.wrapping_add(5),offset&255)
2C29  5B BA     addi.n a11, a10, 5  | a11=a10+5
2C2B  60 C0 74  extui a12, a6, 0, 8  | a12=a6 bits 0..7
2C2E  C2 4B 00  s8i a12, a11, 0  | u8[a11]=a12

L113  Memory.put(at.wrapping_add(6),offset>>8)
2C31  6B AA     addi.n a10, a10, 6  | a10=a10+6
2C33  60 B8 41  srli a11, a6, 8  | a11=a6>>8
2C36  B2 4A 00  s8i a11, a10, 0  | u8[a10]=a11

L114  let out=header.wrapping_add(1).wrapping_add(count.wrapping_mul(7)).wrapping_add(offset)
2C39  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
2C3B  1B A8     addi.n a10, a8, 1  | a10=a8+1
2C3D  0C 7B     movi.n a11, 7  | a11=7
2C3F  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
2C41  B0 B8 82  mull a11, a8, a11  | a11=a8*a11
2C44  BA AA     add.n a10, a10, a11  | a10=a10+a11
2C46  6A AA     add.n a10, a10, a6  | a10=a10+a6

L115  stroke(out,w,h,r,ptr)
2C48  B8 01     l32i.n a11, a1, 0  | a11=u32[a1]
2C4A  CD 05     mov.n a12, a5  | a12=a5
2C4C  ED 07     mov.n a14, a7  | a14=a7
2C4E  65 AB FF  call8 0x40382390  | Call stroke 2704

L116  ptr=ptr.wrapping_add(1).wrapping_add(Memory.byte(ptr)<<1)
2C51  1B A7     addi.n a10, a7, 1  | a10=a7+1
2C53  72 07 00  l8ui a7, a7, 0  | a7=u8[a7]
2C56  F0 77 11  slli a7, a7, 1  | a7=a7<<1
2C59  7A 7A     add.n a7, a10, a7  | a7=a10+a7

L117  offset=offset.wrapping_add(w.wrapping_mul(h).wrapping_add(1)>>1)
2C5B  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
2C5D  50 58 82  mull a5, a8, a5  | a5=a8*a5
2C60  1B 55     addi.n a5, a5, 1  | a5=a5+1
2C62  50 51 41  srli a5, a5, 1  | a5=a5>>1
2C65  5A 66     add.n a6, a6, a5  | a6=a6+a5

L88  for i in 0..used {
2C67  1B 33     addi.n a3, a3, 1  | a3=a3+1
2C69  46 C6 FF  j 0x40382812  | Jump 2B86

L79  while input < src+199 {
2C6C  86 B2 FF  j 0x403827c6  | Jump 2B3A

L9  priv const OUTPUT:u32 = 47259
2C6F  21 C4 F5  l32r a2, 0x4038000c  | a2=0xB89B @0380

L71  pub fn inflate_masks(dest:u32,cap:u32,src:u32,size:u32,flags:u32) -> u32 needs { Memory } {
2C72  1D F0     retw.n  | Return
```

</details>

</details>


<details>
<summary><code>2C74–2C9F</code> &nbsp; <strong>Padding, checksum and digest</strong> &nbsp; · &nbsp; 44 B</summary>

```
2C74  00 00 00 00 00 00 00 00 00 00 00  Checksum alignment · 11 zero bytes place the checksum at the end of a 16-byte block.
2C7F  67           Segment checksum · Starting with 0xEF, the packer combines every payload byte with XOR. The result is 0x67.
2C80  5F A7 B2 64 50 52 7D A0 D9 53 E2 47 8A E7 6B 63 46 EF 26 E6 02 73 7D 13 DF 78 0A 85 4B E6 F4 61  Embedded SHA-256 digest · The digest covers all 11,392 preceding bytes, including the headers, padding and checksum. The loader can use it to detect corruption.
```

</details>

← [AMOLED and battery drivers](04-drivers.md) · [Key](README.md#reading-a-row) · [Raw hex](06-hex.md) →

[Back to the explorer](../../README.md#firmware-explorer) · [Back to the watch](../../README.md#stopwatch-in-blood)
