# Stopwatch in Blood · Firmware listing

[Eight bytes for two buttons](../../README.md#from-a-blood-line-to-eight-bytes) · [Key](#reading-a-row) · [Raw hex](06-hex.md) · [Offline inspector](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/firmware-explorer.html)

**11,424 bytes · 68 functions · 3,840 Xtensa instructions.** Choose a range, then expand just the function or glyph you want. Each range includes its last byte. For the [GPIO read](../../source/firmware/io/src/io.blood#L12), open **Buttons and clock** → **buttons** and look for `11DD`.

| File offsets | Explore by component |
| --- | --- |
| `0000–056B` | [Headers, typeface and constants](01-data.md) |
| `056C–11D3` | [Startup and sleep](02-startup.md) |
| `11D4–1D8B` | [Buttons, timing and the watch face](03-stopwatch.md) |
| `1D8C–2703` | [AMOLED and battery drivers](04-drivers.md) |
| `2704–2C9F` | [Font rasterizer and image trailer](05-rasterizer.md) |

The [detailed file map](../bytes.md#file-map) separates payload and alignment bytes for all 13 regions. The [plain text dump](../firmware.hex.txt) shows the same bytes in file order.

## Reading a row

**L** marks a Blood source line. The rows underneath show the offset, stored bytes, Xtensa instruction and effect. One source expression can generate multiple instructions. The instruction column uses processor addresses. The offset and explanation columns refer to positions in the file.

<details>
<summary><strong>Key to the instruction rows</strong> · registers, addresses and bit operations</summary>

```
11D7  21 85 FC  l32r a2, 0x40380078  | a2=0x60004000 @03EC
  ↑       ↑              ↑                        ↑
offset   bytes       instruction                effect
```

* `a2` is a processor register. The effect on the right shows the value it receives. `@03EC` gives the file offset of the constant. Calls and jumps also show their destination in the file.
* `u32[a2+60]` means four bytes of memory at the address in `a2` plus 60. The number in `u8`, `u16` or `u32` counts bits. Loads of narrow values fill the upper bits with zeros.
* `&`, `|` and `^` mean bitwise AND, OR and exclusive OR. `<<` and `>>` shift bits and fill empty positions with zeros. Bit 0 is the least significant bit.
* Arithmetic keeps the low 32 bits. `/` and `%` use unsigned integers and give the quotient and remainder. `==` tests equality and `!=` tests inequality.
* Offsets are hexadecimal. The two bytes `28 F2` form one instruction. Its fields span bits within the pair. Each individual byte makes sense in the context of its instruction or data field.

</details>

## Where the line numbers come from

The [tracing build](../../trace/README.md) follows each source line through the compiler. The [mapping notes](../bytes.md#where-the-line-numbers-come-from) explain shared constants, generated instructions and expressions that leave no bytes. See [how the mapping was verified](06-hex.md#source-mapping) for the byte counts.

## Checking the listings

[The verifier](../../verify) checks two views of the same image. The [byte check](../../testing/bytes.py) reconstructs the image from the annotated rows and compares all 714 hex rows with the plain text dump. The [source trace](../../trace/check.py) checks both the compact function blocks and the [detailed listings](../bytes.md) against the compiler trace.

[Reproduce the results](../../README.md#reproduce-the-results) · [Back to the explorer](../../README.md#firmware-explorer) · [Back to the watch](../../README.md#stopwatch-in-blood)
