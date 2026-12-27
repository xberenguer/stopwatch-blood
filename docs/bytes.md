# All 11,424 bytes of the stopwatch

[Explore the firmware on GitHub](https://github.com/xberenguer/stopwatch-blood#firmware-explorer) · [Browse the raw hex on the main page](https://github.com/xberenguer/stopwatch-blood#raw-hex) · [Download the full interactive HTML](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/firmware-explorer.html) · [Release files](https://github.com/xberenguer/stopwatch-blood/releases/tag/v1.0.0)

Open any component on the main page to follow its Blood lines and machine instructions. This guide also provides a [plain text dump](firmware.hex.txt) and separate annotated listings.

## How to read a hex dump

The first column is the file offset in hexadecimal. Each pair in the middle is one byte. The last column shows printable ASCII, using a dot for everything else. Here are the first four of 714 rows.

```text
00000000  E9 02 02 5F F8 01 38 40  EE 00 00 00 09 00 00 00  |..._..8@........|
00000010  00 FF FF 00 00 00 00 01  00 80 C9 3F 4C 03 00 00  |...........?L...|
00000020  00 00 0B 0B 13 13 10 58  57 17 58 57 57 58 57 58  |.......XW.XWWXWX|
00000030  58 25 1D 19 1E E9 0F 74  0A 16 0C 20 21 1A 69 28  |X%.....t... !.i(|
```

The first byte, `E9`, identifies an ESP image. The next byte, `02`, says there are two segments to load. Bytes 4–7 are `F8 01 38 40`. Read least significant byte first, that is **0x403801F8**, the address where the chip starts executing. Those four bytes point to the [first instruction](listing/startup.md#blood_entry) at file offset **0x056C**.

## One button read

The [Blood source](../source/firmware/io/src/io.blood#L12) asks for both GPIO pins at once.

```blood
let gpio = Reg.read(0x6000403c)
```

| Offset | Bytes | Xtensa | Effect |
| --- | --- | --- | --- |
| `11D7` | `21 85 FC` | `l32r a2, 0x40380078` | Load the shared base address `0x60004000` from file offset `03EC` into register a2. |
| `11DA` | `C0 20 00` | `memw` | Keep the hardware read in order with earlier memory accesses. |
| `11DD` | `28 F2` | `l32i.n a2, a2, 60` | Read a 32-bit word at the base plus 60 bytes (`0x3C`). |

That single line accounts for eight instruction bytes. The two bytes `28 F2` form a single instruction. Its operation and operands share bits. [The rest of the function](listing/input.md#buttons) extracts the pin values, accounts for opposite electrical polarities and returns one bit per button.

## File map

Each range is inclusive. Follow a section to see its Blood lines and the explanation of each field or instruction. The code rows include the zero bytes between functions. Their two numeric columns separate the work from the padding.

| Hex range | Section | Payload bytes | Alignment bytes |
| --- | --- | ---: | ---: |
| `0000–001F` | [ESP header and first segment descriptor](listing/structure.md) | 32 | 0 |
| `0020–0357` | [Font metrics and stroke paths](listing/typeface.md) | 824 | 0 |
| `0358–036B` | [Digit redraw tables](listing/structure.md) | 19 | 1 |
| `036C–0373` | [Second segment descriptor](listing/structure.md) | 8 | 0 |
| `0374–056B` | [126 constants](listing/constants.md) | 504 | 0 |
| `056C–11D3` | [Startup and sleep](listing/startup.md) · 14 functions | 3,148 | 28 |
| `11D4–12BB` | [Buttons and timer](listing/input.md) · 4 functions | 225 | 7 |
| `12BC–172F` | [Stopwatch logic](listing/controls.md) · 4 functions | 1,137 | 3 |
| `1730–1D8B` | [Watch face](listing/display.md) · 6 functions | 1,615 | 13 |
| `1D8C–2383` | [AMOLED driver](listing/panel.md) · 25 functions | 1,493 | 35 |
| `2384–2703` | [Battery](listing/battery.md) · 13 functions | 883 | 13 |
| `2704–2C73` | [Font rasterizer](listing/rasterizer.md) · 2 functions | 1,392 | 0 |
| `2C74–2C9F` | [Checksum, digest and their alignment](listing/structure.md) | 33 | 11 |
| | **Total** | **11,313** | **111** |

## Where the line numbers come from

A tracing build of the [watch compiler](../native/README.md) kept the parser’s source line with each operation through optimization, register allocation, instruction selection and layout. It produced a byte-identical ELF and the same 68 function addresses. The trace lives outside the firmware.

An instruction points to the expression that produced it. Compiler-generated entry, return and trap sequences can point to the function declaration. A long branch can expand to two instructions. A constant can serve many expressions, so each constant lists a representative source and the offsets of its loads. A line optimized away may have no bytes of its own.

The font and image fields link to the matching packer rules or stroke definitions. The image has 3,840 instructions, 99 inter-function padding bytes, 126 constant words and 558 other fields. The 4,623 records cover every file byte exactly once. The factory ROM, erased tail of the final flash sector and expanded working memory are outside this file.

**Firmware SHA-256**

```text
09cda43c397da46c14725472d68d5901132b5eb8eed75343814a20517586972b
```
