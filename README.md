# Stopwatch in Blood

**A compiler, a firmware packager and a USB programmer, all written in [Blood](https://blood-lang.org/).** Follow [one read of both button pins](#from-a-blood-line-to-eight-bytes) from a line of source to eight bytes of Xtensa machine code, then explore the other 11,416 bytes in the watch image.

The working example is a two-button stopwatch for the round Waveshare ESP32-S3-Touch-AMOLED-1.75C. It boots directly from the chip’s factory ROM. Its complete **11,424-byte** image includes the rounded typeface, display and battery drivers, timing logic and light sleep.

[How it works](#from-blood-to-the-watch) · [Controls](#controls) · [Blood vs Rust](#blood-vs-rust) · [Inside the watch](#inside-the-watch) · [Firmware explorer](#firmware-explorer) · [Raw hex](#raw-hex) · [Toolchain](#toolchain) · [Reproduce](#reproduce-the-results) · [Verification](#verification) · [Build](#build)

![The Blood renderer animates a recorded lap, a timer with hours and a simulated battery reading on three round charcoal-backed displays](docs/states.gif)

*The watch renderer in motion. Left to right, the stopwatch pauses at 01:23.47 with a 01:14.32 lap, the timer runs past twelve hours, and a long press reveals a simulated 63% battery level.* [View still frames](docs/preview.png)

## From Blood to the watch

### Is the firmware 100% Blood?

**Yes. All 68 functions in the 11,424-byte firmware come from nine Blood source files.** That includes the first instruction after the chip’s factory ROM hands over control, every hardware register access and every pixel the watch draws. The firmware links no hand-written assembly, C, Rust, operating system, C library or vendor SDK.

The [3,840 Xtensa instructions](#firmware-explorer) take **9,893 bytes**. The remaining **1,531 bytes** hold the rounded typeface (824), redraw tables (20), constants (504), alignment (99) and ESP image framing (84). The factory ROM is already on the chip. The [Rust comparison](#blood-vs-rust), host tests and HTML viewer stay outside those 11,424 bytes.

The [parser’s input list](native/src/parse.blood#L575-L595) names the seven packages. Follow a pixel through them and you can see how far Blood reaches. Blood configures the pins, programs the SPI controller and sends pixels to the display. If a transfer times out, the [panel driver](source/firmware/panel/src/panel.blood#L226-L253) can replay that region by driving the pins directly.

### How does Blood build its own target?

The upstream Blood compiler builds the development tools on ARM64 Linux. One of those tools is a [specialized compiler written in Blood](native/README.md). It handles the subset of the language used by the watch. It does not implement all the upstream compiler’s ownership and effect checks. The [host tools and independent tests](#toolchain) have separate dependencies.

![The Blood build driver runs the font packer, Xtensa compiler and ESP image packager. The USB programmer can install the result on a provisioned device.](docs/pipeline.svg)

### From source to silicon

One compiler handles parsing through linking. The table follows the order in which it computes the layout and writes the final instructions. Open any step to read its implementation.

| Step | What to look for in the source |
| --- | --- |
| [Blood build driver](driver/src/main.blood#L60-L81) | The driver builds a font packer, a native compiler and an image writer. These three programs run on the computer. |
| [Blood font packer](font/src/main.blood#L74-L95) | Read glyph dimensions and spacing, then combine them with the [stroke paths](font/src/paths.blood). The build checks all 824 bytes against the selected face. |
| [Blood parser](native/src/parse.blood#L575-L595) | Read nine Blood files. Check the package manifests and build a tree of declarations and expressions. |
| [Blood lowerer](native/src/lower.blood#L387-L398) | Turn expressions into operations. A hardware read becomes a memory operation. A normal function call retains its target name. |
| [Blood optimizer](native/src/optimize.blood#L121-L143) | Fold constants, remove unused values and look for peripheral addresses that can share a base. |
| [Blood register allocator](native/src/alloc.blood#L16) | Find values needed after each instruction. Keep them in registers or save them on the stack across calls. |
| [Blood instruction selector](native/src/select.blood#L9) | Convert operations to Xtensa instructions, using shorter forms when the registers and operands allow it. |
| [Blood linker](native/src/layout.blood#L7) | Lay out the constant pool and functions, expand long branches and resolve call destinations. |
| [Blood Xtensa encoder and ELF writer](native/src/encode.blood#L77) | Write each instruction as two or three bytes. The [ELF writer](native/src/write_elf.blood#L34) describes the two regions to load into RAM. |
| [Blood firmware packager](package/src/main.blood#L13-L35) | Add the ESP headers, checksum, padding and SHA-256 digest. The result is the complete 11,424-byte file. |
| [Blood USB programmer](flash/README.md) | The Blood USB utility talks to the chip ROM. It checks a device-specific profile before any write and verifies the result afterward. |
| [ESP32-S3 startup](source/firmware/release/src/main.blood#L158-L175) | At reset the factory ROM loads the segments and jumps to `0x403801F8`. The watch sets up its timer, samples both pins, expands the typeface and draws the first frame. |

The firmware runs from SRAM. The source files, ELF metadata, symbol map, compiler and USB utility stay on the computer.

**Who writes to flash?** The [Blood USB programmer](flash/src/program.blood#L9) checks the target and the existing installation. It sends twelve blocks of 1,024 data bytes to Espressif’s ROM and checks the result by readback. Each block also carries 16 bytes of command fields before protocol framing. The ROM performs the flash operation. At reset it loads 844 bytes of data and 10,496 bytes of instruction memory, then hands control to the watch.

**Board support.** This is a direct-boot image for the Waveshare ESP32-S3-Touch-AMOLED-1.75C. It replaces the usual bootloader at offset zero. The USB tool supports upgrades on previously verified installations only. A new board requires a separate provisioning procedure. All the [verification steps](#reproduce-the-results) run without a board.

## Controls

Hold the watch with both buttons at the top. The labels above the time change with the current state.

| Button | At zero | Running | Paused | Asleep |
| --- | --- | --- | --- | --- |
| Large · left | Start | Pause | Resume | Wake and start |
| Small · right | Hold for sleep or battery | Record a lap | Reset | Wake at zero |

The first lap starts at zero. Each later lap measures time since the previous split. At zero, hold the small button for **0.6 seconds** to blank the screen. Keep holding to **1.2 seconds** to see the battery if a reading is available. Release to leave the screen blank. The processor can enter light sleep on battery power.

<details>
<summary><strong>Inspect the watch faces at rest</strong> · lap, hours and battery</summary>

![Three emulated displays at a fixed instant with the rounded typeface](docs/preview.png)

The hardware panel has 466 × 466 pixels. The gray surround shows its circular boundary. The preview uses the same charcoal as the [original Rust watch](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75).

</details>

## Blood vs Rust

**The matched Rust image is 1,472 bytes smaller than Blood.** Both direct-boot implementations fit in three 4 KiB flash sectors. Blood’s distinctive result is the complete development chain, from the compiler that selects each Xtensa instruction to the USB utility that verifies the write.

| Implementation | Image | Pixel buffer | Stored font | Test boundary |
| --- | ---: | ---: | ---: | --- |
| [Original Rust 1.1.6](https://github.com/xberenguer/stopwatch/blob/4c846ae567f5aa6c38b00ee2beea99830cd27c75/bin/stopwatch-app.bin) | 182,256 B | 434,312 B | 47,259 B | Published app for the existing bootloader |
| [Blood](source/firmware/release/src/main.blood) | 11,424 B | 14,912 B | 824 B | Installed in flash, USB readback, display and CPU tests |
| [Matched Rust](rust/README.md) | 9,952 B | 14,912 B | 824 B | Display tested from RAM, CPU tests, never flashed |

![Three firmware image sizes. The matched direct-boot pair is shown again on a common 12 KiB scale.](docs/footprint.svg)

### Can Rust get this small with the same design?

Yes. The [second Rust implementation](rust/main.rs) uses the same rounded face, narrow pixel buffer, direct register access, power policy, two SRAM segments and ESP image packager. The code runs without an OS, heap or vendor SDK. The compiler and linker differ. The Rust build uses the Espressif Rust toolchain with size optimization and GNU linking. Blood uses its own target compiler and linker.

| Bytes in the direct-boot images | Blood | Matched Rust |
| --- | ---: | ---: |
| Instruction RAM including constants and alignment | 10,496 | 8,908 |
| Data RAM loaded from the file | 844 | 968 |
| Headers, padding, checksum and digest | 84 | 76 |
| **Total** | **11,424** | **9,952** |

Rust uses **12.89% fewer image bytes** in this pair. Its instruction segment saves 1,588 bytes. Its data segment adds 124 bytes, and its image framing saves 8. Both use the same 824-byte font. Rust also stores tables for register setup. The [machine-readable comparison](docs/comparison.json) gives the precise artifact hashes.

<details>
<summary><strong>How closely do the two direct-boot builds agree?</strong></summary>

Both passed the same four [emulated CPU tests](testing/README.md). The controls matched 4,188 samples from the original Rust library. The renderer checks covered 4,022 strip selections, 47,259 decoded bytes and 41 full frames. The host reconstructed those frames from 1,638 rectangles, including seven full redraws. It used the expected update modes and strip model. This replay cannot test the watch’s physical display driver. The original raster artwork and the custom rounded face are distinct references.

The Linux emulator maps instruction memory at a different address. Its adapter adjusts 40 Rust function pointers identified by relocation records. The Blood build needs no adjustments. Both keep their original instruction bytes. Compare the [Blood report](docs/blood-cpu.json) and [Rust report](docs/rust-cpu.json).

Both releases also drove the physical display from RAM. Only Blood was installed in flash. Equivalent cold boot, SPI timing, wake behavior, battery life and clock accuracy remain open questions.

</details>

### What happened on the actual watch?

The same USB-powered Waveshare ran both builds. For each one, the ROM received both original image segments in SRAM. The panel went dark and drew `00:00.00` again before the next reset. After each trial the programmer checked the installed Blood image and protected flash ranges, then restarted Blood from flash. Rust ran only in RAM.

**The two timers ended one hundredth apart.** To investigate, two separate [diagnostic builds](testing/board/inputs.patch) supplied seven timed button presses to the real control and display loops. Each recorded when it first saw a press and when the press passed the 12 ms debounce check. The table shows the readings on the physical panel.

| Display reading | Blood | Matched Rust |
| --- | ---: | ---: |
| First lap | 00:01.53 | 00:01.53 |
| First pause | 00:03.33 | 00:03.33 |
| Second lap after resuming | 00:03.02 | 00:03.02 |
| Second pause | **00:06.14** | **00:06.13** |
| Reset | 00:00.00 | 00:00.00 |

The stopwatch timestamps a press at the first poll that sees it. Over the two running intervals, the [sample times](testing/board/events.json) explain the entire **8.121 ms** difference. Both production builds returned identical elapsed and lap values when given the same timestamps. This pair of runs shows how polling can change the last digit. It cannot establish clock drift or which compiler generally produces faster code.

<details>
<summary><strong>Check the arithmetic and the test boundaries</strong></summary>

Times below are microseconds from the end of display initialization. Subtract the start from the first pause and the resume from the second pause, then add the two intervals.

| First observed press | Blood | Matched Rust |
| --- | ---: | ---: |
| Start | 505,213 | 505,151 |
| Pause | 3,843,220 | 3,841,221 |
| Resume | 5,010,027 | 5,010,195 |
| Pause | 7,816,039 | 7,810,023 |
| **Accumulated time** | **6,144,019** | **6,135,898** |

The display drops fractions of a hundredth. The final scheduled press was at 7,810,000 µs. Blood sampled it 6,039 µs later and Rust 23 µs later. Those are individual observations with instrumentation. The tests used scripted button masks, a real panel and the watch’s own timer. They bypassed the physical switches.

The [replay test](testing/check.py) feeds each timeline to both linked releases in QEMU and to the original Rust controls. It checks all 14 elapsed and lap pairs per implementation. The [trial notes](testing/board/README.md) separate the exact binaries, the instrumented builds and the limits of this evidence.

</details>

### What explains the difference from the original Rust release?

Blood saves **170,832 bytes**, or **93.73%**, against the original Rust file. The original file contains an application intended for a board with an existing bootloader. Both direct-boot files contain everything the ESP32-S3 ROM needs to start the watch.

### Is the Rust comparison fair?

The original and Blood columns measure the two published files. The [verifier](testing/bytes.py) finds all five original assets inside the Rust binary, each exactly once in a distinct range. That makes it possible to separate the stored typeface from everything else.

| Contents | Original Rust | Blood | Difference |
| --- | ---: | ---: | ---: |
| Stored font data | 47,259 B | 824 B | 46,435 B |
| Everything else in the image | 134,997 B | 10,600 B | 124,397 B |
| **Total** | **182,256 B** | **11,424 B** | **170,832 B** |

**Stored font data accounts for 27.18% of the gap.** This measures the difference between embedded assets. Blood spends some of those savings on code to draw the glyphs. The remaining difference includes drivers, startup, library choices, compiler output and the two image layouts. A release-to-release comparison cannot isolate the effect of language choice.

### How much memory does a redraw need?

![The original Rust framebuffer holds 466 rows and the Blood renderer reuses 16. Both buffers are drawn at the same scale.](docs/memory.svg)

The [original Rust renderer](https://github.com/xberenguer/stopwatch/blob/4c846ae567f5aa6c38b00ee2beea99830cd27c75/firmware/src/main.rs#L161-L174) keeps the entire screen in external PSRAM. Blood paints a strip **16 pixels wide**, sends it to the panel and reuses that memory. The pixel buffer is **419,400 bytes smaller**. The watch can draw without initializing external PSRAM.

### What changes when the last digit ticks?

![A slowed replay of 01:23.45 becoming 01:23.47. Four regions move from controller memory to the rotated watch face.](docs/redraw.gif)

The [renderer](source/firmware/roundtiles/src/main.blood#L59-L75) chooses strips 21 through 24. Each transfer covers 102 × 16 pixels. The display rotates the controller coordinates by a quarter turn relative to the upright watch. In this slowed replay, **926 pixel values change**. Sending those four rectangles also transfers 5,602 unchanged pixels, for a total of **13,056 pixel bytes** before commands.

The original [Rust display driver](https://github.com/xberenguer/stopwatch/blob/4c846ae567f5aa6c38b00ee2beea99830cd27c75/firmware/src/panel.rs#L64-L113) also skips unchanged bands and polls buttons during transfers. The buffer comparison establishes a memory saving. A [separate replay](testing/README.md#replay-one-digit-change) feeds button samples to each compiled implementation, checks which strips it selects and counts the changed pixels in two rendered frames. The animation illustrates the result. Physical bus speed remains unmeasured.

<details>
<summary><strong>Decode the strip selection table</strong></summary>

A 466 × 466 display at two bytes per pixel takes 434,312 bytes for a full frame. A strip takes 466 × 16 × 2 = 14,912 bytes. The [tile definition](source/firmware/roundtiles/src/main.blood#L3-L10) shows the exact allocation.

```blood
@repr(C)
pub struct Tile { words:[u16;7456] }
@repr(C)
pub struct Fonts { bytes:[u8;47259] }
```

If `01:23.45` becomes `01:23.47`, only the last digit changes. The [renderer](source/firmware/roundtiles/src/main.blood#L59-L75) compares character positions and uses a small lookup table to find the strips that touch that digit.

```blood
let codes:[u8]=if n==11 { "DF I, OQ TV" } else { "dg kn ru" }
```

For the shorter time format, the last entry is `u`, or `0x75`. Its low five bits give strip 21. The high three bits store the count minus one, so the value 3 selects four strips. The [display loop](source/firmware/release/src/main.blood#L137-L156) can send four 102 × 16 regions, a total of **13,056 pixel bytes** before bus commands. The loop checks the buttons between strips.

The display buffer is only part of working memory. Blood also reserves 47,259 bytes for the decoded font masks, along with state, scratch space and stack. Decoding the font adds startup work.

</details>

| What changes | Blood watch | Original Rust watch |
| --- | --- | --- |
| Boot | ROM loads the two RAM segments directly | Existing bootloader selects the app |
| Display storage | Reusable strip in internal SRAM | Full framebuffer in external PSRAM |
| Typeface | 824 bytes of paths and metrics, rasterized on startup | Five pre-rendered assets totaling 47,259 bytes |
| Hardware support | Drivers and a compiler specialized for this watch | Rust embedded libraries and the Xtensa toolchain |
| Installation | Replaces the normal bootloader | Preserves the existing bootloader and writes the app slot |

The original Rust and Blood releases also differ when idle. The [original Rust implementation](https://github.com/xberenguer/stopwatch/blob/4c846ae567f5aa6c38b00ee2beea99830cd27c75/firmware/src/idle.rs#L30-L67) uses GPIO interrupts. The direct-boot designs poll on USB and arm a periodic wake on battery to recheck power. Their idle current has yet to be measured. The rounded face follows the original layout with its own strokes. Smaller files and buffers alone cannot establish battery life, clock accuracy or boot speed.

<details>
<summary><strong>Compare the desktop builds</strong> · ARM64 Linux, same display and inputs</summary>

The [desktop benchmark](desktop/README.md) measures two Linux ports on an Apple M4. The scripts reproduce the offscreen tests. Window and first-frame figures come from separate sessions. Both used the same C host for timing, keyboard input and SDL3 presentation, the same five original font masks, and full link-time optimization. The fast profiles used optimization level 3. The small profiles used size optimization. Neither desktop executable runs on the watch.

| Metric | Blood | Rust |
| --- | ---: | ---: |
| Stripped fast executable | 182,696 B | 332,288 B |
| Stripped small executable | 157,864 B | 315,624 B |
| Fast build · median control step | 1.30 ns | 1.70 ns |
| Fast build · median panel draw | 42.58 µs | 53.71 µs |
| Fast build · median first frame | 20.97 ms | 21.22 ms |
| Small build · median control step | 3.76 ns | 2.99 ns |
| Small build · median panel draw | 84.04 µs | 109.09 µs |

These are three different tests. The control loop excludes input and debouncing. Panel draws include incremental updates and exclude SDL presentation. First frame measures the time from process launch through the first submission to the window system.

The fast Blood build spent **20.7% less time** drawing a panel. The small Rust build took less time per control step. Both fast builds sustained the requested 50 updates per second. The host paced updates every 20 ms. Maximum throughput remains unmeasured. Their median first frames were only 0.25 ms apart, with overlapping timing ranges. The desktop tests matched 3,396 control states, 109 full display buffers and six reference views per build.

| Fast build with a running window | Blood | Rust |
| --- | ---: | ---: |
| CPU use as a share of one core | 13.38% | 13.77% |
| Memory including proportional share of libraries | 82.74 MiB | 82.48 MiB |
| Updates per second | 50.00 | 50.00 |

Each window ran for two short sessions. The shared display stack accounts for much of that memory. All 168 desktop timer readings agreed with the supplied microsecond timestamps. Across eight ten-second runs, the largest difference from the raw system clock was 2.473 µs. Both clocks are on the same machine, so this test cannot measure long-term drift against an external reference.

</details>

### What fits into 824 bytes?

**The 824 bytes store the typeface.** One zero takes 51 bytes. Its first byte, `19` in hexadecimal, announces 25 points. The next two bytes move the pen to the orange dot. The remaining points draw 24 connected segments, ending where the stroke began.

![Actual zero path, starting at offset 00E7. Twenty-five coordinate pairs become the large 45 by 58 pixel digit.](docs/font.svg)

The right panel enlarges the actual 45 × 58 mask. The [stroke routine](source/standard/src/main.blood#L15) measures the distance from each pixel to the path. Partial coverage at the edge produces intermediate shades, so the face stays smooth at watch scale.

| What the watch needs | Bytes | Where |
| --- | ---: | --- |
| Glyph metrics | 199 | Image data |
| Character paths | 625 | Image data |
| **Stored typeface** | **824** | **Included once in the firmware** |
| `stroke` rasterizer | 976 | Function region at `2704–2AD3` |
| `inflate_masks` decoder | 416 | Function region at `2AD4–2C73` |
| **Stored typeface and dedicated function regions** | **2,216** | **Includes function alignment** |
| Expanded masks | 47,259 | Working RAM at startup |

The 2,216-byte subtotal includes the 824 bytes above. It excludes shared constants, general text layout and display transfers. The decoded masks stay in RAM to avoid repeating this work for each frame.

## Inside the watch

[Blood](https://blood-lang.org/) is a general-purpose language for native programs and WebAssembly. The [upstream compiler](https://github.com/anomalyco/blood) checks ownership at compile time without a garbage collector. Blood also lets a function declare the services it needs. On this watch, that makes it easy to see where the code touches a physical pin and where it just manipulates values.

**All 68 functions in the image come from nine Blood source files in seven packages.** The first instruction after the ROM handoff, the stopwatch logic, the display driver, the battery interface and sleep handling all come from Blood. The image links no C, Rust, hand-written assembly, operating system, C library or vendor SDK.

The ESP32-S3 always starts in Espressif’s factory ROM. That fixed code lives on the chip, outside the file. It copies the two segments to RAM and transfers control to [`blood_entry`](source/firmware/release/src/main.blood#L158-L175). All 189 call instructions in this release target functions inside the image.

### Where Blood manages memory

In the host compiler, each function becomes an instruction buffer. The [selection loop](native/src/main.blood#L16-L23) finishes one buffer at a time.

```blood
            if !select_body(f,mut b,mut img) {return false}
            img.bodies.push(move b)
```

Here `mut b` lets the selector fill a buffer. Then `move b` transfers ownership to the collection of compiled functions. The compiler can grow that collection while preparing the image. On the watch, the display loop reuses storage at fixed addresses for its lifetime.

| Blood watch storage | Address | Bytes | Reused for |
| --- | --- | ---: | --- |
| Packed face | `0x3FC98000` | 824 | Metrics and paths loaded by the ROM |
| Decoded masks | `0x3FCA0000` | 47,259 | Coverage of the glyphs in five sizes |
| Display strip | `0x3FCAC000` | 14,912 | Up to 16 rows of 466 RGB565 pixels |
| Current and drawn samples | `0x3FCB0100`, `0x3FCB0120` | 24 each | Compare the new time with the last frame |
| Rendering workspace | `0x3FCB1000` | 2,052 | Scratch bytes and the strip number |

These are selected regions from the [memory layout](source/firmware/release/src/main.blood#L91-L99) and [type definitions](source/firmware/roundtiles/src/main.blood#L3-L10). A complete RAM budget would also count executable code, constant words, control state, stack use and gaps between regions.

<details>
<summary><strong>What does the compiler check, and what must the programmer check?</strong></summary>

The host compiler checks the Blood code used to build the development tools. The [watch backend](native/README.md) implements a narrower language. For example, the [lowerer](native/src/lower.blood#L275-L300) emits index checks for array and slice access. It also accepts explicit addresses for peripheral registers.

The code that chooses those addresses must respect the board's memory map, alignment and electrical configuration. A type declaration alone cannot tell whether a pin is wired to a button. Register reads and writes need ordering, and the timer must advance. A stalled hardware latch can leave the [timer read](source/firmware/io/src/io.blood#L18-L29) waiting indefinitely. The emulator exercises the computational routines. It cannot establish the behavior of the real peripheral.

</details>

### One read, two buttons

```blood
@c_fn("buttons",signal_safe: true)
pub fn buttons() -> u32 needs { Reg } {
    let gpio = Reg.read(0x6000403c)
    // GPIO3 active high, GPIO0 active low. A single snapshot orders ties.
    ((gpio >> 3) & 1) | (((gpio ^ 1) & 1) << 1)
}
```

[`pub extern service Reg`](source/firmware/io/src/io.blood#L5-L15) declares the register service. `needs { Reg }` tells the reader that `buttons` depends on it. This [specialized parser](native/src/parse.blood#L449-L452) accepts the clause without enforcing effects. It uses `@c_fn` to name the exported symbol. The [compiler](native/src/lower.blood#L391-L394) recognizes `read32` and emits a direct memory read. No C function runs here.

One button reads high when pressed. The other reads low. The function packs both results into two bits, returning `1` for the large button, `2` for the small button and `3` when both are down.

<details>
<summary><strong>What happens when both buttons arrive together?</strong></summary>

The [control logic](source/firmware/controls/src/step.blood#L72-L82) records the start of each uninterrupted press. If both qualify in the same poll, the watch processes both in timestamp order. An exact tie processes the large button first.

```blood
    if b && (!a || r < l) { press(mut s,false,r) }
    if a { press(mut s,true,l) }
    if a && b && r >= l { press(mut s,false,r) }
```

Here `a` and `b` are confirmed presses. The first and third conditions place the small press before or after the large one. At zero, a true tie starts the clock and then records a zero-length first lap.

</details>

<details>
<summary><strong>How does the watch reject a bounce without losing 12 milliseconds?</strong></summary>

A button has to stay down for 12,000 microseconds. Once the press qualifies, the stopwatch counts from the start of that stable press. A short bounce never starts it.

```blood
test "the stopwatch counts from the first contact" {
    let s = State {}
    let face = Sample {}
    step(mut s, 0, 0, mut face)
    step(mut s, 1000, 1, mut face)
    step(mut s, 12999, 1, mut face)
    assert face.flags == 0
    step(mut s, 13000, 1, mut face)
    assert face.flags == 1
    assert face.total == 12000
}
```

This [test](examples/buttons.blood) passes time and button values to the same `step` function as the firmware. It can check the microsecond before the threshold exactly, without waiting for a human to press a real button.

</details>

<details>
<summary><strong>How are time, laps and sleep handled?</strong></summary>

The [system timer](source/firmware/io/src/io.blood#L17-L29) counts 16 ticks per microsecond on this board. Blood latches the hardware count, reads its two halves, checks that the low half stayed stable and shifts the combined value right four bits.

While running, elapsed time is the banked time plus the difference between now and the last start. Pausing banks the result. The display caps at **99:59:59.99**. Recording a [lap](source/firmware/controls/src/step.blood#L58-L61) subtracts the previous split and advances the split to the new total.

```blood
        s.lap = if time > s.split { time-s.split } else { 0 }
        s.split = time
```

Screen blanking and processor sleep are separate. The [sleep routine](source/firmware/release/src/main.blood#L352-L379) checks the power source and the pins again before requesting light sleep. On USB power, or if the power chip cannot be read, the screen can go dark while the processor stays awake.

</details>

### On the watch

| Component | What Blood does | What the hardware supplies |
| --- | --- | --- |
| [Startup and sleep](source/firmware/release/src/main.blood) | Sets up clocks, handles sleep and wake, and runs the main loop | Espressif’s factory ROM runs first, loads both segments into RAM and jumps to `0x403801F8` |
| [Time and input](source/firmware/io/src/io.blood) | Reads both buttons and converts counter ticks to microseconds | GPIO pins, a crystal and the system timer |
| [Stopwatch](source/firmware/controls/src/step.blood) | Filters contact bounce, records split intervals, pauses and resumes | Only the timestamp and button bits from the input layer |
| [Type](source/standard/src/main.blood) | Draws rounded strokes into reusable masks at startup | RAM to hold the decoded masks |
| [Layout](source/firmware/roundtiles/src/main.blood) | Formats the time and lap, finds changed digits and paints narrow strips | RAM for one strip at a time |
| [Display](source/firmware/panel/src/panel.blood) | Initializes the panel and sends the pixel data | SPI hardware and the AMOLED controller |
| [Battery](source/firmware/battery/src/battery.blood) | Communicates over I²C, checks power status and reads charge percentage | The power-management chip measures charge |


Three kinds of bytes sit beside the instructions. The compiler stores shared numbers and alignment padding. The renderer reads a compact typeface and a table of strips to redraw. The chip expects headers and integrity fields. All of these are data. The tools that produce them are also written in Blood.

## Firmware explorer

[**Download the full interactive hex explorer**](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/firmware-explorer.html) · [Browse the expandable listing here](#explore-by-component) · [Raw hex](#raw-hex)

[![Screenshot of the live offline inspector. The selected 28 F2 instruction at 0x11DD points to line 12 of the Blood input driver. Select the image to download the interactive HTML.](docs/inspector.png)](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/firmware-explorer.html)

Select the screenshot to download the original viewer, then open `firmware-explorer.html` in a browser. A checkout also includes the complete viewer in `docs/firmware-explorer.html`. It works offline without a server.

Try `0x11DD`. Select either byte to see the instruction, its address in RAM and the Blood line that produced it. Switch to **Blood source** to go the other way. Select **0x11D7** and follow the constant to see which other instructions reuse it. The arrow keys move through bytes and rows. The inspector arrows step through instructions and data fields.

**11,424 bytes · 68 functions · 3,840 instructions.** Open any range below to inspect the actual firmware on this page. The first number on each line is a hexadecimal file offset.

### From a Blood line to eight bytes

```blood
let gpio = Reg.read(0x6000403c)
```

```
Offset    00 01 02 03 04 05 06 07  08 09 0A 0B 0C 0D 0E 0F
000011D0  F0 00 00 00 36 41 00 21  85 FC C0 20 00 28 F2 20
```

The read begins at `11D7` and ends at `11DE`. Expand each instruction to follow the value through the processor.

<details>
<summary><code>11D7 &nbsp; 21 85 FC</code> &nbsp; Load the GPIO base address</summary>

`l32r a2, 0x40380078` loads a shared 32-bit constant into register `a2`. The four bytes at file offset `03EC` are `00 40 00 60`. Read least significant byte first, they represent `0x60004000`.

The compiler can reuse that single constant for several registers on the same page. In this firmware, **44 loads** refer to that word.

</details>

<details>
<summary><code>11DA &nbsp; C0 20 00</code> &nbsp; Keep the memory accesses in order</summary>

The compiler emits `memw` before this hardware read. That instruction orders memory operations so that the peripheral sees them in the required sequence. It contributes three bytes even though the Blood source has no separate line for it.

</details>

<details>
<summary><code>11DD &nbsp; 28 F2</code> &nbsp; Read both pins</summary>

`l32i.n a2, a2, 60` adds 60 bytes (`0x3C`) to the base address and loads the 32-bit input register at `0x6000403C`. The result replaces the old base in `a2`. Two instruction bytes read a four-byte value.

The following instructions extract GPIO3 and GPIO0, invert the active-low signal and pack both buttons into the result. The complete function occupies 33 instruction bytes. Three padding bytes put the next function on a four-byte boundary.

</details>

<details>
<summary><strong>Decode the individual bits of 28 F2</strong> · why the offset fits exactly</summary>

The [memory encoder](native/src/encode.blood#L56-L64) packs the destination register, base register and offset into a 16-bit instruction.

```blood
    let regs = (d<<4) | (x<<8)
    if kind=="l32i.n" || kind=="s32i.n" {
        if offset>60 || offset%4!=0 { return ENCODE_ERROR }
        let code = if kind=="l32i.n" { 8u32 } else { 9 }
        return code | regs | ((offset/4)<<12)
    }
```

```
Bit positions     15…12      11…8       7…4        3…0
Binary             1111       0010       0010       1000
Hex                   F          2          2          8
Meaning          offset       base       dest     opcode
Value            15 × 4         a2         a2     l32i.n
```

Four offset bits hold at most 15 words. Each word occupies four bytes, so 60 is the largest byte offset that fits. A read at offset 64 would need a different encoding or a different base. The instruction word is `0xF228`. Little-endian storage puts the low byte first, giving **28 F2** in flash.

</details>

### Where the bytes go

![All thirteen ranges of release.bin in file order, including descriptors, constants, function alignment and the checksum.](docs/anatomy.svg)

The map groups each function with its alignment bytes. The table below separates the instructions from the padding.

| Contents | Bytes | Purpose |
| --- | ---: | --- |
| 3,840 Xtensa instructions | 9,893 | The executable code |
| 126 shared constant words | 504 | Addresses, timing values and other literals |
| Function alignment | 99 | Keep function entries on four-byte boundaries |
| Rounded typeface | 824 | 199 bytes of metrics and 625 bytes of paths |
| Redraw tables | 20 | 19 position codes and one alignment byte |
| Image and segment headers | 40 | Tell the ROM where to load the image |
| Trailer | 44 | Eleven padding bytes, one checksum byte and a 32-byte digest |
| **Total** | **11,424** | **Three 4 KiB sectors with 864 bytes left erased** |

<details>
<summary><strong>How do 23 characters fit into 824 bytes?</strong></summary>

The watch needs ten digits, three punctuation marks, one space and nine letters. The [font packer](font/src/main.blood) reads the original glyph dimensions, then generates the paths from hand-drawn centerlines. The 9 reuses the 6’s source path rotated through half a turn. Both have their own packed points.

```blood
        if c=='9' {
            x=441-x
            y=580-y
        }
```

There are **301 coordinate pairs**. Each pair takes two bytes. The upper bit of Y is a pen-lift flag. Each character also has a one-byte point count.

```
199 bytes   Metrics for five text sizes
 23 bytes   One count per character
602 bytes   301 pairs of coordinates
─────────
824 bytes   Stored in the firmware
```

For example, the 0 starts at `00E7` with `19`, or 25 points. Its first pair is `7D 86`. The high bit of `86` tells the rasterizer to move the pen. The coordinates are 125/256 of the width and 6/128 of the height.

At startup, the [rasterizer](source/standard/src/main.blood) expands the table into 47,259 bytes of masks. It measures each pixel’s distance from a stroke and keeps the strongest coverage at joins. The 824 bytes count only the stored font data. The drawing and decoding instructions are counted in the code above.

</details>

### Explore by component

Each range includes its last byte. Choose a component, then a function or glyph. **L** marks a Blood source line. The rows underneath show the offset, stored bytes, Xtensa instruction and effect. One source expression can generate multiple instructions. For the button example, open **Buttons and clock**, then **buttons**. The instruction column uses processor addresses. The offset and explanation columns refer to positions in the file.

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

<details>
<summary><code>0000–001F</code> &nbsp; <strong>Image header and first segment descriptor</strong> &nbsp; · &nbsp; 32 B</summary>

```
0000  E9           ESP image signature · The ROM checks for 0xE9 at the start of a bootable image.
0001  02           Segment count · The loader copies two blocks into RAM. The first holds data and the second holds code.
0002  02           Flash read mode · Mode 2 selects dual I/O. The ROM reads flash over two data lines.
0003  5F           Flash size and speed · The upper nibble 5 specifies 32 MiB of flash. The lower nibble F selects 80 MHz.
0004  F8 01 38 40  Startup address · The ROM jumps to blood_entry at 0x403801f8, after the 504 bytes of constants in instruction RAM.
0008  EE           Write-protect pin · 0xEE disables the custom write-protect pin setting for the flash interface.
0009  00 00 00     Flash pin drive strengths · Six four-bit settings are zero. The image requests no custom drive strengths for the flash pins.
000C  09 00        Target chip · Chip ID 9 identifies the ESP32-S3. The loader uses it to check compatibility.
000E  00           Legacy minimum revision · Zero leaves the older chip-revision check at its minimum.
000F  00 00        Minimum chip revision · Revision 0 is the lower limit for this image.
0011  FF FF        Maximum chip revision · 0xFFFF leaves the upper chip-revision limit open.
0013  00 00 00 00  Reserved header bytes · The packer writes four zeros into these unused header positions.
0017  01           Digest flag · A value of 1 indicates a 32-byte SHA-256 digest after the checksum.
0018  00 80 C9 3F  Data RAM address · The ROM copies this segment to 0x3fc98000.
001C  4C 03 00 00  Data RAM length · The next 844 bytes hold the rounded typeface, display strip codes and one alignment byte.
```

</details>


<details>
<summary><code>0020–0357</code> &nbsp; <strong>Rounded typeface</strong> &nbsp; · &nbsp; 824 B</summary>

<details>
<summary><code>0020–00E6</code> &nbsp; <strong>Glyph metrics</strong> &nbsp; · &nbsp; 199 B</summary>

The [font packer](font/src/main.blood) encodes five text sizes. L numbers refer to that file.


<details>
<summary><code>0020–0036</code> &nbsp; <strong>Battery</strong> &nbsp; · &nbsp; 23 B</summary>

```
0020  00 00        L83  Font offset  Start this size at byte 0 in the 47,259-byte expanded font buffer.
0022  0B           L84  Character slots  Reserve 11 seven-byte character records before the pixel masks.
0023  0B           L85  Characters drawn  The rasterizer builds 11 masks for this size at startup.
0024  13           L86  Digit width  Each digit occupies a mask 19 pixels wide.
0025  13           L87  Digit spacing  Advance 19 pixels horizontally before drawing the next digit.
0026  10           L88  Digit stroke radius  The line radius is 16/16 of a pixel (1 px).
0027  58           L105 Digit 0  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
0028  57           L105 Digit 1  The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
0029  17           L105 Digit 2  The low six bits give a height of 23 px. The top two put the bottom edge 0 px below the baseline.
002A  58           L105 Digit 3  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
002B  57           L105 Digit 4  The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002C  57           L105 Digit 5  The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002D  58           L105 Digit 6  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
002E  57           L105 Digit 7  The low six bits give a height of 23 px. The top two put the bottom edge 1 px below the baseline.
002F  58           L105 Digit 8  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
0030  58           L105 Digit 9  The low six bits give a height of 24 px. The top two put the bottom edge 1 px below the baseline.
0031  25           L107 Percent sign character  ASCII 37 identifies the percent sign in this size.
0032  1D           L107 Percent sign width  The mask spans 29 pixels horizontally.
0033  19           L107 Percent sign height  The mask spans 25 pixel rows.
0034  1E           L107 Percent sign spacing  Move 30 pixels to the right for the next character.
0035  E9           L107 Percent sign vertical position  The top of this mask sits 23 px above the baseline.
0036  0F           L108 Percent sign radius  The stroke radius is 0.9375 px, stored as 15 sixteenths of a pixel.
```

</details>


<details>
<summary><code>0037–0053</code> &nbsp; <strong>Hours</strong> &nbsp; · &nbsp; 29 B</summary>

```
0037  74 0A        L83  Font offset  Start this size at byte 2,676 in the 47,259-byte expanded font buffer.
0039  16           L84  Character slots  Reserve 22 seven-byte character records before the pixel masks.
003A  0C           L85  Characters drawn  The rasterizer builds 12 masks for this size at startup.
003B  20           L86  Digit width  Each digit occupies a mask 32 pixels wide.
003C  21           L87  Digit spacing  Advance 33 pixels horizontally before drawing the next digit.
003D  1A           L88  Digit stroke radius  The line radius is 26/16 of a pixel (1.625 px).
003E  69           L105 Digit 0  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
003F  28           L105 Digit 1  The low six bits give a height of 40 px. The top two put the bottom edge 0 px below the baseline.
0040  69           L105 Digit 2  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0041  69           L105 Digit 3  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0042  28           L105 Digit 4  The low six bits give a height of 40 px. The top two put the bottom edge 0 px below the baseline.
0043  68           L105 Digit 5  The low six bits give a height of 40 px. The top two put the bottom edge 1 px below the baseline.
0044  69           L105 Digit 6  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0045  68           L105 Digit 7  The low six bits give a height of 40 px. The top two put the bottom edge 1 px below the baseline.
0046  69           L105 Digit 8  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0047  69           L105 Digit 9  The low six bits give a height of 41 px. The top two put the bottom edge 1 px below the baseline.
0048  3A           L107 Colon character  ASCII 58 identifies the colon in this size.
0049  10           L107 Colon width  The mask spans 16 pixels horizontally.
004A  1D           L107 Colon height  The mask spans 29 pixel rows.
004B  11           L107 Colon spacing  Move 17 pixels to the right for the next character.
004C  E4           L107 Colon vertical position  The top of this mask sits 28 px above the baseline.
004D  25           L108 Colon radius  The stroke radius is 2.3125 px, stored as 37 sixteenths of a pixel.
004E  2E           L107 Decimal point character  ASCII 46 identifies the decimal point in this size.
004F  10           L107 Decimal point width  The mask spans 16 pixels horizontally.
0050  06           L107 Decimal point height  The mask spans 6 pixel rows.
0051  11           L107 Decimal point spacing  Move 17 pixels to the right for the next character.
0052  FA           L107 Decimal point vertical position  The top of this mask sits 6 px above the baseline.
0053  25           L108 Decimal point radius  The stroke radius is 2.3125 px, stored as 37 sixteenths of a pixel.
```

</details>


<details>
<summary><code>0054–00AC</code> &nbsp; <strong>Labels</strong> &nbsp; · &nbsp; 89 B</summary>

```
0054  4A 40        L83  Font offset  Start this size at byte 16,458 in the 47,259-byte expanded font buffer.
0056  16           L84  Character slots  Reserve 22 seven-byte character records before the pixel masks.
0057  16           L85  Characters drawn  The rasterizer builds 22 masks for this size at startup.
0058  09           L86  Digit width  Each digit occupies a mask 9 pixels wide.
0059  0A           L87  Digit spacing  Advance 10 pixels horizontally before drawing the next digit.
005A  06           L88  Digit stroke radius  The line radius is 6/16 of a pixel (0.375 px).
005B  4C           L105 Digit 0  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005C  4C           L105 Digit 1  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005D  4C           L105 Digit 2  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005E  4C           L105 Digit 3  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
005F  4C           L105 Digit 4  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0060  4C           L105 Digit 5  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0061  4C           L105 Digit 6  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0062  0B           L105 Digit 7  The low six bits give a height of 11 px. The top two put the bottom edge 0 px below the baseline.
0063  4C           L105 Digit 8  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0064  4C           L105 Digit 9  The low six bits give a height of 12 px. The top two put the bottom edge 1 px below the baseline.
0065  3A           L107 Colon character  ASCII 58 identifies the colon in this size.
0066  05           L107 Colon width  The mask spans 5 pixels horizontally.
0067  08           L107 Colon height  The mask spans 8 pixel rows.
0068  06           L107 Colon spacing  Move 6 pixels to the right for the next character.
0069  F8           L107 Colon vertical position  The top of this mask sits 8 px above the baseline.
006A  08           L108 Colon radius  The stroke radius is 0.5 px, stored as 8 sixteenths of a pixel.
006B  2E           L107 Decimal point character  ASCII 46 identifies the decimal point in this size.
006C  05           L107 Decimal point width  The mask spans 5 pixels horizontally.
006D  02           L107 Decimal point height  The mask spans 2 pixel rows.
006E  06           L107 Decimal point spacing  Move 6 pixels to the right for the next character.
006F  FE           L107 Decimal point vertical position  The top of this mask sits 2 px above the baseline.
0070  08           L108 Decimal point radius  The stroke radius is 0.5 px, stored as 8 sixteenths of a pixel.
0071  20           L107 Space character  ASCII 32 identifies the space in this size.
0072  05           L107 Space width  The mask spans 5 pixels horizontally.
0073  01           L107 Space height  The mask spans 1 pixel row.
0074  06           L107 Space spacing  Move 6 pixels to the right for the next character.
0075  00           L107 Space vertical position  The blank mask begins at the baseline.
0076  08           L108 Space radius  This unused radius fills the standard record. A space has no strokes.
0077  4C           L107 L character  ASCII 76 identifies the letter L in this size.
0078  09           L107 L width  The mask spans 9 pixels horizontally.
0079  0C           L107 L height  The mask spans 12 pixel rows.
007A  0A           L107 L spacing  Move 10 pixels to the right for the next character.
007B  F5           L107 L vertical position  The top of this mask sits 11 px above the baseline.
007C  07           L108 L radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
007D  41           L107 A character  ASCII 65 identifies the letter A in this size.
007E  0B           L107 A width  The mask spans 11 pixels horizontally.
007F  0C           L107 A height  The mask spans 12 pixel rows.
0080  0C           L107 A spacing  Move 12 pixels to the right for the next character.
0081  F5           L107 A vertical position  The top of this mask sits 11 px above the baseline.
0082  07           L108 A radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
0083  50           L107 P character  ASCII 80 identifies the letter P in this size.
0084  0A           L107 P width  The mask spans 10 pixels horizontally.
0085  0C           L107 P height  The mask spans 12 pixel rows.
0086  0B           L107 P spacing  Move 11 pixels to the right for the next character.
0087  F5           L107 P vertical position  The top of this mask sits 11 px above the baseline.
0088  07           L108 P radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
0089  52           L107 R character  ASCII 82 identifies the letter R in this size.
008A  0B           L107 R width  The mask spans 11 pixels horizontally.
008B  0C           L107 R height  The mask spans 12 pixel rows.
008C  0C           L107 R spacing  Move 12 pixels to the right for the next character.
008D  F5           L107 R vertical position  The top of this mask sits 11 px above the baseline.
008E  07           L108 R radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
008F  45           L107 E character  ASCII 69 identifies the letter E in this size.
0090  0A           L107 E width  The mask spans 10 pixels horizontally.
0091  0C           L107 E height  The mask spans 12 pixel rows.
0092  0B           L107 E spacing  Move 11 pixels to the right for the next character.
0093  F5           L107 E vertical position  The top of this mask sits 11 px above the baseline.
0094  07           L108 E radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
0095  53           L107 S character  ASCII 83 identifies the letter S in this size.
0096  0A           L107 S width  The mask spans 10 pixels horizontally.
0097  0C           L107 S height  The mask spans 12 pixel rows.
0098  0B           L107 S spacing  Move 11 pixels to the right for the next character.
0099  F4           L107 S vertical position  The top of this mask sits 12 px above the baseline.
009A  07           L108 S radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
009B  54           L107 T character  ASCII 84 identifies the letter T in this size.
009C  0A           L107 T width  The mask spans 10 pixels horizontally.
009D  0C           L107 T height  The mask spans 12 pixel rows.
009E  0B           L107 T spacing  Move 11 pixels to the right for the next character.
009F  F5           L107 T vertical position  The top of this mask sits 11 px above the baseline.
00A0  07           L108 T radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
00A1  55           L107 U character  ASCII 85 identifies the letter U in this size.
00A2  0B           L107 U width  The mask spans 11 pixels horizontally.
00A3  0C           L107 U height  The mask spans 12 pixel rows.
00A4  0C           L107 U spacing  Move 12 pixels to the right for the next character.
00A5  F5           L107 U vertical position  The top of this mask sits 11 px above the baseline.
00A6  07           L108 U radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
00A7  4D           L107 M character  ASCII 77 identifies the letter M in this size.
00A8  0D           L107 M width  The mask spans 13 pixels horizontally.
00A9  0C           L107 M height  The mask spans 12 pixel rows.
00AA  0E           L107 M spacing  Move 14 pixels to the right for the next character.
00AB  F5           L107 M vertical position  The top of this mask sits 11 px above the baseline.
00AC  07           L108 M radius  The stroke radius is 0.4375 px, stored as 7 sixteenths of a pixel.
```

</details>


<details>
<summary><code>00AD–00C9</code> &nbsp; <strong>Main timer</strong> &nbsp; · &nbsp; 29 B</summary>

```
00AD  53 45        L83  Font offset  Start this size at byte 17,747 in the 47,259-byte expanded font buffer.
00AF  16           L84  Character slots  Reserve 22 seven-byte character records before the pixel masks.
00B0  0C           L85  Characters drawn  The rasterizer builds 12 masks for this size at startup.
00B1  2D           L86  Digit width  Each digit occupies a mask 45 pixels wide.
00B2  2D           L87  Digit spacing  Advance 45 pixels horizontally before drawing the next digit.
00B3  25           L88  Digit stroke radius  The line radius is 37/16 of a pixel (2.3125 px).
00B4  7A           L105 Digit 0  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00B5  38           L105 Digit 1  The low six bits give a height of 56 px. The top two put the bottom edge 0 px below the baseline.
00B6  39           L105 Digit 2  The low six bits give a height of 57 px. The top two put the bottom edge 0 px below the baseline.
00B7  7A           L105 Digit 3  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00B8  38           L105 Digit 4  The low six bits give a height of 56 px. The top two put the bottom edge 0 px below the baseline.
00B9  B9           L105 Digit 5  The low six bits give a height of 57 px. The top two put the bottom edge 2 px below the baseline.
00BA  7A           L105 Digit 6  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00BB  78           L105 Digit 7  The low six bits give a height of 56 px. The top two put the bottom edge 1 px below the baseline.
00BC  7A           L105 Digit 8  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00BD  7A           L105 Digit 9  The low six bits give a height of 58 px. The top two put the bottom edge 1 px below the baseline.
00BE  3A           L107 Colon character  ASCII 58 identifies the colon in this size.
00BF  17           L107 Colon width  The mask spans 23 pixels horizontally.
00C0  28           L107 Colon height  The mask spans 40 pixel rows.
00C1  18           L107 Colon spacing  Move 24 pixels to the right for the next character.
00C2  D8           L107 Colon vertical position  The top of this mask sits 40 px above the baseline.
00C3  38           L108 Colon radius  The stroke radius is 3.5 px, stored as 56 sixteenths of a pixel.
00C4  2E           L107 Decimal point character  ASCII 46 identifies the decimal point in this size.
00C5  17           L107 Decimal point width  The mask spans 23 pixels horizontally.
00C6  09           L107 Decimal point height  The mask spans 9 pixel rows.
00C7  18           L107 Decimal point spacing  Move 24 pixels to the right for the next character.
00C8  F8           L107 Decimal point vertical position  The top of this mask sits 8 px above the baseline.
00C9  38           L108 Decimal point radius  The stroke radius is 3.5 px, stored as 56 sixteenths of a pixel.
```

</details>


<details>
<summary><code>00CA–00E6</code> &nbsp; <strong>Lap time</strong> &nbsp; · &nbsp; 29 B</summary>

```
00CA  F7 AE        L83  Font offset  Start this size at byte 44,791 in the 47,259-byte expanded font buffer.
00CC  16           L84  Character slots  Reserve 22 seven-byte character records before the pixel masks.
00CD  0C           L85  Characters drawn  The rasterizer builds 12 masks for this size at startup.
00CE  0D           L86  Digit width  Each digit occupies a mask 13 pixels wide.
00CF  0E           L87  Digit spacing  Advance 14 pixels horizontally before drawing the next digit.
00D0  09           L88  Digit stroke radius  The line radius is 9/16 of a pixel (0.5625 px).
00D1  51           L105 Digit 0  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D2  10           L105 Digit 1  The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D3  51           L105 Digit 2  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D4  51           L105 Digit 3  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D5  10           L105 Digit 4  The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D6  51           L105 Digit 5  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D7  51           L105 Digit 6  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00D8  10           L105 Digit 7  The low six bits give a height of 16 px. The top two put the bottom edge 0 px below the baseline.
00D9  51           L105 Digit 8  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00DA  51           L105 Digit 9  The low six bits give a height of 17 px. The top two put the bottom edge 1 px below the baseline.
00DB  3A           L107 Colon character  ASCII 58 identifies the colon in this size.
00DC  07           L107 Colon width  The mask spans 7 pixels horizontally.
00DD  0C           L107 Colon height  The mask spans 12 pixel rows.
00DE  08           L107 Colon spacing  Move 8 pixels to the right for the next character.
00DF  F5           L107 Colon vertical position  The top of this mask sits 11 px above the baseline.
00E0  10           L108 Colon radius  The stroke radius is 1 px, stored as 16 sixteenths of a pixel.
00E1  2E           L107 Decimal point character  ASCII 46 identifies the decimal point in this size.
00E2  07           L107 Decimal point width  The mask spans 7 pixels horizontally.
00E3  03           L107 Decimal point height  The mask spans 3 pixel rows.
00E4  08           L107 Decimal point spacing  Move 8 pixels to the right for the next character.
00E5  FE           L107 Decimal point vertical position  The top of this mask sits 2 px above the baseline.
00E6  10           L108 Decimal point radius  The stroke radius is 1 px, stored as 16 sixteenths of a pixel.
```

</details>

</details>


<details>
<summary><code>00E7–0357</code> &nbsp; <strong>23 character paths</strong> &nbsp; · &nbsp; 625 B</summary>

Each character starts with a point count. Each pair after that stores X and Y. The top bit of Y lifts the pen. Coordinates below refer to the original [stroke definitions](font/src/paths.blood).


<details>
<summary><code>00E7–0119</code> &nbsp; <strong>Character 0</strong> &nbsp; · &nbsp; 51 B</summary>

```
00E7  19           25 points form 1 stroke. Each point occupies two bytes.
00E8  7D 86        L7   Move to (22, 2.6)
00EA  9A 07        L7   Draw to (27, 3.3)
00EC  B0 0C        L7   Draw to (31, 5.3)
00EE  C5 15        L7   Draw to (34.6, 9.3)
00F0  D2 21        L7   Draw to (37, 14.8)
00F2  DC 31        L7   Draw to (38.6, 22)
00F4  DE 40        L7   Draw to (39, 29)
00F6  DC 4F        L7   Draw to (38.6, 36)
00F8  D2 60        L7   Draw to (37, 43.4)
00FA  C5 6B        L7   Draw to (34.6, 48.7)
00FC  B0 74        L7   Draw to (31, 52.5)
00FE  9A 78        L7   Draw to (27, 54.6)
0100  7D 7A        L7   Draw to (22, 55.5)
0102  61 78        L7   Draw to (17, 54.6)
0104  4A 74        L7   Draw to (13, 52.5)
0106  36 6B        L7   Draw to (9.5, 48.7)
0108  28 60        L7   Draw to (7, 43.4)
010A  20 4F        L7   Draw to (5.6, 36)
010C  1E 40        L7   Draw to (5.2, 29)
010E  20 31        L7   Draw to (5.6, 22)
0110  28 21        L7   Draw to (7, 14.8)
0112  36 15        L7   Draw to (9.5, 9.3)
0114  4A 0C        L7   Draw to (13, 5.3)
0116  61 07        L7   Draw to (17, 3.3)
0118  7D 06        L7   Draw to (22, 2.6)
```

</details>


<details>
<summary><code>011A–0126</code> &nbsp; <strong>Character 1</strong> &nbsp; · &nbsp; 13 B</summary>

```
011A  06           6 points form 1 stroke. Each point occupies two bytes.
011B  33 9B        L8   Move to (9, 12)
011D  5B 1B        L8   Draw to (16, 11.6)
011F  77 17        L8   Draw to (21, 9.9)
0121  89 0E        L8   Draw to (24, 6)
0123  8F 02        L8   Draw to (25.2, 1)
0125  8F 7F        L8   Draw to (25.2, 56)
```

</details>


<details>
<summary><code>0127–014B</code> &nbsp; <strong>Character 2</strong> &nbsp; · &nbsp; 37 B</summary>

```
0127  12           18 points form 1 stroke. Each point occupies two bytes.
0128  28 A7        L9   Move to (7, 17.4)
012A  2C 1B        L9   Draw to (7.8, 12)
012C  3B 10        L9   Draw to (10.3, 7.1)
012E  52 09        L9   Draw to (14.4, 4.2)
0130  70 06        L9   Draw to (19.6, 2.8)
0132  8E 07        L9   Draw to (25, 2.9)
0134  AF 0B        L9   Draw to (30.7, 4.8)
0136  C4 12        L9   Draw to (34.4, 8)
0138  D0 1C        L9   Draw to (36.6, 12.5)
013A  D2 26        L9   Draw to (37, 17)
013C  CC 31        L9   Draw to (35.8, 22)
013E  BC 3A        L9   Draw to (33, 26)
0140  9F 45        L9   Draw to (28, 30.8)
0142  50 5B        L9   Draw to (14, 40.4)
0144  37 65        L9   Draw to (9.7, 45)
0146  2A 6F        L9   Draw to (7.4, 49.5)
0148  22 7B        L9   Draw to (6, 54.6)
014A  DB 7B        L9   Draw to (38.5, 54.6)
```

</details>


<details>
<summary><code>014C–0184</code> &nbsp; <strong>Character 3</strong> &nbsp; · &nbsp; 57 B</summary>

```
014C  1C           28 points form 1 stroke. Each point occupies two bytes.
014D  27 A2        L10  Move to (6.8, 15.6)
014F  30 17        L10  Draw to (8.4, 10.2)
0151  40 0D        L10  Draw to (11.3, 6)
0153  5C 08        L10  Draw to (16.1, 3.4)
0155  7F 06        L10  Draw to (22.4, 2.5)
0157  9F 07        L10  Draw to (28, 3.3)
0159  B9 0D        L10  Draw to (32.6, 5.7)
015B  C9 15        L10  Draw to (35.4, 9.7)
015D  CE 1F        L10  Draw to (36.2, 14)
015F  C9 29        L10  Draw to (35.4, 18.5)
0161  BC 31        L10  Draw to (33, 22.3)
0163  A7 37        L10  Draw to (29.4, 24.8)
0165  89 3B        L10  Draw to (24, 26.6)
0167  70 3B        L10  Draw to (19.6, 26.6)
0169  92 3B        L10  Draw to (25.7, 26.8)
016B  AF 3F        L10  Draw to (30.7, 28.4)
016D  C7 45        L10  Draw to (35, 31.4)
016F  D6 4E        L10  Draw to (37.6, 35.5)
0171  DA 59        L10  Draw to (38.4, 40.4)
0173  D6 64        L10  Draw to (37.6, 45.5)
0175  C6 6F        L10  Draw to (34.8, 50.2)
0177  AB 76        L10  Draw to (30.1, 53.6)
0179  8E 7A        L10  Draw to (25, 55.2)
017B  6C 7A        L10  Draw to (19, 55.2)
017D  4B 77        L10  Draw to (13.1, 53.7)
017F  33 6F        L10  Draw to (9, 50.5)
0181  23 63        L10  Draw to (6.1, 45)
0183  1F 5A        L10  Draw to (5.4, 40.7)
```

</details>


<details>
<summary><code>0185–018D</code> &nbsp; <strong>Character 4</strong> &nbsp; · &nbsp; 9 B</summary>

```
0185  04           4 points form 1 stroke. Each point occupies two bytes.
0186  AE FF        L11  Move to (30.6, 56)
0188  AE 04        L11  Draw to (30.6, 1.8)
018A  1A 59        L11  Draw to (4.5, 39.1)
018C  E4 59        L11  Draw to (40.1, 39.1)
```

</details>


<details>
<summary><code>018E–01B4</code> &nbsp; <strong>Character 5</strong> &nbsp; · &nbsp; 39 B</summary>

```
018E  13           19 points form 1 stroke. Each point occupies two bytes.
018F  CF 85        L12  Move to (36.3, 2.3)
0191  42 05        L12  Draw to (11.6, 2.3)
0193  28 3C        L12  Draw to (7, 26.5)
0195  40 34        L12  Draw to (11.3, 23)
0197  5D 2F        L12  Draw to (16.3, 20.8)
0199  81 2D        L12  Draw to (22.7, 20.1)
019B  A3 30        L12  Draw to (28.6, 21.3)
019D  BE 37        L12  Draw to (33.4, 24.3)
019F  D1 41        L12  Draw to (36.7, 29)
01A1  D8 4C        L12  Draw to (38, 34)
01A3  D8 5A        L12  Draw to (38, 40.3)
01A5  CF 67        L12  Draw to (36.3, 46)
01A7  B9 71        L12  Draw to (32.5, 50.5)
01A9  A2 77        L12  Draw to (28.4, 53.1)
01AB  7E 7A        L12  Draw to (22.1, 54.5)
01AD  5E 79        L12  Draw to (16.6, 54)
01AF  40 75        L12  Draw to (11.2, 51.9)
01B1  2A 6B        L12  Draw to (7.4, 47.7)
01B3  1F 5D        L12  Draw to (5.4, 41.2)
```

</details>


<details>
<summary><code>01B5–01F1</code> &nbsp; <strong>Character 6</strong> &nbsp; · &nbsp; 61 B</summary>

```
01B5  1E           30 points form 1 stroke. Each point occupies two bytes.
01B6  D4 9C        L13  Move to (37.2, 12.5)
01B8  C8 12        L13  Draw to (35.1, 8.1)
01BA  B5 0B        L13  Draw to (31.8, 4.9)
01BC  9A 07        L13  Draw to (27, 3)
01BE  77 06        L13  Draw to (21, 2.7)
01C0  59 09        L13  Draw to (15.6, 4.1)
01C2  40 10        L13  Draw to (11.3, 7.2)
01C4  30 1A        L13  Draw to (8.5, 12)
01C6  23 2B        L13  Draw to (6.2, 19.7)
01C8  20 3F        L13  Draw to (5.6, 28.7)
01CA  22 53        L13  Draw to (6, 37.8)
01CC  2B 64        L13  Draw to (7.6, 45.2)
01CE  3B 6E        L13  Draw to (10.4, 50)
01D0  50 75        L13  Draw to (14, 53)
01D2  6A 79        L13  Draw to (18.7, 54.9)
01D4  8B 7A        L13  Draw to (24.4, 55.3)
01D6  AB 77        L13  Draw to (30, 53.8)
01D8  C3 70        L13  Draw to (34.2, 50.9)
01DA  D5 66        L13  Draw to (37.5, 46.4)
01DC  DE 5B        L13  Draw to (39, 41.3)
01DE  DD 4E        L13  Draw to (38.8, 35.5)
01E0  D3 43        L13  Draw to (37.1, 30.2)
01E2  BC 39        L13  Draw to (33, 25.9)
01E4  A3 34        L13  Draw to (28.7, 23.6)
01E6  83 32        L13  Draw to (23.1, 22.8)
01E8  68 34        L13  Draw to (18.3, 23.4)
01EA  4C 38        L13  Draw to (13.4, 25.4)
01EC  36 41        L13  Draw to (9.5, 29.4)
01EE  28 4D        L13  Draw to (7, 34.9)
01F0  26 58        L13  Draw to (6.7, 40)
```

</details>


<details>
<summary><code>01F2–0200</code> &nbsp; <strong>Character 7</strong> &nbsp; · &nbsp; 15 B</summary>

```
01F2  07           7 points form 1 stroke. Each point occupies two bytes.
01F3  20 85        L14  Move to (5.6, 2.3)
01F5  D2 05        L14  Draw to (37, 2.3)
01F7  A5 20        L14  Draw to (29, 14.1)
01F9  86 37        L14  Draw to (23.5, 24.2)
01FB  6D 4F        L14  Draw to (19.2, 34.6)
01FD  5E 67        L14  Draw to (16.5, 45)
01FF  53 7F        L14  Draw to (14.6, 56)
```

</details>


<details>
<summary><code>0201–024B</code> &nbsp; <strong>Character 8</strong> &nbsp; · &nbsp; 75 B</summary>

```
0201  25           37 points form 1 stroke. Each point occupies two bytes.
0202  7D BB        L15  Move to (22, 26.6)
0204  5D 39        L15  Draw to (16.3, 25.7)
0206  42 33        L15  Draw to (11.6, 23.3)
0208  30 2B        L15  Draw to (8.5, 19.6)
020A  2A 22        L15  Draw to (7.4, 15.2)
020C  2E 17        L15  Draw to (8, 10.5)
020E  3B 0F        L15  Draw to (10.3, 6.9)
0210  50 09        L15  Draw to (14, 4.3)
0212  66 07        L15  Draw to (18, 3)
0214  7D 06        L15  Draw to (22, 2.5)
0216  94 07        L15  Draw to (26, 3)
0218  AB 09        L15  Draw to (30, 4.3)
021A  C0 0F        L15  Draw to (33.7, 6.9)
021C  CD 17        L15  Draw to (36, 10.5)
021E  D0 22        L15  Draw to (36.6, 15.2)
0220  CA 2B        L15  Draw to (35.5, 19.6)
0222  B8 33        L15  Draw to (32.4, 23.3)
0224  9E 39        L15  Draw to (27.7, 25.7)
0226  7D 3B        L15  Draw to (22, 26.6)
0228  5B 3C        L15  Draw to (16, 27.4)
022A  3F 42        L15  Draw to (11, 29.7)
022C  2A 4A        L15  Draw to (7.4, 33.5)
022E  21 54        L15  Draw to (5.8, 38.1)
0230  21 60        L15  Draw to (5.8, 43.5)
0232  2A 6B        L15  Draw to (7.4, 48.3)
0234  3D 73        L15  Draw to (10.7, 52)
0236  58 78        L15  Draw to (15.4, 54.4)
0238  7D 7A        L15  Draw to (22, 55.5)
023A  A3 78        L15  Draw to (28.6, 54.4)
023C  BD 73        L15  Draw to (33.3, 52)
023E  D0 6B        L15  Draw to (36.6, 48.3)
0240  D9 60        L15  Draw to (38.2, 43.5)
0242  D9 54        L15  Draw to (38.2, 38.1)
0244  D0 4A        L15  Draw to (36.6, 33.5)
0246  BC 42        L15  Draw to (33, 29.7)
0248  9F 3C        L15  Draw to (28, 27.4)
024A  7D 3B        L15  Draw to (22, 26.6)
```

</details>


<details>
<summary><code>024C–0288</code> &nbsp; <strong>Character 9</strong> &nbsp; · &nbsp; 61 B</summary>

```
024C  1E           30 points form 1 stroke. Each point occupies two bytes. The packer rotates the 6 by 180 degrees.
024D  27 E4        L13  Move to (6.9, 45.5)
024F  33 6E        L13  Draw to (9.0, 49.9)
0251  46 75        L13  Draw to (12.3, 53.1)
0253  61 79        L13  Draw to (17.1, 55)
0255  83 7A        L13  Draw to (23.1, 55.3)
0257  A2 77        L13  Draw to (28.5, 53.9)
0259  BB 70        L13  Draw to (32.8, 50.8)
025B  CB 66        L13  Draw to (35.6, 46)
025D  D8 55        L13  Draw to (37.9, 38.3)
025F  DB 41        L13  Draw to (38.5, 29.3)
0261  D9 2D        L13  Draw to (38.1, 20.2)
0263  D0 1C        L13  Draw to (36.5, 12.8)
0265  C0 12        L13  Draw to (33.7, 8)
0267  AB 0B        L13  Draw to (30.1, 5)
0269  90 07        L13  Draw to (25.4, 3.1)
026B  70 06        L13  Draw to (19.7, 2.7)
026D  50 09        L13  Draw to (14.1, 4.2)
026F  38 10        L13  Draw to (9.9, 7.1)
0271  26 1A        L13  Draw to (6.6, 11.6)
0273  1D 25        L13  Draw to (5.1, 16.7)
0275  1E 32        L13  Draw to (5.3, 22.5)
0277  28 3D        L13  Draw to (7.0, 27.8)
0279  3F 47        L13  Draw to (11.1, 32.1)
027B  58 4C        L13  Draw to (15.4, 34.4)
027D  77 4E        L13  Draw to (21.0, 35.2)
027F  93 4C        L13  Draw to (25.8, 34.6)
0281  AF 48        L13  Draw to (30.7, 32.6)
0283  C5 3F        L13  Draw to (34.6, 28.6)
0285  D3 33        L13  Draw to (37.1, 23.1)
0287  D5 28        L13  Draw to (37.4, 18)
```

</details>


<details>
<summary><code>0289–02B9</code> &nbsp; <strong>Character Percent sign</strong> &nbsp; · &nbsp; 49 B</summary>

```
0289  18           24 points form 3 strokes. Each point occupies two bytes.
028A  B9 81        L16  Move to (21, 0.2)
028C  3E 7C        L16  Draw to (7, 24.2)
028E  42 87        L16  Move to (7.5, 1.4)
0290  59 0C        L16  Draw to (10.1, 2.4)
0292  66 19        L16  Draw to (11.5, 4.8)
0294  66 2C        L16  Draw to (11.5, 8.5)
0296  59 38        L16  Draw to (10.1, 10.9)
0298  42 3C        L16  Draw to (7.5, 11.8)
029A  29 38        L16  Draw to (4.7, 10.9)
029C  1D 2B        L16  Draw to (3.3, 8.4)
029E  1D 19        L16  Draw to (3.3, 4.8)
02A0  29 0C        L16  Draw to (4.7, 2.4)
02A2  42 07        L16  Draw to (7.5, 1.4)
02A4  BD C2        L16  Move to (21.4, 12.8)
02A6  D4 46        L16  Draw to (24, 13.7)
02A8  E2 53        L16  Draw to (25.6, 16.2)
02AA  E2 66        L16  Draw to (25.6, 20)
02AC  D4 73        L16  Draw to (24, 22.4)
02AE  BD 77        L16  Draw to (21.4, 23.3)
02B0  A6 73        L16  Draw to (18.8, 22.4)
02B2  98 66        L16  Draw to (17.2, 20)
02B4  98 53        L16  Draw to (17.2, 16.2)
02B6  A6 46        L16  Draw to (18.8, 13.7)
02B8  BD 42        L16  Draw to (21.4, 12.8)
```

</details>


<details>
<summary><code>02BA–02C2</code> &nbsp; <strong>Character Colon</strong> &nbsp; · &nbsp; 9 B</summary>

```
02BA  04           4 points form 2 strokes. Each point occupies two bytes.
02BB  79 81        L17  Move to (10.9, 0.4)
02BD  79 12        L17  Draw to (10.9, 5.5)
02BF  79 EE        L17  Move to (10.9, 34.4)
02C1  79 7E        L17  Draw to (10.9, 39.5)
```

</details>


<details>
<summary><code>02C3–02C7</code> &nbsp; <strong>Character Decimal point</strong> &nbsp; · &nbsp; 5 B</summary>

```
02C3  02           2 points form 1 stroke. Each point occupies two bytes.
02C4  79 86        L18  Move to (10.9, 0.4)
02C6  79 7A        L18  Draw to (10.9, 8.6)
```

</details>


<details>
<summary><code>02C8–02C8</code> &nbsp; <strong>Character Space</strong> &nbsp; · &nbsp; 1 B</summary>

```
02C8  00           A space advances the text without drawing any strokes.
```

</details>


<details>
<summary><code>02C9–02CF</code> &nbsp; <strong>Character L</strong> &nbsp; · &nbsp; 7 B</summary>

```
02C9  03           3 points form 1 stroke. Each point occupies two bytes.
02CA  30 83        L20  Move to (1.7, 0.3)
02CC  30 74        L20  Draw to (1.7, 10.9)
02CE  EC 74        L20  Draw to (8.3, 10.9)
```

</details>


<details>
<summary><code>02D0–02DA</code> &nbsp; <strong>Character A</strong> &nbsp; · &nbsp; 11 B</summary>

```
02D0  05           5 points form 2 strokes. Each point occupies two bytes.
02D1  10 F5        L21  Move to (0.7, 11)
02D3  7B 05        L21  Draw to (5.3, 0.5)
02D5  E2 75        L21  Draw to (9.7, 11)
02D7  36 CD        L21  Move to (2.3, 7.2)
02D9  BD 4D        L21  Draw to (8.1, 7.2)
```

</details>


<details>
<summary><code>02DB–02EB</code> &nbsp; <strong>Character P</strong> &nbsp; · &nbsp; 17 B</summary>

```
02DB  08           8 points form 1 stroke. Each point occupies two bytes.
02DC  2C F5        L22  Move to (1.7, 11)
02DE  2C 05        L22  Draw to (1.7, 0.5)
02E0  A9 05        L22  Draw to (6.6, 0.5)
02E2  DF 11        L22  Draw to (8.7, 1.6)
02E4  E4 23        L22  Draw to (8.9, 3.3)
02E6  D2 36        L22  Draw to (8.2, 5.1)
02E8  A9 3F        L22  Draw to (6.6, 5.9)
02EA  2C 3F        L22  Draw to (1.7, 5.9)
```

</details>


<details>
<summary><code>02EC–0302</code> &nbsp; <strong>Character R</strong> &nbsp; · &nbsp; 23 B</summary>

```
02EC  0B           11 points form 2 strokes. Each point occupies two bytes.
02ED  28 F5        L23  Move to (1.7, 11)
02EF  28 05        L23  Draw to (1.7, 0.5)
02F1  A1 05        L23  Draw to (6.9, 0.5)
02F3  CF 0F        L23  Draw to (8.9, 1.4)
02F5  D6 23        L23  Draw to (9.2, 3.3)
02F7  C6 34        L23  Draw to (8.5, 4.9)
02F9  A1 3E        L23  Draw to (6.9, 5.8)
02FB  28 3E        L23  Draw to (1.7, 5.8)
02FD  9E BF        L23  Move to (6.8, 5.9)
02FF  C8 4A        L23  Draw to (8.6, 6.9)
0301  D8 75        L23  Draw to (9.3, 11)
```

</details>


<details>
<summary><code>0303–030F</code> &nbsp; <strong>Character E</strong> &nbsp; · &nbsp; 13 B</summary>

```
0303  06           6 points form 2 strokes. Each point occupies two bytes.
0304  DA 85        L24  Move to (8.5, 0.5)
0306  2C 05        L24  Draw to (1.7, 0.5)
0308  2C 74        L24  Draw to (1.7, 10.9)
030A  DF 74        L24  Draw to (8.7, 10.9)
030C  2C BB        L24  Move to (1.7, 5.5)
030E  CF 3B        L24  Draw to (8.1, 5.5)
```

</details>


<details>
<summary><code>0310–0330</code> &nbsp; <strong>Character S</strong> &nbsp; · &nbsp; 33 B</summary>

```
0310  10           16 points form 1 stroke. Each point occupies two bytes.
0311  E1 A3        L25  Move to (8.8, 3.3)
0313  CD 10        L25  Draw to (8, 1.5)
0315  A4 07        L25  Draw to (6.4, 0.7)
0317  61 07        L25  Draw to (3.8, 0.7)
0319  33 0F        L25  Draw to (2, 1.4)
031B  1F 21        L25  Draw to (1.2, 3.1)
031D  31 32        L25  Draw to (1.9, 4.7)
031F  66 3B        L25  Draw to (4, 5.5)
0321  C3 46        L25  Draw to (7.6, 6.6)
0323  E1 52        L25  Draw to (8.8, 7.7)
0325  E1 65        L25  Draw to (8.8, 9.5)
0327  C5 74        L25  Draw to (7.7, 10.9)
0329  8D 7C        L25  Draw to (5.5, 11.6)
032B  54 79        L25  Draw to (3.3, 11.3)
032D  26 6D        L25  Draw to (1.5, 10.2)
032F  1A 5A        L25  Draw to (1, 8.4)
```

</details>


<details>
<summary><code>0331–0339</code> &nbsp; <strong>Character T</strong> &nbsp; · &nbsp; 9 B</summary>

```
0331  04           4 points form 2 strokes. Each point occupies two bytes.
0332  0D 85        L26  Move to (0.5, 0.5)
0334  E6 05        L26  Draw to (9, 0.5)
0336  78 85        L26  Move to (4.7, 0.5)
0338  78 75        L26  Draw to (4.7, 11)
```

</details>


<details>
<summary><code>033A–0348</code> &nbsp; <strong>Character U</strong> &nbsp; · &nbsp; 15 B</summary>

```
033A  07           7 points form 1 stroke. Each point occupies two bytes.
033B  1C 83        L27  Move to (1.2, 0.3)
033D  1C 53        L27  Draw to (1.2, 7.8)
033F  38 6F        L27  Draw to (2.4, 10.4)
0341  7B 7B        L27  Draw to (5.3, 11.5)
0343  BF 6F        L27  Draw to (8.2, 10.4)
0345  DB 53        L27  Draw to (9.4, 7.8)
0347  DB 03        L27  Draw to (9.4, 0.3)
```

</details>


<details>
<summary><code>0349–0357</code> &nbsp; <strong>Character M</strong> &nbsp; · &nbsp; 15 B</summary>

```
0349  07           7 points form 1 stroke. Each point occupies two bytes.
034A  20 F5        L28  Move to (1.6, 11)
034C  20 06        L28  Draw to (1.6, 0.6)
034E  27 06        L28  Draw to (2, 0.6)
0350  80 72        L28  Draw to (6.5, 10.7)
0352  D7 06        L28  Draw to (10.9, 0.6)
0354  DF 06        L28  Draw to (11.3, 0.6)
0356  DF 75        L28  Draw to (11.3, 11)
```

</details>

</details>

</details>


<details>
<summary><code>0358–036B</code> &nbsp; <strong>Redraw tables</strong> &nbsp; · &nbsp; 20 B</summary>

```
0358  44           With hours · Tens of hours · A change here redraws 3 strips, numbered 4 through 6. They cover screen columns 64 to 111.
0359  46           With hours · Hours · A change here redraws 3 strips, numbered 6 through 8. They cover screen columns 96 to 143.
035A  20           With hours · Hour colon · This separator stays fixed between ticks. The space holds its place in the lookup table.
035B  49           With hours · Tens of minutes · A change here redraws 3 strips, numbered 9 through 11. They cover screen columns 144 to 191.
035C  2C           With hours · Minutes · A change here redraws 2 strips, numbered 12 through 13. They cover screen columns 192 to 223.
035D  20           With hours · Minute colon · This separator stays fixed between ticks. The space holds its place in the lookup table.
035E  4F           With hours · Tens of seconds · A change here redraws 3 strips, numbered 15 through 17. They cover screen columns 240 to 287.
035F  51           With hours · Seconds · A change here redraws 3 strips, numbered 17 through 19. They cover screen columns 272 to 319.
0360  20           With hours · Decimal point · This separator stays fixed between ticks. The space holds its place in the lookup table.
0361  54           With hours · Tenths · A change here redraws 3 strips, numbered 20 through 22. They cover screen columns 320 to 367.
0362  56           With hours · Hundredths · A change here redraws 3 strips, numbered 22 through 24. They cover screen columns 352 to 399.
0363  64           Without hours · Tens of minutes · A change here redraws 4 strips, numbered 4 through 7. They cover screen columns 64 to 127.
0364  67           Without hours · Minutes · A change here redraws 4 strips, numbered 7 through 10. They cover screen columns 112 to 175.
0365  20           Without hours · Minute colon · This separator stays fixed between ticks. The space holds its place in the lookup table.
0366  6B           Without hours · Tens of seconds · A change here redraws 4 strips, numbered 11 through 14. They cover screen columns 176 to 239.
0367  6E           Without hours · Seconds · A change here redraws 4 strips, numbered 14 through 17. They cover screen columns 224 to 287.
0368  20           Without hours · Decimal point · This separator stays fixed between ticks. The space holds its place in the lookup table.
0369  72           Without hours · Tenths · A change here redraws 4 strips, numbered 18 through 21. They cover screen columns 288 to 351.
036A  75           Without hours · Hundredths · A change here redraws 4 strips, numbered 21 through 24. They cover screen columns 336 to 399.
036B  00           Data alignment · One zero byte rounds the data block up to a multiple of four bytes.
```

</details>


<details>
<summary><code>036C–0373</code> &nbsp; <strong>Instruction RAM segment header</strong> &nbsp; · &nbsp; 8 B</summary>

```
036C  00 00 38 40  Instruction RAM address · The ROM copies this segment to 0x40380000.
0370  00 29 00 00  Instruction RAM length · The next 10,496 bytes hold the 504-byte constant pool and the compiled watch routines.
```

</details>


<details>
<summary><code>0374–056B</code> &nbsp; <strong>126 shared constants</strong> &nbsp; · &nbsp; 504 B</summary>

Each four-byte word is stored least significant byte first. The detailed [constant table](docs/listing/constants.md) lists every instruction that loads it.


<details>
<summary><code>0374–03B3</code> &nbsp; <strong>Words 1–16</strong> &nbsp; · &nbsp; 64 B</summary>

```
0374  20 4E 00 00  Screen refresh interval · While running, the watch redraws the time after 20,000 microseconds. The startup failure loop uses the same delay.
0378  00 00 CB 3F  Stopwatch state · RAM address for button history, timing, laps and screen state.
037C  00 00 CA 3F  Expanded font buffer · RAM address where the watch builds the glyph masks used for drawing.
0380  9B B8 00 00  Expanded font size · The five font faces occupy 47,259 bytes after expansion.
0384  00 80 C9 3F  Packed font address · Start of the 824-byte font table in data RAM.
0388  A0 86 01 00  Font error delay · Waits 100 milliseconds per loop if the font expansion returns the wrong length.
038C  A1 3A D8 50  Watchdog write key · Temporarily unlocks RTC and timer watchdog settings during startup.
0390  00 30 02 60  System timer base · Starting address of the registers used to latch and read the system timer.
0394  00 00 00 40  Timer snapshot request · Sets bit 30 to capture the current timer count.
0398  00 00 00 20  Timer snapshot ready · Bit 29 indicates that the captured count is ready to read.
039C  FF FF FF 7F  Timer count mask · Keeps the low 31 bits of the startup timer sample.
03A0  00 80 00 60  Real-time clock base · Starting address for clock, sleep, alarm and watchdog registers.
03A4  2A 31 1D 8F  Super watchdog write key · Unlocks the separate super watchdog before startup enables automatic feeding.
03A8  00 00 00 80  High bit · Enables automatic super watchdog feeding. The same bit also triggers RTC requests.
03AC  98 80 00 60  RTC watchdog settings · Address of the RTC watchdog configuration register.
03B0  B0 80 00 60  RTC watchdog protection · Address used to unlock and relock RTC watchdog settings.
```

</details>


<details>
<summary><code>03B4–03F3</code> &nbsp; <strong>Words 17–32</strong> &nbsp; · &nbsp; 64 B</summary>

```
03B4  FF EF FF 7F  RTC watchdog mask · Clears the boot and regular enable bits while preserving the remaining settings.
03B8  00 00 0C 60  Peripheral control base · Shared register page for peripheral clocks and resets. The first clock register is 24 bytes in.
03BC  00 A0 00 20  Timer clock gates · Enables clocks for both timer groups and the system timer.
03C0  FF 5F FF DF  Timer reset mask · Clears the reset bits for the three timer blocks.
03C4  48 F0 01 60  Timer 0 watchdog settings · Configuration address for the watchdog in timer group 0.
03C8  64 F0 01 60  Timer 0 watchdog protection · Address used to unlock and relock the timer group 0 watchdog.
03CC  FF BF FF 7F  Timer watchdog mask · Clears the boot and regular watchdog enable bits in both timer groups.
03D0  48 00 02 60  Timer 1 watchdog settings · Configuration address for the watchdog in timer group 1.
03D4  64 00 02 60  Timer 1 watchdog protection · Address used to unlock and relock the timer group 1 watchdog.
03D8  FF FF FF DF  Timer reset release · Clears the system timer reset bit on a second startup attempt.
03DC  FF FF FF E7  Timer stall mask · Clears the bits that would pause the timer when a CPU stalls.
03E0  01 00 00 40  System timer enable · Turns on timer unit 0 and its clock.
03E4  00 0E 00 00  Minimum startup ticks · The timer must advance at least 3,584 ticks during the 256-microsecond startup check.
03E8  00 13 00 00  Maximum startup ticks · The startup check accepts at most 4,864 ticks over 256 microseconds.
03EC  00 40 00 60  GPIO register base · Starting address for pin input, output and wake settings.
03F0  00 90 00 60  Pin routing page · Shared register page for pin functions. The GPIO0 register is four bytes in.
```

</details>


<details>
<summary><code>03F4–0433</code> &nbsp; <strong>Words 33–48</strong> &nbsp; · &nbsp; 64 B</summary>

```
03F4  00 1B 00 00  GPIO0 input settings · Configures the GPIO0 button input with a pull-up. The battery bus uses the same pin settings.
03F8  00 1A 00 00  GPIO3 input settings · Configures the GPIO3 button input with the board supplying its bias.
03FC  00 40 00 00  Battery clock pin · Selects GPIO14 for the battery bus clock. The same bit selects GPIO46 in the upper pin bank.
0400  74 40 00 60  Pin configuration table · Each GPIO pin has a four-byte settings register starting at this address.
0404  54 45 00 60  Output signal table · Base address of the registers that select each pin's output signal.
0408  04 90 00 60  Pin function table · Base address for the pin function registers, indexed by pin number.
040C  00 18 00 00  Display pin settings · Selects GPIO routing and drive strength for display output pins.
0410  00 01 CB 3F  Live sample · RAM address for the latest time, lap, count and control flags.
0414  00 C0 CA 3F  Display tile buffer · RAM address of one 466-by-16 strip of pixels.
0418  20 1D 00 00  Pixels per strip · One full strip contains 7,456 pixels, each stored in a 16-bit word.
041C  40 01 CB 3F  Screen rectangle · RAM address of the x position, y position, width and height sent to the panel.
0420  FF FF FF 3F  Full redraw mask · Selects all 30 strips when the watch starts or changes screens.
0424  F0 FF FF 01  Time and labels mask · Selects strips 4 through 24 to refresh the time, action labels and lap details.
0428  20 01 CB 3F  Displayed sample · RAM address of the sample used for the current frame and compared with the next live sample.
042C  00 18 CB 3F  Current strip index · The renderer reads the selected strip number 2,048 bytes into the rows buffer.
0430  00 10 CB 3F  Rows buffer · RAM address passed to the renderer with the current strip selection.
```

</details>


<details>
<summary><code>0434–0473</code> &nbsp; <strong>Words 49–64</strong> &nbsp; · &nbsp; 64 B</summary>

```
0434  00 80 03 60  USB status page · The sleep check reads the USB register four bytes into this page.
0438  00 00 00 38  RTC selection mask · Preserves three selection bits while requesting a fresh RTC reading.
043C  00 00 01 00  RTC alarm enable · Sets bit 16 above the high part of the 48-bit alarm target.
0440  00 00 40 00  RTC bridge setting · Preserves the bridge bit when requesting sleep.
0444  00 80 00 00  Sleep request limit · Limits polling to 32,768 iterations if the CPU keeps running after a sleep request.
0448  00 40 01 00  Battery sleep interval · Requests 81,920 slow-clock ticks, nominally about 0.6 seconds.
044C  40 15 00 00  RTC power guard · Declines sleep if conflicting power options are active.
0450  00 00 00 CA  Sleep clock guard · Checks for clock settings incompatible with the planned light sleep.
0454  08 20 28 00  Digital power guard · Detects conflicting digital power settings before sleep.
0458  00 00 04 00  Peripheral power guard · Declines sleep if this peripheral power bit is already set.
045C  00 E4 03 00  Button interrupt guard · Checks both button pins for conflicting interrupt or wake settings.
0460  80 2A 00 00  RTC power options · Sets the power options used to keep clock circuitry running during light sleep.
0464  00 80 00 14  Sleep clock options · Sets the RTC clock bits used to retain clock support during light sleep.
0468  FF FF DF FF  SDIO sleep mask · Temporarily clears bit 21 in the SDIO settings during light sleep.
046C  FF FF EF FF  Peripheral sleep mask · Temporarily clears bit 20 in the peripheral power settings.
0470  FF FF FF 07  Digital sleep mask · Clears the five high power-down bits before entering light sleep.
```

</details>


<details>
<summary><code>0474–04B3</code> &nbsp; <strong>Words 65–80</strong> &nbsp; · &nbsp; 64 B</summary>

```
0474  00 00 06 00  Wake sources · Selects the GPIO buttons and RTC timer as wake sources.
0478  FF 0F 00 80  Sleep rejection mask · Preserves unrelated bits before replacing the sleep rejection settings.
047C  00 C0 00 40  Sleep rejection sources · Allows a button or timer event to cancel a pending light sleep request.
0480  00 26 00 00  GPIO0 wake level · Sets the GPIO0 button to wake the watch on a low level.
0484  80 26 00 00  GPIO3 wake level · Sets the GPIO3 button to wake the watch on a high level.
0488  10 00 00 F8  Digital power readback · Selects the six digital power bits checked before requesting sleep.
048C  00 F0 FF 7F  Sleep rejection readback · Selects the rejection settings that must match before sleep.
0490  E0 2E 00 00  Button debounce interval · A changed button must stay stable for 12 milliseconds. The screen-off idle check uses the same interval.
0494  90 D0 03 00  Sleep retry delay · Delays the next power check by 250 milliseconds after a failed attempt.
0498  00 20 0C 60  Interrupt routing table · Start of the primary CPU's peripheral interrupt routes, one word per source.
049C  F0 E8 AB D1  Stopwatch limit · Low 32 bits of the 359,999,990,000-microsecond cap, or 99 hours, 59 minutes and 59.99 seconds.
04A0  C0 27 09 00  Long press threshold · At zero, holding the small button for 600 milliseconds starts the screen-off sequence.
04A4  7F B0 ED FF  Deadline overflow guard · Low 32 bits of the latest safe starting time for adding a 1.2-second delay.
04A8  80 4F 12 00  Battery screen deadline · The battery screen becomes available after a 1.2-second hold.
04AC  10 27 00 00  Centisecond divisor · Divides microseconds by 10,000 to obtain hundredths of a second.
04B0  40 7E 05 00  One-hour threshold · At 360,000 hundredths, the watch adds hours and switches to compact digits.
```

</details>


<details>
<summary><code>04B4–04F3</code> &nbsp; <strong>Words 81–96</strong> &nbsp; · &nbsp; 64 B</summary>

```
04B4  38 83 C9 3F  Long time strip table · Address of the 11 strip codes used to redraw changed digits when hours are shown.
04B8  43 83 C9 3F  Short time strip table · Address of the eight strip codes used when the time is under one hour.
04BC  90 0E 00 00  Tile clearing count · Clears 3,728 pairs of pixels before drawing a fresh strip.
04C0  00 08 00 00  Strip index offset · The current strip number follows 2,048 reserved bytes in the rows buffer.
04C4  E9 D0 D3 01  Battery text layout · Packs center x 233, baseline y 244 and shade 58 for the battery percentage.
04C8  74 0A 00 00  Compact digits · Byte offset 2,676 selects the compact time font in the expanded buffer.
04CC  53 45 00 00  Large digits · Byte offset 17,747 selects the large time font in the expanded buffer.
04D0  00 00 90 07  Main time shade · Places shade 242 in the high bits of the time layout word.
04D4  00 F4 03 00  Compact time baseline · Packs a baseline of 253 pixels into the layout for the time with hours.
04D8  00 18 04 00  Large time baseline · Packs a baseline of 262 pixels into the layout for the time without hours.
04DC  CF 51 19 01  PAUSE label · Five packed glyph indices spell PAUSE while the stopwatch runs.
04E0  72 3A 38 01  START label · Five packed glyph indices spell START when the stopwatch is at zero.
04E4  30 4A 5A 23  RESUME label · Six packed glyph indices spell RESUME when the stopwatch is paused.
04E8  4A 40 00 00  Label font · Byte offset 16,458 selects the action and lap label font.
04EC  9B D8 61 03  Primary action layout · Packs center x 155, baseline y 118 and shade 108 for the primary button label.
04F0  CD 3D 00 00  LAP label · Three packed glyph indices spell LAP while the stopwatch runs.
```

</details>


<details>
<summary><code>04F4–0533</code> &nbsp; <strong>Words 97–112</strong> &nbsp; · &nbsp; 64 B</summary>

```
04F4  30 CA 38 01  RESET label · Five packed glyph indices spell RESET while the stopwatch is stopped.
04F8  00 D8 01 00  Secondary action baseline · Packs a baseline of 118 pixels for the LAP or RESET label.
04FC  E9 14 C5 02  Lap count layout · Packs center x 233, baseline y 325 and shade 88 for the lap count.
0500  F7 AE 00 00  Lap time font · Byte offset 44,791 selects the small font for the last lap time.
0504  E9 90 F5 04  Lap time layout · Packs center x 233, baseline y 356 and shade 158 for the last lap time.
0508  08 40 00 60  GPIO set register · Writing a one drives the selected output high without changing other outputs.
050C  0C 40 00 60  GPIO clear register · Writing a one drives the selected output low without changing other outputs.
0510  00 10 00 00  Display chip select · Selects GPIO12 for display commands. The SPI idle loop also uses 4,096 as its limit.
0514  02 10 00 00  Display idle levels · Drives chip select and reset high before enabling the display outputs.
0518  F2 10 00 00  Display output mask · Enables the display's chip select, reset and four data pins.
051C  40 0D 03 00  Panel reset delay · Waits 200 milliseconds on each side of the display reset release.
0520  C0 D4 01 00  Panel wake delay · Waits 120 milliseconds after sending the display's sleep exit command.
0524  00 40 02 60  SPI2 register base · Starting address of the display transfer controller's registers.
0528  00 80 20 00  SPI2 control settings · Selects most-significant-bit first and configures the quad and write-protect polarity bits.
052C  01 10 00 00  SPI2 clock divider · Divides the 80 MHz source to generate a 40 MHz display clock.
0530  00 00 00 B8  SPI address length · Sets the display transfer address field to 24 bits.
```

</details>


<details>
<summary><code>0534–056B</code> &nbsp; <strong>Words 113–126</strong> &nbsp; · &nbsp; 56 B</summary>

```
0534  32 00 00 70  SPI display command · Packs command 0x32 with an eight-bit command length.
0538  00 00 3C 00  SPI display address · Left-aligns the display's 24-bit address 0x003C00 in a 32-bit register.
053C  00 44 00 60  SPI pin routing page · Shared register page for connecting the display clock and data pins to SPI2.
0540  00 00 80 01  SPI busy mask · Tests whether the SPI controller is still updating or transferring data.
0544  C0 20 00 C8  First SPI burst · Sends the command and address before the first group of quad-lane pixels.
0548  C0 20 00 08  Following SPI bursts · Continues sending pixels across four data lines without repeating the command or address.
054C  00 00 80 00  SPI update command · Tells SPI2 to apply the current transfer settings.
0550  00 00 00 01  SPI transfer command · Starts the configured SPI2 transfer.
0554  98 40 02 60  SPI pixel buffer · Address of the first transfer word. Each word carries two 16-bit pixels.
0558  00 C0 00 00  Battery bus pins · Selects both the clock and data pins to check that the battery bus has returned high.
055C  28 40 00 60  Release battery bus · Disables the selected output drivers so the battery bus lines can rise.
0560  24 40 00 60  Pull battery bus low · Enables the selected low output drivers to pull battery bus lines down.
0564  FF FF FF 00  Glyph distance mask · Keeps the low 24 bits of the squared distance used to shade a stroke.
0568  2C A5 10 C3  Packed font check · Expected result of the rolling check over all 824 packed font bytes before drawing.
```

</details>

</details>


<details>
<summary><code>056C–11D3</code> &nbsp; <strong>Startup and sleep</strong> &nbsp; · &nbsp; 3,176 B · 14 functions</summary>

<details>
<summary><code>056C–070B</code> &nbsp; <strong>blood_entry</strong> &nbsp; · &nbsp; 416 B</summary>

[release/main.blood · L159](source/firmware/release/src/main.blood#L159) · 162 instructions

```
L159  pub fn entry() needs { Chip } {
056C  36 81 00  entry a1, 64  | Stack 64 B

L160  if !cold_start() {
056F  65 21 00  call8 0x40380410  | Call cold_start 0784
0572  56 8A 00  bnez a10, 0x4038020a  | If a10!=0 go 057E

L161  while true { Chip.delay_us(20000) }
0575  A1 7F FF  l32r a10, 0x40380000  | a10=0x4E20 @0374
0578  A5 D1 00  call8 0x40380f20  | Call delay_us 1294
057B  86 FD FF  j 0x40380201  | Jump 0575

L163  setup_io()
057E  25 3F 00  call8 0x403805fc  | Call setup_io 0970

L164  for word in 0..1024u32 { Chip.write(STATE+word*4,0) }
0581  32 A4 00  movi a3, 0x400  | a3=1024
0584  0C 02     movi.n a2, 0  | a2=0
0586  37 B2 13  bgeu a2, a3, 0x40380229  | If a2>=a3 unsigned go 059D

L95  priv const STATE:u32 = 0x3fcb0000
0589  41 7B FF  l32r a4, 0x40380004  | a4=0x3FCB0000 @0378

L164  for word in 0..1024u32 { Chip.write(STATE+word*4,0) }
058C  E0 52 11  slli a5, a2, 2  | a5=a2<<2
058F  5A 44     add.n a4, a4, a5  | a4=a4+a5
0591  0C 05     movi.n a5, 0  | a5=0
0593  C0 20 00  memw  | Memory barrier
0596  59 04     s32i.n a5, a4, 0  | u32[a4]=a5
0598  1B 22     addi.n a2, a2, 1  | a2=a2+1
059A  06 FA FF  j 0x40380212  | Jump 0586

L166  poll()
059D  65 46 00  call8 0x40380690  | Call poll 0A04

L93  priv const FONTS:u32 = 0x3fca0000
05A0  A1 77 FF  l32r a10, 0x40380008  | a10=0x3FCA0000 @037C

L167  let n = Chip.inflate(FONTS,47259,0x3fc98000,824,0)
05A3  B1 77 FF  l32r a11, 0x4038000c  | a11=0xB89B @0380
05A6  C1 77 FF  l32r a12, 0x40380010  | a12=0x3FC98000 @0384
05A9  D2 A3 38  movi a13, 0x338  | a13=824
05AC  0C 0E     movi.n a14, 0  | a14=0
05AE  65 52 02  call8 0x40382760  | Call inflate_masks 2AD4
05B1  2D 0A     mov.n a2, a10  | a2=a10

L168  while n != 47259 {
05B3  31 73 FF  l32r a3, 0x4038000c  | a3=0xB89B @0380
05B6  37 12 08  beq a2, a3, 0x4038024e  | If a2==a3 go 05C2

L169  Chip.delay_us(100000) }
05B9  A1 73 FF  l32r a10, 0x40380014  | a10=0x186A0 @0388
05BC  65 CD 00  call8 0x40380f20  | Call delay_us 1294

L168  while n != 47259 {
05BF  06 FC FF  j 0x4038023f  | Jump 05B3

L170  Chip.power()
05C2  E5 02 02  call8 0x4038227c  | Call battery_init 25F0

L171  Chip.init()
05C5  65 7C 01  call8 0x40381a18  | Call panel_init 1D8C

L172  poll()
05C8  A5 43 00  call8 0x40380690  | Call poll 0A04

L173  draw(-1,2)
05CB  7C FA     movi.n a10, -1  | a10=-1
05CD  0C 2B     movi.n a11, 2  | a11=2
05CF  25 49 00  call8 0x403806ec  | Call draw 0A60

L174  Chip.show()
05D2  25 7C 01  call8 0x40381a20  | Call panel_show 1D94

L175  let last = Chip.now()
05D5  25 C2 00  call8 0x40380e84  | Call now_us 11F8
05D8  5D 0A     mov.n a5, a10  | a5=a10
05DA  7D 0B     mov.n a7, a11  | a7=a11

L176  let shown = 0u32
05DC  0C 02     movi.n a2, 0  | a2=0

L177  let laps = 0u32
05DE  0C 08     movi.n a8, 0  | a8=0
05E0  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L178  let zero = true
05E2  0C 18     movi.n a8, 1  | a8=1
05E4  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L180  poll()
05E6  E5 41 00  call8 0x40380690  | Call poll 0A04

L181  let now = Chip.now()
05E9  E5 C0 00  call8 0x40380e84  | Call now_us 11F8
05EC  6D 0A     mov.n a6, a10  | a6=a10
05EE  8D 0B     mov.n a8, a11  | a8=a11
05F0  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8

L182  let status = Chip.read(LIVE+20)
05F2  31 61 FF  l32r a3, 0x40380004  | a3=0x3FCB0000 @0378
05F5  C0 20 00  memw  | Memory barrier
05F8  82 A1 14  movi a8, 0x114  | a8=276
05FB  8A 83     add.n a8, a3, a8  | a8=a3+a8
05FD  38 08     l32i.n a3, a8, 0  | a3=u32[a8]

L183  let screen = status >> 1
05FF  30 41 41  srli a4, a3, 1  | a4=a3>>1

L184  let lap = Chip.read(LIVE+16)
0602  A1 5D FF  l32r a10, 0x40380004  | a10=0x3FCB0000 @0378
0605  C0 20 00  memw  | Memory barrier
0608  82 A1 10  movi a8, 0x110  | a8=272
060B  8A 8A     add.n a8, a10, a8  | a8=a10+a8
060D  A8 08     l32i.n a10, a8, 0  | a10=u32[a8]
060F  8D 0A     mov.n a8, a10  | a8=a10
0611  89 31     s32i.n a8, a1, 12  | u32[a1+12]=a8

L185  let at_zero = Chip.read(LIVE) == 0 && Chip.read(LIVE+4) == 0
0613  0C 0A     movi.n a10, 0  | a10=0

L96  priv const LIVE:u32 = 0x3fcb0100
0615  B1 58 FF  l32r a11, 0x40380004  | a11=0x3FCB0000 @0378

L185  let at_zero = Chip.read(LIVE) == 0 && Chip.read(LIVE+4) == 0
0618  C0 20 00  memw  | Memory barrier
061B  82 A1 00  movi a8, 0x100  | a8=256
061E  8A 8B     add.n a8, a11, a8  | a8=a11+a8
0620  B8 08     l32i.n a11, a8, 0  | a11=u32[a8]
0622  56 1B 01  bnez a11, 0x403802c3  | If a11!=0 go 0637
0625  B1 54 FF  l32r a11, 0x40380004  | a11=0x3FCB0000 @0378
0628  C0 20 00  memw  | Memory barrier
062B  82 A1 04  movi a8, 0x104  | a8=260
062E  8A 8B     add.n a8, a11, a8  | a8=a11+a8
0630  B8 08     l32i.n a11, a8, 0  | a11=u32[a8]
0632  56 1B 00  bnez a11, 0x403802c3  | If a11!=0 go 0637
0635  0C 1A     movi.n a10, 1  | a10=1
0637  8D 0A     mov.n a8, a10  | a8=a10
0639  89 41     s32i.n a8, a1, 16  | u32[a1+16]=a8

L186  let changed = status != shown || lap != laps || (screen == 0 && at_zero != zero)
063B  0C 0A     movi.n a10, 0  | a10=0
063D  27 93 10  bne a3, a2, 0x403802dd  | If a3!=a2 go 0651
0640  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
0642  98 01     l32i.n a9, a1, 0  | a9=u32[a1]
0644  97 98 09  bne a8, a9, 0x403802dd  | If a8!=a9 go 0651
0647  56 84 00  bnez a4, 0x403802df  | If a4!=0 go 0653
064A  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
064C  98 11     l32i.n a9, a1, 4  | a9=u32[a1+4]
064E  97 18 01  beq a8, a9, 0x403802df  | If a8==a9 go 0653
0651  0C 1A     movi.n a10, 1  | a10=1

L187  if screen == 0 {
0653  56 E4 06  bnez a4, 0x40380351  | If a4!=0 go 06C5

L188  if changed || (status == 1 && now-last >= 20000) {
0656  56 FA 03  bnez a10, 0x40380325  | If a10!=0 go 0699
0659  0C 1B     movi.n a11, 1  | a11=1
065B  B7 93 63  bne a3, a11, 0x4038034e  | If a3!=a11 go 06C2
065E  50 C6 C0  sub a12, a6, a5  | a12=a6-a5
0661  0C 0B     movi.n a11, 0  | a11=0
0663  57 B6 01  bgeu a6, a5, 0x403802f4  | If a6>=a5 unsigned go 0668
0666  0C 1B     movi.n a11, 1  | a11=1
0668  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
066A  70 D8 C0  sub a13, a8, a7  | a13=a8-a7
066D  B0 BD C0  sub a11, a13, a11  | a11=a13-a11
0670  D1 41 FF  l32r a13, 0x40380000  | a13=0x4E20 @0374
0673  0C 0E     movi.n a14, 0  | a14=0
0675  D7 BC 04  bgeu a12, a13, 0x40380309  | If a12>=a13 unsigned go 067D
0678  0C 0C     movi.n a12, 0  | a12=0
067A  46 00 00  j 0x4038030b  | Jump 067F
067D  0C 1C     movi.n a12, 1  | a12=1
067F  0C 0D     movi.n a13, 0  | a13=0
0681  56 1B 00  bnez a11, 0x40380312  | If a11!=0 go 0686
0684  0C 1D     movi.n a13, 1  | a13=1
0686  B7 3E 04  bltu a14, a11, 0x4038031a  | If a14<a11 unsigned go 068E
0689  0C 0B     movi.n a11, 0  | a11=0
068B  46 00 00  j 0x4038031c  | Jump 0690
068E  0C 1B     movi.n a11, 1  | a11=1
0690  C0 CD 10  and a12, a13, a12  | a12=a13&a12
0693  C0 BB 20  or a11, a11, a12  | a11=a11|a12
0696  16 8B 02  beqz a11, 0x4038034e  | If a11==0 go 06C2

L189  draw(-1,if shown >= 2 { 2 } else if changed { 1 } else { 0 })
0699  7C F5     movi.n a5, -1  | a5=-1
069B  0C 27     movi.n a7, 2  | a7=2
069D  77 32 04  bltu a2, a7, 0x40380331  | If a2<a7 unsigned go 06A5
06A0  0C 2B     movi.n a11, 2  | a11=2
06A2  46 02 00  j 0x4038033b  | Jump 06AF
06A5  16 4A 00  beqz a10, 0x40380339  | If a10==0 go 06AD
06A8  0C 1B     movi.n a11, 1  | a11=1
06AA  46 00 00  j 0x4038033b  | Jump 06AF
06AD  0C 0B     movi.n a11, 0  | a11=0
06AF  AD 05     mov.n a10, a5  | a10=a5
06B1  E5 3A 00  call8 0x403806ec  | Call draw 0A60

L190  if shown >= 2 { Chip.show() }
06B4  0C 25     movi.n a5, 2  | a5=2
06B6  57 32 02  bltu a2, a5, 0x40380348  | If a2<a5 unsigned go 06BC
06B9  A5 6D 01  call8 0x40381a20  | Call panel_show 1D94

L191  last = now
06BC  5D 06     mov.n a5, a6  | a5=a6
06BE  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
06C0  7D 08     mov.n a7, a8  | a7=a8

L187  if screen == 0 {
06C2  46 09 00  j 0x40380377  | Jump 06EB

L193  } else if changed {
06C5  16 2A 02  beqz a10, 0x40380377  | If a10==0 go 06EB

L194  Chip.hide()
06C8  25 6D 01  call8 0x40381a28  | Call panel_hide 1D9C

L195  if screen == 3 {
06CB  0C 32     movi.n a2, 3  | a2=3
06CD  27 94 1A  bne a4, a2, 0x40380377  | If a4!=a2 go 06EB

L196  let percent = Chip.level()
06D0  25 FE 01  call8 0x40382340  | Call battery_percent 26B4

L197  if percent >= 0 {
06D3  0C 02     movi.n a2, 0  | a2=0
06D5  27 2A 12  blt a10, a2, 0x40380377  | If a10<a2 signed go 06EB

L198  draw(percent,2)
06D8  0C 2B     movi.n a11, 2  | a11=2
06DA  65 38 00  call8 0x403806ec  | Call draw 0A60

L199  if Chip.keys() & 2 != 0 { Chip.show() }
06DD  65 AF 00  call8 0x40380e60  | Call buttons 11D4
06E0  0C 22     movi.n a2, 2  | a2=2
06E2  20 2A 10  and a2, a10, a2  | a2=a10&a2
06E5  16 22 00  beqz a2, 0x40380377  | If a2==0 go 06EB
06E8  A5 6A 01  call8 0x40381a20  | Call panel_show 1D94

L203  zero = at_zero
06EB  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
06ED  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L204  shown = status
06EF  2D 03     mov.n a2, a3  | a2=a3

L205  laps = lap
06F1  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
06F3  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L206  if screen == 1 {
06F5  0C 13     movi.n a3, 1  | a3=1
06F7  37 94 05  bne a4, a3, 0x4038038c  | If a4!=a3 go 0700

L207  off_screen()
06FA  65 96 00  call8 0x40380cec  | Call off_screen 1060

L206  if screen == 1 {
06FD  46 01 00  j 0x40380392  | Jump 0706

L209  Chip.delay_us(200)
0700  A2 A0 C8  movi a10, 200  | a10=200
0703  25 B9 00  call8 0x40380f20  | Call delay_us 1294

L179  while true {
0706  06 B7 FF  j 0x40380272  | Jump 05E6

L159  pub fn entry() needs { Chip } {
0709  1D F0     retw.n  | Return

070B  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>070C–073F</code> &nbsp; <strong>end_watchdog</strong> &nbsp; · &nbsp; 52 B</summary>

[release/main.blood · L31](source/firmware/release/src/main.blood#L31) · 20 instructions

```
L31  fn end_watchdog(config:u32, protect:u32, keep:u32) -> bool needs { Chip } {
070C  36 41 00  entry a1, 32  | Stack 32 B

L34  let v = Chip.read(config)
070F  C0 20 00  memw  | Memory barrier
0712  58 02     l32i.n a5, a2, 0  | a5=u32[a2]

L35  Chip.write(protect,0x50d83aa1)
0714  61 1E FF  l32r a6, 0x40380018  | a6=0x50D83AA1 @038C
0717  C0 20 00  memw  | Memory barrier
071A  69 03     s32i.n a6, a3, 0  | u32[a3]=a6

L36  Chip.write(config,v & keep)
071C  40 55 10  and a5, a5, a4  | a5=a5&a4
071F  C0 20 00  memw  | Memory barrier
0722  59 02     s32i.n a5, a2, 0  | u32[a2]=a5

L37  Chip.write(protect,0)
0724  0C 05     movi.n a5, 0  | a5=0
0726  C0 20 00  memw  | Memory barrier
0729  59 03     s32i.n a5, a3, 0  | u32[a3]=a5

L38  (Chip.read(config) | keep) == keep
072B  C0 20 00  memw  | Memory barrier
072E  28 02     l32i.n a2, a2, 0  | a2=u32[a2]
0730  40 22 20  or a2, a2, a4  | a2=a2|a4
0733  47 12 04  beq a2, a4, 0x403803c7  | If a2==a4 go 073B
0736  0C 02     movi.n a2, 0  | a2=0
0738  46 00 00  j 0x403803c9  | Jump 073D
073B  0C 12     movi.n a2, 1  | a2=1

L31  fn end_watchdog(config:u32, protect:u32, keep:u32) -> bool needs { Chip } {
073D  1D F0     retw.n  | Return

073F  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>0740–0783</code> &nbsp; <strong>snapshot</strong> &nbsp; · &nbsp; 68 B</summary>

[release/main.blood · L42](source/firmware/release/src/main.blood#L42) · 24 instructions

```
L42  fn snapshot() -> u32 needs { Chip } {
0740  36 41 00  entry a1, 32  | Stack 32 B

L43  Chip.write(TIMER+4,0x40000000)
0743  21 13 FF  l32r a2, 0x4038001c  | a2=0x60023000 @0390
0746  31 13 FF  l32r a3, 0x40380020  | a3=0x40000000 @0394
0749  C0 20 00  memw  | Memory barrier
074C  39 12     s32i.n a3, a2, 4  | u32[a2+4]=a3

L44  for i in 0..256u32 {
074E  32 A1 00  movi a3, 0x100  | a3=256
0751  0C 02     movi.n a2, 0  | a2=0
0753  37 B2 26  bgeu a2, a3, 0x40380409  | If a2>=a3 unsigned go 077D

L45  if Chip.read(TIMER+4) & 0x20000000 != 0 {
0756  41 0E FF  l32r a4, 0x4038001c  | a4=0x60023000 @0390
0759  C0 20 00  memw  | Memory barrier
075C  48 14     l32i.n a4, a4, 4  | a4=u32[a4+4]
075E  51 0E FF  l32r a5, 0x40380024  | a5=0x20000000 @0398
0761  50 44 10  and a4, a4, a5  | a4=a4&a5
0764  16 04 01  beqz a4, 0x40380404  | If a4==0 go 0778

L46  return Chip.read(TIMER+0x44) & 0x7fffffff
0767  21 0A FF  l32r a2, 0x4038001c  | a2=0x60023000 @0390
076A  C0 20 00  memw  | Memory barrier
076D  22 22 11  l32i a2, a2, 68  | a2=u32[a2+68]
0770  31 0B FF  l32r a3, 0x40380028  | a3=0x7FFFFFFF @039C
0773  30 22 10  and a2, a2, a3  | a2=a2&a3
0776  1D F0     retw.n  | Return

L44  for i in 0..256u32 {
0778  1B 22     addi.n a2, a2, 1  | a2=a2+1
077A  46 F5 FF  j 0x403803df  | Jump 0753

L49  0xffffffff
077D  7C F2     movi.n a2, -1  | a2=-1

L42  fn snapshot() -> u32 needs { Chip } {
077F  1D F0     retw.n  | Return

0781  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>0784–096F</code> &nbsp; <strong>cold_start</strong> &nbsp; · &nbsp; 492 B</summary>

[release/main.blood · L53](source/firmware/release/src/main.blood#L53) · 178 instructions

```
L53  fn cold_start() -> bool needs { Chip } {
0784  36 41 00  entry a1, 32  | Stack 32 B

L54  if !disconnect_irqs() { return false }
0787  E5 9F 00  call8 0x40380e10  | Call disconnect_irqs 1184
078A  56 3A 00  bnez a10, 0x4038041d  | If a10!=0 go 0791
078D  0C 02     movi.n a2, 0  | a2=0
078F  1D F0     retw.n  | Return

L56  let swd = Chip.read(0x600080b4)
0791  21 03 FF  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
0794  C0 20 00  memw  | Memory barrier
0797  22 22 2D  l32i a2, a2, 180  | a2=u32[a2+180]

L57  Chip.write(0x600080b8,0x8f1d312a)
079A  31 01 FF  l32r a3, 0x4038002c  | a3=0x60008000 @03A0
079D  41 01 FF  l32r a4, 0x40380030  | a4=0x8F1D312A @03A4
07A0  C0 20 00  memw  | Memory barrier
07A3  42 63 2E  s32i a4, a3, 184  | u32[a3+184]=a4

L58  Chip.write(0x600080b4,swd | 0x80000000)
07A6  31 FE FE  l32r a3, 0x4038002c  | a3=0x60008000 @03A0
07A9  41 FF FE  l32r a4, 0x40380034  | a4=0x80000000 @03A8
07AC  40 22 20  or a2, a2, a4  | a2=a2|a4
07AF  C0 20 00  memw  | Memory barrier
07B2  22 63 2D  s32i a2, a3, 180  | u32[a3+180]=a2

L59  Chip.write(0x600080b8,0)
07B5  21 FA FE  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
07B8  0C 03     movi.n a3, 0  | a3=0
07BA  C0 20 00  memw  | Memory barrier
07BD  32 62 2E  s32i a3, a2, 184  | u32[a2+184]=a3

L60  let rtc = end_watchdog(0x60008098,0x600080b0,0x7fffefff)
07C0  A1 FB FE  l32r a10, 0x40380038  | a10=0x60008098 @03AC
07C3  B1 FB FE  l32r a11, 0x4038003c  | a11=0x600080B0 @03B0
07C6  C1 FB FE  l32r a12, 0x40380040  | a12=0x7FFFEFFF @03B4
07C9  25 F4 FF  call8 0x40380398  | Call end_watchdog 070C
07CC  2D 0A     mov.n a2, a10  | a2=a10

L25  priv const CLK0:u32 = 0x600c0018
07CE  31 FA FE  l32r a3, 0x40380044  | a3=0x600C0000 @03B8
07D1  41 F9 FE  l32r a4, 0x40380044  | a4=0x600C0000 @03B8

L62  Chip.write(CLK0,Chip.read(CLK0) | 0x2000a000)
07D4  C0 20 00  memw  | Memory barrier
07D7  48 64     l32i.n a4, a4, 24  | a4=u32[a4+24]
07D9  51 F8 FE  l32r a5, 0x40380048  | a5=0x2000A000 @03BC
07DC  50 44 20  or a4, a4, a5  | a4=a4|a5
07DF  C0 20 00  memw  | Memory barrier
07E2  49 63     s32i.n a4, a3, 24  | u32[a3+24]=a4

L26  priv const RST0:u32 = 0x600c0020
07E4  31 F5 FE  l32r a3, 0x40380044  | a3=0x600C0000 @03B8
07E7  41 F4 FE  l32r a4, 0x40380044  | a4=0x600C0000 @03B8

L63  Chip.write(RST0,Chip.read(RST0) & 0xdfff5fff)
07EA  C0 20 00  memw  | Memory barrier
07ED  48 84     l32i.n a4, a4, 32  | a4=u32[a4+32]
07EF  51 F4 FE  l32r a5, 0x4038004c  | a5=0xDFFF5FFF @03C0
07F2  50 44 10  and a4, a4, a5  | a4=a4&a5
07F5  C0 20 00  memw  | Memory barrier
07F8  49 83     s32i.n a4, a3, 32  | u32[a3+32]=a4

L25  priv const CLK0:u32 = 0x600c0018
07FA  31 EF FE  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L64  if Chip.read(CLK0) & 0x2000a000 != 0x2000a000 || Chip.read(RST0) & 0x2000a000 != 0 { return false }
07FD  C0 20 00  memw  | Memory barrier
0800  38 63     l32i.n a3, a3, 24  | a3=u32[a3+24]
0802  41 EE FE  l32r a4, 0x40380048  | a4=0x2000A000 @03BC
0805  40 33 10  and a3, a3, a4  | a3=a3&a4
0808  41 ED FE  l32r a4, 0x40380048  | a4=0x2000A000 @03BC
080B  47 93 10  bne a3, a4, 0x403804ab  | If a3!=a4 go 081F

L26  priv const RST0:u32 = 0x600c0020
080E  31 EA FE  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L64  if Chip.read(CLK0) & 0x2000a000 != 0x2000a000 || Chip.read(RST0) & 0x2000a000 != 0 { return false }
0811  C0 20 00  memw  | Memory barrier
0814  38 83     l32i.n a3, a3, 32  | a3=u32[a3+32]
0816  41 E9 FE  l32r a4, 0x40380048  | a4=0x2000A000 @03BC
0819  40 33 10  and a3, a3, a4  | a3=a3&a4
081C  16 33 00  beqz a3, 0x403804af  | If a3==0 go 0823
081F  0C 02     movi.n a2, 0  | a2=0
0821  1D F0     retw.n  | Return

L65  let tg0 = end_watchdog(0x6001f048,0x6001f064,0x7fffbfff)
0823  A1 E8 FE  l32r a10, 0x40380050  | a10=0x6001F048 @03C4
0826  B1 E8 FE  l32r a11, 0x40380054  | a11=0x6001F064 @03C8
0829  C1 E8 FE  l32r a12, 0x40380058  | a12=0x7FFFBFFF @03CC
082C  E5 ED FF  call8 0x40380398  | Call end_watchdog 070C
082F  3D 0A     mov.n a3, a10  | a3=a10

L66  let tg1 = end_watchdog(0x60020048,0x60020064,0x7fffbfff)
0831  A1 E7 FE  l32r a10, 0x4038005c  | a10=0x60020048 @03D0
0834  B1 E8 FE  l32r a11, 0x40380060  | a11=0x60020064 @03D4
0837  C1 E5 FE  l32r a12, 0x40380058  | a12=0x7FFFBFFF @03CC
083A  25 ED FF  call8 0x40380398  | Call end_watchdog 070C

L67  if !rtc || !tg0 || !tg1 || Chip.read(0x600080b4) & 0x80000000 == 0 { return false }
083D  16 72 01  beqz a2, 0x403804e4  | If a2==0 go 0858
0840  16 43 01  beqz a3, 0x403804e4  | If a3==0 go 0858
0843  16 1A 01  beqz a10, 0x403804e4  | If a10==0 go 0858
0846  21 D6 FE  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
0849  C0 20 00  memw  | Memory barrier
084C  22 22 2D  l32i a2, a2, 180  | a2=u32[a2+180]
084F  31 D6 FE  l32r a3, 0x40380034  | a3=0x80000000 @03A8
0852  30 22 10  and a2, a2, a3  | a2=a2&a3
0855  56 32 00  bnez a2, 0x403804e8  | If a2!=0 go 085C
0858  0C 02     movi.n a2, 0  | a2=0
085A  1D F0     retw.n  | Return

L27  priv const CLK1:u32 = 0x600c001c
085C  21 D7 FE  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L69  if Chip.read(CLK1) & 0x400 == 0 { Chip.write(CLK1,Chip.read(CLK1) | 0x400) }
085F  C0 20 00  memw  | Memory barrier
0862  28 72     l32i.n a2, a2, 28  | a2=u32[a2+28]
0864  32 A4 00  movi a3, 0x400  | a3=1024
0867  30 22 10  and a2, a2, a3  | a2=a2&a3
086A  56 52 01  bnez a2, 0x4038050f  | If a2!=0 go 0883

L27  priv const CLK1:u32 = 0x600c001c
086D  21 D2 FE  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
0870  31 D2 FE  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L69  if Chip.read(CLK1) & 0x400 == 0 { Chip.write(CLK1,Chip.read(CLK1) | 0x400) }
0873  C0 20 00  memw  | Memory barrier
0876  38 73     l32i.n a3, a3, 28  | a3=u32[a3+28]
0878  42 A4 00  movi a4, 0x400  | a4=1024
087B  40 33 20  or a3, a3, a4  | a3=a3|a4
087E  C0 20 00  memw  | Memory barrier
0881  39 72     s32i.n a3, a2, 28  | u32[a2+28]=a3

L28  priv const RST1:u32 = 0x600c0024
0883  21 CD FE  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L70  if Chip.read(RST1) & 0x400 != 0 { Chip.write(RST1,Chip.read(RST1) & 0xfffffbff) }
0886  C0 20 00  memw  | Memory barrier
0889  28 92     l32i.n a2, a2, 36  | a2=u32[a2+36]
088B  32 A4 00  movi a3, 0x400  | a3=1024
088E  30 22 10  and a2, a2, a3  | a2=a2&a3
0891  16 52 01  beqz a2, 0x40380536  | If a2==0 go 08AA

L28  priv const RST1:u32 = 0x600c0024
0894  21 C9 FE  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
0897  31 C8 FE  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L70  if Chip.read(RST1) & 0x400 != 0 { Chip.write(RST1,Chip.read(RST1) & 0xfffffbff) }
089A  C0 20 00  memw  | Memory barrier
089D  38 93     l32i.n a3, a3, 36  | a3=u32[a3+36]
089F  42 AB FF  movi a4, 0xfffffbff  | a4=-1025 (0xfffffbff)
08A2  40 33 10  and a3, a3, a4  | a3=a3&a4
08A5  C0 20 00  memw  | Memory barrier
08A8  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L27  priv const CLK1:u32 = 0x600c001c
08AA  21 C3 FE  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L71  if Chip.read(CLK1) & 0x400 == 0 || Chip.read(RST1) & 0x400 != 0 { return false }
08AD  C0 20 00  memw  | Memory barrier
08B0  28 72     l32i.n a2, a2, 28  | a2=u32[a2+28]
08B2  32 A4 00  movi a3, 0x400  | a3=1024
08B5  30 22 10  and a2, a2, a3  | a2=a2&a3
08B8  16 02 01  beqz a2, 0x40380558  | If a2==0 go 08CC

L28  priv const RST1:u32 = 0x600c0024
08BB  21 BF FE  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L71  if Chip.read(CLK1) & 0x400 == 0 || Chip.read(RST1) & 0x400 != 0 { return false }
08BE  C0 20 00  memw  | Memory barrier
08C1  28 92     l32i.n a2, a2, 36  | a2=u32[a2+36]
08C3  32 A4 00  movi a3, 0x400  | a3=1024
08C6  30 22 10  and a2, a2, a3  | a2=a2&a3
08C9  16 32 00  beqz a2, 0x4038055c  | If a2==0 go 08D0
08CC  0C 02     movi.n a2, 0  | a2=0
08CE  1D F0     retw.n  | Return

L74  for attempt in 0..2u32 {
08D0  0C 24     movi.n a4, 2  | a4=2
08D2  0C 02     movi.n a2, 0  | a2=0
08D4  47 32 02  bltu a2, a4, 0x40380566  | If a2<a4 unsigned go 08DA
08D7  C6 23 00  j 0x403805f6  | Jump 096A

L75  if attempt == 1 {
08DA  0C 13     movi.n a3, 1  | a3=1
08DC  37 92 2B  bne a2, a3, 0x40380597  | If a2!=a3 go 090B

L26  priv const RST0:u32 = 0x600c0020
08DF  31 B6 FE  l32r a3, 0x40380044  | a3=0x600C0000 @03B8
08E2  51 B5 FE  l32r a5, 0x40380044  | a5=0x600C0000 @03B8

L76  Chip.write(RST0,Chip.read(RST0) | 0x20000000)
08E5  C0 20 00  memw  | Memory barrier
08E8  58 85     l32i.n a5, a5, 32  | a5=u32[a5+32]
08EA  61 AB FE  l32r a6, 0x40380024  | a6=0x20000000 @0398
08ED  60 55 20  or a5, a5, a6  | a5=a5|a6
08F0  C0 20 00  memw  | Memory barrier
08F3  59 83     s32i.n a5, a3, 32  | u32[a3+32]=a5

L26  priv const RST0:u32 = 0x600c0020
08F5  31 B0 FE  l32r a3, 0x40380044  | a3=0x600C0000 @03B8
08F8  51 B0 FE  l32r a5, 0x40380044  | a5=0x600C0000 @03B8

L77  Chip.write(RST0,Chip.read(RST0) & 0xdfffffff)
08FB  C0 20 00  memw  | Memory barrier
08FE  58 85     l32i.n a5, a5, 32  | a5=u32[a5+32]
0900  61 B6 FE  l32r a6, 0x40380064  | a6=0xDFFFFFFF @03D8
0903  60 55 10  and a5, a5, a6  | a5=a5&a6
0906  C0 20 00  memw  | Memory barrier
0909  59 83     s32i.n a5, a3, 32  | u32[a3+32]=a5

L24  priv const TIMER:u32 = 0x60023000
090B  31 A1 FE  l32r a3, 0x4038001c  | a3=0x60023000 @0390
090E  51 A0 FE  l32r a5, 0x4038001c  | a5=0x60023000 @0390

L79  Chip.write(TIMER,(Chip.read(TIMER) & 0xe7ffffff) | 0x40000001)
0911  C0 20 00  memw  | Memory barrier
0914  58 05     l32i.n a5, a5, 0  | a5=u32[a5]
0916  61 B1 FE  l32r a6, 0x40380068  | a6=0xE7FFFFFF @03DC
0919  60 55 10  and a5, a5, a6  | a5=a5&a6
091C  61 B1 FE  l32r a6, 0x4038006c  | a6=0x40000001 @03E0
091F  60 55 20  or a5, a5, a6  | a5=a5|a6
0922  C0 20 00  memw  | Memory barrier
0925  59 03     s32i.n a5, a3, 0  | u32[a3]=a5

L80  let a = snapshot()
0927  A5 E1 FF  call8 0x403803cc  | Call snapshot 0740
092A  3D 0A     mov.n a3, a10  | a3=a10

L81  if a == 0xffffffff { continue }
092C  7C F5     movi.n a5, -1  | a5=-1
092E  57 93 02  bne a3, a5, 0x403805c0  | If a3!=a5 go 0934
0931  06 0C 00  j 0x403805f1  | Jump 0965

L82  Chip.delay_us(256)
0934  A2 A1 00  movi a10, 0x100  | a10=256
0937  E5 95 00  call8 0x40380f20  | Call delay_us 1294

L83  let b = snapshot()
093A  65 E0 FF  call8 0x403803cc  | Call snapshot 0740
093D  5D 0A     mov.n a5, a10  | a5=a10

L84  if b == 0xffffffff { continue }
093F  7C F6     movi.n a6, -1  | a6=-1
0941  67 95 02  bne a5, a6, 0x403805d3  | If a5!=a6 go 0947
0944  46 07 00  j 0x403805f1  | Jump 0965

L85  let ticks = (b+0x80000000-a) & 0x7fffffff
0947  61 98 FE  l32r a6, 0x40380034  | a6=0x80000000 @03A8
094A  6A 55     add.n a5, a5, a6  | a5=a5+a6
094C  30 35 C0  sub a3, a5, a3  | a3=a5-a3
094F  51 93 FE  l32r a5, 0x40380028  | a5=0x7FFFFFFF @039C
0952  50 33 10  and a3, a3, a5  | a3=a3&a5

L86  if ticks >= 3584 && ticks <= 4864 { return true }
0955  51 A3 FE  l32r a5, 0x40380070  | a5=0xE00 @03E4
0958  57 33 09  bltu a3, a5, 0x403805f1  | If a3<a5 unsigned go 0965
095B  51 A3 FE  l32r a5, 0x40380074  | a5=0x1300 @03E8
095E  37 35 03  bltu a5, a3, 0x403805f1  | If a5<a3 unsigned go 0965
0961  0C 12     movi.n a2, 1  | a2=1
0963  1D F0     retw.n  | Return

L74  for attempt in 0..2u32 {
0965  1B 22     addi.n a2, a2, 1  | a2=a2+1
0967  46 DA FF  j 0x40380560  | Jump 08D4

L88  false
096A  0C 02     movi.n a2, 0  | a2=0

L53  fn cold_start() -> bool needs { Chip } {
096C  1D F0     retw.n  | Return

096E  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>0970–0A03</code> &nbsp; <strong>setup_io</strong> &nbsp; · &nbsp; 148 B</summary>

[release/main.blood · L102](source/firmware/release/src/main.blood#L102) · 57 instructions

```
L102  fn setup_io() needs { Chip } {
0970  36 41 00  entry a1, 32  | Stack 32 B

L104  Chip.write(0x60004028,9)
0973  21 9E FE  l32r a2, 0x40380078  | a2=0x60004000 @03EC
0976  0C 93     movi.n a3, 9  | a3=9
0978  C0 20 00  memw  | Memory barrier
097B  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L105  Chip.write(0x60009004,0x1b00)
097D  21 9C FE  l32r a2, 0x4038007c  | a2=0x60009000 @03F0
0980  31 9D FE  l32r a3, 0x40380080  | a3=0x1B00 @03F4
0983  C0 20 00  memw  | Memory barrier
0986  39 12     s32i.n a3, a2, 4  | u32[a2+4]=a3

L106  Chip.write(0x60009010,0x1a00)
0988  21 9A FE  l32r a2, 0x4038007c  | a2=0x60009000 @03F0
098B  31 9B FE  l32r a3, 0x40380084  | a3=0x1A00 @03F8
098E  C0 20 00  memw  | Memory barrier
0991  39 42     s32i.n a3, a2, 16  | u32[a2+16]=a3

L108  Chip.write(0x6000400c,4)
0993  21 96 FE  l32r a2, 0x40380078  | a2=0x60004000 @03EC
0996  0C 43     movi.n a3, 4  | a3=4
0998  C0 20 00  memw  | Memory barrier
099B  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L109  Chip.write(0x60004018,0x4000)
099D  21 93 FE  l32r a2, 0x40380078  | a2=0x60004000 @03EC
09A0  31 97 FE  l32r a3, 0x40380088  | a3=0x4000 @03FC
09A3  C0 20 00  memw  | Memory barrier
09A6  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L110  for i in 0..2u32 {
09A8  0C 24     movi.n a4, 2  | a4=2
09AA  0C 02     movi.n a2, 0  | a2=0
09AC  47 B2 3D  bgeu a2, a4, 0x40380679  | If a2>=a4 unsigned go 09ED

L111  let pin = if i == 0 { 2u32 } else { 46u32 }
09AF  56 42 00  bnez a2, 0x40380643  | If a2!=0 go 09B7
09B2  0C 23     movi.n a3, 2  | a3=2
09B4  46 00 00  j 0x40380645  | Jump 09B9
09B7  2C E3     movi.n a3, 46  | a3=46

L112  Chip.write(0x60004074+pin*4,0)
09B9  51 91 FE  l32r a5, 0x4038008c  | a5=0x60004074 @0400
09BC  E0 63 11  slli a6, a3, 2  | a6=a3<<2
09BF  6A 55     add.n a5, a5, a6  | a5=a5+a6
09C1  0C 06     movi.n a6, 0  | a6=0
09C3  C0 20 00  memw  | Memory barrier
09C6  69 05     s32i.n a6, a5, 0  | u32[a5]=a6

L113  Chip.write(0x60004554+pin*4,0x500)
09C8  51 8F FE  l32r a5, 0x40380090  | a5=0x60004554 @0404
09CB  E0 63 11  slli a6, a3, 2  | a6=a3<<2
09CE  6A 55     add.n a5, a5, a6  | a5=a5+a6
09D0  62 A5 00  movi a6, 0x500  | a6=1280
09D3  C0 20 00  memw  | Memory barrier
09D6  69 05     s32i.n a6, a5, 0  | u32[a5]=a6

L114  Chip.write(0x60009004+pin*4,0x1800)
09D8  51 8C FE  l32r a5, 0x40380094  | a5=0x60009004 @0408
09DB  E0 33 11  slli a3, a3, 2  | a3=a3<<2
09DE  3A 35     add.n a3, a5, a3  | a3=a5+a3
09E0  51 8B FE  l32r a5, 0x40380098  | a5=0x1800 @040C
09E3  C0 20 00  memw  | Memory barrier
09E6  59 03     s32i.n a5, a3, 0  | u32[a3]=a5

L110  for i in 0..2u32 {
09E8  1B 22     addi.n a2, a2, 1  | a2=a2+1
09EA  86 EF FF  j 0x40380638  | Jump 09AC

L116  Chip.write(0x60004024,4)
09ED  21 7F FE  l32r a2, 0x40380078  | a2=0x60004000 @03EC
09F0  0C 43     movi.n a3, 4  | a3=4
09F2  C0 20 00  memw  | Memory barrier
09F5  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L117  Chip.write(0x60004030,0x4000)
09F7  21 7D FE  l32r a2, 0x40380078  | a2=0x60004000 @03EC
09FA  31 80 FE  l32r a3, 0x40380088  | a3=0x4000 @03FC
09FD  C0 20 00  memw  | Memory barrier
0A00  39 C2     s32i.n a3, a2, 48  | u32[a2+48]=a3

L102  fn setup_io() needs { Chip } {
0A02  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>0A04–0A27</code> &nbsp; <strong>poll</strong> &nbsp; · &nbsp; 36 B</summary>

[release/main.blood · L121](source/firmware/release/src/main.blood#L121) · 14 instructions

```
L121  fn poll() needs { Chip } {
0A04  36 41 00  entry a1, 32  | Stack 32 B

L95  priv const STATE:u32 = 0x3fcb0000
0A07  21 5C FE  l32r a2, 0x40380004  | a2=0x3FCB0000 @0378

L122  Chip.sample(STATE,Chip.now(),Chip.keys().to_u64(),LIVE)
0A0A  E5 7E 00  call8 0x40380e84  | Call now_us 11F8
0A0D  3D 0A     mov.n a3, a10  | a3=a10
0A0F  4D 0B     mov.n a4, a11  | a4=a11
0A11  25 7C 00  call8 0x40380e60  | Call buttons 11D4
0A14  0C 0E     movi.n a14, 0  | a14=0

L96  priv const LIVE:u32 = 0x3fcb0100
0A16  F1 7E FE  l32r a15, 0x4038009c  | a15=0x3FCB0100 @0410

L122  Chip.sample(STATE,Chip.now(),Chip.keys().to_u64(),LIVE)
0A19  BD 03     mov.n a11, a3  | a11=a3
0A1B  CD 04     mov.n a12, a4  | a12=a4
0A1D  DD 0A     mov.n a13, a10  | a13=a10
0A1F  AD 02     mov.n a10, a2  | a10=a2
0A21  A5 AF 00  call8 0x403811a8  | Call step 151C

L121  fn poll() needs { Chip } {
0A24  1D F0     retw.n  | Return

0A26  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>0A28–0A5F</code> &nbsp; <strong>band</strong> &nbsp; · &nbsp; 56 B</summary>

[release/main.blood · L128](source/firmware/release/src/main.blood#L128) · 18 instructions

```
L128  fn band(x:u32,y:u32,w:u32,h:u32) needs { Chip } {
0A28  36 41 00  entry a1, 32  | Stack 32 B

L98  priv const RECT:u32 = 0x3fcb0140
0A2B  61 53 FE  l32r a6, 0x40380004  | a6=0x3FCB0000 @0378

L129  Chip.write(RECT,x)
0A2E  C0 20 00  memw  | Memory barrier
0A31  22 66 50  s32i a2, a6, 0x140  | u32[a6+0x140]=a2

L130  Chip.write(RECT+4,y)
0A34  21 51 FE  l32r a2, 0x40380004  | a2=0x3FCB0000 @0378
0A37  C0 20 00  memw  | Memory barrier
0A3A  32 62 51  s32i a3, a2, 0x144  | u32[a2+0x144]=a3

L131  Chip.write(RECT+8,w)
0A3D  21 4E FE  l32r a2, 0x40380004  | a2=0x3FCB0000 @0378
0A40  C0 20 00  memw  | Memory barrier
0A43  42 62 52  s32i a4, a2, 0x148  | u32[a2+0x148]=a4

L132  Chip.write(RECT+12,h)
0A46  21 4C FE  l32r a2, 0x40380004  | a2=0x3FCB0000 @0378
0A49  C0 20 00  memw  | Memory barrier
0A4C  52 62 53  s32i a5, a2, 0x14c  | u32[a2+0x14c]=a5

L94  priv const TILE:u32 = 0x3fcac000
0A4F  A1 71 FE  l32r a10, 0x403800a0  | a10=0x3FCAC000 @0414

L133  let _ = Chip.send(TILE,7456,RECT)
0A52  B1 71 FE  l32r a11, 0x403800a4  | a11=0x1D20 @0418

L98  priv const RECT:u32 = 0x3fcb0140
0A55  C1 71 FE  l32r a12, 0x403800a8  | a12=0x3FCB0140 @041C

L133  let _ = Chip.send(TILE,7456,RECT)
0A58  A5 34 01  call8 0x40381a30  | Call panel_band 1DA4

L128  fn band(x:u32,y:u32,w:u32,h:u32) needs { Chip } {
0A5B  1D F0     retw.n  | Return

0A5D  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>0A60–0B33</code> &nbsp; <strong>draw</strong> &nbsp; · &nbsp; 212 B</summary>

[release/main.blood · L137](source/firmware/release/src/main.blood#L137) · 81 instructions

```
L137  fn draw(pct:i32,mode:u32) needs { Chip } {
0A60  36 41 00  entry a1, 32  | Stack 32 B
0A63  5D 02     mov.n a5, a2  | a5=a2

L138  let mask = if mode == 2 { 0x3fffffffu32 } else if mode == 1 { 0x1fffff0u32 } else { Chip.dirty(FRAME,LIVE) }
0A65  0C 22     movi.n a2, 2  | a2=2
0A67  27 93 05  bne a3, a2, 0x403806fc  | If a3!=a2 go 0A70
0A6A  61 6D FE  l32r a6, 0x403800ac  | a6=0x3FFFFFFF @0420
0A6D  46 05 00  j 0x40380712  | Jump 0A86
0A70  0C 12     movi.n a2, 1  | a2=1
0A72  27 93 05  bne a3, a2, 0x40380707  | If a3!=a2 go 0A7B
0A75  61 6B FE  l32r a6, 0x403800b0  | a6=0x1FFFFF0 @0424
0A78  86 02 00  j 0x40380712  | Jump 0A86

L97  priv const FRAME:u32 = 0x3fcb0120
0A7B  A1 6B FE  l32r a10, 0x403800b4  | a10=0x3FCB0120 @0428

L96  priv const LIVE:u32 = 0x3fcb0100
0A7E  B1 64 FE  l32r a11, 0x4038009c  | a11=0x3FCB0100 @0410

L138  let mask = if mode == 2 { 0x3fffffffu32 } else if mode == 1 { 0x1fffff0u32 } else { Chip.dirty(FRAME,LIVE) }
0A81  65 DE 00  call8 0x403814f4  | Call dirty_tiles 1868
0A84  6D 0A     mov.n a6, a10  | a6=a10

L139  for i in 0..6u32 { Chip.write(FRAME+i*4,Chip.read(LIVE+i*4)) }
0A86  0C 64     movi.n a4, 6  | a4=6
0A88  0C 02     movi.n a2, 0  | a2=0
0A8A  47 B2 1E  bgeu a2, a4, 0x40380738  | If a2>=a4 unsigned go 0AAC

L97  priv const FRAME:u32 = 0x3fcb0120
0A8D  71 66 FE  l32r a7, 0x403800b4  | a7=0x3FCB0120 @0428

L139  for i in 0..6u32 { Chip.write(FRAME+i*4,Chip.read(LIVE+i*4)) }
0A90  E0 A2 11  slli a10, a2, 2  | a10=a2<<2
0A93  AA 77     add.n a7, a7, a10  | a7=a7+a10

L96  priv const LIVE:u32 = 0x3fcb0100
0A95  A1 5E FE  l32r a10, 0x4038009c  | a10=0x3FCB0100 @0410

L139  for i in 0..6u32 { Chip.write(FRAME+i*4,Chip.read(LIVE+i*4)) }
0A98  E0 B2 11  slli a11, a2, 2  | a11=a2<<2
0A9B  BA AA     add.n a10, a10, a11  | a10=a10+a11
0A9D  C0 20 00  memw  | Memory barrier
0AA0  A8 0A     l32i.n a10, a10, 0  | a10=u32[a10]
0AA2  C0 20 00  memw  | Memory barrier
0AA5  A9 07     s32i.n a10, a7, 0  | u32[a7]=a10
0AA7  1B 22     addi.n a2, a2, 1  | a2=a2+1
0AA9  46 F7 FF  j 0x40380716  | Jump 0A8A

L140  for tile in 0..30u32 {
0AAC  1C E7     movi.n a7, 30  | a7=30
0AAE  0C 02     movi.n a2, 0  | a2=0
0AB0  77 B2 7B  bgeu a2, a7, 0x403807bb  | If a2>=a7 unsigned go 0B2F

L141  if mask & (1u32 << tile) == 0 { continue }
0AB3  0C 14     movi.n a4, 1  | a4=1
0AB5  00 12 40  ssl a2  | Set left shift to a2&31
0AB8  00 44 A1  sll a4, a4  | a4=a4<<shift
0ABB  40 46 10  and a4, a6, a4  | a4=a6&a4
0ABE  56 24 00  bnez a4, 0x40380750  | If a4!=0 go 0AC4
0AC1  46 19 00  j 0x403807b6  | Jump 0B2A

L142  let y = tile*16
0AC4  C0 42 11  slli a4, a2, 4  | a4=a2<<4

L143  Chip.write(ROWS+2048,tile)
0AC7  A1 59 FE  l32r a10, 0x403800b8  | a10=0x3FCB1800 @042C
0ACA  C0 20 00  memw  | Memory barrier
0ACD  29 0A     s32i.n a2, a10, 0  | u32[a10]=a2

L99  priv const ROWS:u32 = 0x3fcb1000
0ACF  A1 58 FE  l32r a10, 0x403800bc  | a10=0x3FCB1000 @0430

L94  priv const TILE:u32 = 0x3fcac000
0AD2  B1 50 FE  l32r a11, 0x403800a0  | a11=0x3FCAC000 @0414

L93  priv const FONTS:u32 = 0x3fca0000
0AD5  C1 29 FE  l32r a12, 0x40380008  | a12=0x3FCA0000 @037C

L97  priv const FRAME:u32 = 0x3fcb0120
0AD8  D1 54 FE  l32r a13, 0x403800b4  | a13=0x3FCB0120 @0428

L144  Chip.paint(ROWS,TILE,FONTS,FRAME,pct)
0ADB  ED 05     mov.n a14, a5  | a14=a5
0ADD  25 0C 01  call8 0x4038182c  | Call paint_window 1BA0

L145  if mode == 2 {
0AE0  0C 2A     movi.n a10, 2  | a10=2
0AE2  A7 93 18  bne a3, a10, 0x4038078a  | If a3!=a10 go 0AFE

L146  band(0,y,466,if tile < 29 {16} else {2})
0AE5  0C 0A     movi.n a10, 0  | a10=0
0AE7  C2 A1 D2  movi a12, 0x1d2  | a12=466
0AEA  1C DB     movi.n a11, 29  | a11=29
0AEC  B7 B2 04  bgeu a2, a11, 0x40380780  | If a2>=a11 unsigned go 0AF4
0AEF  1C 0D     movi.n a13, 16  | a13=16
0AF1  46 00 00  j 0x40380782  | Jump 0AF6
0AF4  0C 2D     movi.n a13, 2  | a13=2
0AF6  BD 04     mov.n a11, a4  | a11=a4
0AF8  E5 F2 FF  call8 0x403806b4  | Call band 0A28

L145  if mode == 2 {
0AFB  06 0A 00  j 0x403807b3  | Jump 0B27

L148  band(182,y,102,16)
0AFE  A2 A0 B6  movi a10, 182  | a10=182
0B01  C2 A0 66  movi a12, 102  | a12=102
0B04  1C 0D     movi.n a13, 16  | a13=16
0B06  BD 04     mov.n a11, a4  | a11=a4
0B08  E5 F1 FF  call8 0x403806b4  | Call band 0A28

L149  if mode == 1 {
0B0B  0C 1A     movi.n a10, 1  | a10=1
0B0D  A7 93 16  bne a3, a10, 0x403807b3  | If a3!=a10 go 0B27

L150  band(88,y,74,16)
0B10  5C 8A     movi.n a10, 88  | a10=88
0B12  4C AC     movi.n a12, 74  | a12=74
0B14  1C 0D     movi.n a13, 16  | a13=16
0B16  BD 04     mov.n a11, a4  | a11=a4
0B18  E5 F0 FF  call8 0x403806b4  | Call band 0A28

L151  band(338,y,32,16)
0B1B  A2 A1 52  movi a10, 0x152  | a10=338
0B1E  2C 0C     movi.n a12, 32  | a12=32
0B20  1C 0D     movi.n a13, 16  | a13=16
0B22  BD 04     mov.n a11, a4  | a11=a4
0B24  25 F0 FF  call8 0x403806b4  | Call band 0A28

L154  poll()
0B27  E5 ED FF  call8 0x40380690  | Call poll 0A04

L140  for tile in 0..30u32 {
0B2A  1B 22     addi.n a2, a2, 1  | a2=a2+1
0B2C  06 E0 FF  j 0x4038073c  | Jump 0AB0

L137  fn draw(pct:i32,mode:u32) needs { Chip } {
0B2F  1D F0     retw.n  | Return

0B31  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>0B34–0B67</code> &nbsp; <strong>rtc_inputs</strong> &nbsp; · &nbsp; 52 B</summary>

[release/main.blood · L224](source/firmware/release/src/main.blood#L224) · 18 instructions

```
L224  pub fn rtc_inputs() -> u32 needs { Chip } {
0B34  36 41 00  entry a1, 32  | Stack 32 B

L225  let g = Chip.read(RTC_GPIO+0x3c)
0B37  21 2D FE  l32r a2, 0x40380078  | a2=0x60004000 @03EC
0B3A  C0 20 00  memw  | Memory barrier
0B3D  28 F2     l32i.n a2, a2, 60  | a2=u32[a2+60]

L226  ((g >> 3) & 1) | (((g ^ 1) & 1) << 1) | (Chip.read(0x60038004) & 4)
0B3F  20 33 41  srli a3, a2, 3  | a3=a2>>3
0B42  30 30 04  extui a3, a3, 0, 1  | a3=a3 bit 0
0B45  0C 14     movi.n a4, 1  | a4=1
0B47  40 22 30  xor a2, a2, a4  | a2=a2^a4
0B4A  20 20 04  extui a2, a2, 0, 1  | a2=a2 bit 0
0B4D  F0 22 11  slli a2, a2, 1  | a2=a2<<1
0B50  20 23 20  or a2, a3, a2  | a2=a3|a2
0B53  31 38 FE  l32r a3, 0x403800c0  | a3=0x60038000 @0434
0B56  C0 20 00  memw  | Memory barrier
0B59  38 13     l32i.n a3, a3, 4  | a3=u32[a3+4]
0B5B  0C 44     movi.n a4, 4  | a4=4
0B5D  40 33 10  and a3, a3, a4  | a3=a3&a4
0B60  30 22 20  or a2, a2, a3  | a2=a2|a3

L224  pub fn rtc_inputs() -> u32 needs { Chip } {
0B63  1D F0     retw.n  | Return

0B65  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>0B68–0BB3</code> &nbsp; <strong>rtc_ticks</strong> &nbsp; · &nbsp; 76 B</summary>

[release/main.blood · L232](source/firmware/release/src/main.blood#L232) · 29 instructions

```
L232  fn rtc_ticks() -> u64 needs { Chip } {
0B68  36 41 00  entry a1, 32  | Stack 32 B

L233  let select = Chip.read(RTC_BASE+0x0c) & 0x38000000
0B6B  21 0D FE  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
0B6E  C0 20 00  memw  | Memory barrier
0B71  28 32     l32i.n a2, a2, 12  | a2=u32[a2+12]
0B73  31 31 FE  l32r a3, 0x403800c4  | a3=0x38000000 @0438
0B76  30 32 10  and a3, a2, a3  | a3=a2&a3

L234  for i in 0..10u32 {
0B79  0C A4     movi.n a4, 10  | a4=10
0B7B  0C 02     movi.n a2, 0  | a2=0
0B7D  47 B2 17  bgeu a2, a4, 0x40380824  | If a2>=a4 unsigned go 0B98

L235  Chip.write(RTC_BASE+0x0c,select | 0x80000000)
0B80  51 08 FE  l32r a5, 0x4038002c  | a5=0x60008000 @03A0
0B83  61 09 FE  l32r a6, 0x40380034  | a6=0x80000000 @03A8
0B86  60 63 20  or a6, a3, a6  | a6=a3|a6
0B89  C0 20 00  memw  | Memory barrier
0B8C  69 35     s32i.n a6, a5, 12  | u32[a5+12]=a6

L236  Chip.delay_us(1)
0B8E  0C 1A     movi.n a10, 1  | a10=1
0B90  25 70 00  call8 0x40380f20  | Call delay_us 1294

L234  for i in 0..10u32 {
0B93  1B 22     addi.n a2, a2, 1  | a2=a2+1
0B95  06 F9 FF  j 0x40380809  | Jump 0B7D

L238  let high = Chip.read(RTC_BASE+0x14) & 65535
0B98  21 02 FE  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
0B9B  C0 20 00  memw  | Memory barrier
0B9E  28 52     l32i.n a2, a2, 20  | a2=u32[a2+20]
0BA0  20 20 F4  extui a2, a2, 0, 16  | a2=a2 bits 0..15

L239  (high.to_u64()<<32) | Chip.read(RTC_BASE+0x10).to_u64()
0BA3  31 FF FD  l32r a3, 0x4038002c  | a3=0x60008000 @03A0
0BA6  C0 20 00  memw  | Memory barrier
0BA9  38 43     l32i.n a3, a3, 16  | a3=u32[a3+16]

L232  fn rtc_ticks() -> u64 needs { Chip } {
0BAB  8D 03     mov.n a8, a3  | a8=a3
0BAD  3D 02     mov.n a3, a2  | a3=a2
0BAF  2D 08     mov.n a2, a8  | a2=a8
0BB1  1D F0     retw.n  | Return

0BB3  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>0BB4–0D77</code> &nbsp; <strong>rtc_request</strong> &nbsp; · &nbsp; 452 B</summary>

[release/main.blood · L246](source/firmware/release/src/main.blood#L246) · 176 instructions

```
L246  fn rtc_request(ticks:u32) -> u32 needs { Chip } {
0BB4  36 41 00  entry a1, 32  | Stack 32 B
0BB7  5D 02     mov.n a5, a2  | a5=a2

L247  let check = rtc_ticks()
0BB9  E5 FA FF  call8 0x403807f4  | Call rtc_ticks 0B68
0BBC  4D 0A     mov.n a4, a10  | a4=a10
0BBE  6D 0B     mov.n a6, a11  | a6=a11

L248  Chip.delay_us(128)
0BC0  A2 A0 80  movi a10, 128  | a10=128
0BC3  25 6D 00  call8 0x40380f20  | Call delay_us 1294

L249  let start = rtc_ticks()
0BC6  25 FA FF  call8 0x403807f4  | Call rtc_ticks 0B68
0BC9  3D 0A     mov.n a3, a10  | a3=a10
0BCB  2D 0B     mov.n a2, a11  | a2=a11

L250  if start < check+8 || start > check+40 { return 64 }
0BCD  8B 74     addi.n a7, a4, 8  | a7=a4+8
0BCF  0C 0A     movi.n a10, 0  | a10=0
0BD1  47 B7 01  bgeu a7, a4, 0x40380862  | If a7>=a4 unsigned go 0BD6
0BD4  0C 1A     movi.n a10, 1  | a10=1
0BD6  BD 06     mov.n a11, a6  | a11=a6
0BD8  AA AB     add.n a10, a11, a10  | a10=a11+a10
0BDA  77 33 04  bltu a3, a7, 0x4038086e  | If a3<a7 unsigned go 0BE2
0BDD  0C 07     movi.n a7, 0  | a7=0
0BDF  46 00 00  j 0x40380870  | Jump 0BE4
0BE2  0C 17     movi.n a7, 1  | a7=1
0BE4  0C 0B     movi.n a11, 0  | a11=0
0BE6  A7 92 01  bne a2, a10, 0x40380877  | If a2!=a10 go 0BEB
0BE9  0C 1B     movi.n a11, 1  | a11=1
0BEB  A7 32 04  bltu a2, a10, 0x4038087f  | If a2<a10 unsigned go 0BF3
0BEE  0C 0A     movi.n a10, 0  | a10=0
0BF0  46 00 00  j 0x40380881  | Jump 0BF5
0BF3  0C 1A     movi.n a10, 1  | a10=1
0BF5  70 7B 10  and a7, a11, a7  | a7=a11&a7
0BF8  70 7A 20  or a7, a10, a7  | a7=a10|a7
0BFB  56 F7 02  bnez a7, 0x403808ba  | If a7!=0 go 0C2E
0BFE  72 C4 28  addi a7, a4, 40  | a7=a4+40
0C01  47 37 04  bltu a7, a4, 0x40380895  | If a7<a4 unsigned go 0C09
0C04  0C 04     movi.n a4, 0  | a4=0
0C06  46 00 00  j 0x40380897  | Jump 0C0B
0C09  0C 14     movi.n a4, 1  | a4=1
0C0B  4A 46     add.n a4, a6, a4  | a4=a6+a4
0C0D  0C 06     movi.n a6, 0  | a6=0
0C0F  37 B7 01  bgeu a7, a3, 0x403808a0  | If a7>=a3 unsigned go 0C14
0C12  0C 16     movi.n a6, 1  | a6=1
0C14  0C 07     movi.n a7, 0  | a7=0
0C16  27 94 01  bne a4, a2, 0x403808a7  | If a4!=a2 go 0C1B
0C19  0C 17     movi.n a7, 1  | a7=1
0C1B  27 34 04  bltu a4, a2, 0x403808af  | If a4<a2 unsigned go 0C23
0C1E  0C 04     movi.n a4, 0  | a4=0
0C20  46 00 00  j 0x403808b1  | Jump 0C25
0C23  0C 14     movi.n a4, 1  | a4=1
0C25  60 67 10  and a6, a7, a6  | a6=a7&a6
0C28  60 44 20  or a4, a4, a6  | a4=a4|a6
0C2B  16 34 00  beqz a4, 0x403808be  | If a4==0 go 0C32
0C2E  4C 02     movi.n a2, 64  | a2=64
0C30  1D F0     retw.n  | Return

L251  let target = start+ticks.to_u64()
0C32  4D 05     mov.n a4, a5  | a4=a5
0C34  4A 43     add.n a4, a3, a4  | a4=a3+a4
0C36  0C 06     movi.n a6, 0  | a6=0
0C38  37 B4 01  bgeu a4, a3, 0x403808c9  | If a4>=a3 unsigned go 0C3D
0C3B  0C 16     movi.n a6, 1  | a6=1
0C3D  7D 02     mov.n a7, a2  | a7=a2
0C3F  6A 77     add.n a7, a7, a6  | a7=a7+a6
0C41  6D 04     mov.n a6, a4  | a6=a4
0C43  4D 07     mov.n a4, a7  | a4=a7

L252  if target >= 0x1000000000000u64 { return 64 }
0C45  0C 0A     movi.n a10, 0  | a10=0
0C47  71 FD FD  l32r a7, 0x403800c8  | a7=0x10000 @043C
0C4A  A7 B6 04  bgeu a6, a10, 0x403808de  | If a6>=a10 unsigned go 0C52
0C4D  0C 0A     movi.n a10, 0  | a10=0
0C4F  46 00 00  j 0x403808e0  | Jump 0C54
0C52  0C 1A     movi.n a10, 1  | a10=1
0C54  0C 0B     movi.n a11, 0  | a11=0
0C56  77 94 01  bne a4, a7, 0x403808e7  | If a4!=a7 go 0C5B
0C59  0C 1B     movi.n a11, 1  | a11=1
0C5B  47 37 04  bltu a7, a4, 0x403808ef  | If a7<a4 unsigned go 0C63
0C5E  0C 07     movi.n a7, 0  | a7=0
0C60  46 00 00  j 0x403808f1  | Jump 0C65
0C63  0C 17     movi.n a7, 1  | a7=1
0C65  A0 AB 10  and a10, a11, a10  | a10=a11&a10
0C68  A0 77 20  or a7, a7, a10  | a7=a7|a10
0C6B  16 37 00  beqz a7, 0x403808fe  | If a7==0 go 0C72
0C6E  4C 02     movi.n a2, 64  | a2=64
0C70  1D F0     retw.n  | Return

L253  Chip.write(RTC_BASE+0x4c,0x403) // W1C only wake, reject and main timer
0C72  71 CB FD  l32r a7, 0x4038002c  | a7=0x60008000 @03A0
0C75  A2 A4 03  movi a10, 0x403  | a10=1027
0C78  C0 20 00  memw  | Memory barrier
0C7B  A2 67 13  s32i a10, a7, 76  | u32[a7+76]=a10

L254  Chip.write(RTC_BASE+4,(target & 0xffffffffu64).to_u32())
0C7E  71 C8 FD  l32r a7, 0x4038002c  | a7=0x60008000 @03A0
0C81  7C FA     movi.n a10, -1  | a10=-1
0C83  A0 66 10  and a6, a6, a10  | a6=a6&a10
0C86  C0 20 00  memw  | Memory barrier
0C89  69 17     s32i.n a6, a7, 4  | u32[a7+4]=a6

L255  Chip.write(RTC_BASE+8,(target >> 32).to_u32() | 0x10000)
0C8B  61 C5 FD  l32r a6, 0x4038002c  | a6=0x60008000 @03A0
0C8E  71 EB FD  l32r a7, 0x403800c8  | a7=0x10000 @043C
0C91  70 44 20  or a4, a4, a7  | a4=a4|a7
0C94  C0 20 00  memw  | Memory barrier
0C97  49 26     s32i.n a4, a6, 8  | u32[a6+8]=a4

L256  let event = rtc_inputs()
0C99  A5 E9 FF  call8 0x403807c0  | Call rtc_inputs 0B34
0C9C  4D 0A     mov.n a4, a10  | a4=a10

L257  if event != 0 || Chip.read(RTC_BASE+0x44) & 0x403 != 0 { return 64 | event }
0C9E  56 14 01  bnez a4, 0x4038093f  | If a4!=0 go 0CB3
0CA1  61 BF FD  l32r a6, 0x4038002c  | a6=0x60008000 @03A0
0CA4  C0 20 00  memw  | Memory barrier
0CA7  62 26 11  l32i a6, a6, 68  | a6=u32[a6+68]
0CAA  72 A4 03  movi a7, 0x403  | a7=1027
0CAD  70 66 10  and a6, a6, a7  | a6=a6&a7
0CB0  16 66 00  beqz a6, 0x40380946  | If a6==0 go 0CBA
0CB3  4C 02     movi.n a2, 64  | a2=64
0CB5  40 22 20  or a2, a2, a4  | a2=a2|a4
0CB8  1D F0     retw.n  | Return

L258  let bridge = Chip.read(RTC_BASE+0x18) & 0x400000
0CBA  41 B9 FD  l32r a4, 0x4038002c  | a4=0x60008000 @03A0
0CBD  C0 20 00  memw  | Memory barrier
0CC0  48 64     l32i.n a4, a4, 24  | a4=u32[a4+24]
0CC2  61 DF FD  l32r a6, 0x403800cc  | a6=0x400000 @0440
0CC5  60 64 10  and a6, a4, a6  | a6=a4&a6

L259  Chip.write(RTC_BASE+0x18,bridge | 0x80000000)
0CC8  41 B6 FD  l32r a4, 0x4038002c  | a4=0x60008000 @03A0
0CCB  71 B7 FD  l32r a7, 0x40380034  | a7=0x80000000 @03A8
0CCE  70 76 20  or a7, a6, a7  | a7=a6|a7
0CD1  C0 20 00  memw  | Memory barrier
0CD4  79 64     s32i.n a7, a4, 24  | u32[a4+24]=a7

L262  for i in 0..32768u32 {
0CD6  A1 DB FD  l32r a10, 0x403800d0  | a10=0x8000 @0444
0CD9  0C 04     movi.n a4, 0  | a4=0
0CDB  A7 34 02  bltu a4, a10, 0x4038096d  | If a4<a10 unsigned go 0CE1
0CDE  C6 21 00  j 0x403809f5  | Jump 0D69

L263  let raw = Chip.read(RTC_BASE+0x44)
0CE1  71 AF FD  l32r a7, 0x4038002c  | a7=0x60008000 @03A0
0CE4  C0 20 00  memw  | Memory barrier
0CE7  72 27 11  l32i a7, a7, 68  | a7=u32[a7+68]

L264  if raw & 2 != 0 { return 32 }
0CEA  0C 2B     movi.n a11, 2  | a11=2
0CEC  B0 B7 10  and a11, a7, a11  | a11=a7&a11
0CEF  16 3B 00  beqz a11, 0x40380982  | If a11==0 go 0CF6
0CF2  2C 02     movi.n a2, 32  | a2=32
0CF4  1D F0     retw.n  | Return

L265  if raw & 1 != 0 {
0CF6  70 70 04  extui a7, a7, 0, 1  | a7=a7 bit 0
0CF9  16 77 06  beqz a7, 0x403809f0  | If a7==0 go 0D64

L266  let cause = Chip.read(RTC_BASE+0x130)
0CFC  41 A9 FD  l32r a4, 0x4038002c  | a4=0x60008000 @03A0
0CFF  C0 20 00  memw  | Memory barrier
0D02  82 A1 30  movi a8, 0x130  | a8=304
0D05  8A 84     add.n a8, a4, a8  | a8=a4+a8
0D07  48 08     l32i.n a4, a8, 0  | a4=u32[a8]

L267  let result = (cause & 8) | ((cause & 4)<<2)
0D09  0C 86     movi.n a6, 8  | a6=8
0D0B  60 64 10  and a6, a4, a6  | a6=a4&a6
0D0E  0C 47     movi.n a7, 4  | a7=4
0D10  70 44 10  and a4, a4, a7  | a4=a4&a7
0D13  E0 44 11  slli a4, a4, 2  | a4=a4<<2
0D16  40 46 20  or a4, a6, a4  | a4=a6|a4

L268  if result == 0 { return 64 }
0D19  56 34 00  bnez a4, 0x403809ac  | If a4!=0 go 0D20
0D1C  4C 02     movi.n a2, 64  | a2=64
0D1E  1D F0     retw.n  | Return

L269  if ticks == 256 {
0D20  62 A1 00  movi a6, 0x100  | a6=256
0D23  67 95 39  bne a5, a6, 0x403809ec  | If a5!=a6 go 0D60

L270  let end = rtc_ticks()
0D26  25 E4 FF  call8 0x403807f4  | Call rtc_ticks 0B68
0D29  5D 0A     mov.n a5, a10  | a5=a10
0D2B  6D 0B     mov.n a6, a11  | a6=a11

L271  if end < start { return 64 }
0D2D  0C 07     movi.n a7, 0  | a7=0
0D2F  37 B5 01  bgeu a5, a3, 0x403809c0  | If a5>=a3 unsigned go 0D34
0D32  0C 17     movi.n a7, 1  | a7=1
0D34  0C 0A     movi.n a10, 0  | a10=0
0D36  27 96 01  bne a6, a2, 0x403809c7  | If a6!=a2 go 0D3B
0D39  0C 1A     movi.n a10, 1  | a10=1
0D3B  27 36 04  bltu a6, a2, 0x403809cf  | If a6<a2 unsigned go 0D43
0D3E  0C 02     movi.n a2, 0  | a2=0
0D40  46 00 00  j 0x403809d1  | Jump 0D45
0D43  0C 12     movi.n a2, 1  | a2=1
0D45  70 6A 10  and a6, a10, a7  | a6=a10&a7
0D48  60 22 20  or a2, a2, a6  | a2=a2|a6
0D4B  16 32 00  beqz a2, 0x403809de  | If a2==0 go 0D52
0D4E  4C 02     movi.n a2, 64  | a2=64
0D50  1D F0     retw.n  | Return

L272  return result | (((end-start) & 65535).to_u32()<<16)
0D52  30 25 C0  sub a2, a5, a3  | a2=a5-a3
0D55  20 20 F4  extui a2, a2, 0, 16  | a2=a2 bits 0..15
0D58  00 22 11  slli a2, a2, 16  | a2=a2<<16
0D5B  20 24 20  or a2, a4, a2  | a2=a4|a2
0D5E  1D F0     retw.n  | Return

L274  return result
0D60  2D 04     mov.n a2, a4  | a2=a4
0D62  1D F0     retw.n  | Return

L262  for i in 0..32768u32 {
0D64  1B 44     addi.n a4, a4, 1  | a4=a4+1
0D66  46 DC FF  j 0x40380967  | Jump 0CDB

L277  Chip.write(RTC_BASE+0x18,bridge)
0D69  21 8D FD  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
0D6C  C0 20 00  memw  | Memory barrier
0D6F  69 62     s32i.n a6, a2, 24  | u32[a2+24]=a6

L278  128
0D71  22 A0 80  movi a2, 128  | a2=128

L246  fn rtc_request(ticks:u32) -> u32 needs { Chip } {
0D74  1D F0     retw.n  | Return

0D76  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>0D78–105F</code> &nbsp; <strong>rtc_light</strong> &nbsp; · &nbsp; 744 B</summary>

[release/main.blood · L284](source/firmware/release/src/main.blood#L284) · 270 instructions

```
L284  pub fn rtc_light(ticks:u32) -> u32 needs { Chip } {
0D78  36 A1 00  entry a1, 80  | Stack 80 B

L285  let event = rtc_inputs()
0D7B  A5 DB FF  call8 0x403807c0  | Call rtc_inputs 0B34
0D7E  3D 0A     mov.n a3, a10  | a3=a10

L286  if event != 0 { return 64 | event }
0D80  16 63 00  beqz a3, 0x40380a16  | If a3==0 go 0D8A
0D83  4C 02     movi.n a2, 64  | a2=64
0D85  30 22 20  or a2, a2, a3  | a2=a2|a3
0D88  1D F0     retw.n  | Return

L287  if ticks != 256 && ticks != 81920 { return 64 }
0D8A  32 A1 00  movi a3, 0x100  | a3=256
0D8D  37 12 09  beq a2, a3, 0x40380a26  | If a2==a3 go 0D9A
0D90  31 AE FD  l32r a3, 0x403800d4  | a3=0x14000 @0448
0D93  37 12 03  beq a2, a3, 0x40380a26  | If a2==a3 go 0D9A
0D96  4C 02     movi.n a2, 64  | a2=64
0D98  1D F0     retw.n  | Return

L220  priv const RTC_BASE:u32 = 0x60008000
0D9A  31 81 FD  l32r a3, 0x4038002c  | a3=0x60008000 @03A0

L288  let options = Chip.read(RTC_BASE) & 0x7fffffff
0D9D  C0 20 00  memw  | Memory barrier
0DA0  38 03     l32i.n a3, a3, 0  | a3=u32[a3]
0DA2  41 7E FD  l32r a4, 0x40380028  | a4=0x7FFFFFFF @039C
0DA5  40 33 10  and a3, a3, a4  | a3=a3&a4

L289  let clock = Chip.read(RTC_BASE+0x74)
0DA8  41 7E FD  l32r a4, 0x4038002c  | a4=0x60008000 @03A0
0DAB  C0 20 00  memw  | Memory barrier
0DAE  42 24 1D  l32i a4, a4, 116  | a4=u32[a4+116]

L290  let digital = Chip.read(RTC_BASE+0x90)
0DB1  51 7B FD  l32r a5, 0x4038002c  | a5=0x60008000 @03A0
0DB4  C0 20 00  memw  | Memory barrier
0DB7  52 25 24  l32i a5, a5, 144  | a5=u32[a5+144]

L291  let periph = Chip.read(RTC_BASE+0x88)
0DBA  61 79 FD  l32r a6, 0x4038002c  | a6=0x60008000 @03A0
0DBD  C0 20 00  memw  | Memory barrier
0DC0  62 26 22  l32i a6, a6, 136  | a6=u32[a6+136]

L292  let reg = Chip.read(RTC_BASE+0x84)
0DC3  71 77 FD  l32r a7, 0x4038002c  | a7=0x60008000 @03A0
0DC6  C0 20 00  memw  | Memory barrier
0DC9  72 27 21  l32i a7, a7, 132  | a7=u32[a7+132]

L293  let pin0 = Chip.read(RTC_GPIO+0x74)
0DCC  A1 88 FD  l32r a10, 0x40380078  | a10=0x60004000 @03EC
0DCF  C0 20 00  memw  | Memory barrier
0DD2  A2 2A 1D  l32i a10, a10, 116  | a10=u32[a10+116]
0DD5  8D 0A     mov.n a8, a10  | a8=a10
0DD7  89 01     s32i.n a8, a1, 0  | u32[a1]=a8

L294  let pin3 = Chip.read(RTC_GPIO+0x80)
0DD9  A1 84 FD  l32r a10, 0x40380078  | a10=0x60004000 @03EC
0DDC  C0 20 00  memw  | Memory barrier
0DDF  A2 2A 20  l32i a10, a10, 128  | a10=u32[a10+128]
0DE2  8D 0A     mov.n a8, a10  | a8=a10
0DE4  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L297  if options & 0x1540 != 0 || clock & 0xca000000 != 0 ||
0DE6  A1 99 FD  l32r a10, 0x403800d8  | a10=0x1540 @044C
0DE9  A0 A3 10  and a10, a3, a10  | a10=a3&a10
0DEC  56 6A 05  bnez a10, 0x40380ad2  | If a10!=0 go 0E46
0DEF  A1 98 FD  l32r a10, 0x403800dc  | a10=0xCA000000 @0450
0DF2  A0 A4 10  and a10, a4, a10  | a10=a4&a10
0DF5  56 DA 04  bnez a10, 0x40380ad2  | If a10!=0 go 0E46

L298  digital & 0x282008 != 0 || periph & 0x40000 != 0 || reg & 0x40000000 != 0 ||
0DF8  A1 97 FD  l32r a10, 0x403800e0  | a10=0x282008 @0454
0DFB  A0 A5 10  and a10, a5, a10  | a10=a5&a10
0DFE  56 4A 04  bnez a10, 0x40380ad2  | If a10!=0 go 0E46
0E01  A1 95 FD  l32r a10, 0x403800e4  | a10=0x40000 @0458
0E04  A0 A6 10  and a10, a6, a10  | a10=a6&a10
0E07  56 BA 03  bnez a10, 0x40380ad2  | If a10!=0 go 0E46
0E0A  A1 62 FD  l32r a10, 0x40380020  | a10=0x40000000 @0394
0E0D  A0 A7 10  and a10, a7, a10  | a10=a7&a10
0E10  56 2A 03  bnez a10, 0x40380ad2  | If a10!=0 go 0E46

L299  (pin0 | pin3) & 0x3e400 != 0 || Chip.read(RTC_BASE+0x18) & 0x80000000 != 0 ||
0E13  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
0E15  98 11     l32i.n a9, a1, 4  | a9=u32[a1+4]
0E17  90 A8 20  or a10, a8, a9  | a10=a8|a9
0E1A  B1 90 FD  l32r a11, 0x403800e8  | a11=0x3E400 @045C
0E1D  B0 AA 10  and a10, a10, a11  | a10=a10&a11
0E20  56 2A 02  bnez a10, 0x40380ad2  | If a10!=0 go 0E46
0E23  A1 5F FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0E26  C0 20 00  memw  | Memory barrier
0E29  A8 6A     l32i.n a10, a10, 24  | a10=u32[a10+24]
0E2B  B1 5F FD  l32r a11, 0x40380034  | a11=0x80000000 @03A8
0E2E  B0 AA 10  and a10, a10, a11  | a10=a10&a11
0E31  56 1A 01  bnez a10, 0x40380ad2  | If a10!=0 go 0E46

L300  Chip.read(RTC_BASE+0x40) & 0x403 != 0 { return 64 }
0E34  A1 5B FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0E37  C0 20 00  memw  | Memory barrier
0E3A  A2 2A 10  l32i a10, a10, 64  | a10=u32[a10+64]
0E3D  B2 A4 03  movi a11, 0x403  | a11=1027
0E40  B0 AA 10  and a10, a10, a11  | a10=a10&a11
0E43  16 3A 00  beqz a10, 0x40380ad6  | If a10==0 go 0E4A
0E46  4C 02     movi.n a2, 64  | a2=64
0E48  1D F0     retw.n  | Return

L301  let sdio = Chip.read(RTC_BASE+0x7c)
0E4A  A1 55 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0E4D  C0 20 00  memw  | Memory barrier
0E50  A2 2A 1F  l32i a10, a10, 124  | a10=u32[a10+124]
0E53  8D 0A     mov.n a8, a10  | a8=a10
0E55  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8

L302  let timing = Chip.read(RTC_BASE+0x1c)
0E57  A1 52 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0E5A  C0 20 00  memw  | Memory barrier
0E5D  A8 7A     l32i.n a10, a10, 28  | a10=u32[a10+28]
0E5F  8D 0A     mov.n a8, a10  | a8=a10
0E61  89 31     s32i.n a8, a1, 12  | u32[a1+12]=a8

L303  let wake = Chip.read(RTC_BASE+0x3c)
0E63  A1 4F FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0E66  C0 20 00  memw  | Memory barrier
0E69  A8 FA     l32i.n a10, a10, 60  | a10=u32[a10+60]
0E6B  8D 0A     mov.n a8, a10  | a8=a10
0E6D  89 41     s32i.n a8, a1, 16  | u32[a1+16]=a8

L304  let reject = Chip.read(RTC_BASE+0x68)
0E6F  A1 4C FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0E72  C0 20 00  memw  | Memory barrier
0E75  A2 2A 1A  l32i a10, a10, 104  | a10=u32[a10+104]
0E78  8D 0A     mov.n a8, a10  | a8=a10
0E7A  89 51     s32i.n a8, a1, 20  | u32[a1+20]=a8

L305  let oldlo = Chip.read(RTC_BASE+4)
0E7C  A1 49 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0E7F  C0 20 00  memw  | Memory barrier
0E82  A8 1A     l32i.n a10, a10, 4  | a10=u32[a10+4]
0E84  8D 0A     mov.n a8, a10  | a8=a10
0E86  89 71     s32i.n a8, a1, 28  | u32[a1+28]=a8

L306  let oldhi = Chip.read(RTC_BASE+8) & 65535
0E88  A1 46 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0E8B  C0 20 00  memw  | Memory barrier
0E8E  A8 2A     l32i.n a10, a10, 8  | a10=u32[a10+8]
0E90  A0 A0 F4  extui a10, a10, 0, 16  | a10=a10 bits 0..15
0E93  8D 0A     mov.n a8, a10  | a8=a10
0E95  89 81     s32i.n a8, a1, 32  | u32[a1+32]=a8

L220  priv const RTC_BASE:u32 = 0x60008000
0E97  A1 42 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0

L309  Chip.write(RTC_BASE,options | 0x2a80)
0E9A  B1 71 FD  l32r a11, 0x403800ec  | a11=0x2A80 @0460
0E9D  B0 B3 20  or a11, a3, a11  | a11=a3|a11
0EA0  C0 20 00  memw  | Memory barrier
0EA3  B9 0A     s32i.n a11, a10, 0  | u32[a10]=a11

L310  Chip.write(RTC_BASE+0x74,clock | 0x14008000)
0EA5  A1 3E FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0EA8  B1 6F FD  l32r a11, 0x403800f0  | a11=0x14008000 @0464
0EAB  B0 B4 20  or a11, a4, a11  | a11=a4|a11
0EAE  C0 20 00  memw  | Memory barrier
0EB1  B2 6A 1D  s32i a11, a10, 116  | u32[a10+116]=a11

L311  Chip.write(RTC_BASE+0x84,reg | 0x80000000)
0EB4  A1 3B FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0EB7  B1 3C FD  l32r a11, 0x40380034  | a11=0x80000000 @03A8
0EBA  B0 B7 20  or a11, a7, a11  | a11=a7|a11
0EBD  C0 20 00  memw  | Memory barrier
0EC0  B2 6A 21  s32i a11, a10, 132  | u32[a10+132]=a11

L312  Chip.write(RTC_BASE+0x7c,sdio & 0xffdfffff)
0EC3  A1 37 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0EC6  B1 68 FD  l32r a11, 0x403800f4  | a11=0xFFDFFFFF @0468
0EC9  88 21     l32i.n a8, a1, 8  | a8=u32[a1+8]
0ECB  B0 B8 10  and a11, a8, a11  | a11=a8&a11
0ECE  C0 20 00  memw  | Memory barrier
0ED1  B2 6A 1F  s32i a11, a10, 124  | u32[a10+124]=a11

L313  Chip.write(RTC_BASE+0x88,periph & 0xffefffff)
0ED4  A1 33 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0ED7  B1 65 FD  l32r a11, 0x403800f8  | a11=0xFFEFFFFF @046C
0EDA  B0 B6 10  and a11, a6, a11  | a11=a6&a11
0EDD  C0 20 00  memw  | Memory barrier
0EE0  B2 6A 22  s32i a11, a10, 136  | u32[a10+136]=a11

L315  Chip.write(RTC_BASE+0x90,(digital & 0x07ffffff) | 16)
0EE3  A1 2F FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0EE6  B1 62 FD  l32r a11, 0x403800fc  | a11=0x7FFFFFF @0470
0EE9  B0 B5 10  and a11, a5, a11  | a11=a5&a11
0EEC  1C 0C     movi.n a12, 16  | a12=16
0EEE  C0 BB 20  or a11, a11, a12  | a11=a11|a12
0EF1  C0 20 00  memw  | Memory barrier
0EF4  B2 6A 24  s32i a11, a10, 144  | u32[a10+144]=a11

L316  Chip.write(RTC_BASE+0x1c,timing | 1)
0EF7  A1 2A FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0EFA  0C 1B     movi.n a11, 1  | a11=1
0EFC  88 31     l32i.n a8, a1, 12  | a8=u32[a1+12]
0EFE  B0 B8 20  or a11, a8, a11  | a11=a8|a11
0F01  C0 20 00  memw  | Memory barrier
0F04  B9 7A     s32i.n a11, a10, 28  | u32[a10+28]=a11

L317  Chip.write(RTC_BASE+0x3c,(wake & 0x7fff) | 0x60000)
0F06  A1 26 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0F09  88 41     l32i.n a8, a1, 16  | a8=u32[a1+16]
0F0B  80 B0 E4  extui a11, a8, 0, 15  | a11=a8 bits 0..14
0F0E  C1 59 FD  l32r a12, 0x40380100  | a12=0x60000 @0474
0F11  C0 BB 20  or a11, a11, a12  | a11=a11|a12
0F14  C0 20 00  memw  | Memory barrier
0F17  B9 FA     s32i.n a11, a10, 60  | u32[a10+60]=a11

L318  Chip.write(RTC_BASE+0x68,(reject & 0x80000fff) | 0x4000c000)
0F19  A1 21 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0F1C  B1 57 FD  l32r a11, 0x40380104  | a11=0x80000FFF @0478
0F1F  88 51     l32i.n a8, a1, 20  | a8=u32[a1+20]
0F21  B0 B8 10  and a11, a8, a11  | a11=a8&a11
0F24  C1 56 FD  l32r a12, 0x40380108  | a12=0x4000C000 @047C
0F27  C0 BB 20  or a11, a11, a12  | a11=a11|a12
0F2A  C0 20 00  memw  | Memory barrier
0F2D  B2 6A 1A  s32i a11, a10, 104  | u32[a10+104]=a11

L319  Chip.write(RTC_GPIO+0x4c,9)
0F30  A1 2F FD  l32r a10, 0x40380078  | a10=0x60004000 @03EC
0F33  0C 9B     movi.n a11, 9  | a11=9
0F35  C0 20 00  memw  | Memory barrier
0F38  B2 6A 13  s32i a11, a10, 76  | u32[a10+76]=a11

L320  Chip.write(RTC_GPIO+0x74,(pin0 & 0xfffff87f) | 0x2600) // GPIO0 low
0F3B  A1 2C FD  l32r a10, 0x40380078  | a10=0x60004000 @03EC
0F3E  B2 A8 7F  movi a11, 0xfffff87f  | a11=-1921 (0xfffff87f)
0F41  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
0F43  B0 B8 10  and a11, a8, a11  | a11=a8&a11
0F46  C1 4E FD  l32r a12, 0x4038010c  | a12=0x2600 @0480
0F49  C0 BB 20  or a11, a11, a12  | a11=a11|a12
0F4C  C0 20 00  memw  | Memory barrier
0F4F  B2 6A 1D  s32i a11, a10, 116  | u32[a10+116]=a11

L321  Chip.write(RTC_GPIO+0x80,(pin3 & 0xfffff87f) | 0x2680) // GPIO3 high
0F52  A1 26 FD  l32r a10, 0x40380078  | a10=0x60004000 @03EC
0F55  B2 A8 7F  movi a11, 0xfffff87f  | a11=-1921 (0xfffff87f)
0F58  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
0F5A  B0 B8 10  and a11, a8, a11  | a11=a8&a11
0F5D  C1 49 FD  l32r a12, 0x40380110  | a12=0x2680 @0484
0F60  C0 BB 20  or a11, a11, a12  | a11=a11|a12
0F63  C0 20 00  memw  | Memory barrier
0F66  B2 6A 20  s32i a11, a10, 128  | u32[a10+128]=a11

L322  let result = 64u32
0F69  4C 08     movi.n a8, 64  | a8=64
0F6B  89 61     s32i.n a8, a1, 24  | u32[a1+24]=a8

L323  if Chip.read(RTC_BASE+0x90) & 0xf8000010 == 16 &&
0F6D  A1 0C FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0F70  C0 20 00  memw  | Memory barrier
0F73  A2 2A 24  l32i a10, a10, 144  | a10=u32[a10+144]
0F76  B1 44 FD  l32r a11, 0x40380114  | a11=0xF8000010 @0488
0F79  B0 AA 10  and a10, a10, a11  | a10=a10&a11
0F7C  1C 0B     movi.n a11, 16  | a11=16
0F7E  B7 9A 3B  bne a10, a11, 0x40380c49  | If a10!=a11 go 0FBD

L324  Chip.read(RTC_BASE+0x3c) >> 15 == 12 &&
0F81  A1 07 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0F84  C0 20 00  memw  | Memory barrier
0F87  A8 FA     l32i.n a10, a10, 60  | a10=u32[a10+60]
0F89  A0 AF 41  srli a10, a10, 15  | a10=a10>>15
0F8C  0C CB     movi.n a11, 12  | a11=12
0F8E  B7 9A 2B  bne a10, a11, 0x40380c49  | If a10!=a11 go 0FBD

L325  Chip.read(RTC_BASE+0x68) & 0x7ffff000 == 0x4000c000 &&
0F91  A1 03 FD  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0F94  C0 20 00  memw  | Memory barrier
0F97  A2 2A 1A  l32i a10, a10, 104  | a10=u32[a10+104]
0F9A  B1 3C FD  l32r a11, 0x40380118  | a11=0x7FFFF000 @048C
0F9D  B0 AA 10  and a10, a10, a11  | a10=a10&a11
0FA0  B1 37 FD  l32r a11, 0x40380108  | a11=0x4000C000 @047C
0FA3  B7 9A 16  bne a10, a11, 0x40380c49  | If a10!=a11 go 0FBD

L326  Chip.read(RTC_BASE+0x1c) & 1 != 0 {
0FA6  A1 FE FC  l32r a10, 0x4038002c  | a10=0x60008000 @03A0
0FA9  C0 20 00  memw  | Memory barrier
0FAC  A8 7A     l32i.n a10, a10, 28  | a10=u32[a10+28]
0FAE  A0 A0 04  extui a10, a10, 0, 1  | a10=a10 bit 0
0FB1  16 8A 00  beqz a10, 0x40380c49  | If a10==0 go 0FBD

L327  result = rtc_request(ticks)
0FB4  AD 02     mov.n a10, a2  | a10=a2
0FB6  E5 BF FF  call8 0x40380840  | Call rtc_request 0BB4
0FB9  8D 0A     mov.n a8, a10  | a8=a10
0FBB  89 61     s32i.n a8, a1, 24  | u32[a1+24]=a8

L331  Chip.write(RTC_BASE+8,oldhi)
0FBD  21 F8 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
0FC0  98 81     l32i.n a9, a1, 32  | a9=u32[a1+32]
0FC2  C0 20 00  memw  | Memory barrier
0FC5  99 22     s32i.n a9, a2, 8  | u32[a2+8]=a9

L332  Chip.write(RTC_BASE+4,oldlo)
0FC7  21 F6 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
0FCA  98 71     l32i.n a9, a1, 28  | a9=u32[a1+28]
0FCC  C0 20 00  memw  | Memory barrier
0FCF  99 12     s32i.n a9, a2, 4  | u32[a2+4]=a9

L333  Chip.write(RTC_BASE+0x4c,0x403)
0FD1  21 F3 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
0FD4  A2 A4 03  movi a10, 0x403  | a10=1027
0FD7  C0 20 00  memw  | Memory barrier
0FDA  A2 62 13  s32i a10, a2, 76  | u32[a2+76]=a10

L334  Chip.write(RTC_GPIO+0x74,pin0)
0FDD  21 03 FD  l32r a2, 0x40380078  | a2=0x60004000 @03EC
0FE0  98 01     l32i.n a9, a1, 0  | a9=u32[a1]
0FE2  C0 20 00  memw  | Memory barrier
0FE5  92 62 1D  s32i a9, a2, 116  | u32[a2+116]=a9

L335  Chip.write(RTC_GPIO+0x80,pin3)
0FE8  21 01 FD  l32r a2, 0x40380078  | a2=0x60004000 @03EC
0FEB  98 11     l32i.n a9, a1, 4  | a9=u32[a1+4]
0FED  C0 20 00  memw  | Memory barrier
0FF0  92 62 20  s32i a9, a2, 128  | u32[a2+128]=a9

L336  Chip.write(RTC_GPIO+0x4c,9)
0FF3  21 FE FC  l32r a2, 0x40380078  | a2=0x60004000 @03EC
0FF6  0C 9A     movi.n a10, 9  | a10=9
0FF8  C0 20 00  memw  | Memory barrier
0FFB  A2 62 13  s32i a10, a2, 76  | u32[a2+76]=a10

L337  Chip.write(RTC_BASE+0x68,reject)
0FFE  21 E8 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
1001  98 51     l32i.n a9, a1, 20  | a9=u32[a1+20]
1003  C0 20 00  memw  | Memory barrier
1006  92 62 1A  s32i a9, a2, 104  | u32[a2+104]=a9

L338  Chip.write(RTC_BASE+0x3c,wake)
1009  21 E5 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
100C  98 41     l32i.n a9, a1, 16  | a9=u32[a1+16]
100E  C0 20 00  memw  | Memory barrier
1011  99 F2     s32i.n a9, a2, 60  | u32[a2+60]=a9

L339  Chip.write(RTC_BASE+0x1c,timing)
1013  21 E3 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
1016  98 31     l32i.n a9, a1, 12  | a9=u32[a1+12]
1018  C0 20 00  memw  | Memory barrier
101B  99 72     s32i.n a9, a2, 28  | u32[a2+28]=a9

L340  Chip.write(RTC_BASE+0x90,digital)
101D  21 E0 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
1020  C0 20 00  memw  | Memory barrier
1023  52 62 24  s32i a5, a2, 144  | u32[a2+144]=a5

L341  Chip.write(RTC_BASE+0x88,periph)
1026  21 DE FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
1029  C0 20 00  memw  | Memory barrier
102C  62 62 22  s32i a6, a2, 136  | u32[a2+136]=a6

L342  Chip.write(RTC_BASE+0x7c,sdio)
102F  21 DC FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
1032  98 21     l32i.n a9, a1, 8  | a9=u32[a1+8]
1034  C0 20 00  memw  | Memory barrier
1037  92 62 1F  s32i a9, a2, 124  | u32[a2+124]=a9

L343  Chip.write(RTC_BASE+0x84,reg)
103A  21 D9 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
103D  C0 20 00  memw  | Memory barrier
1040  72 62 21  s32i a7, a2, 132  | u32[a2+132]=a7

L344  Chip.write(RTC_BASE+0x74,clock)
1043  21 D7 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0
1046  C0 20 00  memw  | Memory barrier
1049  42 62 1D  s32i a4, a2, 116  | u32[a2+116]=a4

L220  priv const RTC_BASE:u32 = 0x60008000
104C  21 D5 FC  l32r a2, 0x4038002c  | a2=0x60008000 @03A0

L345  Chip.write(RTC_BASE,options)
104F  C0 20 00  memw  | Memory barrier
1052  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L346  result | rtc_inputs()
1054  E5 AD FF  call8 0x403807c0  | Call rtc_inputs 0B34
1057  88 61     l32i.n a8, a1, 24  | a8=u32[a1+24]
1059  A0 28 20  or a2, a8, a10  | a2=a8|a10

L284  pub fn rtc_light(ticks:u32) -> u32 needs { Chip } {
105C  1D F0     retw.n  | Return

105E  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1060–1183</code> &nbsp; <strong>off_screen</strong> &nbsp; · &nbsp; 292 B</summary>

[release/main.blood · L352](source/firmware/release/src/main.blood#L352) · 114 instructions

```
L352  fn off_screen() needs { Chip } {
1060  36 41 00  entry a1, 32  | Stack 32 B

L353  let last_active = Chip.now()
1063  65 19 00  call8 0x40380e84  | Call now_us 11F8
1066  4D 0A     mov.n a4, a10  | a4=a10
1068  5D 0B     mov.n a5, a11  | a5=a11

L354  let next_check = last_active
106A  7D 04     mov.n a7, a4  | a7=a4
106C  6D 05     mov.n a6, a5  | a6=a5

L355  while Chip.read(LIVE+20) == 2 {
106E  21 C2 FC  l32r a2, 0x40380004  | a2=0x3FCB0000 @0378
1071  C0 20 00  memw  | Memory barrier
1074  82 A1 14  movi a8, 0x114  | a8=276
1077  8A 82     add.n a8, a2, a8  | a8=a2+a8
1079  28 08     l32i.n a2, a8, 0  | a2=u32[a8]
107B  0C 23     movi.n a3, 2  | a3=2
107D  37 12 02  beq a2, a3, 0x40380d0f  | If a2==a3 go 1083
1080  06 3F 00  j 0x40380e0c  | Jump 1180

L356  poll()
1083  25 98 FF  call8 0x40380690  | Call poll 0A04

L357  if Chip.read(LIVE+20) != 2 { return }
1086  21 BC FC  l32r a2, 0x40380004  | a2=0x3FCB0000 @0378
1089  C0 20 00  memw  | Memory barrier
108C  82 A1 14  movi a8, 0x114  | a8=276
108F  8A 82     add.n a8, a2, a8  | a8=a2+a8
1091  28 08     l32i.n a2, a8, 0  | a2=u32[a8]
1093  0C 23     movi.n a3, 2  | a3=2
1095  37 12 01  beq a2, a3, 0x40380d26  | If a2==a3 go 109A
1098  1D F0     retw.n  | Return

L358  let t = Chip.now()
109A  E5 15 00  call8 0x40380e84  | Call now_us 11F8
109D  2D 0A     mov.n a2, a10  | a2=a10
109F  3D 0B     mov.n a3, a11  | a3=a11

L359  if rtc_inputs() != 0 {
10A1  25 A9 FF  call8 0x403807c0  | Call rtc_inputs 0B34
10A4  16 6A 00  beqz a10, 0x40380d3a  | If a10==0 go 10AE

L360  last_active = t
10A7  4D 02     mov.n a4, a2  | a4=a2
10A9  5D 03     mov.n a5, a3  | a5=a3

L359  if rtc_inputs() != 0 {
10AB  06 32 00  j 0x40380e03  | Jump 1177

L361  } else if t >= last_active && t-last_active >= 12000 && t >= next_check {
10AE  0C 0A     movi.n a10, 0  | a10=0
10B0  47 32 01  bltu a2, a4, 0x40380d41  | If a2<a4 unsigned go 10B5
10B3  0C 1A     movi.n a10, 1  | a10=1
10B5  0C 0B     movi.n a11, 0  | a11=0
10B7  57 93 01  bne a3, a5, 0x40380d48  | If a3!=a5 go 10BC
10BA  0C 1B     movi.n a11, 1  | a11=1
10BC  0C 0C     movi.n a12, 0  | a12=0
10BE  37 B5 01  bgeu a5, a3, 0x40380d4f  | If a5>=a3 unsigned go 10C3
10C1  0C 1C     movi.n a12, 1  | a12=1
10C3  A0 AB 10  and a10, a11, a10  | a10=a11&a10
10C6  A0 AC 20  or a10, a12, a10  | a10=a12|a10
10C9  16 AA 0A  beqz a10, 0x40380e03  | If a10==0 go 1177
10CC  40 B2 C0  sub a11, a2, a4  | a11=a2-a4
10CF  0C 0A     movi.n a10, 0  | a10=0
10D1  47 B2 01  bgeu a2, a4, 0x40380d62  | If a2>=a4 unsigned go 10D6
10D4  0C 1A     movi.n a10, 1  | a10=1
10D6  50 C3 C0  sub a12, a3, a5  | a12=a3-a5
10D9  A0 AC C0  sub a10, a12, a10  | a10=a12-a10
10DC  C1 ED FC  l32r a12, 0x4038011c  | a12=0x2EE0 @0490
10DF  0C 0D     movi.n a13, 0  | a13=0
10E1  C7 BB 04  bgeu a11, a12, 0x40380d75  | If a11>=a12 unsigned go 10E9
10E4  0C 0B     movi.n a11, 0  | a11=0
10E6  46 00 00  j 0x40380d77  | Jump 10EB
10E9  0C 1B     movi.n a11, 1  | a11=1
10EB  0C 0C     movi.n a12, 0  | a12=0
10ED  56 1A 00  bnez a10, 0x40380d7e  | If a10!=0 go 10F2
10F0  0C 1C     movi.n a12, 1  | a12=1
10F2  A7 3D 04  bltu a13, a10, 0x40380d86  | If a13<a10 unsigned go 10FA
10F5  0C 0A     movi.n a10, 0  | a10=0
10F7  46 00 00  j 0x40380d88  | Jump 10FC
10FA  0C 1A     movi.n a10, 1  | a10=1
10FC  B0 BC 10  and a11, a12, a11  | a11=a12&a11
10FF  B0 AA 20  or a10, a10, a11  | a10=a10|a11
1102  16 1A 07  beqz a10, 0x40380e03  | If a10==0 go 1177
1105  0C 0A     movi.n a10, 0  | a10=0
1107  77 32 01  bltu a2, a7, 0x40380d98  | If a2<a7 unsigned go 110C
110A  0C 1A     movi.n a10, 1  | a10=1
110C  0C 0B     movi.n a11, 0  | a11=0
110E  67 93 01  bne a3, a6, 0x40380d9f  | If a3!=a6 go 1113
1111  0C 1B     movi.n a11, 1  | a11=1
1113  0C 0C     movi.n a12, 0  | a12=0
1115  37 B6 01  bgeu a6, a3, 0x40380da6  | If a6>=a3 unsigned go 111A
1118  0C 1C     movi.n a12, 1  | a12=1
111A  A0 AB 10  and a10, a11, a10  | a10=a11&a10
111D  A0 AC 20  or a10, a12, a10  | a10=a12|a10
1120  16 3A 05  beqz a10, 0x40380e03  | If a10==0 go 1177

L363  if Chip.supply() == 1 && rtc_inputs() == 0 {
1123  E5 56 01  call8 0x4038231c  | Call battery_only 2690
1126  0C 16     movi.n a6, 1  | a6=1
1128  67 9A 3A  bne a10, a6, 0x40380df2  | If a10!=a6 go 1166
112B  A5 A0 FF  call8 0x403807c0  | Call rtc_inputs 0B34
112E  56 4A 03  bnez a10, 0x40380df2  | If a10!=0 go 1166

L364  let event = rtc_light(81920)
1131  A1 C5 FC  l32r a10, 0x403800d4  | a10=0x14000 @0448
1134  25 C4 FF  call8 0x40380a04  | Call rtc_light 0D78
1137  2D 0A     mov.n a2, a10  | a2=a10

L365  poll()
1139  A5 8C FF  call8 0x40380690  | Call poll 0A04

L366  let returned = Chip.now()
113C  A5 0B 00  call8 0x40380e84  | Call now_us 11F8
113F  7D 0A     mov.n a7, a10  | a7=a10
1141  6D 0B     mov.n a6, a11  | a6=a11

L367  last_active = returned
1143  4D 07     mov.n a4, a7  | a4=a7
1145  5D 06     mov.n a5, a6  | a5=a6

L368  if event & 224 != 0 { next_check = returned+250000 }
1147  32 A0 E0  movi a3, 224  | a3=224
114A  30 22 10  and a2, a2, a3  | a2=a2&a3
114D  16 22 01  beqz a2, 0x40380def  | If a2==0 go 1163
1150  21 D1 FC  l32r a2, 0x40380120  | a2=0x3D090 @0494
1153  2A 27     add.n a2, a7, a2  | a2=a7+a2
1155  0C 03     movi.n a3, 0  | a3=0
1157  77 B2 01  bgeu a2, a7, 0x40380de8  | If a2>=a7 unsigned go 115C
115A  0C 13     movi.n a3, 1  | a3=1
115C  3A 66     add.n a6, a6, a3  | a6=a6+a3
115E  7D 02     mov.n a7, a2  | a7=a2
1160  C6 FF FF  j 0x40380def  | Jump 1163

L363  if Chip.supply() == 1 && rtc_inputs() == 0 {
1163  06 04 00  j 0x40380e03  | Jump 1177

L371  next_check = t+250000
1166  61 CB FC  l32r a6, 0x40380120  | a6=0x3D090 @0494
1169  6A 72     add.n a7, a2, a6  | a7=a2+a6
116B  27 37 04  bltu a7, a2, 0x40380dff  | If a7<a2 unsigned go 1173
116E  0C 02     movi.n a2, 0  | a2=0
1170  46 00 00  j 0x40380e01  | Jump 1175
1173  0C 12     movi.n a2, 1  | a2=1
1175  2A 63     add.n a6, a3, a2  | a6=a3+a2

L374  Chip.delay_us(200)
1177  A2 A0 C8  movi a10, 200  | a10=200
117A  A5 11 00  call8 0x40380f20  | Call delay_us 1294

L355  while Chip.read(LIVE+20) == 2 {
117D  46 BB FF  j 0x40380cfa  | Jump 106E

L352  fn off_screen() needs { Chip } {
1180  1D F0     retw.n  | Return

1182  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1184–11D3</code> &nbsp; <strong>disconnect_irqs</strong> &nbsp; · &nbsp; 80 B</summary>

[release/main.blood · L381](source/firmware/release/src/main.blood#L381) · 31 instructions

```
L381  fn disconnect_irqs() -> bool needs { Chip } {
1184  36 41 00  entry a1, 32  | Stack 32 B

L382  for source in 0..99u32 {
1187  42 A0 63  movi a4, 99  | a4=99
118A  0C 02     movi.n a2, 0  | a2=0
118C  47 B2 3D  bgeu a2, a4, 0x40380e59  | If a2>=a4 unsigned go 11CD

L383  if source != 15 && source != 23 && source != 33 && source != 34 && source != 46 {
118F  0C F3     movi.n a3, 15  | a3=15
1191  37 12 33  beq a2, a3, 0x40380e54  | If a2==a3 go 11C8
1194  1C 73     movi.n a3, 23  | a3=23
1196  37 12 2E  beq a2, a3, 0x40380e54  | If a2==a3 go 11C8
1199  2C 13     movi.n a3, 33  | a3=33
119B  37 12 29  beq a2, a3, 0x40380e54  | If a2==a3 go 11C8
119E  2C 23     movi.n a3, 34  | a3=34
11A0  37 12 24  beq a2, a3, 0x40380e54  | If a2==a3 go 11C8
11A3  2C E3     movi.n a3, 46  | a3=46
11A5  37 12 1F  beq a2, a3, 0x40380e54  | If a2==a3 go 11C8

L384  let addr = 0x600c2000u32 + source*4
11A8  31 BC FC  l32r a3, 0x40380124  | a3=0x600C2000 @0498
11AB  E0 52 11  slli a5, a2, 2  | a5=a2<<2
11AE  5A 33     add.n a3, a3, a5  | a3=a3+a5

L385  Chip.write(addr,16)
11B0  1C 05     movi.n a5, 16  | a5=16
11B2  C0 20 00  memw  | Memory barrier
11B5  59 03     s32i.n a5, a3, 0  | u32[a3]=a5

L386  if Chip.read(addr) & 31 != 16 { return false }
11B7  C0 20 00  memw  | Memory barrier
11BA  38 03     l32i.n a3, a3, 0  | a3=u32[a3]
11BC  30 30 44  extui a3, a3, 0, 5  | a3=a3 bits 0..4
11BF  1C 05     movi.n a5, 16  | a5=16
11C1  57 13 03  beq a3, a5, 0x40380e54  | If a3==a5 go 11C8
11C4  0C 02     movi.n a2, 0  | a2=0
11C6  1D F0     retw.n  | Return

L382  for source in 0..99u32 {
11C8  1B 22     addi.n a2, a2, 1  | a2=a2+1
11CA  86 EF FF  j 0x40380e18  | Jump 118C

L389  true
11CD  0C 12     movi.n a2, 1  | a2=1

L381  fn disconnect_irqs() -> bool needs { Chip } {
11CF  1D F0     retw.n  | Return

11D1  00 00 00  Align next function to 4 bytes
```

</details>

</details>


<details>
<summary><code>11D4–12BB</code> &nbsp; <strong>Buttons and clock</strong> &nbsp; · &nbsp; 232 B · 4 functions</summary>

<details>
<summary><code>11D4–11F7</code> &nbsp; <strong>buttons</strong> &nbsp; · &nbsp; 36 B</summary>

[io/io.blood · L11](source/firmware/io/src/io.blood#L11) · 12 instructions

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

[io/io.blood · L18](source/firmware/io/src/io.blood#L18) · 34 instructions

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

[io/delay.blood · L6](source/firmware/io/src/delay.blood#L6) · 22 instructions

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

[io/delay.blood · L17](source/firmware/io/src/delay.blood#L17) · 15 instructions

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

[controls/step.blood · L18](source/firmware/controls/src/step.blood#L18) · 62 instructions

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

[controls/step.blood · L33](source/firmware/controls/src/step.blood#L33) · 77 instructions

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

[controls/step.blood · L43](source/firmware/controls/src/step.blood#L43) · 108 instructions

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

[controls/step.blood · L74](source/firmware/controls/src/step.blood#L74) · 213 instructions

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

[roundtiles/main.blood · L16](source/firmware/roundtiles/src/main.blood#L16) · 70 instructions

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

[roundtiles/main.blood · L38](source/firmware/roundtiles/src/main.blood#L38) · 50 instructions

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

[roundtiles/main.blood · L60](source/firmware/roundtiles/src/main.blood#L60) · 69 instructions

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

[roundtiles/main.blood · L79](source/firmware/roundtiles/src/main.blood#L79) · 17 instructions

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

[roundtiles/main.blood · L91](source/firmware/roundtiles/src/main.blood#L91) · 238 instructions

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

[roundtiles/main.blood · L135](source/firmware/roundtiles/src/main.blood#L135) · 194 instructions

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


<details>
<summary><code>1D8C–2383</code> &nbsp; <strong>AMOLED driver</strong> &nbsp; · &nbsp; 1,528 B · 25 functions</summary>

<details>
<summary><code>1D8C–1D93</code> &nbsp; <strong>panel_init</strong> &nbsp; · &nbsp; 8 B</summary>

[panel/hardware.blood · L10](source/firmware/panel/src/hardware.blood#L10) · 3 instructions

```
L10  pub fn panel_init() needs { Bus } { initialize() }
1D8C  36 41 00  entry a1, 32  | Stack 32 B
1D8F  25 14 00  call8 0x40381b5c  | Call initialize 1ED0
1D92  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1D94–1D9B</code> &nbsp; <strong>panel_show</strong> &nbsp; · &nbsp; 8 B</summary>

[panel/hardware.blood · L13](source/firmware/panel/src/hardware.blood#L13) · 3 instructions

```
L13  pub fn panel_show() needs { Bus } { show() }
1D94  36 41 00  entry a1, 32  | Stack 32 B
1D97  25 21 00  call8 0x40381c34  | Call show 1FA8
1D9A  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1D9C–1DA3</code> &nbsp; <strong>panel_hide</strong> &nbsp; · &nbsp; 8 B</summary>

[panel/hardware.blood · L16](source/firmware/panel/src/hardware.blood#L16) · 3 instructions

```
L16  pub fn panel_hide() needs { Bus } { hide() }
1D9C  36 41 00  entry a1, 32  | Stack 32 B
1D9F  E5 21 00  call8 0x40381c48  | Call hide 1FBC
1DA2  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1DA4–1DBB</code> &nbsp; <strong>panel_band</strong> &nbsp; · &nbsp; 24 B</summary>

[panel/hardware.blood · L23](source/firmware/panel/src/hardware.blood#L23) · 10 instructions

```
L23  pub fn panel_band(fb:[u16], rect:Band) -> u32 needs { Bus } {
1DA4  36 41 00  entry a1, 32  | Stack 32 B

L24  band(fb,rect.x,rect.y,rect.w,rect.h)
1DA7  C8 04     l32i.n a12, a4, 0  | a12=u32[a4]
1DA9  D8 14     l32i.n a13, a4, 4  | a13=u32[a4+4]
1DAB  E8 24     l32i.n a14, a4, 8  | a14=u32[a4+8]
1DAD  F8 34     l32i.n a15, a4, 12  | a15=u32[a4+12]
1DAF  AD 02     mov.n a10, a2  | a10=a2
1DB1  BD 03     mov.n a11, a3  | a11=a3
1DB3  65 4C 00  call8 0x40381f04  | Call band 2278
1DB6  2D 0A     mov.n a2, a10  | a2=a10

L23  pub fn panel_band(fb:[u16], rect:Band) -> u32 needs { Bus } {
1DB8  1D F0     retw.n  | Return

1DBA  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1DBC–1DEF</code> &nbsp; <strong>prepare</strong> &nbsp; · &nbsp; 52 B</summary>

[panel/panel.blood · L19](source/firmware/panel/src/panel.blood#L19) · 20 instructions

```
L19  fn prepare(pin:u32) needs { Bus } {
1DBC  36 41 00  entry a1, 32  | Stack 32 B

L11  priv const PIN:u32 = 0x60004074
1DBF  31 90 F9  l32r a3, 0x4038008c  | a3=0x60004074 @0400

L21  Bus.write32(PIN + pin*4, 0)
1DC2  E0 42 11  slli a4, a2, 2  | a4=a2<<2
1DC5  4A 33     add.n a3, a3, a4  | a3=a3+a4
1DC7  0C 04     movi.n a4, 0  | a4=0
1DC9  C0 20 00  memw  | Memory barrier
1DCC  49 03     s32i.n a4, a3, 0  | u32[a3]=a4

L12  priv const OUT_SEL:u32 = 0x60004554
1DCE  31 8D F9  l32r a3, 0x40380090  | a3=0x60004554 @0404

L22  Bus.write32(OUT_SEL + pin*4, 0x500)
1DD1  E0 42 11  slli a4, a2, 2  | a4=a2<<2
1DD4  4A 33     add.n a3, a3, a4  | a3=a3+a4
1DD6  42 A5 00  movi a4, 0x500  | a4=1280
1DD9  C0 20 00  memw  | Memory barrier
1DDC  49 03     s32i.n a4, a3, 0  | u32[a3]=a4

L13  priv const IO_MUX:u32 = 0x60009004
1DDE  31 8A F9  l32r a3, 0x40380094  | a3=0x60009004 @0408

L23  Bus.write32(IO_MUX + pin*4, 0x1800)
1DE1  E0 22 11  slli a2, a2, 2  | a2=a2<<2
1DE4  2A 23     add.n a2, a3, a2  | a2=a3+a2
1DE6  31 89 F9  l32r a3, 0x40380098  | a3=0x1800 @040C
1DE9  C0 20 00  memw  | Memory barrier
1DEC  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L19  fn prepare(pin:u32) needs { Bus } {
1DEE  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1DF0–1E0B</code> &nbsp; <strong>pulse</strong> &nbsp; · &nbsp; 28 B</summary>

[panel/panel.blood · L27](source/firmware/panel/src/panel.blood#L27) · 10 instructions

```
L27  fn pulse() needs { Bus } {
1DF0  36 41 00  entry a1, 32  | Stack 32 B

L7  priv const SET1:u32 = 0x60004014
1DF3  21 7E F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L17  priv const SCK:u32 = 64        // GPIO38 in bank 1
1DF6  4C 03     movi.n a3, 64  | a3=64

L29  Bus.write32(SET1,SCK)
1DF8  C0 20 00  memw  | Memory barrier
1DFB  39 52     s32i.n a3, a2, 20  | u32[a2+20]=a3

L8  priv const CLEAR1:u32 = 0x60004018
1DFD  21 7B F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L17  priv const SCK:u32 = 64        // GPIO38 in bank 1
1E00  4C 03     movi.n a3, 64  | a3=64

L30  Bus.write32(CLEAR1,SCK)
1E02  C0 20 00  memw  | Memory barrier
1E05  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L27  fn pulse() needs { Bus } {
1E07  1D F0     retw.n  | Return

1E09  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1E0C–1E43</code> &nbsp; <strong>serial</strong> &nbsp; · &nbsp; 56 B</summary>

[panel/panel.blood · L34](source/firmware/panel/src/panel.blood#L34) · 20 instructions

```
L34  fn serial(byte:u32) needs { Bus } {
1E0C  36 41 00  entry a1, 32  | Stack 32 B
1E0F  3D 02     mov.n a3, a2  | a3=a2

L35  for bit in 0..8u32 {
1E11  0C 84     movi.n a4, 8  | a4=8
1E13  0C 02     movi.n a2, 0  | a2=0
1E15  47 B2 26  bgeu a2, a4, 0x40381acb  | If a2>=a4 unsigned go 1E3F

L36  Bus.write32(if (byte & (128 >> bit)) != 0 { SET } else { CLEAR },16)
1E18  52 A0 80  movi a5, 128  | a5=128
1E1B  00 02 40  ssr a2  | Set right shift to a2&31
1E1E  50 50 91  srl a5, a5  | a5=a5>>shift
1E21  50 53 10  and a5, a3, a5  | a5=a3&a5
1E24  16 55 00  beqz a5, 0x40381ab9  | If a5==0 go 1E2D
1E27  51 B8 F9  l32r a5, 0x40380194  | a5=0x60004008 @0508
1E2A  86 00 00  j 0x40381abc  | Jump 1E30
1E2D  51 B7 F9  l32r a5, 0x40380198  | a5=0x6000400C @050C
1E30  1C 06     movi.n a6, 16  | a6=16
1E32  C0 20 00  memw  | Memory barrier
1E35  69 05     s32i.n a6, a5, 0  | u32[a5]=a6

L37  pulse()
1E37  A5 FB FF  call8 0x40381a7c  | Call pulse 1DF0

L35  for bit in 0..8u32 {
1E3A  1B 22     addi.n a2, a2, 1  | a2=a2+1
1E3C  46 F5 FF  j 0x40381aa1  | Jump 1E15

L34  fn serial(byte:u32) needs { Bus } {
1E3F  1D F0     retw.n  | Return

1E41  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1E44–1E67</code> &nbsp; <strong>nibble</strong> &nbsp; · &nbsp; 36 B</summary>

[panel/panel.blood · L42](source/firmware/panel/src/panel.blood#L42) · 13 instructions

```
L42  fn nibble(value:u32) needs { Bus } {
1E44  36 41 00  entry a1, 32  | Stack 32 B

L44  let high = (value & 15) << 4
1E47  20 20 34  extui a2, a2, 0, 4  | a2=a2 bits 0..3
1E4A  C0 22 11  slli a2, a2, 4  | a2=a2<<4

L6  priv const CLEAR:u32 = 0x6000400c
1E4D  31 67 F9  l32r a3, 0x40380078  | a3=0x60004000 @03EC

L16  priv const DATA:u32 = 0xf0     // GPIO4 through GPIO7
1E50  42 A0 F0  movi a4, 240  | a4=240

L45  Bus.write32(CLEAR, DATA ^ high)
1E53  20 44 30  xor a4, a4, a2  | a4=a4^a2
1E56  C0 20 00  memw  | Memory barrier
1E59  49 33     s32i.n a4, a3, 12  | u32[a3+12]=a4

L5  priv const SET:u32 = 0x60004008
1E5B  31 64 F9  l32r a3, 0x40380078  | a3=0x60004000 @03EC

L46  Bus.write32(SET, high)
1E5E  C0 20 00  memw  | Memory barrier
1E61  29 23     s32i.n a2, a3, 8  | u32[a3+8]=a2

L47  pulse()
1E63  E5 F8 FF  call8 0x40381a7c  | Call pulse 1DF0

L42  fn nibble(value:u32) needs { Bus } {
1E66  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1E68–1E77</code> &nbsp; <strong>quad</strong> &nbsp; · &nbsp; 16 B</summary>

[panel/panel.blood · L51](source/firmware/panel/src/panel.blood#L51) · 6 instructions

```
L51  fn quad(byte:u32) needs { Bus } {
1E68  36 41 00  entry a1, 32  | Stack 32 B

L52  nibble(byte >> 4)
1E6B  20 A4 41  srli a10, a2, 4  | a10=a2>>4
1E6E  65 FD FF  call8 0x40381ad0  | Call nibble 1E44

L53  nibble(byte)
1E71  AD 02     mov.n a10, a2  | a10=a2
1E73  25 FD FF  call8 0x40381ad0  | Call nibble 1E44

L51  fn quad(byte:u32) needs { Bus } {
1E76  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1E78–1E9B</code> &nbsp; <strong>begin</strong> &nbsp; · &nbsp; 36 B</summary>

[panel/panel.blood · L59](source/firmware/panel/src/panel.blood#L59) · 14 instructions

```
L59  fn begin(command:u32, reg:u32) needs { Bus } {
1E78  36 41 00  entry a1, 32  | Stack 32 B

L6  priv const CLEAR:u32 = 0x6000400c
1E7B  41 5C F9  l32r a4, 0x40380078  | a4=0x60004000 @03EC

L15  priv const CS:u32 = 0x1000     // GPIO12
1E7E  51 A4 F9  l32r a5, 0x4038019c  | a5=0x1000 @0510

L60  Bus.write32(CLEAR,CS)
1E81  C0 20 00  memw  | Memory barrier
1E84  59 34     s32i.n a5, a4, 12  | u32[a4+12]=a5

L61  serial(command)
1E86  AD 02     mov.n a10, a2  | a10=a2
1E88  25 F8 FF  call8 0x40381a98  | Call serial 1E0C

L62  serial(0)
1E8B  0C 0A     movi.n a10, 0  | a10=0
1E8D  E5 F7 FF  call8 0x40381a98  | Call serial 1E0C

L63  serial(reg)
1E90  AD 03     mov.n a10, a3  | a10=a3
1E92  A5 F7 FF  call8 0x40381a98  | Call serial 1E0C

L64  serial(0)
1E95  0C 0A     movi.n a10, 0  | a10=0
1E97  65 F7 FF  call8 0x40381a98  | Call serial 1E0C

L59  fn begin(command:u32, reg:u32) needs { Bus } {
1E9A  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1E9C–1EAB</code> &nbsp; <strong>end</strong> &nbsp; · &nbsp; 16 B</summary>

[panel/panel.blood · L67](source/firmware/panel/src/panel.blood#L67) · 6 instructions

```
L67  fn end() needs { Bus } { Bus.write32(SET,CS) }
1E9C  36 41 00  entry a1, 32  | Stack 32 B

L5  priv const SET:u32 = 0x60004008
1E9F  21 53 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L15  priv const CS:u32 = 0x1000     // GPIO12
1EA2  31 9B F9  l32r a3, 0x4038019c  | a3=0x1000 @0510

L67  fn end() needs { Bus } { Bus.write32(SET,CS) }
1EA5  C0 20 00  memw  | Memory barrier
1EA8  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3
1EAA  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1EAC–1EBB</code> &nbsp; <strong>command</strong> &nbsp; · &nbsp; 16 B</summary>

[panel/panel.blood · L69](source/firmware/panel/src/panel.blood#L69) · 6 instructions

```
L69  fn command(reg:u32) needs { Bus } {
1EAC  36 41 00  entry a1, 32  | Stack 32 B

L70  begin(2,reg)
1EAF  0C 2A     movi.n a10, 2  | a10=2
1EB1  BD 02     mov.n a11, a2  | a11=a2
1EB3  65 FC FF  call8 0x40381b04  | Call begin 1E78

L71  end()
1EB6  65 FE FF  call8 0x40381b28  | Call end 1E9C

L69  fn command(reg:u32) needs { Bus } {
1EB9  1D F0     retw.n  | Return

1EBB  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>1EBC–1ECF</code> &nbsp; <strong>setting</strong> &nbsp; · &nbsp; 20 B</summary>

[panel/panel.blood · L75](source/firmware/panel/src/panel.blood#L75) · 8 instructions

```
L75  fn setting(reg:u32, value:u32) needs { Bus } {
1EBC  36 41 00  entry a1, 32  | Stack 32 B

L76  begin(2,reg)
1EBF  0C 2A     movi.n a10, 2  | a10=2
1EC1  BD 02     mov.n a11, a2  | a11=a2
1EC3  65 FB FF  call8 0x40381b04  | Call begin 1E78

L77  serial(value)
1EC6  AD 03     mov.n a10, a3  | a10=a3
1EC8  25 F4 FF  call8 0x40381a98  | Call serial 1E0C

L78  end()
1ECB  25 FD FF  call8 0x40381b28  | Call end 1E9C

L75  fn setting(reg:u32, value:u32) needs { Bus } {
1ECE  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>1ED0–1FA7</code> &nbsp; <strong>initialize</strong> &nbsp; · &nbsp; 216 B</summary>

[panel/panel.blood · L81](source/firmware/panel/src/panel.blood#L81) · 82 instructions

```
L81  pub fn initialize() needs { Bus } {
1ED0  36 41 00  entry a1, 32  | Stack 32 B

L5  priv const SET:u32 = 0x60004008
1ED3  21 46 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L84  Bus.write32(SET,CS|RESET)
1ED6  31 8F F9  l32r a3, 0x403801a0  | a3=0x1002 @0514
1ED9  C0 20 00  memw  | Memory barrier
1EDC  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3

L6  priv const CLEAR:u32 = 0x6000400c
1EDE  21 43 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L16  priv const DATA:u32 = 0xf0     // GPIO4 through GPIO7
1EE1  32 A0 F0  movi a3, 240  | a3=240

L85  Bus.write32(CLEAR,DATA)
1EE4  C0 20 00  memw  | Memory barrier
1EE7  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L8  priv const CLEAR1:u32 = 0x60004018
1EE9  21 40 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L17  priv const SCK:u32 = 64        // GPIO38 in bank 1
1EEC  4C 03     movi.n a3, 64  | a3=64

L86  Bus.write32(CLEAR1,SCK)
1EEE  C0 20 00  memw  | Memory barrier
1EF1  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L87  prepare(12)
1EF3  0C CA     movi.n a10, 12  | a10=12
1EF5  65 EC FF  call8 0x40381a48  | Call prepare 1DBC

L88  prepare(1)
1EF8  0C 1A     movi.n a10, 1  | a10=1
1EFA  25 EC FF  call8 0x40381a48  | Call prepare 1DBC

L89  for pin in 4..8u32 { prepare(pin) }
1EFD  0C 83     movi.n a3, 8  | a3=8
1EFF  0C 42     movi.n a2, 4  | a2=4
1F01  37 B2 09  bgeu a2, a3, 0x40381b9a  | If a2>=a3 unsigned go 1F0E
1F04  AD 02     mov.n a10, a2  | a10=a2
1F06  65 EB FF  call8 0x40381a48  | Call prepare 1DBC
1F09  1B 22     addi.n a2, a2, 1  | a2=a2+1
1F0B  86 FC FF  j 0x40381b8d  | Jump 1F01

L90  prepare(38)
1F0E  2C 6A     movi.n a10, 38  | a10=38
1F10  A5 EA FF  call8 0x40381a48  | Call prepare 1DBC

L9  priv const ENABLE:u32 = 0x60004024
1F13  21 36 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L91  Bus.write32(ENABLE,CS|RESET|DATA)
1F16  31 80 F9  l32r a3, 0x403801a4  | a3=0x10F2 @0518
1F19  C0 20 00  memw  | Memory barrier
1F1C  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L10  priv const ENABLE1:u32 = 0x60004030
1F1E  21 33 F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L17  priv const SCK:u32 = 64        // GPIO38 in bank 1
1F21  4C 03     movi.n a3, 64  | a3=64

L92  Bus.write32(ENABLE1,SCK)
1F23  C0 20 00  memw  | Memory barrier
1F26  39 C2     s32i.n a3, a2, 48  | u32[a2+48]=a3

L93  Bus.delay_us(10000)
1F28  A1 61 F9  l32r a10, 0x40380138  | a10=0x2710 @04AC
1F2B  A5 36 FF  call8 0x40380f20  | Call delay_us 1294

L6  priv const CLEAR:u32 = 0x6000400c
1F2E  21 2F F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L14  priv const RESET:u32 = 2       // GPIO1
1F31  0C 23     movi.n a3, 2  | a3=2

L94  Bus.write32(CLEAR,RESET)
1F33  C0 20 00  memw  | Memory barrier
1F36  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L95  Bus.delay_us(200000)
1F38  A1 79 F9  l32r a10, 0x403801a8  | a10=0x30D40 @051C
1F3B  A5 35 FF  call8 0x40380f20  | Call delay_us 1294

L5  priv const SET:u32 = 0x60004008
1F3E  21 2B F9  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L14  priv const RESET:u32 = 2       // GPIO1
1F41  0C 23     movi.n a3, 2  | a3=2

L96  Bus.write32(SET,RESET)
1F43  C0 20 00  memw  | Memory barrier
1F46  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3

L97  Bus.delay_us(200000)
1F48  A1 75 F9  l32r a10, 0x403801a8  | a10=0x30D40 @051C
1F4B  A5 34 FF  call8 0x40380f20  | Call delay_us 1294

L98  command(0x11)
1F4E  1C 1A     movi.n a10, 17  | a10=17
1F50  A5 F5 FF  call8 0x40381b38  | Call command 1EAC

L99  Bus.delay_us(120000)
1F53  A1 73 F9  l32r a10, 0x403801ac  | a10=0x1D4C0 @0520
1F56  E5 33 FF  call8 0x40380f20  | Call delay_us 1294

L100  setting(0xfe,0)
1F59  A2 A0 FE  movi a10, 254  | a10=254
1F5C  0C 0B     movi.n a11, 0  | a11=0
1F5E  E5 F5 FF  call8 0x40381b48  | Call setting 1EBC

L101  setting(0xc4,0x80)
1F61  A2 A0 C4  movi a10, 196  | a10=196
1F64  B2 A0 80  movi a11, 128  | a11=128
1F67  65 F5 FF  call8 0x40381b48  | Call setting 1EBC

L102  setting(0x3a,0x55)
1F6A  3C AA     movi.n a10, 58  | a10=58
1F6C  5C 5B     movi.n a11, 85  | a11=85
1F6E  E5 F4 FF  call8 0x40381b48  | Call setting 1EBC

L103  setting(0x53,0x20)
1F71  5C 3A     movi.n a10, 83  | a10=83
1F73  2C 0B     movi.n a11, 32  | a11=32
1F75  65 F4 FF  call8 0x40381b48  | Call setting 1EBC

L104  setting(0x63,0xff)
1F78  A2 A0 63  movi a10, 99  | a10=99
1F7B  B2 A0 FF  movi a11, 255  | a11=255
1F7E  E5 F3 FF  call8 0x40381b48  | Call setting 1EBC

L105  setting(0x51,0)
1F81  5C 1A     movi.n a10, 81  | a10=81
1F83  0C 0B     movi.n a11, 0  | a11=0
1F85  65 F3 FF  call8 0x40381b48  | Call setting 1EBC

L106  setting(0x58,0)
1F88  5C 8A     movi.n a10, 88  | a10=88
1F8A  0C 0B     movi.n a11, 0  | a11=0
1F8C  E5 F2 FF  call8 0x40381b48  | Call setting 1EBC

L107  setting(0x36,0)
1F8F  3C 6A     movi.n a10, 54  | a10=54
1F91  0C 0B     movi.n a11, 0  | a11=0
1F93  A5 F2 FF  call8 0x40381b48  | Call setting 1EBC

L108  command(0x20)
1F96  2C 0A     movi.n a10, 32  | a10=32
1F98  25 F1 FF  call8 0x40381b38  | Call command 1EAC

L109  command(0x28)
1F9B  2C 8A     movi.n a10, 40  | a10=40
1F9D  E5 F0 FF  call8 0x40381b38  | Call command 1EAC

L110  setup_spi()
1FA0  65 05 00  call8 0x40381c84  | Call setup_spi 1FF8

L81  pub fn initialize() needs { Bus } {
1FA3  1D F0     retw.n  | Return

1FA5  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1FA8–1FBB</code> &nbsp; <strong>show</strong> &nbsp; · &nbsp; 20 B</summary>

[panel/panel.blood · L113](source/firmware/panel/src/panel.blood#L113) · 7 instructions

```
L113  pub fn show() needs { Bus } {
1FA8  36 41 00  entry a1, 32  | Stack 32 B

L114  command(0x29)
1FAB  2C 9A     movi.n a10, 41  | a10=41
1FAD  E5 EF FF  call8 0x40381b38  | Call command 1EAC

L115  setting(0x51,128)
1FB0  5C 1A     movi.n a10, 81  | a10=81
1FB2  B2 A0 80  movi a11, 128  | a11=128
1FB5  65 F0 FF  call8 0x40381b48  | Call setting 1EBC

L113  pub fn show() needs { Bus } {
1FB8  1D F0     retw.n  | Return

1FBA  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>1FBC–1FCF</code> &nbsp; <strong>hide</strong> &nbsp; · &nbsp; 20 B</summary>

[panel/panel.blood · L118](source/firmware/panel/src/panel.blood#L118) · 7 instructions

```
L118  pub fn hide() needs { Bus } {
1FBC  36 41 00  entry a1, 32  | Stack 32 B

L119  setting(0x51,0)
1FBF  5C 1A     movi.n a10, 81  | a10=81
1FC1  0C 0B     movi.n a11, 0  | a11=0
1FC3  A5 EF FF  call8 0x40381b48  | Call setting 1EBC

L120  command(0x28)
1FC6  2C 8A     movi.n a10, 40  | a10=40
1FC8  25 EE FF  call8 0x40381b38  | Call command 1EAC

L118  pub fn hide() needs { Bus } {
1FCB  1D F0     retw.n  | Return

1FCD  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1FD0–1FF7</code> &nbsp; <strong>window</strong> &nbsp; · &nbsp; 40 B</summary>

[panel/panel.blood · L123](source/firmware/panel/src/panel.blood#L123) · 14 instructions

```
L123  fn window(reg:u32, start:u32, stop:u32) needs { Bus } {
1FD0  36 41 00  entry a1, 32  | Stack 32 B

L124  begin(2,reg)
1FD3  0C 2A     movi.n a10, 2  | a10=2
1FD5  BD 02     mov.n a11, a2  | a11=a2
1FD7  25 EA FF  call8 0x40381b04  | Call begin 1E78

L125  serial(start >> 8)
1FDA  30 A8 41  srli a10, a3, 8  | a10=a3>>8
1FDD  E5 E2 FF  call8 0x40381a98  | Call serial 1E0C

L126  serial(start)
1FE0  AD 03     mov.n a10, a3  | a10=a3
1FE2  A5 E2 FF  call8 0x40381a98  | Call serial 1E0C

L127  serial(stop >> 8)
1FE5  40 A8 41  srli a10, a4, 8  | a10=a4>>8
1FE8  25 E2 FF  call8 0x40381a98  | Call serial 1E0C

L128  serial(stop)
1FEB  AD 04     mov.n a10, a4  | a10=a4
1FED  E5 E1 FF  call8 0x40381a98  | Call serial 1E0C

L129  end()
1FF0  A5 EA FF  call8 0x40381b28  | Call end 1E9C

L123  fn window(reg:u32, start:u32, stop:u32) needs { Bus } {
1FF3  1D F0     retw.n  | Return

1FF5  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>1FF8–20B7</code> &nbsp; <strong>setup_spi</strong> &nbsp; · &nbsp; 192 B</summary>

[panel/panel.blood · L142](source/firmware/panel/src/panel.blood#L142) · 71 instructions

```
L142  fn setup_spi() needs { Bus } {
1FF8  36 41 00  entry a1, 32  | Stack 32 B

L134  priv const PERIP_CLK:u32 = 0x600c0018
1FFB  21 EF F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
1FFE  31 EE F8  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L143  Bus.write32(PERIP_CLK,Bus.read32(PERIP_CLK) | SPI2)
2001  C0 20 00  memw  | Memory barrier
2004  38 63     l32i.n a3, a3, 24  | a3=u32[a3+24]

L136  priv const SPI2:u32 = 64
2006  4C 04     movi.n a4, 64  | a4=64

L143  Bus.write32(PERIP_CLK,Bus.read32(PERIP_CLK) | SPI2)
2008  40 33 20  or a3, a3, a4  | a3=a3|a4
200B  C0 20 00  memw  | Memory barrier
200E  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L135  priv const PERIP_RST:u32 = 0x600c0020
2010  21 EA F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
2013  31 E9 F8  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L144  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
2016  C0 20 00  memw  | Memory barrier
2019  38 83     l32i.n a3, a3, 32  | a3=u32[a3+32]

L136  priv const SPI2:u32 = 64
201B  4C 04     movi.n a4, 64  | a4=64

L144  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
201D  40 33 20  or a3, a3, a4  | a3=a3|a4
2020  C0 20 00  memw  | Memory barrier
2023  39 82     s32i.n a3, a2, 32  | u32[a2+32]=a3

L135  priv const PERIP_RST:u32 = 0x600c0020
2025  21 E4 F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
2028  31 E4 F8  l32r a3, 0x40380044  | a3=0x600C0000 @03B8

L145  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) & 0xffffffbf)
202B  C0 20 00  memw  | Memory barrier
202E  38 83     l32i.n a3, a3, 32  | a3=u32[a3+32]
2030  42 AF BF  movi a4, -65  | a4=-65
2033  40 33 10  and a3, a3, a4  | a3=a3&a4
2036  C0 20 00  memw  | Memory barrier
2039  39 82     s32i.n a3, a2, 32  | u32[a2+32]=a3

L134  priv const PERIP_CLK:u32 = 0x600c0018
203B  21 DF F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L146  if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
203E  C0 20 00  memw  | Memory barrier
2041  28 62     l32i.n a2, a2, 24  | a2=u32[a2+24]

L136  priv const SPI2:u32 = 64
2043  4C 03     movi.n a3, 64  | a3=64

L146  if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
2045  30 22 10  and a2, a2, a3  | a2=a2&a3
2048  16 F2 00  beqz a2, 0x40381ce7  | If a2==0 go 205B

L135  priv const PERIP_RST:u32 = 0x600c0020
204B  21 DB F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L146  if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
204E  C0 20 00  memw  | Memory barrier
2051  28 82     l32i.n a2, a2, 32  | a2=u32[a2+32]

L136  priv const SPI2:u32 = 64
2053  4C 03     movi.n a3, 64  | a3=64

L146  if (Bus.read32(PERIP_CLK) & SPI2) == 0 || (Bus.read32(PERIP_RST) & SPI2) != 0 { return }
2055  30 22 10  and a2, a2, a3  | a2=a2&a3
2058  16 12 00  beqz a2, 0x40381ce9  | If a2==0 go 205D
205B  1D F0     retw.n  | Return

L147  Bus.write32(CMD+0xe8,7)          // CLK_GATE: PLL 80 MHz, master clock on
205D  21 31 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2060  0C 73     movi.n a3, 7  | a3=7
2062  C0 20 00  memw  | Memory barrier
2065  32 62 3A  s32i a3, a2, 232  | u32[a2+232]=a3

L148  Bus.write32(CMD+0xe0,0)          // SLAVE: master
2068  21 2F F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
206B  0C 03     movi.n a3, 0  | a3=0
206D  C0 20 00  memw  | Memory barrier
2070  32 62 38  s32i a3, a2, 224  | u32[a2+224]=a3

L149  Bus.write32(CMD+0x08,0x208000)   // CTRL: normal MSB-first, FREAD_QUAD, WP_POL
2073  21 2C F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2076  31 2C F9  l32r a3, 0x403801b4  | a3=0x208000 @0528
2079  C0 20 00  memw  | Memory barrier
207C  39 22     s32i.n a3, a2, 8  | u32[a2+8]=a3

L150  Bus.write32(CMD+0x0c,0x1001)     // CLOCK: N=L=1, H=PRE=0, 40 MHz
207E  21 29 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2081  31 2A F9  l32r a3, 0x403801b8  | a3=0x1001 @052C
2084  C0 20 00  memw  | Memory barrier
2087  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L151  Bus.write32(CMD+0x20,0)          // MISC: idle low, SDR
2089  21 26 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
208C  0C 03     movi.n a3, 0  | a3=0
208E  C0 20 00  memw  | Memory barrier
2091  39 82     s32i.n a3, a2, 32  | u32[a2+32]=a3

L152  Bus.write32(CMD+0x14,0xb8000000) // USER1: 24-bit address
2093  21 24 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2096  31 26 F9  l32r a3, 0x403801bc  | a3=0xB8000000 @0530
2099  C0 20 00  memw  | Memory barrier
209C  39 52     s32i.n a3, a2, 20  | u32[a2+20]=a3

L153  Bus.write32(CMD+0x18,0x70000032) // USER2: 8-bit command 0x32
209E  21 21 F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
20A1  31 24 F9  l32r a3, 0x403801c0  | a3=0x70000032 @0534
20A4  C0 20 00  memw  | Memory barrier
20A7  39 62     s32i.n a3, a2, 24  | u32[a2+24]=a3

L154  Bus.write32(CMD+0x04,0x003c0000) // ADDR: left-aligned 0x003c00
20A9  21 1E F9  l32r a2, 0x403801b0  | a2=0x60024000 @0524
20AC  31 23 F9  l32r a3, 0x403801c4  | a3=0x3C0000 @0538
20AF  C0 20 00  memw  | Memory barrier
20B2  39 12     s32i.n a3, a2, 4  | u32[a2+4]=a3

L142  fn setup_spi() needs { Bus } {
20B4  1D F0     retw.n  | Return

20B6  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>20B8–20FB</code> &nbsp; <strong>route_spi</strong> &nbsp; · &nbsp; 68 B</summary>

[panel/panel.blood · L158](source/firmware/panel/src/panel.blood#L158) · 22 instructions

```
L158  fn route_spi() needs { Bus } {
20B8  36 41 00  entry a1, 32  | Stack 32 B

L161  Bus.write32(OUT_SEL+4*4,0x400 | 103)
20BB  21 20 F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20BE  32 A4 67  movi a3, 0x467  | a3=1127
20C1  C0 20 00  memw  | Memory barrier
20C4  32 62 59  s32i a3, a2, 0x164  | u32[a2+0x164]=a3

L162  Bus.write32(OUT_SEL+5*4,0x400 | 102)
20C7  21 1D F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20CA  32 A4 66  movi a3, 0x466  | a3=1126
20CD  C0 20 00  memw  | Memory barrier
20D0  32 62 5A  s32i a3, a2, 0x168  | u32[a2+0x168]=a3

L163  Bus.write32(OUT_SEL+6*4,0x400 | 105)
20D3  21 1A F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20D6  32 A4 69  movi a3, 0x469  | a3=1129
20D9  C0 20 00  memw  | Memory barrier
20DC  32 62 5B  s32i a3, a2, 0x16c  | u32[a2+0x16c]=a3

L164  Bus.write32(OUT_SEL+7*4,0x400 | 104)
20DF  21 17 F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20E2  32 A4 68  movi a3, 0x468  | a3=1128
20E5  C0 20 00  memw  | Memory barrier
20E8  32 62 5C  s32i a3, a2, 0x170  | u32[a2+0x170]=a3

L165  Bus.write32(OUT_SEL+38*4,0x400 | 101)
20EB  21 14 F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
20EE  32 A4 65  movi a3, 0x465  | a3=1125
20F1  C0 20 00  memw  | Memory barrier
20F4  32 62 7B  s32i a3, a2, 0x1ec  | u32[a2+0x1ec]=a3

L158  fn route_spi() needs { Bus } {
20F7  1D F0     retw.n  | Return

20F9  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>20FC–212B</code> &nbsp; <strong>route_gpio</strong> &nbsp; · &nbsp; 48 B</summary>

[panel/panel.blood · L169](source/firmware/panel/src/panel.blood#L169) · 17 instructions

```
L169  fn route_gpio() needs { Bus } {
20FC  36 41 00  entry a1, 32  | Stack 32 B

L170  Bus.write32(OUT_SEL+38*4,0x500)
20FF  21 0F F9  l32r a2, 0x403801c8  | a2=0x60004400 @053C
2102  32 A5 00  movi a3, 0x500  | a3=1280
2105  C0 20 00  memw  | Memory barrier
2108  32 62 7B  s32i a3, a2, 0x1ec  | u32[a2+0x1ec]=a3

L171  for pin in 4..8u32 { Bus.write32(OUT_SEL+pin*4,0x500) }
210B  0C 83     movi.n a3, 8  | a3=8
210D  0C 42     movi.n a2, 4  | a2=4
210F  37 B2 14  bgeu a2, a3, 0x40381db3  | If a2>=a3 unsigned go 2127

L12  priv const OUT_SEL:u32 = 0x60004554
2112  41 BC F8  l32r a4, 0x40380090  | a4=0x60004554 @0404

L171  for pin in 4..8u32 { Bus.write32(OUT_SEL+pin*4,0x500) }
2115  E0 52 11  slli a5, a2, 2  | a5=a2<<2
2118  5A 44     add.n a4, a4, a5  | a4=a4+a5
211A  52 A5 00  movi a5, 0x500  | a5=1280
211D  C0 20 00  memw  | Memory barrier
2120  59 04     s32i.n a5, a4, 0  | u32[a4]=a5
2122  1B 22     addi.n a2, a2, 1  | a2=a2+1
2124  C6 F9 FF  j 0x40381d9b  | Jump 210F

L169  fn route_gpio() needs { Bus } {
2127  1D F0     retw.n  | Return

2129  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>212C–2157</code> &nbsp; <strong>idle</strong> &nbsp; · &nbsp; 44 B</summary>

[panel/panel.blood · L175](source/firmware/panel/src/panel.blood#L175) · 16 instructions

```
L175  fn idle() -> bool needs { Bus } {
212C  36 41 00  entry a1, 32  | Stack 32 B

L176  for i in 0..4096u32 {
212F  31 F8 F8  l32r a3, 0x4038019c  | a3=0x1000 @0510
2132  0C 02     movi.n a2, 0  | a2=0
2134  37 B2 19  bgeu a2, a3, 0x40381ddd  | If a2>=a3 unsigned go 2151

L137  priv const CMD:u32 = 0x60024000
2137  41 FB F8  l32r a4, 0x403801b0  | a4=0x60024000 @0524

L177  if (Bus.read32(CMD) & (UPDATE | USR)) == 0 { return true }
213A  C0 20 00  memw  | Memory barrier
213D  48 04     l32i.n a4, a4, 0  | a4=u32[a4]
213F  51 00 F9  l32r a5, 0x403801cc  | a5=0x1800000 @0540
2142  50 44 10  and a4, a4, a5  | a4=a4&a5
2145  56 34 00  bnez a4, 0x40381dd8  | If a4!=0 go 214C
2148  0C 12     movi.n a2, 1  | a2=1
214A  1D F0     retw.n  | Return

L176  for i in 0..4096u32 {
214C  1B 22     addi.n a2, a2, 1  | a2=a2+1
214E  86 F8 FF  j 0x40381dc0  | Jump 2134

L179  false
2151  0C 02     movi.n a2, 0  | a2=0

L175  fn idle() -> bool needs { Bus } {
2153  1D F0     retw.n  | Return

2155  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>2158–21B3</code> &nbsp; <strong>transfer</strong> &nbsp; · &nbsp; 92 B</summary>

[panel/panel.blood · L183](source/firmware/panel/src/panel.blood#L183) · 35 instructions

```
L183  fn transfer(words:u32, first:bool) -> bool needs { Bus } {
2158  36 41 00  entry a1, 32  | Stack 32 B
215B  8D 02     mov.n a8, a2  | a8=a2
215D  2D 03     mov.n a2, a3  | a2=a3
215F  3D 08     mov.n a3, a8  | a3=a8

L186  Bus.write32(CMD+0x10,if first { 0xc80020c0 } else { 0x080020c0 })
2161  41 F0 F8  l32r a4, 0x403801b0  | a4=0x60024000 @0524
2164  16 52 00  beqz a2, 0x40381df9  | If a2==0 go 216D
2167  21 F7 F8  l32r a2, 0x403801d0  | a2=0xC80020C0 @0544
216A  86 00 00  j 0x40381dfc  | Jump 2170
216D  21 F6 F8  l32r a2, 0x403801d4  | a2=0x80020C0 @0548
2170  C0 20 00  memw  | Memory barrier
2173  29 44     s32i.n a2, a4, 16  | u32[a4+16]=a2

L187  Bus.write32(CMD+0x1c,words*32-1)
2175  21 EB F8  l32r a2, 0x403801b0  | a2=0x60024000 @0524
2178  B0 33 11  slli a3, a3, 5  | a3=a3<<5
217B  0B 33     addi.n a3, a3, -1  | a3=a3-1
217D  C0 20 00  memw  | Memory barrier
2180  39 72     s32i.n a3, a2, 28  | u32[a2+28]=a3

L137  priv const CMD:u32 = 0x60024000
2182  21 E8 F8  l32r a2, 0x403801b0  | a2=0x60024000 @0524

L138  priv const UPDATE:u32 = 0x800000
2185  31 F1 F8  l32r a3, 0x403801d8  | a3=0x800000 @054C

L188  Bus.write32(CMD,UPDATE)
2188  C0 20 00  memw  | Memory barrier
218B  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L189  if !idle() { return false }
218D  E5 F9 FF  call8 0x40381db8  | Call idle 212C
2190  56 3A 00  bnez a10, 0x40381e23  | If a10!=0 go 2197
2193  0C 02     movi.n a2, 0  | a2=0
2195  1D F0     retw.n  | Return

L190  Bus.write32(CMD+0x38,0x1000) // TRANS_DONE write-one-to-clear
2197  21 E3 F8  l32r a2, 0x403801b0  | a2=0x60024000 @0524
219A  31 DD F8  l32r a3, 0x4038019c  | a3=0x1000 @0510
219D  C0 20 00  memw  | Memory barrier
21A0  39 E2     s32i.n a3, a2, 56  | u32[a2+56]=a3

L137  priv const CMD:u32 = 0x60024000
21A2  21 E0 F8  l32r a2, 0x403801b0  | a2=0x60024000 @0524

L139  priv const USR:u32 = 0x1000000
21A5  31 EA F8  l32r a3, 0x403801dc  | a3=0x1000000 @0550

L191  Bus.write32(CMD,USR)
21A8  C0 20 00  memw  | Memory barrier
21AB  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L192  idle()
21AD  E5 F7 FF  call8 0x40381db8  | Call idle 212C
21B0  2D 0A     mov.n a2, a10  | a2=a10

L183  fn transfer(words:u32, first:bool) -> bool needs { Bus } {
21B2  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>21B4–2257</code> &nbsp; <strong>send_spi</strong> &nbsp; · &nbsp; 164 B</summary>

[panel/panel.blood · L196](source/firmware/panel/src/panel.blood#L196) · 68 instructions

```
L196  fn send_spi(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> bool needs { Bus } {
21B4  36 61 00  entry a1, 48  | Stack 48 B
21B7  8D 03     mov.n a8, a3  | a8=a3
21B9  3D 07     mov.n a3, a7  | a3=a7
21BB  7D 06     mov.n a7, a6  | a7=a6
21BD  6D 04     mov.n a6, a4  | a6=a4
21BF  4D 02     mov.n a4, a2  | a4=a2
21C1  2D 05     mov.n a2, a5  | a2=a5
21C3  5D 08     mov.n a5, a8  | a5=a8

L197  let n = 0u32
21C5  0C 0A     movi.n a10, 0  | a10=0

L198  let first = true
21C7  0C 1B     movi.n a11, 1  | a11=1

L199  for row in y..y+h {
21C9  3A 82     add.n a8, a2, a3  | a8=a2+a3
21CB  89 01     s32i.n a8, a1, 0  | u32[a1]=a8
21CD  98 01     l32i.n a9, a1, 0  | a9=u32[a1]
21CF  97 B2 71  bgeu a2, a9, 0x40381ed0  | If a2>=a9 unsigned go 2244

L200  let start = (row%16)*466+x
21D2  1C 03     movi.n a3, 16  | a3=16
21D4  30 32 E2  remu a3, a2, a3  | a3=a2%a3
21D7  C2 A1 D2  movi a12, 0x1d2  | a12=466
21DA  C0 33 82  mull a3, a3, a12  | a3=a3*a12
21DD  6A 33     add.n a3, a3, a6  | a3=a3+a6
21DF  8D 03     mov.n a8, a3  | a8=a3
21E1  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8

L201  for pair in 0..(w/2) {
21E3  0C 23     movi.n a3, 2  | a3=2
21E5  30 87 C2  quou a8, a7, a3  | a8=a7/a3
21E8  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8
21EA  0C 03     movi.n a3, 0  | a3=0
21EC  98 21     l32i.n a9, a1, 8  | a9=u32[a1+8]
21EE  97 B3 4D  bgeu a3, a9, 0x40381ecb  | If a3>=a9 unsigned go 223F

L202  let i = start + pair*2
21F1  F0 C3 11  slli a12, a3, 1  | a12=a3<<1
21F4  88 11     l32i.n a8, a1, 4  | a8=u32[a1+4]
21F6  CA D8     add.n a13, a8, a12  | a13=a8+a12

L203  let low = fb[i.to_u64()].to_u32()
21F8  CD 0D     mov.n a12, a13  | a12=a13
21FA  57 BC 54  bgeu a12, a5, 0x40381ede  | If a12>=a5 unsigned go 2252
21FD  CA CC     add.n a12, a12, a12  | a12=a12+a12
21FF  CA C4     add.n a12, a4, a12  | a12=a4+a12
2201  C2 1C 00  l16ui a12, a12, 0  | a12=u16[a12]
2204  ED 0C     mov.n a14, a12  | a14=a12

L204  let high = fb[(i+1).to_u64()].to_u32()
2206  1B CD     addi.n a12, a13, 1  | a12=a13+1
2208  57 BC 46  bgeu a12, a5, 0x40381ede  | If a12>=a5 unsigned go 2252
220B  CA CC     add.n a12, a12, a12  | a12=a12+a12
220D  CA C4     add.n a12, a4, a12  | a12=a4+a12
220F  C2 1C 00  l16ui a12, a12, 0  | a12=u16[a12]

L140  priv const FIFO:u32 = 0x60024098
2212  D1 D0 F8  l32r a13, 0x403801e0  | a13=0x60024098 @0554

L205  Bus.write32(FIFO+4*n,low | (high << 16))
2215  E0 FA 11  slli a15, a10, 2  | a15=a10<<2
2218  FA DD     add.n a13, a13, a15  | a13=a13+a15
221A  00 CC 11  slli a12, a12, 16  | a12=a12<<16
221D  C0 CE 20  or a12, a14, a12  | a12=a14|a12
2220  C0 20 00  memw  | Memory barrier
2223  C9 0D     s32i.n a12, a13, 0  | u32[a13]=a12

L206  n = n+1
2225  1B AA     addi.n a10, a10, 1  | a10=a10+1

L207  if n == 16 {
2227  1C 0C     movi.n a12, 16  | a12=16
2229  C7 9A 0D  bne a10, a12, 0x40381ec6  | If a10!=a12 go 223A

L208  if !transfer(n,first) { return false }
222C  A5 F2 FF  call8 0x40381de4  | Call transfer 2158
222F  56 3A 00  bnez a10, 0x40381ec2  | If a10!=0 go 2236
2232  0C 02     movi.n a2, 0  | a2=0
2234  1D F0     retw.n  | Return

L209  n = 0
2236  0C 0A     movi.n a10, 0  | a10=0

L210  first = false
2238  0C 0B     movi.n a11, 0  | a11=0

L201  for pair in 0..(w/2) {
223A  1B 33     addi.n a3, a3, 1  | a3=a3+1
223C  06 EB FF  j 0x40381e78  | Jump 21EC

L199  for row in y..y+h {
223F  1B 22     addi.n a2, a2, 1  | a2=a2+1
2241  06 E2 FF  j 0x40381e59  | Jump 21CD

L214  if n != 0 { return transfer(n,first) }
2244  16 6A 00  beqz a10, 0x40381eda  | If a10==0 go 224E
2247  25 F1 FF  call8 0x40381de4  | Call transfer 2158
224A  2D 0A     mov.n a2, a10  | a2=a10
224C  1D F0     retw.n  | Return

L215  true
224E  0C 12     movi.n a2, 1  | a2=1

L196  fn send_spi(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> bool needs { Bus } {
2250  1D F0     retw.n  | Return
2252  00 00 00  ill  | Trap

2255  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>2258–2277</code> &nbsp; <strong>area</strong> &nbsp; · &nbsp; 32 B</summary>

[panel/panel.blood · L218](source/firmware/panel/src/panel.blood#L218) · 14 instructions

```
L218  fn area(x:u32,y:u32,w:u32,h:u32) needs { Bus } {
2258  36 41 00  entry a1, 32  | Stack 32 B

L219  window(0x2a,x+6,x+w+5)
225B  2C AA     movi.n a10, 42  | a10=42
225D  6B B2     addi.n a11, a2, 6  | a11=a2+6
225F  4A 22     add.n a2, a2, a4  | a2=a2+a4
2261  5B C2     addi.n a12, a2, 5  | a12=a2+5
2263  E5 D6 FF  call8 0x40381c5c  | Call window 1FD0

L220  window(0x2b,y,y+h-1)
2266  2C BA     movi.n a10, 43  | a10=43
2268  5A 23     add.n a2, a3, a5  | a2=a3+a5
226A  0B C2     addi.n a12, a2, -1  | a12=a2-1
226C  BD 03     mov.n a11, a3  | a11=a3
226E  25 D6 FF  call8 0x40381c5c  | Call window 1FD0

L221  command(0x2c)
2271  2C CA     movi.n a10, 44  | a10=44
2273  A5 C3 FF  call8 0x40381b38  | Call command 1EAC

L218  fn area(x:u32,y:u32,w:u32,h:u32) needs { Bus } {
2276  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2278–2383</code> &nbsp; <strong>band</strong> &nbsp; · &nbsp; 268 B</summary>

[panel/panel.blood · L226](source/firmware/panel/src/panel.blood#L226) · 105 instructions

```
L226  pub fn band(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> u32 needs { Bus } {
2278  36 61 00  entry a1, 48  | Stack 48 B
227B  29 01     s32i.n a2, a1, 0  | u32[a1]=a2

L227  if fb.len() != 7456 || x >= 466 || y >= 466 || w == 0 || h == 0 ||
227D  21 66 F8  l32r a2, 0x403800a4  | a2=0x1D20 @0418
2280  27 93 31  bne a3, a2, 0x40381f41  | If a3!=a2 go 22B5
2283  22 A1 D2  movi a2, 0x1d2  | a2=466
2286  27 B4 2B  bgeu a4, a2, 0x40381f41  | If a4>=a2 unsigned go 22B5
2289  22 A1 D2  movi a2, 0x1d2  | a2=466
228C  27 B5 25  bgeu a5, a2, 0x40381f41  | If a5>=a2 unsigned go 22B5
228F  16 26 02  beqz a6, 0x40381f41  | If a6==0 go 22B5
2292  16 F7 01  beqz a7, 0x40381f41  | If a7==0 go 22B5

L228  w > 466-x || h > 466-y || h > 16 || ((x | w) & 1) != 0 { return 0 }
2295  22 A1 D2  movi a2, 0x1d2  | a2=466
2298  40 22 C0  sub a2, a2, a4  | a2=a2-a4
229B  67 32 16  bltu a2, a6, 0x40381f41  | If a2<a6 unsigned go 22B5
229E  22 A1 D2  movi a2, 0x1d2  | a2=466
22A1  50 22 C0  sub a2, a2, a5  | a2=a2-a5
22A4  77 32 0D  bltu a2, a7, 0x40381f41  | If a2<a7 unsigned go 22B5
22A7  1C 02     movi.n a2, 16  | a2=16
22A9  77 32 08  bltu a2, a7, 0x40381f41  | If a2<a7 unsigned go 22B5
22AC  60 24 20  or a2, a4, a6  | a2=a4|a6
22AF  20 20 04  extui a2, a2, 0, 1  | a2=a2 bit 0
22B2  16 32 00  beqz a2, 0x40381f45  | If a2==0 go 22B9
22B5  0C 02     movi.n a2, 0  | a2=0
22B7  1D F0     retw.n  | Return

L229  area(x,y,w,h)
22B9  AD 04     mov.n a10, a4  | a10=a4
22BB  BD 05     mov.n a11, a5  | a11=a5
22BD  CD 06     mov.n a12, a6  | a12=a6
22BF  DD 07     mov.n a13, a7  | a13=a7
22C1  65 F9 FF  call8 0x40381ee4  | Call area 2258

L134  priv const PERIP_CLK:u32 = 0x600c0018
22C4  21 3D F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L230  if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22C7  C0 20 00  memw  | Memory barrier
22CA  28 62     l32i.n a2, a2, 24  | a2=u32[a2+24]

L136  priv const SPI2:u32 = 64
22CC  4C 0A     movi.n a10, 64  | a10=64

L230  if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22CE  A0 22 10  and a2, a2, a10  | a2=a2&a10
22D1  16 B2 05  beqz a2, 0x40381fbc  | If a2==0 go 2330

L135  priv const PERIP_RST:u32 = 0x600c0020
22D4  21 39 F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8

L230  if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22D7  C0 20 00  memw  | Memory barrier
22DA  28 82     l32i.n a2, a2, 32  | a2=u32[a2+32]

L136  priv const SPI2:u32 = 64
22DC  4C 0A     movi.n a10, 64  | a10=64

L230  if (Bus.read32(PERIP_CLK) & SPI2) != 0 && (Bus.read32(PERIP_RST) & SPI2) == 0 {
22DE  A0 22 10  and a2, a2, a10  | a2=a2&a10
22E1  56 B2 04  bnez a2, 0x40381fbc  | If a2!=0 go 2330

L231  route_spi()
22E4  25 DD FF  call8 0x40381d44  | Call route_spi 20B8

L6  priv const CLEAR:u32 = 0x6000400c
22E7  21 41 F8  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L15  priv const CS:u32 = 0x1000     // GPIO12
22EA  A1 89 F8  l32r a10, 0x4038019c  | a10=0x1000 @0510

L232  Bus.write32(CLEAR,CS)
22ED  C0 20 00  memw  | Memory barrier
22F0  A9 32     s32i.n a10, a2, 12  | u32[a2+12]=a10

L233  let ok = send_spi(fb,x,y,w,h)
22F2  A8 01     l32i.n a10, a1, 0  | a10=u32[a1]
22F4  BD 03     mov.n a11, a3  | a11=a3
22F6  CD 04     mov.n a12, a4  | a12=a4
22F8  DD 05     mov.n a13, a5  | a13=a5
22FA  ED 06     mov.n a14, a6  | a14=a6
22FC  FD 07     mov.n a15, a7  | a15=a7
22FE  65 EB FF  call8 0x40381e40  | Call send_spi 21B4
2301  2D 0A     mov.n a2, a10  | a2=a10

L234  end()
2303  A5 B9 FF  call8 0x40381b28  | Call end 1E9C

L235  route_gpio()
2306  65 DF FF  call8 0x40381d88  | Call route_gpio 20FC

L236  if ok { return 1 }
2309  16 32 00  beqz a2, 0x40381f9c  | If a2==0 go 2310
230C  0C 12     movi.n a2, 1  | a2=1
230E  1D F0     retw.n  | Return

L135  priv const PERIP_RST:u32 = 0x600c0020
2310  21 2A F8  l32r a2, 0x40380044  | a2=0x600C0000 @03B8
2313  A1 29 F8  l32r a10, 0x40380044  | a10=0x600C0000 @03B8

L239  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
2316  C0 20 00  memw  | Memory barrier
2319  A8 8A     l32i.n a10, a10, 32  | a10=u32[a10+32]

L136  priv const SPI2:u32 = 64
231B  4C 0B     movi.n a11, 64  | a11=64

L239  Bus.write32(PERIP_RST,Bus.read32(PERIP_RST) | SPI2)
231D  B0 AA 20  or a10, a10, a11  | a10=a10|a11
2320  C0 20 00  memw  | Memory barrier
2323  A9 82     s32i.n a10, a2, 32  | u32[a2+32]=a10

L240  area(x,y,w,h)
2325  AD 04     mov.n a10, a4  | a10=a4
2327  BD 05     mov.n a11, a5  | a11=a5
2329  CD 06     mov.n a12, a6  | a12=a6
232B  DD 07     mov.n a13, a7  | a13=a7
232D  A5 F2 FF  call8 0x40381ee4  | Call area 2258

L242  begin(0x32,0x3c)
2330  3C 2A     movi.n a10, 50  | a10=50
2332  3C CB     movi.n a11, 60  | a11=60
2334  25 B4 FF  call8 0x40381b04  | Call begin 1E78

L243  for row in y..y+h {
2337  7A 85     add.n a8, a5, a7  | a8=a5+a7
2339  89 11     s32i.n a8, a1, 4  | u32[a1+4]=a8
233B  98 11     l32i.n a9, a1, 4  | a9=u32[a1+4]
233D  97 B5 38  bgeu a5, a9, 0x40382005  | If a5>=a9 unsigned go 2379

L244  let start = (row%16)*466+x
2340  1C 02     movi.n a2, 16  | a2=16
2342  20 25 E2  remu a2, a5, a2  | a2=a5%a2
2345  72 A1 D2  movi a7, 0x1d2  | a7=466
2348  70 22 82  mull a2, a2, a7  | a2=a2*a7
234B  4A 22     add.n a2, a2, a4  | a2=a2+a4

L245  for i in start..start+w {
234D  6A 82     add.n a8, a2, a6  | a8=a2+a6
234F  89 21     s32i.n a8, a1, 8  | u32[a1+8]=a8
2351  98 21     l32i.n a9, a1, 8  | a9=u32[a1+8]
2353  97 B2 1D  bgeu a2, a9, 0x40382000  | If a2>=a9 unsigned go 2374

L246  let word = fb[i.to_u64()].to_u32()
2356  7D 02     mov.n a7, a2  | a7=a2
2358  37 B7 24  bgeu a7, a3, 0x4038200c  | If a7>=a3 unsigned go 2380
235B  7A 77     add.n a7, a7, a7  | a7=a7+a7
235D  88 01     l32i.n a8, a1, 0  | a8=u32[a1]
235F  7A 78     add.n a7, a8, a7  | a7=a8+a7
2361  72 17 00  l16ui a7, a7, 0  | a7=u16[a7]

L247  quad(word)
2364  AD 07     mov.n a10, a7  | a10=a7
2366  25 B0 FF  call8 0x40381af4  | Call quad 1E68

L248  quad(word >> 8)
2369  70 A8 41  srli a10, a7, 8  | a10=a7>>8
236C  A5 AF FF  call8 0x40381af4  | Call quad 1E68

L245  for i in start..start+w {
236F  1B 22     addi.n a2, a2, 1  | a2=a2+1
2371  06 F7 FF  j 0x40381fdd  | Jump 2351

L243  for row in y..y+h {
2374  1B 55     addi.n a5, a5, 1  | a5=a5+1
2376  46 F0 FF  j 0x40381fc7  | Jump 233B

L251  end()
2379  25 B2 FF  call8 0x40381b28  | Call end 1E9C

L252  1
237C  0C 12     movi.n a2, 1  | a2=1

L226  pub fn band(fb:[u16], x:u32, y:u32, w:u32, h:u32) -> u32 needs { Bus } {
237E  1D F0     retw.n  | Return
2380  00 00 00  ill  | Trap

2383  00        Align next function to 4 bytes
```

</details>

</details>


<details>
<summary><code>2384–2703</code> &nbsp; <strong>Battery and power</strong> &nbsp; · &nbsp; 896 B · 13 functions</summary>

<details>
<summary><code>2384–23B7</code> &nbsp; <strong>configure</strong> &nbsp; · &nbsp; 52 B</summary>

[battery/battery.blood · L18](source/firmware/battery/src/battery.blood#L18) · 20 instructions

```
L18  fn configure(pin:u32) needs { Bus } {
2384  36 41 00  entry a1, 32  | Stack 32 B

L19  Bus.write32(0x60004074 + pin*4, 4)
2387  31 1E F8  l32r a3, 0x4038008c  | a3=0x60004074 @0400
238A  E0 42 11  slli a4, a2, 2  | a4=a2<<2
238D  4A 33     add.n a3, a3, a4  | a3=a3+a4
238F  0C 44     movi.n a4, 4  | a4=4
2391  C0 20 00  memw  | Memory barrier
2394  49 03     s32i.n a4, a3, 0  | u32[a3]=a4

L20  Bus.write32(0x60004554 + pin*4, 0x500)
2396  31 1B F8  l32r a3, 0x40380090  | a3=0x60004554 @0404
2399  E0 42 11  slli a4, a2, 2  | a4=a2<<2
239C  4A 33     add.n a3, a3, a4  | a3=a3+a4
239E  42 A5 00  movi a4, 0x500  | a4=1280
23A1  C0 20 00  memw  | Memory barrier
23A4  49 03     s32i.n a4, a3, 0  | u32[a3]=a4

L21  Bus.write32(0x60009004 + pin*4, 0x1b00)
23A6  31 18 F8  l32r a3, 0x40380094  | a3=0x60009004 @0408
23A9  E0 22 11  slli a2, a2, 2  | a2=a2<<2
23AC  2A 23     add.n a2, a3, a2  | a2=a3+a2
23AE  31 11 F8  l32r a3, 0x40380080  | a3=0x1B00 @03F4
23B1  C0 20 00  memw  | Memory barrier
23B4  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L18  fn configure(pin:u32) needs { Bus } {
23B6  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>23B8–23C3</code> &nbsp; <strong>wait_half</strong> &nbsp; · &nbsp; 12 B</summary>

[battery/battery.blood · L25](source/firmware/battery/src/battery.blood#L25) · 4 instructions

```
L25  fn wait_half() needs { Bus } { Bus.delay_us(5) }
23B8  36 41 00  entry a1, 32  | Stack 32 B
23BB  0C 5A     movi.n a10, 5  | a10=5
23BD  65 ED FE  call8 0x40380f20  | Call delay_us 1294
23C0  1D F0     retw.n  | Return

23C2  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>23C4–23FF</code> &nbsp; <strong>raise_clock</strong> &nbsp; · &nbsp; 60 B</summary>

[battery/battery.blood · L28](source/firmware/battery/src/battery.blood#L28) · 22 instructions

```
L28  fn raise_clock() -> bool needs { Bus } {
23C4  36 41 00  entry a1, 32  | Stack 32 B

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
23C7  21 09 F8  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L10  priv const SCL:u32 = 0x4000 // GPIO14
23CA  31 0C F8  l32r a3, 0x40380088  | a3=0x4000 @03FC

L29  Bus.write32(RELEASE,SCL)
23CD  C0 20 00  memw  | Memory barrier
23D0  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L30  for i in 0..250u32 {
23D2  32 A0 FA  movi a3, 250  | a3=250
23D5  0C 02     movi.n a2, 0  | a2=0
23D7  37 B2 1E  bgeu a2, a3, 0x40382085  | If a2>=a3 unsigned go 23F9

L13  priv const INPUT:u32 = 0x6000403c
23DA  41 04 F8  l32r a4, 0x40380078  | a4=0x60004000 @03EC

L31  if Bus.read32(INPUT) & SCL != 0 { return true }
23DD  C0 20 00  memw  | Memory barrier
23E0  48 F4     l32i.n a4, a4, 60  | a4=u32[a4+60]

L10  priv const SCL:u32 = 0x4000 // GPIO14
23E2  51 06 F8  l32r a5, 0x40380088  | a5=0x4000 @03FC

L31  if Bus.read32(INPUT) & SCL != 0 { return true }
23E5  50 44 10  and a4, a4, a5  | a4=a4&a5
23E8  16 34 00  beqz a4, 0x4038207b  | If a4==0 go 23EF
23EB  0C 12     movi.n a2, 1  | a2=1
23ED  1D F0     retw.n  | Return

L32  Bus.delay_us(1)
23EF  0C 1A     movi.n a10, 1  | a10=1
23F1  25 EA FE  call8 0x40380f20  | Call delay_us 1294

L30  for i in 0..250u32 {
23F4  1B 22     addi.n a2, a2, 1  | a2=a2+1
23F6  46 F7 FF  j 0x40382063  | Jump 23D7

L34  false
23F9  0C 02     movi.n a2, 0  | a2=0

L28  fn raise_clock() -> bool needs { Bus } {
23FB  1D F0     retw.n  | Return

23FD  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>2400–244F</code> &nbsp; <strong>start</strong> &nbsp; · &nbsp; 80 B</summary>

[battery/battery.blood · L37](source/firmware/battery/src/battery.blood#L37) · 30 instructions

```
L37  fn start() -> bool needs { Bus } {
2400  36 41 00  entry a1, 32  | Stack 32 B

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2403  21 FA F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L9  priv const SDA:u32 = 0x8000 // GPIO15
2406  31 0F F8  l32r a3, 0x403800d0  | a3=0x8000 @0444

L38  Bus.write32(RELEASE,SDA)
2409  C0 20 00  memw  | Memory barrier
240C  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L39  wait_half()
240E  A5 FA FF  call8 0x40382044  | Call wait_half 23B8

L40  if !raise_clock() { return false }
2411  25 FB FF  call8 0x40382050  | Call raise_clock 23C4
2414  56 3A 00  bnez a10, 0x403820a7  | If a10!=0 go 241B
2417  0C 02     movi.n a2, 0  | a2=0
2419  1D F0     retw.n  | Return

L41  wait_half()
241B  E5 F9 FF  call8 0x40382044  | Call wait_half 23B8

L13  priv const INPUT:u32 = 0x6000403c
241E  21 F3 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L43  if Bus.read32(INPUT) & SDA == 0 { return false }
2421  C0 20 00  memw  | Memory barrier
2424  28 F2     l32i.n a2, a2, 60  | a2=u32[a2+60]

L9  priv const SDA:u32 = 0x8000 // GPIO15
2426  31 07 F8  l32r a3, 0x403800d0  | a3=0x8000 @0444

L43  if Bus.read32(INPUT) & SDA == 0 { return false }
2429  30 22 10  and a2, a2, a3  | a2=a2&a3
242C  56 32 00  bnez a2, 0x403820bf  | If a2!=0 go 2433
242F  0C 02     movi.n a2, 0  | a2=0
2431  1D F0     retw.n  | Return

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2433  21 EE F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L9  priv const SDA:u32 = 0x8000 // GPIO15
2436  31 03 F8  l32r a3, 0x403800d0  | a3=0x8000 @0444

L44  Bus.write32(LOW,SDA)
2439  C0 20 00  memw  | Memory barrier
243C  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L45  wait_half()
243E  A5 F7 FF  call8 0x40382044  | Call wait_half 23B8

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2441  21 EA F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L10  priv const SCL:u32 = 0x4000 // GPIO14
2444  31 EE F7  l32r a3, 0x40380088  | a3=0x4000 @03FC

L46  Bus.write32(LOW,SCL)
2447  C0 20 00  memw  | Memory barrier
244A  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L47  true
244C  0C 12     movi.n a2, 1  | a2=1

L37  fn start() -> bool needs { Bus } {
244E  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2450–24A3</code> &nbsp; <strong>stop</strong> &nbsp; · &nbsp; 84 B</summary>

[battery/battery.blood · L50](source/firmware/battery/src/battery.blood#L50) · 30 instructions

```
L50  fn stop() -> bool needs { Bus } {
2450  36 41 00  entry a1, 32  | Stack 32 B

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
2453  21 E6 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L10  priv const SCL:u32 = 0x4000 // GPIO14
2456  31 E9 F7  l32r a3, 0x40380088  | a3=0x4000 @03FC

L51  Bus.write32(LOW,SCL)
2459  C0 20 00  memw  | Memory barrier
245C  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
245E  21 E3 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L9  priv const SDA:u32 = 0x8000 // GPIO15
2461  31 F8 F7  l32r a3, 0x403800d0  | a3=0x8000 @0444

L52  Bus.write32(LOW,SDA)
2464  C0 20 00  memw  | Memory barrier
2467  39 92     s32i.n a3, a2, 36  | u32[a2+36]=a3

L53  wait_half()
2469  E5 F4 FF  call8 0x40382044  | Call wait_half 23B8

L54  let high = raise_clock()
246C  65 F5 FF  call8 0x40382050  | Call raise_clock 23C4
246F  2D 0A     mov.n a2, a10  | a2=a10

L55  wait_half()
2471  65 F4 FF  call8 0x40382044  | Call wait_half 23B8

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2474  31 DE F7  l32r a3, 0x40380078  | a3=0x60004000 @03EC

L9  priv const SDA:u32 = 0x8000 // GPIO15
2477  41 F3 F7  l32r a4, 0x403800d0  | a4=0x8000 @0444

L56  Bus.write32(RELEASE,SDA)
247A  C0 20 00  memw  | Memory barrier
247D  49 A3     s32i.n a4, a3, 40  | u32[a3+40]=a4

L57  wait_half()
247F  A5 F3 FF  call8 0x40382044  | Call wait_half 23B8

L58  high && (Bus.read32(INPUT) & (SDA | SCL)) == (SDA | SCL)
2482  0C 03     movi.n a3, 0  | a3=0
2484  16 52 01  beqz a2, 0x40382129  | If a2==0 go 249D

L13  priv const INPUT:u32 = 0x6000403c
2487  21 D9 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L58  high && (Bus.read32(INPUT) & (SDA | SCL)) == (SDA | SCL)
248A  C0 20 00  memw  | Memory barrier
248D  28 F2     l32i.n a2, a2, 60  | a2=u32[a2+60]
248F  41 32 F8  l32r a4, 0x403801e4  | a4=0xC000 @0558
2492  40 22 10  and a2, a2, a4  | a2=a2&a4
2495  41 30 F8  l32r a4, 0x403801e4  | a4=0xC000 @0558
2498  47 92 01  bne a2, a4, 0x40382129  | If a2!=a4 go 249D
249B  0C 13     movi.n a3, 1  | a3=1

L50  fn stop() -> bool needs { Bus } {
249D  2D 03     mov.n a2, a3  | a2=a3
249F  1D F0     retw.n  | Return

24A1  00 00 00  Align next function to 4 bytes
```

</details>


<details>
<summary><code>24A4–24EF</code> &nbsp; <strong>bit</strong> &nbsp; · &nbsp; 76 B</summary>

[battery/battery.blood · L63](source/firmware/battery/src/battery.blood#L63) · 28 instructions

```
L63  fn bit(high:bool) -> i32 needs { Bus } {
24A4  36 41 00  entry a1, 32  | Stack 32 B

L64  Bus.write32(if high { RELEASE } else { LOW }, SDA)
24A7  16 52 00  beqz a2, 0x4038213c  | If a2==0 go 24B0
24AA  21 2C F8  l32r a2, 0x403801e8  | a2=0x60004028 @055C
24AD  86 00 00  j 0x4038213f  | Jump 24B3
24B0  21 2C F8  l32r a2, 0x403801ec  | a2=0x60004024 @0560

L9  priv const SDA:u32 = 0x8000 // GPIO15
24B3  31 E4 F7  l32r a3, 0x403800d0  | a3=0x8000 @0444

L64  Bus.write32(if high { RELEASE } else { LOW }, SDA)
24B6  C0 20 00  memw  | Memory barrier
24B9  39 02     s32i.n a3, a2, 0  | u32[a2]=a3

L65  wait_half()
24BB  E5 EF FF  call8 0x40382044  | Call wait_half 23B8

L66  if !raise_clock() { return -1 }
24BE  65 F0 FF  call8 0x40382050  | Call raise_clock 23C4
24C1  56 3A 00  bnez a10, 0x40382154  | If a10!=0 go 24C8
24C4  7C F2     movi.n a2, -1  | a2=-1
24C6  1D F0     retw.n  | Return

L67  wait_half()
24C8  E5 EE FF  call8 0x40382044  | Call wait_half 23B8

L13  priv const INPUT:u32 = 0x6000403c
24CB  21 C8 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L68  let sampled = if Bus.read32(INPUT) & SDA == 0 { 0i32 } else { 1i32 }
24CE  C0 20 00  memw  | Memory barrier
24D1  28 F2     l32i.n a2, a2, 60  | a2=u32[a2+60]

L9  priv const SDA:u32 = 0x8000 // GPIO15
24D3  31 DC F7  l32r a3, 0x403800d0  | a3=0x8000 @0444

L68  let sampled = if Bus.read32(INPUT) & SDA == 0 { 0i32 } else { 1i32 }
24D6  30 22 10  and a2, a2, a3  | a2=a2&a3
24D9  56 42 00  bnez a2, 0x4038216d  | If a2!=0 go 24E1
24DC  0C 02     movi.n a2, 0  | a2=0
24DE  46 00 00  j 0x4038216f  | Jump 24E3
24E1  0C 12     movi.n a2, 1  | a2=1

L11  priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
24E3  31 C2 F7  l32r a3, 0x40380078  | a3=0x60004000 @03EC

L10  priv const SCL:u32 = 0x4000 // GPIO14
24E6  41 C5 F7  l32r a4, 0x40380088  | a4=0x4000 @03FC

L69  Bus.write32(LOW,SCL)
24E9  C0 20 00  memw  | Memory barrier
24EC  49 93     s32i.n a4, a3, 36  | u32[a3+36]=a4

L63  fn bit(high:bool) -> i32 needs { Bus } {
24EE  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>24F0–2543</code> &nbsp; <strong>send</strong> &nbsp; · &nbsp; 84 B</summary>

[battery/battery.blood · L74](source/firmware/battery/src/battery.blood#L74) · 34 instructions

```
L74  fn send(byte:u32) -> bool needs { Bus } {
24F0  36 41 00  entry a1, 32  | Stack 32 B
24F3  4D 02     mov.n a4, a2  | a4=a2

L75  for i in 0..8u32 {
24F5  0C 85     movi.n a5, 8  | a5=8
24F7  0C 02     movi.n a2, 0  | a2=0
24F9  57 B2 39  bgeu a2, a5, 0x403821c2  | If a2>=a5 unsigned go 2536

L76  let high = byte & (128 >> i) != 0
24FC  32 A0 80  movi a3, 128  | a3=128
24FF  00 02 40  ssr a2  | Set right shift to a2&31
2502  30 30 91  srl a3, a3  | a3=a3>>shift
2505  30 34 10  and a3, a4, a3  | a3=a4&a3
2508  56 43 00  bnez a3, 0x4038219c  | If a3!=0 go 2510
250B  0C 03     movi.n a3, 0  | a3=0
250D  46 00 00  j 0x4038219e  | Jump 2512
2510  0C 13     movi.n a3, 1  | a3=1

L77  let value = bit(high)
2512  AD 03     mov.n a10, a3  | a10=a3
2514  E5 F8 FF  call8 0x40382130  | Call bit 24A4
2517  6D 0A     mov.n a6, a10  | a6=a10

L78  if value < 0 || ((value == 1) != high) { return false }
2519  0C 07     movi.n a7, 0  | a7=0
251B  77 26 0E  blt a6, a7, 0x403821b9  | If a6<a7 signed go 252D
251E  0C 17     movi.n a7, 1  | a7=1
2520  77 16 04  beq a6, a7, 0x403821b4  | If a6==a7 go 2528
2523  0C 06     movi.n a6, 0  | a6=0
2525  46 00 00  j 0x403821b6  | Jump 252A
2528  0C 16     movi.n a6, 1  | a6=1
252A  37 16 03  beq a6, a3, 0x403821bd  | If a6==a3 go 2531
252D  0C 02     movi.n a2, 0  | a2=0
252F  1D F0     retw.n  | Return

L75  for i in 0..8u32 {
2531  1B 22     addi.n a2, a2, 1  | a2=a2+1
2533  86 F0 FF  j 0x40382185  | Jump 24F9

L80  bit(true) == 0
2536  0C 1A     movi.n a10, 1  | a10=1
2538  A5 F6 FF  call8 0x40382130  | Call bit 24A4
253B  0C 02     movi.n a2, 0  | a2=0
253D  56 1A 00  bnez a10, 0x403821ce  | If a10!=0 go 2542
2540  0C 12     movi.n a2, 1  | a2=1

L74  fn send(byte:u32) -> bool needs { Bus } {
2542  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2544–257B</code> &nbsp; <strong>receive</strong> &nbsp; · &nbsp; 56 B</summary>

[battery/battery.blood · L84](source/firmware/battery/src/battery.blood#L84) · 23 instructions

```
L84  fn receive() -> i32 needs { Bus } {
2544  36 41 00  entry a1, 32  | Stack 32 B

L85  let value = 0i32
2547  0C 02     movi.n a2, 0  | a2=0

L86  for i in 0..8u32 {
2549  0C 84     movi.n a4, 8  | a4=8
254B  0C 03     movi.n a3, 0  | a3=0
254D  47 B3 19  bgeu a3, a4, 0x403821f6  | If a3>=a4 unsigned go 256A

L87  let next = bit(true)
2550  0C 1A     movi.n a10, 1  | a10=1
2552  25 F5 FF  call8 0x40382130  | Call bit 24A4
2555  5D 0A     mov.n a5, a10  | a5=a10

L88  if next < 0 { return -1 }
2557  0C 06     movi.n a6, 0  | a6=0
2559  67 A5 03  bge a5, a6, 0x403821ec  | If a5>=a6 signed go 2560
255C  7C F2     movi.n a2, -1  | a2=-1
255E  1D F0     retw.n  | Return

L89  value = value*2 + next
2560  F0 22 11  slli a2, a2, 1  | a2=a2<<1
2563  5A 22     add.n a2, a2, a5  | a2=a2+a5

L86  for i in 0..8u32 {
2565  1B 33     addi.n a3, a3, 1  | a3=a3+1
2567  86 F8 FF  j 0x403821d9  | Jump 254D

L92  if bit(true) != 1 { return -1 }
256A  0C 1A     movi.n a10, 1  | a10=1
256C  65 F3 FF  call8 0x40382130  | Call bit 24A4
256F  0C 13     movi.n a3, 1  | a3=1
2571  37 1A 03  beq a10, a3, 0x40382204  | If a10==a3 go 2578
2574  7C F2     movi.n a2, -1  | a2=-1
2576  1D F0     retw.n  | Return

L84  fn receive() -> i32 needs { Bus } {
2578  1D F0     retw.n  | Return

257A  00 00     Align next function to 4 bytes
```

</details>


<details>
<summary><code>257C–25DF</code> &nbsp; <strong>transaction</strong> &nbsp; · &nbsp; 100 B</summary>

[battery/battery.blood · L97](source/firmware/battery/src/battery.blood#L97) · 38 instructions

```
L97  fn transaction(address:u32, reg:u32, data:i32) -> i32 needs { Bus } {
257C  36 41 00  entry a1, 32  | Stack 32 B
257F  5D 03     mov.n a5, a3  | a5=a3
2581  3D 02     mov.n a3, a2  | a3=a2

L98  if !start() {
2583  E5 E7 FF  call8 0x4038208c  | Call start 2400
2586  56 EA 00  bnez a10, 0x40382224  | If a10!=0 go 2598

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
2589  21 98 F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L99  Bus.write32(RELEASE,SCL | SDA)
258C  31 F3 F7  l32r a3, 0x403801e4  | a3=0xC000 @0558
258F  C0 20 00  memw  | Memory barrier
2592  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L100  return -1
2594  7C F2     movi.n a2, -1  | a2=-1
2596  1D F0     retw.n  | Return

L102  let result = -1i32
2598  7C F2     movi.n a2, -1  | a2=-1

L103  if send(address*2) && send(reg) {
259A  F0 A3 11  slli a10, a3, 1  | a10=a3<<1
259D  25 F5 FF  call8 0x4038217c  | Call send 24F0
25A0  16 FA 02  beqz a10, 0x4038225f  | If a10==0 go 25D3
25A3  AD 05     mov.n a10, a5  | a10=a5
25A5  A5 F4 FF  call8 0x4038217c  | Call send 24F0
25A8  16 7A 02  beqz a10, 0x4038225f  | If a10==0 go 25D3

L104  if data >= 0 {
25AB  0C 05     movi.n a5, 0  | a5=0
25AD  57 24 0C  blt a4, a5, 0x40382249  | If a4<a5 signed go 25BD

L105  if send(data.to_u32()) { result = 0 }
25B0  AD 04     mov.n a10, a4  | a10=a4
25B2  E5 F3 FF  call8 0x4038217c  | Call send 24F0
25B5  16 1A 00  beqz a10, 0x40382246  | If a10==0 go 25BA
25B8  0C 02     movi.n a2, 0  | a2=0

L104  if data >= 0 {
25BA  46 05 00  j 0x4038225f  | Jump 25D3

L106  } else if start() && send(address*2+1) {
25BD  25 E4 FF  call8 0x4038208c  | Call start 2400
25C0  16 FA 00  beqz a10, 0x4038225f  | If a10==0 go 25D3
25C3  F0 33 11  slli a3, a3, 1  | a3=a3<<1
25C6  1B A3     addi.n a10, a3, 1  | a10=a3+1
25C8  65 F2 FF  call8 0x4038217c  | Call send 24F0
25CB  16 4A 00  beqz a10, 0x4038225f  | If a10==0 go 25D3

L107  result = receive()
25CE  65 F7 FF  call8 0x403821d0  | Call receive 2544
25D1  2D 0A     mov.n a2, a10  | a2=a10

L110  if !stop() { return -1 }
25D3  E5 E7 FF  call8 0x403820dc  | Call stop 2450
25D6  56 3A 00  bnez a10, 0x40382269  | If a10!=0 go 25DD
25D9  7C F2     movi.n a2, -1  | a2=-1
25DB  1D F0     retw.n  | Return

L97  fn transaction(address:u32, reg:u32, data:i32) -> i32 needs { Bus } {
25DD  1D F0     retw.n  | Return

25DF  00        Align next function to 4 bytes
```

</details>


<details>
<summary><code>25E0–25EF</code> &nbsp; <strong>read</strong> &nbsp; · &nbsp; 16 B</summary>

[battery/battery.blood · L114](source/firmware/battery/src/battery.blood#L114) · 7 instructions

```
L114  fn read(address:u32, reg:u32) -> i32 needs { Bus } {
25E0  36 41 00  entry a1, 32  | Stack 32 B

L115  transaction(address,reg,-1)
25E3  7C FC     movi.n a12, -1  | a12=-1
25E5  AD 02     mov.n a10, a2  | a10=a2
25E7  BD 03     mov.n a11, a3  | a11=a3
25E9  25 F9 FF  call8 0x40382208  | Call transaction 257C
25EC  2D 0A     mov.n a2, a10  | a2=a10

L114  fn read(address:u32, reg:u32) -> i32 needs { Bus } {
25EE  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>25F0–268F</code> &nbsp; <strong>battery_init</strong> &nbsp; · &nbsp; 160 B</summary>

[battery/battery.blood · L121](source/firmware/battery/src/battery.blood#L121) · 63 instructions

```
L121  pub fn battery_init() needs { Bus } {
25F0  36 41 00  entry a1, 32  | Stack 32 B

L12  priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
25F3  21 7E F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC

L122  Bus.write32(RELEASE,SCL | SDA)
25F6  31 D8 F7  l32r a3, 0x403801e4  | a3=0xC000 @0558
25F9  C0 20 00  memw  | Memory barrier
25FC  39 A2     s32i.n a3, a2, 40  | u32[a2+40]=a3

L123  Bus.write32(0x6000400c,SCL | SDA)
25FE  21 7B F7  l32r a2, 0x40380078  | a2=0x60004000 @03EC
2601  31 D5 F7  l32r a3, 0x403801e4  | a3=0xC000 @0558
2604  C0 20 00  memw  | Memory barrier
2607  39 32     s32i.n a3, a2, 12  | u32[a2+12]=a3

L124  configure(15)
2609  0C FA     movi.n a10, 15  | a10=15
260B  A5 D7 FF  call8 0x40382010  | Call configure 2384

L125  configure(14)
260E  0C EA     movi.n a10, 14  | a10=14
2610  25 D7 FF  call8 0x40382010  | Call configure 2384

L126  if read(0x6b,0) == 5 {
2613  A2 A0 6B  movi a10, 107  | a10=107
2616  0C 0B     movi.n a11, 0  | a11=0
2618  65 FC FF  call8 0x4038226c  | Call read 25E0
261B  0C 52     movi.n a2, 5  | a2=5
261D  27 9A 38  bne a10, a2, 0x403822e5  | If a10!=a2 go 2659

L127  let r8 = read(0x6b,8)
2620  A2 A0 6B  movi a10, 107  | a10=107
2623  0C 8B     movi.n a11, 8  | a11=8
2625  A5 FB FF  call8 0x4038226c  | Call read 25E0
2628  2D 0A     mov.n a2, a10  | a2=a10

L128  if r8 >= 0 { let _ = transaction(0x6b,8,r8 & 252) }
262A  0C 03     movi.n a3, 0  | a3=0
262C  37 22 0D  blt a2, a3, 0x403822c9  | If a2<a3 signed go 263D
262F  A2 A0 6B  movi a10, 107  | a10=107
2632  0C 8B     movi.n a11, 8  | a11=8
2634  32 A0 FC  movi a3, 252  | a3=252
2637  30 C2 10  and a12, a2, a3  | a12=a2&a3
263A  25 F4 FF  call8 0x40382208  | Call transaction 257C

L129  let r2 = read(0x6b,2)
263D  A2 A0 6B  movi a10, 107  | a10=107
2640  0C 2B     movi.n a11, 2  | a11=2
2642  E5 F9 FF  call8 0x4038226c  | Call read 25E0
2645  2D 0A     mov.n a2, a10  | a2=a10

L130  if r2 >= 0 { let _ = transaction(0x6b,2,r2 | 2) }
2647  0C 03     movi.n a3, 0  | a3=0
2649  37 22 0C  blt a2, a3, 0x403822e5  | If a2<a3 signed go 2659
264C  A2 A0 6B  movi a10, 107  | a10=107
264F  0C 2B     movi.n a11, 2  | a11=2
2651  0C 23     movi.n a3, 2  | a3=2
2653  30 C2 20  or a12, a2, a3  | a12=a2|a3
2656  65 F2 FF  call8 0x40382208  | Call transaction 257C

L132  if read(0x40,1) >= 0 {
2659  4C 0A     movi.n a10, 64  | a10=64
265B  0C 1B     movi.n a11, 1  | a11=1
265D  25 F8 FF  call8 0x4038226c  | Call read 25E0
2660  0C 02     movi.n a2, 0  | a2=0
2662  27 2A 28  blt a10, a2, 0x4038231a  | If a10<a2 signed go 268E

L133  for r in 0x47u32..0x4du32 { let _ = transaction(0x40,r,255) }
2665  4C D3     movi.n a3, 77  | a3=77
2667  4C 72     movi.n a2, 71  | a2=71
2669  37 B2 0E  bgeu a2, a3, 0x40382307  | If a2>=a3 unsigned go 267B
266C  4C 0A     movi.n a10, 64  | a10=64
266E  C2 A0 FF  movi a12, 255  | a12=255
2671  BD 02     mov.n a11, a2  | a11=a2
2673  A5 F0 FF  call8 0x40382208  | Call transaction 257C
2676  1B 22     addi.n a2, a2, 1  | a2=a2+1
2678  46 FB FF  j 0x403822f5  | Jump 2669

L134  let _ = transaction(0x40,1,127)
267B  4C 0A     movi.n a10, 64  | a10=64
267D  0C 1B     movi.n a11, 1  | a11=1
267F  C2 A0 7F  movi a12, 127  | a12=127
2682  A5 EF FF  call8 0x40382208  | Call transaction 257C

L135  let _ = transaction(0x40,6,7)
2685  4C 0A     movi.n a10, 64  | a10=64
2687  0C 6B     movi.n a11, 6  | a11=6
2689  0C 7C     movi.n a12, 7  | a12=7
268B  25 EF FF  call8 0x40382208  | Call transaction 257C

L121  pub fn battery_init() needs { Bus } {
268E  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>2690–26B3</code> &nbsp; <strong>battery_only</strong> &nbsp; · &nbsp; 36 B</summary>

[battery/battery.blood · L140](source/firmware/battery/src/battery.blood#L140) · 15 instructions

```
L140  pub fn battery_only() -> i32 needs { Bus } {
2690  36 41 00  entry a1, 32  | Stack 32 B

L14  priv const PMIC:u32 = 0x34
2693  3C 4A     movi.n a10, 52  | a10=52

L141  let value = read(PMIC,0)
2695  0C 0B     movi.n a11, 0  | a11=0
2697  A5 F4 FF  call8 0x4038226c  | Call read 25E0
269A  2D 0A     mov.n a2, a10  | a2=a10

L142  if value >= 0 && (value & 40) == 8 { 1 } else { 0 }
269C  0C 03     movi.n a3, 0  | a3=0
269E  37 22 0E  blt a2, a3, 0x4038233c  | If a2<a3 signed go 26B0
26A1  2C 83     movi.n a3, 40  | a3=40
26A3  30 22 10  and a2, a2, a3  | a2=a2&a3
26A6  0C 83     movi.n a3, 8  | a3=8
26A8  37 92 04  bne a2, a3, 0x4038233c  | If a2!=a3 go 26B0
26AB  0C 12     movi.n a2, 1  | a2=1
26AD  46 00 00  j 0x4038233e  | Jump 26B2
26B0  0C 02     movi.n a2, 0  | a2=0

L140  pub fn battery_only() -> i32 needs { Bus } {
26B2  1D F0     retw.n  | Return
```

</details>


<details>
<summary><code>26B4–2703</code> &nbsp; <strong>battery_percent</strong> &nbsp; · &nbsp; 80 B</summary>

[battery/battery.blood · L146](source/firmware/battery/src/battery.blood#L146) · 32 instructions

```
L146  pub fn battery_percent() -> i32 needs { Bus } {
26B4  36 41 00  entry a1, 32  | Stack 32 B

L14  priv const PMIC:u32 = 0x34
26B7  3C 4A     movi.n a10, 52  | a10=52

L147  let status = read(PMIC,0)
26B9  0C 0B     movi.n a11, 0  | a11=0
26BB  65 F2 FF  call8 0x4038226c  | Call read 25E0
26BE  2D 0A     mov.n a2, a10  | a2=a10

L148  if status < 0 || (status & 8) == 0 { return -1 }
26C0  0C 03     movi.n a3, 0  | a3=0
26C2  37 22 07  blt a2, a3, 0x40382359  | If a2<a3 signed go 26CD
26C5  0C 83     movi.n a3, 8  | a3=8
26C7  30 22 10  and a2, a2, a3  | a2=a2&a3
26CA  56 32 00  bnez a2, 0x4038235d  | If a2!=0 go 26D1
26CD  7C F2     movi.n a2, -1  | a2=-1
26CF  1D F0     retw.n  | Return

L14  priv const PMIC:u32 = 0x34
26D1  3C 4A     movi.n a10, 52  | a10=52

L149  let gauge = read(PMIC,0x18)
26D3  1C 8B     movi.n a11, 24  | a11=24
26D5  A5 F0 FF  call8 0x4038226c  | Call read 25E0
26D8  2D 0A     mov.n a2, a10  | a2=a10

L150  if gauge < 0 || (gauge & 8) == 0 { return -1 }
26DA  0C 03     movi.n a3, 0  | a3=0
26DC  37 22 07  blt a2, a3, 0x40382373  | If a2<a3 signed go 26E7
26DF  0C 83     movi.n a3, 8  | a3=8
26E1  30 22 10  and a2, a2, a3  | a2=a2&a3
26E4  56 32 00  bnez a2, 0x40382377  | If a2!=0 go 26EB
26E7  7C F2     movi.n a2, -1  | a2=-1
26E9  1D F0     retw.n  | Return

L14  priv const PMIC:u32 = 0x34
26EB  3C 4A     movi.n a10, 52  | a10=52

L151  let percent = read(PMIC,0xa4)
26ED  B2 A0 A4  movi a11, 164  | a11=164
26F0  E5 EE FF  call8 0x4038226c  | Call read 25E0
26F3  2D 0A     mov.n a2, a10  | a2=a10

L152  if percent > 100 { -1 } else { percent }
26F5  32 A0 64  movi a3, 100  | a3=100
26F8  27 A3 04  bge a3, a2, 0x4038238c  | If a3>=a2 signed go 2700
26FB  7C F2     movi.n a2, -1  | a2=-1
26FD  C6 FF FF  j 0x4038238c  | Jump 2700

L146  pub fn battery_percent() -> i32 needs { Bus } {
2700  1D F0     retw.n  | Return

2702  00 00     Align next function to 4 bytes
```

</details>

</details>


<details>
<summary><code>2704–2C73</code> &nbsp; <strong>Font rasterizer</strong> &nbsp; · &nbsp; 1,392 B · 2 functions</summary>

<details>
<summary><code>2704–2AD3</code> &nbsp; <strong>stroke</strong> &nbsp; · &nbsp; 976 B</summary>

[standard/main.blood · L15](source/standard/src/main.blood#L15) · 370 instructions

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

[standard/main.blood · L71](source/standard/src/main.blood#L71) · 171 instructions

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

### Raw hex

The 714 rows each contain 16 bytes. The right column shows printable ASCII, with a dot for each non-printable byte. The first byte `E9` identifies an ESP image. The next byte `02` tells the ROM to load two segments.

```
00000000  E9 02 02 5F F8 01 38 40  EE 00 00 00 09 00 00 00  |..._..8@........|
00000010  00 FF FF 00 00 00 00 01  00 80 C9 3F 4C 03 00 00  |...........?L...|
00000020  00 00 0B 0B 13 13 10 58  57 17 58 57 57 58 57 58  |.......XW.XWWXWX|
00000030  58 25 1D 19 1E E9 0F 74  0A 16 0C 20 21 1A 69 28  |X%.....t... !.i(|
```

Bytes 4–7 read `F8 01 38 40`. That gives the entry address `0x403801F8`. After the headers, data and shared constants, the processor starts with `36 81 00` at file offset `056C`.

<details>
<summary><strong>Browse all 714 rows</strong> · 16 bytes per row, grouped into 512-byte pages</summary>

<details>
<summary><code>0000–01FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00000000  E9 02 02 5F F8 01 38 40  EE 00 00 00 09 00 00 00  |..._..8@........|
00000010  00 FF FF 00 00 00 00 01  00 80 C9 3F 4C 03 00 00  |...........?L...|
00000020  00 00 0B 0B 13 13 10 58  57 17 58 57 57 58 57 58  |.......XW.XWWXWX|
00000030  58 25 1D 19 1E E9 0F 74  0A 16 0C 20 21 1A 69 28  |X%.....t... !.i(|
00000040  69 69 28 68 69 68 69 69  3A 10 1D 11 E4 25 2E 10  |ii(hihii:....%..|
00000050  06 11 FA 25 4A 40 16 16  09 0A 06 4C 4C 4C 4C 4C  |...%J@.....LLLLL|
00000060  4C 4C 0B 4C 4C 3A 05 08  06 F8 08 2E 05 02 06 FE  |LL.LL:..........|
00000070  08 20 05 01 06 00 08 4C  09 0C 0A F5 07 41 0B 0C  |. .....L.....A..|
00000080  0C F5 07 50 0A 0C 0B F5  07 52 0B 0C 0C F5 07 45  |...P.....R.....E|
00000090  0A 0C 0B F5 07 53 0A 0C  0B F4 07 54 0A 0C 0B F5  |.....S.....T....|
000000A0  07 55 0B 0C 0C F5 07 4D  0D 0C 0E F5 07 53 45 16  |.U.....M.....SE.|
000000B0  0C 2D 2D 25 7A 38 39 7A  38 B9 7A 78 7A 7A 3A 17  |.--%z89z8.zxzz:.|
000000C0  28 18 D8 38 2E 17 09 18  F8 38 F7 AE 16 0C 0D 0E  |(..8.....8......|
000000D0  09 51 10 51 51 10 51 51  10 51 51 3A 07 0C 08 F5  |.Q.QQ.QQ.QQ:....|
000000E0  10 2E 07 03 08 FE 10 19  7D 86 9A 07 B0 0C C5 15  |........}.......|
000000F0  D2 21 DC 31 DE 40 DC 4F  D2 60 C5 6B B0 74 9A 78  |.!.1.@.O.`.k.t.x|
00000100  7D 7A 61 78 4A 74 36 6B  28 60 20 4F 1E 40 20 31  |}zaxJt6k(` O.@ 1|
00000110  28 21 36 15 4A 0C 61 07  7D 06 06 33 9B 5B 1B 77  |(!6.J.a.}..3.[.w|
00000120  17 89 0E 8F 02 8F 7F 12  28 A7 2C 1B 3B 10 52 09  |........(.,.;.R.|
00000130  70 06 8E 07 AF 0B C4 12  D0 1C D2 26 CC 31 BC 3A  |p..........&.1.:|
00000140  9F 45 50 5B 37 65 2A 6F  22 7B DB 7B 1C 27 A2 30  |.EP[7e*o"{.{.'.0|
00000150  17 40 0D 5C 08 7F 06 9F  07 B9 0D C9 15 CE 1F C9  |.@.\............|
00000160  29 BC 31 A7 37 89 3B 70  3B 92 3B AF 3F C7 45 D6  |).1.7.;p;.;.?.E.|
00000170  4E DA 59 D6 64 C6 6F AB  76 8E 7A 6C 7A 4B 77 33  |N.Y.d.o.v.zlzKw3|
00000180  6F 23 63 1F 5A 04 AE FF  AE 04 1A 59 E4 59 13 CF  |o#c.Z......Y.Y..|
00000190  85 42 05 28 3C 40 34 5D  2F 81 2D A3 30 BE 37 D1  |.B.(<@4]/.-.0.7.|
000001A0  41 D8 4C D8 5A CF 67 B9  71 A2 77 7E 7A 5E 79 40  |A.L.Z.g.q.w~z^y@|
000001B0  75 2A 6B 1F 5D 1E D4 9C  C8 12 B5 0B 9A 07 77 06  |u*k.].........w.|
000001C0  59 09 40 10 30 1A 23 2B  20 3F 22 53 2B 64 3B 6E  |Y.@.0.#+ ?"S+d;n|
000001D0  50 75 6A 79 8B 7A AB 77  C3 70 D5 66 DE 5B DD 4E  |Pujy.z.w.p.f.[.N|
000001E0  D3 43 BC 39 A3 34 83 32  68 34 4C 38 36 41 28 4D  |.C.9.4.2h4L86A(M|
000001F0  26 58 07 20 85 D2 05 A5  20 86 37 6D 4F 5E 67 53  |&X. .... .7mO^gS|
```

</details>


<details>
<summary><code>0200–03FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00000200  7F 25 7D BB 5D 39 42 33  30 2B 2A 22 2E 17 3B 0F  |.%}.]9B30+*"..;.|
00000210  50 09 66 07 7D 06 94 07  AB 09 C0 0F CD 17 D0 22  |P.f.}.........."|
00000220  CA 2B B8 33 9E 39 7D 3B  5B 3C 3F 42 2A 4A 21 54  |.+.3.9};[<?B*J!T|
00000230  21 60 2A 6B 3D 73 58 78  7D 7A A3 78 BD 73 D0 6B  |!`*k=sXx}z.x.s.k|
00000240  D9 60 D9 54 D0 4A BC 42  9F 3C 7D 3B 1E 27 E4 33  |.`.T.J.B.<};.'.3|
00000250  6E 46 75 61 79 83 7A A2  77 BB 70 CB 66 D8 55 DB  |nFuay.z.w.p.f.U.|
00000260  41 D9 2D D0 1C C0 12 AB  0B 90 07 70 06 50 09 38  |A.-........p.P.8|
00000270  10 26 1A 1D 25 1E 32 28  3D 3F 47 58 4C 77 4E 93  |.&..%.2(=?GXLwN.|
00000280  4C AF 48 C5 3F D3 33 D5  28 18 B9 81 3E 7C 42 87  |L.H.?.3.(...>|B.|
00000290  59 0C 66 19 66 2C 59 38  42 3C 29 38 1D 2B 1D 19  |Y.f.f,Y8B<)8.+..|
000002A0  29 0C 42 07 BD C2 D4 46  E2 53 E2 66 D4 73 BD 77  |).B....F.S.f.s.w|
000002B0  A6 73 98 66 98 53 A6 46  BD 42 04 79 81 79 12 79  |.s.f.S.F.B.y.y.y|
000002C0  EE 79 7E 02 79 86 79 7A  00 03 30 83 30 74 EC 74  |.y~.y.yz..0.0t.t|
000002D0  05 10 F5 7B 05 E2 75 36  CD BD 4D 08 2C F5 2C 05  |...{..u6..M.,.,.|
000002E0  A9 05 DF 11 E4 23 D2 36  A9 3F 2C 3F 0B 28 F5 28  |.....#.6.?,?.(.(|
000002F0  05 A1 05 CF 0F D6 23 C6  34 A1 3E 28 3E 9E BF C8  |......#.4.>(>...|
00000300  4A D8 75 06 DA 85 2C 05  2C 74 DF 74 2C BB CF 3B  |J.u...,.,t.t,..;|
00000310  10 E1 A3 CD 10 A4 07 61  07 33 0F 1F 21 31 32 66  |.......a.3..!12f|
00000320  3B C3 46 E1 52 E1 65 C5  74 8D 7C 54 79 26 6D 1A  |;.F.R.e.t.|Ty&m.|
00000330  5A 04 0D 85 E6 05 78 85  78 75 07 1C 83 1C 53 38  |Z.....x.xu....S8|
00000340  6F 7B 7B BF 6F DB 53 DB  03 07 20 F5 20 06 27 06  |o{{.o.S... . .'.|
00000350  80 72 D7 06 DF 06 DF 75  44 46 20 49 2C 20 4F 51  |.r.....uDF I, OQ|
00000360  20 54 56 64 67 20 6B 6E  20 72 75 00 00 00 38 40  | TVdg kn ru...8@|
00000370  00 29 00 00 20 4E 00 00  00 00 CB 3F 00 00 CA 3F  |.).. N.....?...?|
00000380  9B B8 00 00 00 80 C9 3F  A0 86 01 00 A1 3A D8 50  |.......?.....:.P|
00000390  00 30 02 60 00 00 00 40  00 00 00 20 FF FF FF 7F  |.0.`...@... ....|
000003A0  00 80 00 60 2A 31 1D 8F  00 00 00 80 98 80 00 60  |...`*1.........`|
000003B0  B0 80 00 60 FF EF FF 7F  00 00 0C 60 00 A0 00 20  |...`.......`... |
000003C0  FF 5F FF DF 48 F0 01 60  64 F0 01 60 FF BF FF 7F  |._..H..`d..`....|
000003D0  48 00 02 60 64 00 02 60  FF FF FF DF FF FF FF E7  |H..`d..`........|
000003E0  01 00 00 40 00 0E 00 00  00 13 00 00 00 40 00 60  |...@.........@.`|
000003F0  00 90 00 60 00 1B 00 00  00 1A 00 00 00 40 00 00  |...`.........@..|
```

</details>


<details>
<summary><code>0400–05FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00000400  74 40 00 60 54 45 00 60  04 90 00 60 00 18 00 00  |t@.`TE.`...`....|
00000410  00 01 CB 3F 00 C0 CA 3F  20 1D 00 00 40 01 CB 3F  |...?...? ...@..?|
00000420  FF FF FF 3F F0 FF FF 01  20 01 CB 3F 00 18 CB 3F  |...?.... ..?...?|
00000430  00 10 CB 3F 00 80 03 60  00 00 00 38 00 00 01 00  |...?...`...8....|
00000440  00 00 40 00 00 80 00 00  00 40 01 00 40 15 00 00  |..@......@..@...|
00000450  00 00 00 CA 08 20 28 00  00 00 04 00 00 E4 03 00  |..... (.........|
00000460  80 2A 00 00 00 80 00 14  FF FF DF FF FF FF EF FF  |.*..............|
00000470  FF FF FF 07 00 00 06 00  FF 0F 00 80 00 C0 00 40  |...............@|
00000480  00 26 00 00 80 26 00 00  10 00 00 F8 00 F0 FF 7F  |.&...&..........|
00000490  E0 2E 00 00 90 D0 03 00  00 20 0C 60 F0 E8 AB D1  |......... .`....|
000004A0  C0 27 09 00 7F B0 ED FF  80 4F 12 00 10 27 00 00  |.'.......O...'..|
000004B0  40 7E 05 00 38 83 C9 3F  43 83 C9 3F 90 0E 00 00  |@~..8..?C..?....|
000004C0  00 08 00 00 E9 D0 D3 01  74 0A 00 00 53 45 00 00  |........t...SE..|
000004D0  00 00 90 07 00 F4 03 00  00 18 04 00 CF 51 19 01  |.............Q..|
000004E0  72 3A 38 01 30 4A 5A 23  4A 40 00 00 9B D8 61 03  |r:8.0JZ#J@....a.|
000004F0  CD 3D 00 00 30 CA 38 01  00 D8 01 00 E9 14 C5 02  |.=..0.8.........|
00000500  F7 AE 00 00 E9 90 F5 04  08 40 00 60 0C 40 00 60  |.........@.`.@.`|
00000510  00 10 00 00 02 10 00 00  F2 10 00 00 40 0D 03 00  |............@...|
00000520  C0 D4 01 00 00 40 02 60  00 80 20 00 01 10 00 00  |.....@.`.. .....|
00000530  00 00 00 B8 32 00 00 70  00 00 3C 00 00 44 00 60  |....2..p..<..D.`|
00000540  00 00 80 01 C0 20 00 C8  C0 20 00 08 00 00 80 00  |..... ... ......|
00000550  00 00 00 01 98 40 02 60  00 C0 00 00 28 40 00 60  |.....@.`....(@.`|
00000560  24 40 00 60 FF FF FF 00  2C A5 10 C3 36 81 00 65  |$@.`....,...6..e|
00000570  21 00 56 8A 00 A1 7F FF  A5 D1 00 86 FD FF 25 3F  |!.V...........%?|
00000580  00 32 A4 00 0C 02 37 B2  13 41 7B FF E0 52 11 5A  |.2....7..A{..R.Z|
00000590  44 0C 05 C0 20 00 59 04  1B 22 06 FA FF 65 46 00  |D... .Y.."...eF.|
000005A0  A1 77 FF B1 77 FF C1 77  FF D2 A3 38 0C 0E 65 52  |.w..w..w...8..eR|
000005B0  02 2D 0A 31 73 FF 37 12  08 A1 73 FF 65 CD 00 06  |.-.1s.7...s.e...|
000005C0  FC FF E5 02 02 65 7C 01  A5 43 00 7C FA 0C 2B 25  |.....e|..C.|..+%|
000005D0  49 00 25 7C 01 25 C2 00  5D 0A 7D 0B 0C 02 0C 08  |I.%|.%..].}.....|
000005E0  89 01 0C 18 89 11 E5 41  00 E5 C0 00 6D 0A 8D 0B  |.......A....m...|
000005F0  89 21 31 61 FF C0 20 00  82 A1 14 8A 83 38 08 30  |.!1a.. ......8.0|
```

</details>


<details>
<summary><code>0600–07FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00000600  41 41 A1 5D FF C0 20 00  82 A1 10 8A 8A A8 08 8D  |AA.].. .........|
00000610  0A 89 31 0C 0A B1 58 FF  C0 20 00 82 A1 00 8A 8B  |..1...X.. ......|
00000620  B8 08 56 1B 01 B1 54 FF  C0 20 00 82 A1 04 8A 8B  |..V...T.. ......|
00000630  B8 08 56 1B 00 0C 1A 8D  0A 89 41 0C 0A 27 93 10  |..V.......A..'..|
00000640  88 31 98 01 97 98 09 56  84 00 88 41 98 11 97 18  |.1.....V...A....|
00000650  01 0C 1A 56 E4 06 56 FA  03 0C 1B B7 93 63 50 C6  |...V..V......cP.|
00000660  C0 0C 0B 57 B6 01 0C 1B  88 21 70 D8 C0 B0 BD C0  |...W.....!p.....|
00000670  D1 41 FF 0C 0E D7 BC 04  0C 0C 46 00 00 0C 1C 0C  |.A........F.....|
00000680  0D 56 1B 00 0C 1D B7 3E  04 0C 0B 46 00 00 0C 1B  |.V.....>...F....|
00000690  C0 CD 10 C0 BB 20 16 8B  02 7C F5 0C 27 77 32 04  |..... ...|..'w2.|
000006A0  0C 2B 46 02 00 16 4A 00  0C 1B 46 00 00 0C 0B AD  |.+F...J...F.....|
000006B0  05 E5 3A 00 0C 25 57 32  02 A5 6D 01 5D 06 88 21  |..:..%W2..m.]..!|
000006C0  7D 08 46 09 00 16 2A 02  25 6D 01 0C 32 27 94 1A  |}.F...*.%m..2'..|
000006D0  25 FE 01 0C 02 27 2A 12  0C 2B 65 38 00 65 AF 00  |%....'*..+e8.e..|
000006E0  0C 22 20 2A 10 16 22 00  A5 6A 01 88 41 89 11 2D  |." *.."..j..A..-|
000006F0  03 88 31 89 01 0C 13 37  94 05 65 96 00 46 01 00  |..1....7..e..F..|
00000700  A2 A0 C8 25 B9 00 06 B7  FF 1D F0 00 36 41 00 C0  |...%........6A..|
00000710  20 00 58 02 61 1E FF C0  20 00 69 03 40 55 10 C0  | .X.a... .i.@U..|
00000720  20 00 59 02 0C 05 C0 20  00 59 03 C0 20 00 28 02  | .Y.... .Y.. .(.|
00000730  40 22 20 47 12 04 0C 02  46 00 00 0C 12 1D F0 00  |@" G....F.......|
00000740  36 41 00 21 13 FF 31 13  FF C0 20 00 39 12 32 A1  |6A.!..1... .9.2.|
00000750  00 0C 02 37 B2 26 41 0E  FF C0 20 00 48 14 51 0E  |...7.&A... .H.Q.|
00000760  FF 50 44 10 16 04 01 21  0A FF C0 20 00 22 22 11  |.PD....!... ."".|
00000770  31 0B FF 30 22 10 1D F0  1B 22 46 F5 FF 7C F2 1D  |1..0"...."F..|..|
00000780  F0 00 00 00 36 41 00 E5  9F 00 56 3A 00 0C 02 1D  |....6A....V:....|
00000790  F0 21 03 FF C0 20 00 22  22 2D 31 01 FF 41 01 FF  |.!... .""-1..A..|
000007A0  C0 20 00 42 63 2E 31 FE  FE 41 FF FE 40 22 20 C0  |. .Bc.1..A..@" .|
000007B0  20 00 22 63 2D 21 FA FE  0C 03 C0 20 00 32 62 2E  | ."c-!..... .2b.|
000007C0  A1 FB FE B1 FB FE C1 FB  FE 25 F4 FF 2D 0A 31 FA  |.........%..-.1.|
000007D0  FE 41 F9 FE C0 20 00 48  64 51 F8 FE 50 44 20 C0  |.A... .HdQ..PD .|
000007E0  20 00 49 63 31 F5 FE 41  F4 FE C0 20 00 48 84 51  | .Ic1..A... .H.Q|
000007F0  F4 FE 50 44 10 C0 20 00  49 83 31 EF FE C0 20 00  |..PD.. .I.1... .|
```

</details>


<details>
<summary><code>0800–09FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00000800  38 63 41 EE FE 40 33 10  41 ED FE 47 93 10 31 EA  |8cA..@3.A..G..1.|
00000810  FE C0 20 00 38 83 41 E9  FE 40 33 10 16 33 00 0C  |.. .8.A..@3..3..|
00000820  02 1D F0 A1 E8 FE B1 E8  FE C1 E8 FE E5 ED FF 3D  |...............=|
00000830  0A A1 E7 FE B1 E8 FE C1  E5 FE 25 ED FF 16 72 01  |..........%...r.|
00000840  16 43 01 16 1A 01 21 D6  FE C0 20 00 22 22 2D 31  |.C....!... .""-1|
00000850  D6 FE 30 22 10 56 32 00  0C 02 1D F0 21 D7 FE C0  |..0".V2.....!...|
00000860  20 00 28 72 32 A4 00 30  22 10 56 52 01 21 D2 FE  | .(r2..0".VR.!..|
00000870  31 D2 FE C0 20 00 38 73  42 A4 00 40 33 20 C0 20  |1... .8sB..@3 . |
00000880  00 39 72 21 CD FE C0 20  00 28 92 32 A4 00 30 22  |.9r!... .(.2..0"|
00000890  10 16 52 01 21 C9 FE 31  C8 FE C0 20 00 38 93 42  |..R.!..1... .8.B|
000008A0  AB FF 40 33 10 C0 20 00  39 92 21 C3 FE C0 20 00  |..@3.. .9.!... .|
000008B0  28 72 32 A4 00 30 22 10  16 02 01 21 BF FE C0 20  |(r2..0"....!... |
000008C0  00 28 92 32 A4 00 30 22  10 16 32 00 0C 02 1D F0  |.(.2..0"..2.....|
000008D0  0C 24 0C 02 47 32 02 C6  23 00 0C 13 37 92 2B 31  |.$..G2..#...7.+1|
000008E0  B6 FE 51 B5 FE C0 20 00  58 85 61 AB FE 60 55 20  |..Q... .X.a..`U |
000008F0  C0 20 00 59 83 31 B0 FE  51 B0 FE C0 20 00 58 85  |. .Y.1..Q... .X.|
00000900  61 B6 FE 60 55 10 C0 20  00 59 83 31 A1 FE 51 A0  |a..`U.. .Y.1..Q.|
00000910  FE C0 20 00 58 05 61 B1  FE 60 55 10 61 B1 FE 60  |.. .X.a..`U.a..`|
00000920  55 20 C0 20 00 59 03 A5  E1 FF 3D 0A 7C F5 57 93  |U . .Y....=.|.W.|
00000930  02 06 0C 00 A2 A1 00 E5  95 00 65 E0 FF 5D 0A 7C  |..........e..].||
00000940  F6 67 95 02 46 07 00 61  98 FE 6A 55 30 35 C0 51  |.g..F..a..jU05.Q|
00000950  93 FE 50 33 10 51 A3 FE  57 33 09 51 A3 FE 37 35  |..P3.Q..W3.Q..75|
00000960  03 0C 12 1D F0 1B 22 46  DA FF 0C 02 1D F0 00 00  |......"F........|
00000970  36 41 00 21 9E FE 0C 93  C0 20 00 39 A2 21 9C FE  |6A.!..... .9.!..|
00000980  31 9D FE C0 20 00 39 12  21 9A FE 31 9B FE C0 20  |1... .9.!..1... |
00000990  00 39 42 21 96 FE 0C 43  C0 20 00 39 32 21 93 FE  |.9B!...C. .92!..|
000009A0  31 97 FE C0 20 00 39 62  0C 24 0C 02 47 B2 3D 56  |1... .9b.$..G.=V|
000009B0  42 00 0C 23 46 00 00 2C  E3 51 91 FE E0 63 11 6A  |B..#F..,.Q...c.j|
000009C0  55 0C 06 C0 20 00 69 05  51 8F FE E0 63 11 6A 55  |U... .i.Q...c.jU|
000009D0  62 A5 00 C0 20 00 69 05  51 8C FE E0 33 11 3A 35  |b... .i.Q...3.:5|
000009E0  51 8B FE C0 20 00 59 03  1B 22 86 EF FF 21 7F FE  |Q... .Y.."...!..|
000009F0  0C 43 C0 20 00 39 92 21  7D FE 31 80 FE C0 20 00  |.C. .9.!}.1... .|
```

</details>


<details>
<summary><code>0A00–0BFF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00000A00  39 C2 1D F0 36 41 00 21  5C FE E5 7E 00 3D 0A 4D  |9...6A.!\..~.=.M|
00000A10  0B 25 7C 00 0C 0E F1 7E  FE BD 03 CD 04 DD 0A AD  |.%|....~........|
00000A20  02 A5 AF 00 1D F0 00 00  36 41 00 61 53 FE C0 20  |........6A.aS.. |
00000A30  00 22 66 50 21 51 FE C0  20 00 32 62 51 21 4E FE  |."fP!Q.. .2bQ!N.|
00000A40  C0 20 00 42 62 52 21 4C  FE C0 20 00 52 62 53 A1  |. .BbR!L.. .RbS.|
00000A50  71 FE B1 71 FE C1 71 FE  A5 34 01 1D F0 00 00 00  |q..q..q..4......|
00000A60  36 41 00 5D 02 0C 22 27  93 05 61 6D FE 46 05 00  |6A.].."'..am.F..|
00000A70  0C 12 27 93 05 61 6B FE  86 02 00 A1 6B FE B1 64  |..'..ak.....k..d|
00000A80  FE 65 DE 00 6D 0A 0C 64  0C 02 47 B2 1E 71 66 FE  |.e..m..d..G..qf.|
00000A90  E0 A2 11 AA 77 A1 5E FE  E0 B2 11 BA AA C0 20 00  |....w.^....... .|
00000AA0  A8 0A C0 20 00 A9 07 1B  22 46 F7 FF 1C E7 0C 02  |... ...."F......|
00000AB0  77 B2 7B 0C 14 00 12 40  00 44 A1 40 46 10 56 24  |w.{....@.D.@F.V$|
00000AC0  00 46 19 00 C0 42 11 A1  59 FE C0 20 00 29 0A A1  |.F...B..Y.. .)..|
00000AD0  58 FE B1 50 FE C1 29 FE  D1 54 FE ED 05 25 0C 01  |X..P..)..T...%..|
00000AE0  0C 2A A7 93 18 0C 0A C2  A1 D2 1C DB B7 B2 04 1C  |.*..............|
00000AF0  0D 46 00 00 0C 2D BD 04  E5 F2 FF 06 0A 00 A2 A0  |.F...-..........|
00000B00  B6 C2 A0 66 1C 0D BD 04  E5 F1 FF 0C 1A A7 93 16  |...f............|
00000B10  5C 8A 4C AC 1C 0D BD 04  E5 F0 FF A2 A1 52 2C 0C  |\.L..........R,.|
00000B20  1C 0D BD 04 25 F0 FF E5  ED FF 1B 22 06 E0 FF 1D  |....%......"....|
00000B30  F0 00 00 00 36 41 00 21  2D FE C0 20 00 28 F2 20  |....6A.!-.. .(. |
00000B40  33 41 30 30 04 0C 14 40  22 30 20 20 04 F0 22 11  |3A00...@"0  ..".|
00000B50  20 23 20 31 38 FE C0 20  00 38 13 0C 44 40 33 10  | # 18.. .8..D@3.|
00000B60  30 22 20 1D F0 00 00 00  36 41 00 21 0D FE C0 20  |0" .....6A.!... |
00000B70  00 28 32 31 31 FE 30 32  10 0C A4 0C 02 47 B2 17  |.(211.02.....G..|
00000B80  51 08 FE 61 09 FE 60 63  20 C0 20 00 69 35 0C 1A  |Q..a..`c . .i5..|
00000B90  25 70 00 1B 22 06 F9 FF  21 02 FE C0 20 00 28 52  |%p.."...!... .(R|
00000BA0  20 20 F4 31 FF FD C0 20  00 38 43 8D 03 3D 02 2D  |  .1... .8C..=.-|
00000BB0  08 1D F0 00 36 41 00 5D  02 E5 FA FF 4D 0A 6D 0B  |....6A.]....M.m.|
00000BC0  A2 A0 80 25 6D 00 25 FA  FF 3D 0A 2D 0B 8B 74 0C  |...%m.%..=.-..t.|
00000BD0  0A 47 B7 01 0C 1A BD 06  AA AB 77 33 04 0C 07 46  |.G........w3...F|
00000BE0  00 00 0C 17 0C 0B A7 92  01 0C 1B A7 32 04 0C 0A  |............2...|
00000BF0  46 00 00 0C 1A 70 7B 10  70 7A 20 56 F7 02 72 C4  |F....p{.pz V..r.|
```

</details>


<details>
<summary><code>0C00–0DFF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00000C00  28 47 37 04 0C 04 46 00  00 0C 14 4A 46 0C 06 37  |(G7...F....JF..7|
00000C10  B7 01 0C 16 0C 07 27 94  01 0C 17 27 34 04 0C 04  |......'....'4...|
00000C20  46 00 00 0C 14 60 67 10  60 44 20 16 34 00 4C 02  |F....`g.`D .4.L.|
00000C30  1D F0 4D 05 4A 43 0C 06  37 B4 01 0C 16 7D 02 6A  |..M.JC..7....}.j|
00000C40  77 6D 04 4D 07 0C 0A 71  FD FD A7 B6 04 0C 0A 46  |wm.M...q.......F|
00000C50  00 00 0C 1A 0C 0B 77 94  01 0C 1B 47 37 04 0C 07  |......w....G7...|
00000C60  46 00 00 0C 17 A0 AB 10  A0 77 20 16 37 00 4C 02  |F........w .7.L.|
00000C70  1D F0 71 CB FD A2 A4 03  C0 20 00 A2 67 13 71 C8  |..q...... ..g.q.|
00000C80  FD 7C FA A0 66 10 C0 20  00 69 17 61 C5 FD 71 EB  |.|..f.. .i.a..q.|
00000C90  FD 70 44 20 C0 20 00 49  26 A5 E9 FF 4D 0A 56 14  |.pD . .I&...M.V.|
00000CA0  01 61 BF FD C0 20 00 62  26 11 72 A4 03 70 66 10  |.a... .b&.r..pf.|
00000CB0  16 66 00 4C 02 40 22 20  1D F0 41 B9 FD C0 20 00  |.f.L.@" ..A... .|
00000CC0  48 64 61 DF FD 60 64 10  41 B6 FD 71 B7 FD 70 76  |Hda..`d.A..q..pv|
00000CD0  20 C0 20 00 79 64 A1 DB  FD 0C 04 A7 34 02 C6 21  | . .yd......4..!|
00000CE0  00 71 AF FD C0 20 00 72  27 11 0C 2B B0 B7 10 16  |.q... .r'..+....|
00000CF0  3B 00 2C 02 1D F0 70 70  04 16 77 06 41 A9 FD C0  |;.,...pp..w.A...|
00000D00  20 00 82 A1 30 8A 84 48  08 0C 86 60 64 10 0C 47  | ...0..H...`d..G|
00000D10  70 44 10 E0 44 11 40 46  20 56 34 00 4C 02 1D F0  |pD..D.@F V4.L...|
00000D20  62 A1 00 67 95 39 25 E4  FF 5D 0A 6D 0B 0C 07 37  |b..g.9%..].m...7|
00000D30  B5 01 0C 17 0C 0A 27 96  01 0C 1A 27 36 04 0C 02  |......'....'6...|
00000D40  46 00 00 0C 12 70 6A 10  60 22 20 16 32 00 4C 02  |F....pj.`" .2.L.|
00000D50  1D F0 30 25 C0 20 20 F4  00 22 11 20 24 20 1D F0  |..0%.  ..". $ ..|
00000D60  2D 04 1D F0 1B 44 46 DC  FF 21 8D FD C0 20 00 69  |-....DF..!... .i|
00000D70  62 22 A0 80 1D F0 00 00  36 A1 00 A5 DB FF 3D 0A  |b"......6.....=.|
00000D80  16 63 00 4C 02 30 22 20  1D F0 32 A1 00 37 12 09  |.c.L.0" ..2..7..|
00000D90  31 AE FD 37 12 03 4C 02  1D F0 31 81 FD C0 20 00  |1..7..L...1... .|
00000DA0  38 03 41 7E FD 40 33 10  41 7E FD C0 20 00 42 24  |8.A~.@3.A~.. .B$|
00000DB0  1D 51 7B FD C0 20 00 52  25 24 61 79 FD C0 20 00  |.Q{.. .R%$ay.. .|
00000DC0  62 26 22 71 77 FD C0 20  00 72 27 21 A1 88 FD C0  |b&"qw.. .r'!....|
00000DD0  20 00 A2 2A 1D 8D 0A 89  01 A1 84 FD C0 20 00 A2  | ..*......... ..|
00000DE0  2A 20 8D 0A 89 11 A1 99  FD A0 A3 10 56 6A 05 A1  |* ..........Vj..|
00000DF0  98 FD A0 A4 10 56 DA 04  A1 97 FD A0 A5 10 56 4A  |.....V........VJ|
```

</details>


<details>
<summary><code>0E00–0FFF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00000E00  04 A1 95 FD A0 A6 10 56  BA 03 A1 62 FD A0 A7 10  |.......V...b....|
00000E10  56 2A 03 88 01 98 11 90  A8 20 B1 90 FD B0 AA 10  |V*....... ......|
00000E20  56 2A 02 A1 5F FD C0 20  00 A8 6A B1 5F FD B0 AA  |V*.._.. ..j._...|
00000E30  10 56 1A 01 A1 5B FD C0  20 00 A2 2A 10 B2 A4 03  |.V...[.. ..*....|
00000E40  B0 AA 10 16 3A 00 4C 02  1D F0 A1 55 FD C0 20 00  |....:.L....U.. .|
00000E50  A2 2A 1F 8D 0A 89 21 A1  52 FD C0 20 00 A8 7A 8D  |.*....!.R.. ..z.|
00000E60  0A 89 31 A1 4F FD C0 20  00 A8 FA 8D 0A 89 41 A1  |..1.O.. ......A.|
00000E70  4C FD C0 20 00 A2 2A 1A  8D 0A 89 51 A1 49 FD C0  |L.. ..*....Q.I..|
00000E80  20 00 A8 1A 8D 0A 89 71  A1 46 FD C0 20 00 A8 2A  | ......q.F.. ..*|
00000E90  A0 A0 F4 8D 0A 89 81 A1  42 FD B1 71 FD B0 B3 20  |........B..q... |
00000EA0  C0 20 00 B9 0A A1 3E FD  B1 6F FD B0 B4 20 C0 20  |. ....>..o... . |
00000EB0  00 B2 6A 1D A1 3B FD B1  3C FD B0 B7 20 C0 20 00  |..j..;..<... . .|
00000EC0  B2 6A 21 A1 37 FD B1 68  FD 88 21 B0 B8 10 C0 20  |.j!.7..h..!.... |
00000ED0  00 B2 6A 1F A1 33 FD B1  65 FD B0 B6 10 C0 20 00  |..j..3..e..... .|
00000EE0  B2 6A 22 A1 2F FD B1 62  FD B0 B5 10 1C 0C C0 BB  |.j"./..b........|
00000EF0  20 C0 20 00 B2 6A 24 A1  2A FD 0C 1B 88 31 B0 B8  | . ..j$.*....1..|
00000F00  20 C0 20 00 B9 7A A1 26  FD 88 41 80 B0 E4 C1 59  | . ..z.&..A....Y|
00000F10  FD C0 BB 20 C0 20 00 B9  FA A1 21 FD B1 57 FD 88  |... . ....!..W..|
00000F20  51 B0 B8 10 C1 56 FD C0  BB 20 C0 20 00 B2 6A 1A  |Q....V... . ..j.|
00000F30  A1 2F FD 0C 9B C0 20 00  B2 6A 13 A1 2C FD B2 A8  |./.... ..j..,...|
00000F40  7F 88 01 B0 B8 10 C1 4E  FD C0 BB 20 C0 20 00 B2  |.......N... . ..|
00000F50  6A 1D A1 26 FD B2 A8 7F  88 11 B0 B8 10 C1 49 FD  |j..&..........I.|
00000F60  C0 BB 20 C0 20 00 B2 6A  20 4C 08 89 61 A1 0C FD  |.. . ..j L..a...|
00000F70  C0 20 00 A2 2A 24 B1 44  FD B0 AA 10 1C 0B B7 9A  |. ..*$.D........|
00000F80  3B A1 07 FD C0 20 00 A8  FA A0 AF 41 0C CB B7 9A  |;.... .....A....|
00000F90  2B A1 03 FD C0 20 00 A2  2A 1A B1 3C FD B0 AA 10  |+.... ..*..<....|
00000FA0  B1 37 FD B7 9A 16 A1 FE  FC C0 20 00 A8 7A A0 A0  |.7........ ..z..|
00000FB0  04 16 8A 00 AD 02 E5 BF  FF 8D 0A 89 61 21 F8 FC  |............a!..|
00000FC0  98 81 C0 20 00 99 22 21  F6 FC 98 71 C0 20 00 99  |... .."!...q. ..|
00000FD0  12 21 F3 FC A2 A4 03 C0  20 00 A2 62 13 21 03 FD  |.!...... ..b.!..|
00000FE0  98 01 C0 20 00 92 62 1D  21 01 FD 98 11 C0 20 00  |... ..b.!..... .|
00000FF0  92 62 20 21 FE FC 0C 9A  C0 20 00 A2 62 13 21 E8  |.b !..... ..b.!.|
```

</details>


<details>
<summary><code>1000–11FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00001000  FC 98 51 C0 20 00 92 62  1A 21 E5 FC 98 41 C0 20  |..Q. ..b.!...A. |
00001010  00 99 F2 21 E3 FC 98 31  C0 20 00 99 72 21 E0 FC  |...!...1. ..r!..|
00001020  C0 20 00 52 62 24 21 DE  FC C0 20 00 62 62 22 21  |. .Rb$!... .bb"!|
00001030  DC FC 98 21 C0 20 00 92  62 1F 21 D9 FC C0 20 00  |...!. ..b.!... .|
00001040  72 62 21 21 D7 FC C0 20  00 42 62 1D 21 D5 FC C0  |rb!!... .Bb.!...|
00001050  20 00 39 02 E5 AD FF 88  61 A0 28 20 1D F0 00 00  | .9.....a.( ....|
00001060  36 41 00 65 19 00 4D 0A  5D 0B 7D 04 6D 05 21 C2  |6A.e..M.].}.m.!.|
00001070  FC C0 20 00 82 A1 14 8A  82 28 08 0C 23 37 12 02  |.. ......(..#7..|
00001080  06 3F 00 25 98 FF 21 BC  FC C0 20 00 82 A1 14 8A  |.?.%..!... .....|
00001090  82 28 08 0C 23 37 12 01  1D F0 E5 15 00 2D 0A 3D  |.(..#7.......-.=|
000010A0  0B 25 A9 FF 16 6A 00 4D  02 5D 03 06 32 00 0C 0A  |.%...j.M.]..2...|
000010B0  47 32 01 0C 1A 0C 0B 57  93 01 0C 1B 0C 0C 37 B5  |G2.....W......7.|
000010C0  01 0C 1C A0 AB 10 A0 AC  20 16 AA 0A 40 B2 C0 0C  |........ ...@...|
000010D0  0A 47 B2 01 0C 1A 50 C3  C0 A0 AC C0 C1 ED FC 0C  |.G....P.........|
000010E0  0D C7 BB 04 0C 0B 46 00  00 0C 1B 0C 0C 56 1A 00  |......F......V..|
000010F0  0C 1C A7 3D 04 0C 0A 46  00 00 0C 1A B0 BC 10 B0  |...=...F........|
00001100  AA 20 16 1A 07 0C 0A 77  32 01 0C 1A 0C 0B 67 93  |. .....w2.....g.|
00001110  01 0C 1B 0C 0C 37 B6 01  0C 1C A0 AB 10 A0 AC 20  |.....7......... |
00001120  16 3A 05 E5 56 01 0C 16  67 9A 3A A5 A0 FF 56 4A  |.:..V...g.:...VJ|
00001130  03 A1 C5 FC 25 C4 FF 2D  0A A5 8C FF A5 0B 00 7D  |....%..-.......}|
00001140  0A 6D 0B 4D 07 5D 06 32  A0 E0 30 22 10 16 22 01  |.m.M.].2..0"..".|
00001150  21 D1 FC 2A 27 0C 03 77  B2 01 0C 13 3A 66 7D 02  |!..*'..w....:f}.|
00001160  C6 FF FF 06 04 00 61 CB  FC 6A 72 27 37 04 0C 02  |......a..jr'7...|
00001170  46 00 00 0C 12 2A 63 A2  A0 C8 A5 11 00 46 BB FF  |F....*c......F..|
00001180  1D F0 00 00 36 41 00 42  A0 63 0C 02 47 B2 3D 0C  |....6A.B.c..G.=.|
00001190  F3 37 12 33 1C 73 37 12  2E 2C 13 37 12 29 2C 23  |.7.3.s7..,.7.),#|
000011A0  37 12 24 2C E3 37 12 1F  31 BC FC E0 52 11 5A 33  |7.$,.7..1...R.Z3|
000011B0  1C 05 C0 20 00 59 03 C0  20 00 38 03 30 30 44 1C  |... .Y.. .8.00D.|
000011C0  05 57 13 03 0C 02 1D F0  1B 22 86 EF FF 0C 12 1D  |.W......."......|
000011D0  F0 00 00 00 36 41 00 21  85 FC C0 20 00 28 F2 20  |....6A.!... .(. |
000011E0  33 41 30 30 04 0C 14 40  22 30 20 20 04 F0 22 11  |3A00...@"0  ..".|
000011F0  20 23 20 1D F0 00 00 00  36 41 00 21 65 FC 31 65  | # .....6A.!e.1e|
```

</details>


<details>
<summary><code>1200–13FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00001200  FC C0 20 00 39 12 21 62  FC C0 20 00 28 12 31 62  |.. .9.!b.. .(.1b|
00001210  FC 30 22 10 56 22 00 C6  FA FF 21 5D FC C0 20 00  |.0".V"....!].. .|
00001220  22 22 11 31 5B FC C0 20  00 32 23 10 4D 03 31 58  |"".1[.. .2#.M.1X|
00001230  FC C0 20 00 32 23 11 37  92 13 3D 02 2D 04 20 44  |.. .2#.7..=.-. D|
00001240  41 40 22 01 30 34 41 30  22 20 3D 04 1D F0 2D 03  |A@".04A0" =...-.|
00001250  C6 F3 FF 00 00 00 00 00  36 41 00 21 4D FC 31 4D  |........6A.!M.1M|
00001260  FC C0 20 00 39 12 32 A1  00 0C 02 37 B2 20 41 48  |.. .9.2....7. AH|
00001270  FC C0 20 00 48 14 51 48  FC 50 44 10 16 A4 00 21  |.. .H.QH.PD....!|
00001280  44 FC C0 20 00 22 22 11  1D F0 1B 22 C6 F6 FF 0C  |D.. .""...."....|
00001290  02 1D F0 00 36 41 00 25  FC FF 4D 0A C0 32 11 22  |....6A.%..M..2."|
000012A0  A1 00 2A 53 0C 02 57 B2  0F E5 FA FF 40 6A C0 37  |..*S..W.....@j.7|
000012B0  36 01 1D F0 1B 22 06 FB  FF 1D F0 00 36 41 00 68  |6...."......6A.h|
000012C0  22 37 16 0C 68 32 56 16  00 39 32 39 22 49 02 59  |"7..h2V..929"I.Y|
000012D0  12 68 22 78 32 77 16 77  78 02 68 12 77 B4 04 0C  |.h"x2w.wx.h.w...|
000012E0  07 46 00 00 0C 17 0C 0A  67 95 01 0C 1A 57 36 04  |.F......g....W6.|
000012F0  0C 06 46 00 00 0C 16 70  7A 10 70 66 20 16 F6 04  |..F....pz.pf ...|
00001300  68 02 78 12 60 A4 C0 67  34 04 0C 04 46 00 00 0C  |h.x.`..g4...F...|
00001310  14 70 55 C0 40 45 C0 51  5E FC 0C 06 57 BA 04 0C  |.pU.@E.Q^...W...|
00001320  05 46 00 00 0C 15 0C 07  56 14 00 0C 17 47 36 04  |.F......V....G6.|
00001330  0C 04 46 00 00 0C 14 50  57 10 50 44 20 16 F4 00  |..F....PW.PD ...|
00001340  39 32 0C 22 27 13 04 0C  02 46 00 00 0C 12 1D F0  |92."'....F......|
00001350  0C 02 1D F0 36 41 00 52  22 14 16 75 02 68 A2 58  |....6A.R"..u.h.X|
00001360  B2 67 33 04 0C 06 46 00  00 0C 16 0C 07 57 94 01  |.g3...F......W..|
00001370  0C 17 57 34 04 0C 05 46  00 00 0C 15 60 67 10 60  |..W4...F....`g.`|
00001380  55 20 16 B5 00 38 82 28  92 8D 03 3D 02 2D 08 1D  |U ...8.(...=.-..|
00001390  F0 58 A2 68 B2 50 73 C0  57 33 04 0C 03 46 00 00  |.X.h.Ps.W3...F..|
000013A0  0C 13 60 44 C0 30 34 C0  4D 07 51 3C FC 5C 37 68  |..`D.04.M.Q<.\7h|
000013B0  82 A8 92 60 B5 C0 67 35  04 0C 05 46 00 00 0C 15  |...`..g5...F....|
000013C0  A0 67 C0 50 56 C0 0C 06  B7 B4 01 0C 16 0C 07 57  |.g.PV..........W|
000013D0  93 01 0C 17 57 33 04 0C  05 46 00 00 0C 15 60 67  |....W3...F....`g|
000013E0  10 60 55 20 16 25 01 58  82 68 92 4A 25 0C 04 57  |.`U .%.X.h.J%..W|
000013F0  B2 01 0C 14 3A 36 4A 33  1D F0 0C 03 32 62 14 31  |....:6J3....2b.1|
```

</details>


<details>
<summary><code>1400–15FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00001400  27 FC 5C 34 39 82 49 92  21 25 FC 5C 33 1D F0 00  |'.\49.I.!%.\3...|
00001410  36 41 00 62 22 15 16 96  00 0C 06 62 62 15 56 13  |6A.b"......bb.V.|
00001420  00 1D F0 AD 02 BD 04 CD  05 A5 F2 FF 7D 0A 6D 0B  |............}.m.|
00001430  0C 0A A2 62 16 16 63 04  32 22 14 16 B3 00 79 82  |...b..c.2"....y.|
00001440  69 92 0C 03 32 62 14 46  0C 00 A1 14 FC 5C 33 A7  |i...2b.F.....\3.|
00001450  37 04 0C 07 46 00 00 0C  17 0C 0A 37 96 01 0C 1A  |7...F......7....|
00001460  37 36 04 0C 03 46 00 00  0C 13 70 6A 10 60 33 20  |76...F....pj.`3 |
00001470  16 83 00 49 A2 59 B2 0C  13 32 62 14 46 26 00 32  |...I.Y...2b.F&.2|
00001480  22 14 16 23 06 48 E2 38  F2 77 34 04 0C 04 46 00  |"..#.H.8.w4...F.|
00001490  00 0C 14 0C 05 67 93 01  0C 15 67 33 04 0C 03 46  |.....g....g3...F|
000014A0  00 00 0C 13 40 45 10 40  33 20 16 B3 01 38 E2 48  |....@E.@3 ...8.H|
000014B0  F2 30 57 C0 37 37 04 0C  03 46 00 00 0C 13 40 46  |.0W.77...F....@F|
000014C0  C0 30 44 C0 3D 05 C6 00  00 0C 03 0C 04 39 C2 49  |.0D.=........9.I|
000014D0  D2 79 E2 69 F2 32 22 17  7C F4 47 B3 07 32 22 17  |.y.i.2".|.G..2".|
000014E0  1B 33 32 62 17 06 0C 00  60 37 20 16 F3 01 0C 03  |.32b....`7 .....|
000014F0  0C 04 39 82 49 92 0C 03  0C 04 39 C2 49 D2 0C 03  |..9.I.....9.I...|
00001500  0C 04 39 E2 49 F2 0C 03  32 62 17 86 02 00 0C 13  |..9.I...2b......|
00001510  32 62 16 42 62 10 52 62  11 1D F0 00 36 81 00 10  |2b.Bb.Rb....6...|
00001520  66 01 50 A1 41 A0 66 20  60 60 04 8D 06 89 11 50  |f.P.A.f ``.....P|
00001530  50 04 1B B5 AD 02 CD 03  DD 04 25 D8 FF 8D 0A 89  |P.........%.....|
00001540  21 A2 C2 10 88 11 1B B8  CD 03 DD 04 E5 D6 FF 8D  |!...............|
00001550  0A 89 41 58 02 68 12 8D  05 89 31 52 C2 10 A8 05  |..AX.h....1R....|
00001560  58 15 8D 0A 89 01 88 41  16 18 03 88 21 16 18 02  |X......A....!...|
00001570  88 01 98 31 0C 0A 97 B8  01 0C 1A 0C 0B 67 95 01  |...1.........g..|
00001580  0C 1B 0C 0C 67 B5 01 0C  1C A0 AB 10 A0 AC 20 16  |....g......... .|
00001590  AA 00 0C 0B AD 02 C8 01  DD 05 65 E7 FF 88 21 16  |..........e...!.|
000015A0  A8 00 0C 1B AD 02 C8 31  DD 06 65 E6 FF 88 21 16  |.......1..e...!.|
000015B0  48 03 88 41 16 F8 02 88  01 98 31 0C 0A 97 38 01  |H..A......1...8.|
000015C0  0C 1A 0C 0B 67 95 01 0C  1B 57 36 04 0C 06 46 00  |....g....W6...F.|
000015D0  00 0C 16 A0 AB 10 A0 66  20 16 A6 00 0C 0B AD 02  |.......f .......|
000015E0  C8 01 DD 05 A5 E2 FF 52  22 15 56 65 0D 88 11 56  |.......R".Ve...V|
000015F0  78 00 0C 05 52 62 16 86  31 00 52 22 16 16 05 0C  |x...Rb..1.R"....|
```

</details>


<details>
<summary><code>1600–17FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00001600  62 22 10 52 22 11 67 B3  04 0C 06 46 00 00 0C 16  |b".R".g....F....|
00001610  0C 0A 57 94 01 0C 1A 47  35 04 0C 05 46 00 00 0C  |..W....G5...F...|
00001620  15 60 6A 10 60 55 20 16  65 09 52 22 10 62 22 11  |.`j.`U .e.R".b".|
00001630  50 A3 C0 57 33 04 0C 05  46 00 00 0C 15 60 64 C0  |P..W3...F....`d.|
00001640  50 56 C0 61 97 FB 0C 0B  67 BA 04 0C 06 46 00 00  |PV.a....g....F..|
00001650  0C 16 0C 0A 56 15 00 0C  1A 57 3B 04 0C 05 46 00  |....V....W;...F.|
00001660  00 0C 15 60 6A 10 60 55  20 16 45 05 0C 05 52 62  |...`j.`U .E...Rb|
00001670  16 0C 45 52 62 15 62 22  10 52 22 11 B1 8A FB 7C  |..ERb.b".R"....||
00001680  FA B7 36 04 0C 0B 46 00  00 0C 1B 0C 0C A7 95 01  |..6...F.........|
00001690  0C 1C A7 35 04 0C 0A 46  00 00 0C 1A B0 BC 10 B0  |...5...F........|
000016A0  AA 20 56 4A 00 61 7F FB  7C F5 A1 7F FB AA A6 67  |. VJ.a..|......g|
000016B0  3A 04 0C 06 46 00 00 0C  16 6A 55 A2 62 12 52 62  |:...F....jU.b.Rb|
000016C0  13 C6 10 00 88 11 56 78  00 0C 25 52 62 15 86 0D  |......Vx..%Rb...|
000016D0  00 52 22 15 0C 46 67 95  2E 62 22 12 52 22 13 67  |.R"..Fg..b".R".g|
000016E0  B3 04 0C 06 46 00 00 0C  16 0C 0A 57 94 01 0C 1A  |....F......W....|
000016F0  47 35 04 0C 05 46 00 00  0C 15 60 6A 10 60 55 20  |G5...F....`j.`U |
00001700  16 45 00 0C 65 52 62 15  AD 02 BD 03 CD 04 65 C4  |.E..eRb.......e.|
00001710  FF A9 07 B9 17 38 C2 48  D2 39 27 49 37 32 22 17  |.....8.H.9'I72".|
00001720  39 47 32 22 14 22 22 15  20 23 20 29 57 1D F0 00  |9G2"."". # )W...|
00001730  36 41 00 8D 02 2D 04 4D  08 00 22 11 30 50 F5 50  |6A...-.M..".0P.P|
00001740  22 20 51 5A FB 50 52 E2  00 55 11 30 30 F4 30 35  |" QZ.PR..U.00.05|
00001750  20 51 56 FB 50 22 C2 00  22 11 51 54 FB 50 33 C2  | QV.P"..".QT.P3.|
00001760  30 52 20 21 53 FB 27 35  04 0C B3 46 00 00 0C 83  |0R !S.'5...F....|
00001770  2D 03 0C 06 27 B6 6A 37  92 05 62 A0 64 06 03 00  |-...'.j7..b.d...|
00001780  0C 26 67 92 05 62 A0 64  46 00 00 3C C6 60 75 E2  |.&g..b.dF..<.`u.|
00001790  60 55 C2 22 C2 FE 6D 02  0C EA A7 B6 48 6A 64 0C  |`U."..m.....Hjd.|
000017A0  AA A0 A7 C2 A0 A0 74 A2  46 00 1B 62 0C EA A7 B6  |......t.F..b....|
000017B0  34 6A 64 0C AA A0 77 E2  70 70 74 72 46 00 56 22  |4jd...w.pptrF.V"|
000017C0  00 46 07 00 0B 22 6D 02  0C E7 77 B6 18 6A 74 62  |.F..."m...w..jtb|
000017D0  C3 FD 67 92 04 0C B6 46  00 00 0C A6 62 47 00 C6  |..g....F....bG..|
000017E0  E3 FF 2D 03 1D F0 00 00  00 00 00 00 36 41 00 5D  |..-.........6A.]|
000017F0  03 6D 04 4D 02 0C 02 56  D6 01 2D 04 0C D3 32 42  |.m.M...V..-...2B|
```

</details>


<details>
<summary><code>1800–19FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00001800  00 1B 24 0C E3 32 42 00  2B 24 0C F3 32 42 00 3B  |..$..2B.+$..2B.;|
00001810  24 0C C3 32 42 00 0C 42  0C 13 30 75 C2 0C AA A7  |$..2B..B..0u....|
00001820  37 07 0C A7 70 33 82 C6  FB FF 16 03 02 7D 02 0C  |7...p3.......}..|
00001830  EA A7 B7 2E 7A 74 30 A5  C2 0C AB B0 AA E2 A0 A0  |....zt0.........|
00001840  74 A2 47 00 1B 22 0C A7  70 33 C2 C6 F6 FF 16 F6  |t.G.."..p3......|
00001850  00 3D 02 0C E5 57 B3 0A  3A 34 0C A4 42 43 00 1B  |.=...W..:4..BC..|
00001860  22 1D F0 00 00 00 00 00  36 81 00 6D 03 3D 02 4D  |".......6..m.=.M|
00001870  01 0C 02 29 04 29 14 29  24 29 34 52 C1 10 0C 02  |...).).)$)4R....|
00001880  29 05 29 15 29 25 29 35  B8 06 C8 16 AD 05 25 EA  |).).)%)5......%.|
00001890  FF 2D 0A B8 03 C8 13 AD  04 65 E9 FF A7 12 04 21  |.-.......e.....!|
000018A0  E1 FA 1D F0 0C B3 37 92  07 31 02 FB 0C B6 06 01  |......7..1......|
000018B0  00 31 01 FB 0C 86 AD 03  BD 06 0C 06 0C 03 27 B3  |.1............'.|
000018C0  44 7D 03 0C EC C7 B7 41  7A 75 C2 07 00 7D 03 0C  |D}.....Azu...}..|
000018D0  ED D7 B7 35 7A 74 72 07  00 77 1C 24 7D 03 B7 B7  |...5ztr..w.$}...|
000018E0  28 7A 7A 72 07 00 0C 1C  70 D5 41 1B DD 00 1D 40  |(zzr....p.A....@|
000018F0  00 CC A1 0B CC 70 70 44  00 17 40 00 7C A1 70 66  |.....ppD..@.|.pf|
00001900  20 1B 33 C6 ED FF 2D 06  1D F0 00 00 00 00 00 00  | .3...-.........|
00001910  36 41 00 5D 02 0C 02 0C  04 37 B4 19 4D 02 0C E6  |6A.].....7..M...|
00001920  67 B4 14 4A 45 30 60 44  60 60 74 62 44 00 1B 22  |g..JE0`D``tbD.."|
00001930  30 35 41 06 F8 FF 1D F0  00 00 00 00 36 41 01 29  |05A.........6A.)|
00001940  41 ED 05 FD 06 40 60 F4  40 20 F5 70 43 C5 8D 04  |A....@`.@ .pC...|
00001950  89 01 70 4A 41 40 40 84  8D 04 89 51 70 40 94 AD  |..pJA@@....Qp@..|
00001960  04 0C 05 0C 04 F7 B4 2C  7D 04 0C EB B7 37 02 06  |.......,}....7..|
00001970  8A 00 7A 7E 72 07 00 0C  7B B0 77 82 7A 76 4B 77  |..z~r...{.w.zvKw|
00001980  B1 80 FA B7 37 02 46 84  00 7A 73 72 07 00 7A 55  |....7.F..zsr..zU|
00001990  1B 44 C6 F3 FF 50 41 41  40 7A C0 88 01 89 11 56  |.D...PAA@z.....V|
000019A0  46 00 4C E4 86 00 00 42  A0 9B 4A 46 8D 04 89 61  |F.L....B..JF...a|
000019B0  0C 0A F7 3A 02 06 78 00  4D 0A 0C E5 57 34 02 06  |...:..x.M...W4..|
000019C0  76 00 4A 4E B2 04 00 0C  74 40 4B 82 4A 46 5D 07  |v.JN....t@K.JF].|
000019D0  4B C4 D1 6B FA D7 3C 02  C6 6F 00 CA C3 C2 0C 00  |K..k..<..o......|
000019E0  CA 77 0C BC C7 9B 0C C2  A0 F2 88 01 C7 98 04 82  |.w..............|
000019F0  A0 94 89 11 C2 C2 10 C7  B5 07 77 B2 04 0C CC C7  |..........w.....|
```

</details>


<details>
<summary><code>1A00–1BFF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00001A00  9B 02 86 63 00 2B B4 C1  5E FA C7 3B 02 86 62 00  |...c.+..^..;..b.|
00001A10  BA B3 B2 0B 00 8D 0B 89  21 3B B4 C1 59 FA C7 3B  |........!;..Y..;|
00001A20  02 86 5D 00 BA B3 B2 0B  00 8D 0B 89 71 5B B4 C1  |..].........q[..|
00001A30  54 FA C7 3B 02 86 58 00  BA B3 B2 0B 00 8D 0B 89  |T..;..X.........|
00001A40  81 6B B4 C1 4F FA C7 3B  02 86 53 00 BA B3 B2 0B  |.k..O..;..S.....|
00001A50  00 88 61 BA B8 7B 44 C1  4A FA C7 34 02 86 4E 00  |..a..{D.J..4..N.|
00001A60  4A 43 42 04 00 80 44 11  4A 4B 8D 04 89 91 0C 0B  |JCB...D.JK......|
00001A70  27 35 01 0C 1B 4D 05 56  1B 00 4D 02 CD 04 98 21  |'5...M.V..M....!|
00001A80  9A 45 B2 C2 10 0C 0D B7  B4 01 0C 1D 56 1D 00 4D  |.E..........V..M|
00001A90  0B 8D 04 89 A1 4D 0C 98  A1 97 34 02 06 3D 00 20  |.....M....4..=. |
00001AA0  B4 C0 C2 A1 D2 C0 BB 82  C2 A2 D1 CA BB 98 51 90  |..............Q.|
00001AB0  BB C0 98 81 90 BB C0 8D  0B 89 B1 50 B4 C0 0C 0C  |...........P....|
00001AC0  98 71 97 3C 02 86 31 00  B0 D1 41 88 91 DA D8 81  |.q.<..1...A.....|
00001AD0  2C FA 89 C1 98 C1 97 3D  02 86 2F 00 DA D3 D2 0D  |,......=../.....|
00001AE0  00 B0 80 04 89 E1 88 E1  56 58 00 D0 D4 41 86 00  |........VX...A..|
00001AF0  00 D0 D0 34 88 11 D0 D8  82 0C F8 82 61 10 92 21  |...4........a..!|
00001B00  10 90 DD C2 D0 83 41 82  61 11 82 21 11 50 88 11  |......A.a..!.P..|
00001B10  82 61 12 D0 82 41 82 61  13 82 21 13 B0 88 11 82  |.a...A.a..!.....|
00001B20  61 14 82 21 12 92 21 14  90 88 20 82 61 15 D0 D3  |a..!..!... .a...|
00001B30  41 82 21 15 D0 D8 20 8D  0D 89 31 88 B1 C0 D8 C0  |A.!... ...1.....|
00001B40  81 36 FA 82 61 16 92 21  16 97 BD 4E DA DD 88 41  |.6..a..!...N...A|
00001B50  DA D8 88 31 80 88 41 82  61 18 88 31 80 80 74 82  |...1..A.a..1..t.|
00001B60  61 19 82 21 19 80 88 11  82 61 1A 82 21 18 92 21  |a..!.....a..!..!|
00001B70  1A 90 88 20 82 61 1B 82  21 1B 80 80 F4 82 61 1C  |... .a..!.....a.|
00001B80  92 21 1C 92 5D 00 98 21  9A BB 1B CC 06 CC FF 1B  |.!..]..!........|
00001B90  44 86 C0 FF 1B AA 06 86  FF 1D F0 00 00 00 00 00  |D...............|
00001BA0  36 81 00 AD 02 BD 06 6D  04 4D 03 C1 44 FA 0C 03  |6......m.M..D...|
00001BB0  C7 B3 3A F0 23 11 71 18  FA 77 32 02 C6 71 00 2A  |..:.#.q..w2..q.*|
00001BC0  72 7A 74 0C 0D D2 57 00  1B 72 27 37 04 0C 02 46  |rzt...W..r'7...F|
00001BD0  00 00 0C 12 D1 11 FA 56  C2 1A D7 37 02 86 69 00  |.......V...7..i.|
00001BE0  7A 27 2A 24 0C 07 72 52  00 1B 33 46 F0 FF 21 34  |z'*$..rR..3F..!4|
00001BF0  FA 2A 2A 28 02 1C E3 37  32 01 1D F0 21 31 FA 2A  |.**(...72...!1.*|
```

</details>


<details>
<summary><code>1C00–1DFF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00001C00  2A 28 02 C0 32 11 00 73  11 2D 01 0C 0A A9 02 A9  |*(..2..s.-......|
00001C10  12 A9 22 A9 32 0C 0A A7  2B 24 52 A0 90 57 33 1C  |..".2...+$R..W3.|
00001C20  52 A1 40 37 35 16 0C 1C  AD 02 25 BC FF F1 25 FA  |R.@75.....%...%.|
00001C30  BD 06 CD 07 DD 02 ED 0A  AD 04 25 D0 FF 1D F0 B8  |..........%.....|
00001C40  05 C8 15 AD 02 A5 AE FF  ED 0A 0C BA A7 1E 04 0C  |................|
00001C50  0A 46 00 00 0C 1A 16 5A  00 B1 1B FA 86 00 00 B1  |.F.....Z........|
00001C60  1B FA B0 C7 20 B1 1A FA  16 5A 00 A1 1A FA 86 00  |.... ....Z......|
00001C70  00 A1 19 FA A0 AB 20 B2  A0 E9 B0 FA 20 AD 04 BD  |...... ..... ...|
00001C80  06 DD 02 A5 CB FF A8 55  A0 A0 04 56 4A 00 0C 0A  |.......U...VJ...|
00001C90  46 00 00 0C 1A 8D 0A 89  41 A8 05 B8 15 B0 AA 20  |F.......A...... |
00001CA0  16 4A 00 0C 0A 46 00 00  0C 1A 8D 0A 89 51 5C 0A  |.J...F.......Q\.|
00001CB0  A7 33 39 A2 A0 E0 A7 B3  33 88 41 16 58 00 A1 07  |.39.....3.A.X...|
00001CC0  FA 46 03 00 88 51 16 58  00 A1 05 FA 86 00 00 A1  |.F...Q.X........|
00001CD0  05 FA BD 0A AD 02 A5 C3  FF B1 03 FA B0 C7 20 F1  |.............. .|
00001CE0  03 FA BD 06 DD 02 ED 0A  AD 04 25 C5 FF A2 A0 E0  |..........%.....|
00001CF0  A7 33 47 A2 A1 80 A7 B3  41 88 41 16 58 00 A1 FC  |.3G.....A.A.X...|
00001D00  F9 86 00 00 A1 FC F9 BD  0A AD 02 65 C0 FF ED 0A  |...........e....|
00001D10  A1 F6 F9 A0 C7 20 88 51  16 48 00 3C AA 86 00 00  |..... .Q.H.<....|
00001D20  A2 A0 6C D0 AA 01 B1 F4  F9 B0 AA 20 B2 A1 37 B0  |..l........ ..7.|
00001D30  FA 20 AD 04 BD 06 DD 02  25 C0 FF A8 45 16 4A 04  |. ......%...E.J.|
00001D40  4C 0A A7 33 3F A2 A1 90  A7 B3 39 B8 45 0C 0C AD  |L..3?.....9.E...|
00001D50  02 A5 A9 FF 31 E5 F9 30  C7 20 F1 E8 F9 BD 06 DD  |....1..0. ......|
00001D60  02 ED 0A AD 04 65 BD FF  B8 25 C8 35 AD 02 25 9C  |.....e...%.5..%.|
00001D70  FF 31 E3 F9 30 C7 20 F1  E3 F9 BD 06 DD 02 ED 0A  |.1..0. .........|
00001D80  AD 04 A5 BB FF 1D F0 00  00 00 00 00 36 41 00 25  |............6A.%|
00001D90  14 00 1D F0 36 41 00 25  21 00 1D F0 36 41 00 E5  |....6A.%!...6A..|
00001DA0  21 00 1D F0 36 41 00 C8  04 D8 14 E8 24 F8 34 AD  |!...6A......$.4.|
00001DB0  02 BD 03 65 4C 00 2D 0A  1D F0 00 00 36 41 00 31  |...eL.-.....6A.1|
00001DC0  90 F9 E0 42 11 4A 33 0C  04 C0 20 00 49 03 31 8D  |...B.J3... .I.1.|
00001DD0  F9 E0 42 11 4A 33 42 A5  00 C0 20 00 49 03 31 8A  |..B.J3B... .I.1.|
00001DE0  F9 E0 22 11 2A 23 31 89  F9 C0 20 00 39 02 1D F0  |..".*#1... .9...|
00001DF0  36 41 00 21 7E F9 4C 03  C0 20 00 39 52 21 7B F9  |6A.!~.L.. .9R!{.|
```

</details>


<details>
<summary><code>1E00–1FFF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00001E00  4C 03 C0 20 00 39 62 1D  F0 00 00 00 36 41 00 3D  |L.. .9b.....6A.=|
00001E10  02 0C 84 0C 02 47 B2 26  52 A0 80 00 02 40 50 50  |.....G.&R....@PP|
00001E20  91 50 53 10 16 55 00 51  B8 F9 86 00 00 51 B7 F9  |.PS..U.Q.....Q..|
00001E30  1C 06 C0 20 00 69 05 A5  FB FF 1B 22 46 F5 FF 1D  |... .i....."F...|
00001E40  F0 00 00 00 36 41 00 20  20 34 C0 22 11 31 67 F9  |....6A.  4.".1g.|
00001E50  42 A0 F0 20 44 30 C0 20  00 49 33 31 64 F9 C0 20  |B.. D0. .I31d.. |
00001E60  00 29 23 E5 F8 FF 1D F0  36 41 00 20 A4 41 65 FD  |.)#.....6A. .Ae.|
00001E70  FF AD 02 25 FD FF 1D F0  36 41 00 41 5C F9 51 A4  |...%....6A.A\.Q.|
00001E80  F9 C0 20 00 59 34 AD 02  25 F8 FF 0C 0A E5 F7 FF  |.. .Y4..%.......|
00001E90  AD 03 A5 F7 FF 0C 0A 65  F7 FF 1D F0 36 41 00 21  |.......e....6A.!|
00001EA0  53 F9 31 9B F9 C0 20 00  39 22 1D F0 36 41 00 0C  |S.1... .9"..6A..|
00001EB0  2A BD 02 65 FC FF 65 FE  FF 1D F0 00 36 41 00 0C  |*..e..e.....6A..|
00001EC0  2A BD 02 65 FB FF AD 03  25 F4 FF 25 FD FF 1D F0  |*..e....%..%....|
00001ED0  36 41 00 21 46 F9 31 8F  F9 C0 20 00 39 22 21 43  |6A.!F.1... .9"!C|
00001EE0  F9 32 A0 F0 C0 20 00 39  32 21 40 F9 4C 03 C0 20  |.2... .92!@.L.. |
00001EF0  00 39 62 0C CA 65 EC FF  0C 1A 25 EC FF 0C 83 0C  |.9b..e....%.....|
00001F00  42 37 B2 09 AD 02 65 EB  FF 1B 22 86 FC FF 2C 6A  |B7....e..."...,j|
00001F10  A5 EA FF 21 36 F9 31 80  F9 C0 20 00 39 92 21 33  |...!6.1... .9.!3|
00001F20  F9 4C 03 C0 20 00 39 C2  A1 61 F9 A5 36 FF 21 2F  |.L.. .9..a..6.!/|
00001F30  F9 0C 23 C0 20 00 39 32  A1 79 F9 A5 35 FF 21 2B  |..#. .92.y..5.!+|
00001F40  F9 0C 23 C0 20 00 39 22  A1 75 F9 A5 34 FF 1C 1A  |..#. .9".u..4...|
00001F50  A5 F5 FF A1 73 F9 E5 33  FF A2 A0 FE 0C 0B E5 F5  |....s..3........|
00001F60  FF A2 A0 C4 B2 A0 80 65  F5 FF 3C AA 5C 5B E5 F4  |.......e..<.\[..|
00001F70  FF 5C 3A 2C 0B 65 F4 FF  A2 A0 63 B2 A0 FF E5 F3  |.\:,.e....c.....|
00001F80  FF 5C 1A 0C 0B 65 F3 FF  5C 8A 0C 0B E5 F2 FF 3C  |.\...e..\......<|
00001F90  6A 0C 0B A5 F2 FF 2C 0A  25 F1 FF 2C 8A E5 F0 FF  |j.....,.%..,....|
00001FA0  65 05 00 1D F0 00 00 00  36 41 00 2C 9A E5 EF FF  |e.......6A.,....|
00001FB0  5C 1A B2 A0 80 65 F0 FF  1D F0 00 00 36 41 00 5C  |\....e......6A.\|
00001FC0  1A 0C 0B A5 EF FF 2C 8A  25 EE FF 1D F0 00 00 00  |......,.%.......|
00001FD0  36 41 00 0C 2A BD 02 25  EA FF 30 A8 41 E5 E2 FF  |6A..*..%..0.A...|
00001FE0  AD 03 A5 E2 FF 40 A8 41  25 E2 FF AD 04 E5 E1 FF  |.....@.A%.......|
00001FF0  A5 EA FF 1D F0 00 00 00  36 41 00 21 EF F8 31 EE  |........6A.!..1.|
```

</details>


<details>
<summary><code>2000–21FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00002000  F8 C0 20 00 38 63 4C 04  40 33 20 C0 20 00 39 62  |.. .8cL.@3 . .9b|
00002010  21 EA F8 31 E9 F8 C0 20  00 38 83 4C 04 40 33 20  |!..1... .8.L.@3 |
00002020  C0 20 00 39 82 21 E4 F8  31 E4 F8 C0 20 00 38 83  |. .9.!..1... .8.|
00002030  42 AF BF 40 33 10 C0 20  00 39 82 21 DF F8 C0 20  |B..@3.. .9.!... |
00002040  00 28 62 4C 03 30 22 10  16 F2 00 21 DB F8 C0 20  |.(bL.0"....!... |
00002050  00 28 82 4C 03 30 22 10  16 12 00 1D F0 21 31 F9  |.(.L.0"......!1.|
00002060  0C 73 C0 20 00 32 62 3A  21 2F F9 0C 03 C0 20 00  |.s. .2b:!/.... .|
00002070  32 62 38 21 2C F9 31 2C  F9 C0 20 00 39 22 21 29  |2b8!,.1,.. .9"!)|
00002080  F9 31 2A F9 C0 20 00 39  32 21 26 F9 0C 03 C0 20  |.1*.. .92!&.... |
00002090  00 39 82 21 24 F9 31 26  F9 C0 20 00 39 52 21 21  |.9.!$.1&.. .9R!!|
000020A0  F9 31 24 F9 C0 20 00 39  62 21 1E F9 31 23 F9 C0  |.1$.. .9b!..1#..|
000020B0  20 00 39 12 1D F0 00 00  36 41 00 21 20 F9 32 A4  | .9.....6A.! .2.|
000020C0  67 C0 20 00 32 62 59 21  1D F9 32 A4 66 C0 20 00  |g. .2bY!..2.f. .|
000020D0  32 62 5A 21 1A F9 32 A4  69 C0 20 00 32 62 5B 21  |2bZ!..2.i. .2b[!|
000020E0  17 F9 32 A4 68 C0 20 00  32 62 5C 21 14 F9 32 A4  |..2.h. .2b\!..2.|
000020F0  65 C0 20 00 32 62 7B 1D  F0 00 00 00 36 41 00 21  |e. .2b{.....6A.!|
00002100  0F F9 32 A5 00 C0 20 00  32 62 7B 0C 83 0C 42 37  |..2... .2b{...B7|
00002110  B2 14 41 BC F8 E0 52 11  5A 44 52 A5 00 C0 20 00  |..A...R.ZDR... .|
00002120  59 04 1B 22 C6 F9 FF 1D  F0 00 00 00 36 41 00 31  |Y.."........6A.1|
00002130  F8 F8 0C 02 37 B2 19 41  FB F8 C0 20 00 48 04 51  |....7..A... .H.Q|
00002140  00 F9 50 44 10 56 34 00  0C 12 1D F0 1B 22 86 F8  |..PD.V4......"..|
00002150  FF 0C 02 1D F0 00 00 00  36 41 00 8D 02 2D 03 3D  |........6A...-.=|
00002160  08 41 F0 F8 16 52 00 21  F7 F8 86 00 00 21 F6 F8  |.A...R.!.....!..|
00002170  C0 20 00 29 44 21 EB F8  B0 33 11 0B 33 C0 20 00  |. .)D!...3..3. .|
00002180  39 72 21 E8 F8 31 F1 F8  C0 20 00 39 02 E5 F9 FF  |9r!..1... .9....|
00002190  56 3A 00 0C 02 1D F0 21  E3 F8 31 DD F8 C0 20 00  |V:.....!..1... .|
000021A0  39 E2 21 E0 F8 31 EA F8  C0 20 00 39 02 E5 F7 FF  |9.!..1... .9....|
000021B0  2D 0A 1D F0 36 61 00 8D  03 3D 07 7D 06 6D 04 4D  |-...6a...=.}.m.M|
000021C0  02 2D 05 5D 08 0C 0A 0C  1B 3A 82 89 01 98 01 97  |.-.].....:......|
000021D0  B2 71 1C 03 30 32 E2 C2  A1 D2 C0 33 82 6A 33 8D  |.q..02.....3.j3.|
000021E0  03 89 11 0C 23 30 87 C2  89 21 0C 03 98 21 97 B3  |....#0...!...!..|
000021F0  4D F0 C3 11 88 11 CA D8  CD 0D 57 BC 54 CA CC CA  |M.........W.T...|
```

</details>


<details>
<summary><code>2200–23FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00002200  C4 C2 1C 00 ED 0C 1B CD  57 BC 46 CA CC CA C4 C2  |........W.F.....|
00002210  1C 00 D1 D0 F8 E0 FA 11  FA DD 00 CC 11 C0 CE 20  |............... |
00002220  C0 20 00 C9 0D 1B AA 1C  0C C7 9A 0D A5 F2 FF 56  |. .............V|
00002230  3A 00 0C 02 1D F0 0C 0A  0C 0B 1B 33 06 EB FF 1B  |:..........3....|
00002240  22 06 E2 FF 16 6A 00 25  F1 FF 2D 0A 1D F0 0C 12  |"....j.%..-.....|
00002250  1D F0 00 00 00 00 00 00  36 41 00 2C AA 6B B2 4A  |........6A.,.k.J|
00002260  22 5B C2 E5 D6 FF 2C BA  5A 23 0B C2 BD 03 25 D6  |"[....,.Z#....%.|
00002270  FF 2C CA A5 C3 FF 1D F0  36 61 00 29 01 21 66 F8  |.,......6a.).!f.|
00002280  27 93 31 22 A1 D2 27 B4  2B 22 A1 D2 27 B5 25 16  |'.1"..'.+"..'.%.|
00002290  26 02 16 F7 01 22 A1 D2  40 22 C0 67 32 16 22 A1  |&...."..@".g2.".|
000022A0  D2 50 22 C0 77 32 0D 1C  02 77 32 08 60 24 20 20  |.P".w2...w2.`$  |
000022B0  20 04 16 32 00 0C 02 1D  F0 AD 04 BD 05 CD 06 DD  | ..2............|
000022C0  07 65 F9 FF 21 3D F8 C0  20 00 28 62 4C 0A A0 22  |.e..!=.. .(bL.."|
000022D0  10 16 B2 05 21 39 F8 C0  20 00 28 82 4C 0A A0 22  |....!9.. .(.L.."|
000022E0  10 56 B2 04 25 DD FF 21  41 F8 A1 89 F8 C0 20 00  |.V..%..!A..... .|
000022F0  A9 32 A8 01 BD 03 CD 04  DD 05 ED 06 FD 07 65 EB  |.2............e.|
00002300  FF 2D 0A A5 B9 FF 65 DF  FF 16 32 00 0C 12 1D F0  |.-....e...2.....|
00002310  21 2A F8 A1 29 F8 C0 20  00 A8 8A 4C 0B B0 AA 20  |!*..).. ...L... |
00002320  C0 20 00 A9 82 AD 04 BD  05 CD 06 DD 07 A5 F2 FF  |. ..............|
00002330  3C 2A 3C CB 25 B4 FF 7A  85 89 11 98 11 97 B5 38  |<*<.%..z.......8|
00002340  1C 02 20 25 E2 72 A1 D2  70 22 82 4A 22 6A 82 89  |.. %.r..p".J"j..|
00002350  21 98 21 97 B2 1D 7D 02  37 B7 24 7A 77 88 01 7A  |!.!...}.7.$zw..z|
00002360  78 72 17 00 AD 07 25 B0  FF 70 A8 41 A5 AF FF 1B  |xr....%..p.A....|
00002370  22 06 F7 FF 1B 55 46 F0  FF 25 B2 FF 0C 12 1D F0  |"....UF..%......|
00002380  00 00 00 00 36 41 00 31  1E F8 E0 42 11 4A 33 0C  |....6A.1...B.J3.|
00002390  44 C0 20 00 49 03 31 1B  F8 E0 42 11 4A 33 42 A5  |D. .I.1...B.J3B.|
000023A0  00 C0 20 00 49 03 31 18  F8 E0 22 11 2A 23 31 11  |.. .I.1...".*#1.|
000023B0  F8 C0 20 00 39 02 1D F0  36 41 00 0C 5A 65 ED FE  |.. .9...6A..Ze..|
000023C0  1D F0 00 00 36 41 00 21  09 F8 31 0C F8 C0 20 00  |....6A.!..1... .|
000023D0  39 A2 32 A0 FA 0C 02 37  B2 1E 41 04 F8 C0 20 00  |9.2....7..A... .|
000023E0  48 F4 51 06 F8 50 44 10  16 34 00 0C 12 1D F0 0C  |H.Q..PD..4......|
000023F0  1A 25 EA FE 1B 22 46 F7  FF 0C 02 1D F0 00 00 00  |.%..."F.........|
```

</details>


<details>
<summary><code>2400–25FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00002400  36 41 00 21 FA F7 31 0F  F8 C0 20 00 39 A2 A5 FA  |6A.!..1... .9...|
00002410  FF 25 FB FF 56 3A 00 0C  02 1D F0 E5 F9 FF 21 F3  |.%..V:........!.|
00002420  F7 C0 20 00 28 F2 31 07  F8 30 22 10 56 32 00 0C  |.. .(.1..0".V2..|
00002430  02 1D F0 21 EE F7 31 03  F8 C0 20 00 39 92 A5 F7  |...!..1... .9...|
00002440  FF 21 EA F7 31 EE F7 C0  20 00 39 92 0C 12 1D F0  |.!..1... .9.....|
00002450  36 41 00 21 E6 F7 31 E9  F7 C0 20 00 39 92 21 E3  |6A.!..1... .9.!.|
00002460  F7 31 F8 F7 C0 20 00 39  92 E5 F4 FF 65 F5 FF 2D  |.1... .9....e..-|
00002470  0A 65 F4 FF 31 DE F7 41  F3 F7 C0 20 00 49 A3 A5  |.e..1..A... .I..|
00002480  F3 FF 0C 03 16 52 01 21  D9 F7 C0 20 00 28 F2 41  |.....R.!... .(.A|
00002490  32 F8 40 22 10 41 30 F8  47 92 01 0C 13 2D 03 1D  |2.@".A0.G....-..|
000024A0  F0 00 00 00 36 41 00 16  52 00 21 2C F8 86 00 00  |....6A..R.!,....|
000024B0  21 2C F8 31 E4 F7 C0 20  00 39 02 E5 EF FF 65 F0  |!,.1... .9....e.|
000024C0  FF 56 3A 00 7C F2 1D F0  E5 EE FF 21 C8 F7 C0 20  |.V:.|......!... |
000024D0  00 28 F2 31 DC F7 30 22  10 56 42 00 0C 02 46 00  |.(.1..0".VB...F.|
000024E0  00 0C 12 31 C2 F7 41 C5  F7 C0 20 00 49 93 1D F0  |...1..A... .I...|
000024F0  36 41 00 4D 02 0C 85 0C  02 57 B2 39 32 A0 80 00  |6A.M.....W.92...|
00002500  02 40 30 30 91 30 34 10  56 43 00 0C 03 46 00 00  |.@00.04.VC...F..|
00002510  0C 13 AD 03 E5 F8 FF 6D  0A 0C 07 77 26 0E 0C 17  |.......m...w&...|
00002520  77 16 04 0C 06 46 00 00  0C 16 37 16 03 0C 02 1D  |w....F....7.....|
00002530  F0 1B 22 86 F0 FF 0C 1A  A5 F6 FF 0C 02 56 1A 00  |.."..........V..|
00002540  0C 12 1D F0 36 41 00 0C  02 0C 84 0C 03 47 B3 19  |....6A.......G..|
00002550  0C 1A 25 F5 FF 5D 0A 0C  06 67 A5 03 7C F2 1D F0  |..%..]...g..|...|
00002560  F0 22 11 5A 22 1B 33 86  F8 FF 0C 1A 65 F3 FF 0C  |.".Z".3.....e...|
00002570  13 37 1A 03 7C F2 1D F0  1D F0 00 00 36 41 00 5D  |.7..|.......6A.]|
00002580  03 3D 02 E5 E7 FF 56 EA  00 21 98 F7 31 F3 F7 C0  |.=....V..!..1...|
00002590  20 00 39 A2 7C F2 1D F0  7C F2 F0 A3 11 25 F5 FF  | .9.|...|....%..|
000025A0  16 FA 02 AD 05 A5 F4 FF  16 7A 02 0C 05 57 24 0C  |.........z...W$.|
000025B0  AD 04 E5 F3 FF 16 1A 00  0C 02 46 05 00 25 E4 FF  |..........F..%..|
000025C0  16 FA 00 F0 33 11 1B A3  65 F2 FF 16 4A 00 65 F7  |....3...e...J.e.|
000025D0  FF 2D 0A E5 E7 FF 56 3A  00 7C F2 1D F0 1D F0 00  |.-....V:.|......|
000025E0  36 41 00 7C FC AD 02 BD  03 25 F9 FF 2D 0A 1D F0  |6A.|.....%..-...|
000025F0  36 41 00 21 7E F7 31 D8  F7 C0 20 00 39 A2 21 7B  |6A.!~.1... .9.!{|
```

</details>


<details>
<summary><code>2600–27FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00002600  F7 31 D5 F7 C0 20 00 39  32 0C FA A5 D7 FF 0C EA  |.1... .92.......|
00002610  25 D7 FF A2 A0 6B 0C 0B  65 FC FF 0C 52 27 9A 38  |%....k..e...R'.8|
00002620  A2 A0 6B 0C 8B A5 FB FF  2D 0A 0C 03 37 22 0D A2  |..k.....-...7"..|
00002630  A0 6B 0C 8B 32 A0 FC 30  C2 10 25 F4 FF A2 A0 6B  |.k..2..0..%....k|
00002640  0C 2B E5 F9 FF 2D 0A 0C  03 37 22 0C A2 A0 6B 0C  |.+...-...7"...k.|
00002650  2B 0C 23 30 C2 20 65 F2  FF 4C 0A 0C 1B 25 F8 FF  |+.#0. e..L...%..|
00002660  0C 02 27 2A 28 4C D3 4C  72 37 B2 0E 4C 0A C2 A0  |..'*(L.Lr7..L...|
00002670  FF BD 02 A5 F0 FF 1B 22  46 FB FF 4C 0A 0C 1B C2  |......."F..L....|
00002680  A0 7F A5 EF FF 4C 0A 0C  6B 0C 7C 25 EF FF 1D F0  |.....L..k.|%....|
00002690  36 41 00 3C 4A 0C 0B A5  F4 FF 2D 0A 0C 03 37 22  |6A.<J.....-...7"|
000026A0  0E 2C 83 30 22 10 0C 83  37 92 04 0C 12 46 00 00  |.,.0"...7....F..|
000026B0  0C 02 1D F0 36 41 00 3C  4A 0C 0B 65 F2 FF 2D 0A  |....6A.<J..e..-.|
000026C0  0C 03 37 22 07 0C 83 30  22 10 56 32 00 7C F2 1D  |..7"...0".V2.|..|
000026D0  F0 3C 4A 1C 8B A5 F0 FF  2D 0A 0C 03 37 22 07 0C  |.<J.....-...7"..|
000026E0  83 30 22 10 56 32 00 7C  F2 1D F0 3C 4A B2 A0 A4  |.0".V2.|...<J...|
000026F0  E5 EE FF 2D 0A 32 A0 64  27 A3 04 7C F2 C6 FF FF  |...-.2.d'..|....|
00002700  1D F0 00 00 36 01 03 22  61 16 CD 03 FD 04 0C 02  |....6.."a.......|
00002710  0C 03 8B 45 8B 75 70 44  82 8D 04 89 41 42 06 00  |...E.upD....AB..|
00002720  F0 44 11 4A 46 8D 04 82  61 17 AD 06 92 21 17 97  |.D.JF...a....!..|
00002730  3A 02 06 E7 00 2B AA 72  0A 00 0B 4A 42 04 00 C0  |:....+.r...JB...|
00002740  44 82 8B 44 40 44 41 70  60 64 F0 66 82 4B 66 60  |D..D@DAp`d.f.Kf`|
00002750  63 41 B2 A0 80 B7 37 02  C6 DB 00 20 D4 C0 30 E6  |cA....7.... ..0.|
00002760  C0 D0 7D 82 E0 BE 82 BA  77 8D 07 89 01 0C 0B 37  |..}.....w......7|
00002770  B6 01 0C 1B 7D 06 56 1B  00 7D 03 0C 0B 57 37 01  |....}.V..}...W7.|
00002780  0C 1B 56 1B 00 7D 05 50  77 C0 70 74 41 8D 07 82  |..V..}.Pw.ptA...|
00002790  61 18 0C 0B 27 B4 01 0C  1B 7D 04 56 1B 00 7D 02  |a...'....}.V..}.|
000027A0  0C 0B 57 37 01 0C 1B 56  1B 00 7D 05 50 77 C0 70  |..W7...V..}.Pw.p|
000027B0  74 41 8D 07 89 11 0C 0B  37 36 01 0C 1B 7D 06 56  |tA......76...}.V|
000027C0  1B 00 7D 03 5A 77 70 74  41 1B 77 0C 08 77 BF 01  |..}.ZwptA.w..w..|
000027D0  0C 18 82 61 19 BD 0F 82  21 19 56 18 00 BD 07 8D  |...a....!.V.....|
000027E0  0B 82 61 1A 0C 0B 27 34  01 0C 1B 7D 04 56 1B 00  |..a...'4...}.V..|
000027F0  7D 02 5A 77 70 74 41 1B  77 0C 08 77 BC 01 0C 18  |}.ZwptA.w..w....|
```

</details>


<details>
<summary><code>2800–29FF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00002800  82 61 1B BD 0C 82 21 1B  56 18 00 BD 07 8D 0B 89  |.a....!.V.......|
00002810  51 82 21 18 BD 08 88 11  7D 08 88 11 98 51 97 38  |Q.!.....}....Q.8|
00002820  02 86 A9 00 92 21 1A 97  3B 02 46 A7 00 C0 87 11  |.....!..;.F.....|
00002830  82 61 1E 82 21 1E 8B 88  82 61 1F 82 21 1F 89 61  |.a..!....a..!..a|
00002840  C0 8B 11 82 61 20 82 21  20 8B 88 82 61 21 82 21  |....a .! ...a!.!|
00002850  21 89 71 88 61 20 88 C0  82 61 22 92 21 22 90 8D  |!.q.a ...a".!"..|
00002860  82 82 61 23 88 71 30 88  C0 82 61 24 92 21 24 90  |..a#.q0...a$.!$.|
00002870  8E 82 82 61 25 82 21 23  92 21 25 9A 88 82 61 26  |...a%.!#.!%...a&|
00002880  82 21 26 89 21 81 C8 F6  82 61 27 88 21 92 21 27  |.!&.!....a'.!.!'|
00002890  97 38 06 0C 08 89 81 C6  11 00 88 21 98 01 97 38  |.8.........!...8|
000028A0  04 0C 08 46 00 00 0C 18  82 61 29 88 21 89 91 82  |...F.....a).!...|
000028B0  21 29 56 38 00 88 01 89  91 88 91 80 88 11 82 61  |!)V8...........a|
000028C0  2A 0C 18 82 61 2B 88 01  92 21 2B 90 88 20 82 61  |*...a+...!+.. .a|
000028D0  2C 82 21 2A 92 21 2C 90  88 C2 82 61 2D 82 21 2D  |,.!*.!,....a-.!-|
000028E0  89 81 88 81 89 A1 88 61  20 88 C0 82 61 2E 98 A1  |.......a ...a...|
000028F0  90 8D 82 82 61 2F 82 A0  80 82 61 30 82 21 2F 92  |....a/....a0.!/.|
00002900  21 30 9A 88 82 61 31 82  21 31 80 88 41 82 61 32  |!0...a1.!1..A.a2|
00002910  82 21 2E 92 21 32 90 88  C0 82 61 33 82 21 33 89  |.!..!2....a3.!3.|
00002920  B1 88 71 30 88 C0 82 61  34 98 A1 90 8E 82 82 61  |..q0...a4......a|
00002930  35 82 A0 80 82 61 36 82  21 35 92 21 36 9A 88 82  |5....a6.!5.!6...|
00002940  61 37 82 21 37 80 88 41  82 61 38 82 21 34 92 21  |a7.!7..A.a8.!4.!|
00002950  38 90 88 C0 82 61 39 82  21 39 89 C1 88 B1 98 B1  |8....a9.!9......|
00002960  90 88 82 82 61 3A 88 C1  98 C1 90 88 82 82 61 3B  |....a:........a;|
00002970  82 21 3A 92 21 3B 9A 88  82 61 3C 81 FA F6 82 61  |.!:.!;...a<....a|
00002980  3D 82 21 3C 92 21 3D 90  88 10 82 61 3E 82 21 3E  |=.!<.!=....a>.!>|
00002990  89 D1 88 D1 98 41 97 38  02 86 47 00 88 41 98 D1  |.....A.8..G..A..|
000029A0  90 88 C0 82 61 40 F0 85  11 82 61 41 82 21 40 92  |....a@....aA.!@.|
000029B0  21 41 90 88 C2 89 E1 0C  F8 82 61 42 88 E1 92 21  |!A........aB...!|
000029C0  42 97 38 04 0C 08 46 00  00 0C 18 82 61 43 88 E1  |B.8...F.....aC..|
000029D0  89 F1 82 21 43 56 38 00  0C F8 89 F1 88 F1 82 61  |...!CV8........a|
000029E0  10 C0 8B 82 82 61 44 82  21 44 7A 88 82 61 45 82  |.....aD.!Dz..aE.|
000029F0  21 45 82 61 11 82 21 11  80 81 41 82 61 46 82 21  |!E.a..!...A.aF.!|
```

</details>


<details>
<summary><code>2A00–2BFF</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 512 B</summary>

```
00002A00  16 92 21 46 9A 88 82 61  47 82 21 47 82 61 12 0C  |..!F...aG.!G.a..|
00002A10  18 82 61 48 82 21 11 92  21 48 90 88 30 82 61 49  |..aH.!..!H..0.aI|
00002A20  82 21 49 80 80 04 82 61  4A 82 21 4A E0 88 11 82  |.!I....aJ.!J....|
00002A30  61 4B 82 21 4B 82 61 13  82 21 12 82 08 00 82 61  |aK.!K.a..!.....a|
00002A40  4C 82 21 4C 82 61 14 82  21 14 92 21 13 00 09 40  |L.!L.a..!..!...@|
00002A50  80 80 91 82 61 4D 82 21  4D 80 80 34 82 61 4E 82  |....aM.!M..4.aN.|
00002A60  21 4E 89 31 88 31 92 21  10 97 B8 04 0C 08 46 00  |!N.1.1.!......F.|
00002A70  00 0C 18 82 61 4F 88 31  82 61 15 82 21 4F 56 58  |....aO.1.a..!OVX|
00002A80  00 82 21 10 82 61 15 82  21 15 98 31 90 88 C0 82  |..!..a..!..1....|
00002A90  61 50 82 21 50 82 61 51  82 21 51 92 21 13 00 19  |aP.!P.aQ.!Q.!...|
00002AA0  40 00 88 A1 82 61 52 82  21 14 92 21 52 9A 88 82  |@....aR.!..!R...|
00002AB0  61 53 82 21 12 92 21 53  92 48 00 1B 77 98 51 97  |aS.!..!S.H..w.Q.|
00002AC0  37 05 88 11 7D 08 1B BB  86 53 FF 2D 04 3D 06 46  |7...}....S.-.=.F|
00002AD0  16 FF 1D F0 36 81 00 29  11 21 28 F6 88 11 27 98  |....6..).!(...'.|
00002AE0  14 21 27 F6 27 93 0E 21  27 F6 27 94 08 22 A3 38  |.!'.'..!'.'..".8|
00002AF0  27 95 02 16 36 00 0C 02  1D F0 0C 03 22 A3 38 2A  |'...6.......".8*|
00002B00  54 2D 04 57 B2 0F 1C F6  60 33 82 62 02 00 60 33  |T-.W....`3.b..`3|
00002B10  30 1B 22 06 FB FF 21 94  F6 27 13 03 0C 02 1D F0  |0."...!..'......|
00002B20  21 18 F6 88 11 2A 38 88  11 2D 08 37 B2 09 0C 05  |!....*8..-.7....|
00002B30  52 42 00 1B 22 86 FC FF  2D 04 32 A0 C7 3A 34 37  |RB.."...-.2..:47|
00002B40  32 02 46 4A 00 32 02 00  88 11 3A 38 1B 52 52 05  |2.FJ.2....:8.RR.|
00002B50  00 80 55 11 5A 33 8D 03  89 31 2B 32 32 03 00 8D  |..U.Z3...1+22...|
00002B60  03 89 41 3B 32 32 03 00  8D 03 89 51 4B 22 8D 02  |..A;22.....QK"..|
00002B70  89 21 88 21 3B 28 88 31  98 41 92 48 00 0C 06 32  |.!.!;(.1.A.H...2|
00002B80  A0 C7 3A 74 0C 03 98 51  97 33 02 46 37 00 0C A5  |..:t...Q.3.F7...|
00002B90  57 93 0B 0C B5 88 41 57  18 04 52 A2 9A 5A 74 88  |W.....AW..R..Zt.|
00002BA0  31 1B 58 0C 7A A0 A3 82  AA A5 0C 08 89 01 0C 05  |1.X.z...........|
00002BB0  0C 0D 0C A5 57 B3 46 B2  02 00 1B 22 88 21 52 08  |....W.F....".!R.|
00002BC0  00 8D 05 89 01 B0 50 54  88 21 2B C8 D2 0C 00 C2  |......PT.!+.....|
00002BD0  C3 30 C2 4A 00 1B CA 98  01 92 4C 00 2B CA 52 4C  |.0.J......L.+.RL|
00002BE0  00 3B CA 88 21 1B E8 E2  0E 00 E2 4C 00 4B CA B0  |.;..!......L.K..|
00002BF0  B6 41 50 BB C0 B0 B0 74  B2 4C 00 86 0A 00 0C 5B  |.AP....t.L.....[|
```

</details>


<details>
<summary><code>2C00–2C9F</code> &nbsp; <strong>Hex and ASCII</strong> &nbsp; · &nbsp; 160 B</summary>

```
00002C00  0C 05 B7 B5 0E 5A CA 5A  D2 D2 0D 00 D2 4C 00 1B  |.....Z.Z.....L..|
00002C10  55 46 FB FF 1B 52 52 05  00 8D 05 89 01 2B 52 52  |UF...RR......+RR|
00002C20  05 00 5B B2 D2 0B 00 6B  22 5B BA 60 C0 74 C2 4B  |..[....k"[.`.t.K|
00002C30  00 6B AA 60 B8 41 B2 4A  00 88 31 1B A8 0C 7B 88  |.k.`.A.J..1...{.|
00002C40  41 B0 B8 82 BA AA 6A AA  B8 01 CD 05 ED 07 65 AB  |A.....j.......e.|
00002C50  FF 1B A7 72 07 00 F0 77  11 7A 7A 88 01 50 58 82  |...r...w.zz..PX.|
00002C60  1B 55 50 51 41 5A 66 1B  33 46 C6 FF 86 B2 FF 21  |.UPQAZf.3F.....!|
00002C70  C4 F5 1D F0 00 00 00 00  00 00 00 00 00 00 00 67  |...............g|
00002C80  5F A7 B2 64 50 52 7D A0  D9 53 E2 47 8A E7 6B 63  |_..dPR}..S.G..kc|
00002C90  46 EF 26 E6 02 73 7D 13  DF 78 0A 85 4B E6 F4 61  |F.&..s}..x..K..a|
```

</details>

</details>

<details>
<summary><strong>How the source mapping was verified</strong></summary>

A tracing build carried the parser’s line numbers through optimization, register allocation, instruction selection and layout. The resulting ELF, function addresses and ESP image matched the release byte for byte. The 10,496 instruction-RAM bytes include 504 bytes of constants. The independent GNU assembler reproduced the next 9,992 bytes, including 99 bytes of alignment.

The map accounts for 3,840 instructions, 99 individual alignment bytes, 126 constant words and 558 other fields. Together the **4,623 records** cover the entire file with no gaps or overlaps.

A compiler-generated function entry or return can point to the function declaration. A shared constant can have many users. A source expression optimized away can have no emitted instruction. Field descriptions for the image and typeface refer to their construction rules.

</details>

[Back to the explorer](#firmware-explorer) · [Back to the watch](#stopwatch-in-blood)

## Toolchain

| Part | Written in Blood | Other inputs and tools |
| --- | --- | --- |
| [Build driver](driver/src/main.blood) | Builds and runs the tools in order and verifies their output | Blood 0.0.22, the host build toolchain and ARM64 Linux |
| [Font packer](font/src/main.blood) | Converts hand-drawn paths and glyph dimensions into the 824-byte table | Five [metric files](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75/assets) from the Rust project supply dimensions and spacing |
| [Xtensa compiler and linker](native/README.md) | Reads the seven watch packages, selects instructions, assigns registers and resolves addresses | The host compiler builds this tool. The tool itself generates the watch code without LLVM, an external assembler or a GNU linker |
| [Image writer](package/src/main.blood) | Writes the ESP headers, segments, padding, checksum and digest | The chip ROM defines the required file format |
| [USB tool](flash/README.md) | Checks the target, sends ROM commands and verifies readback | Linux and libc provide the serial connection. The chip ROM performs the writes |
| Browser demo | The controls, font decoder and renderer compile to an 8,673-byte WebAssembly module | HTML and CSS supply the page. JavaScript connects the clock, input and canvas and supplies a simulated battery level |
| [Verification](#verification) | Tests exercise the compiler, controls, font packer and image writer | The original Rust implementation, QEMU, GNU disassembly tools and host scripts provide independent comparisons |

The Linux utilities depend on the host operating system and libc. The browser preview uses a separate WebAssembly build with simulated inputs. The installed watch contains neither layer.

### How Blood makes the watch code

The [parser](native/src/parse.blood) reads the watch packages. The [lowerer](native/src/lower.blood) breaks expressions into operations on temporary values. It represents wide integers with pairs of registers. The [optimizer](native/src/optimize.blood#L132-L142) can split a register address into a shared base and a small offset.

```blood
        f.code[p].imm=addr&0xfffffc00
        f.code[i].imm=addr&1023
```

For the button register, these lines separate `0x6000403C` into `0x60004000` and `0x3C`. That is why the [eight-byte example](#from-a-blood-line-to-eight-bytes) can reuse the same address as other GPIO operations. In total, 386 load instructions share 126 constant words.

The [register allocator](native/src/alloc.blood) works backward to find which values have to survive each operation. The [instruction selector](native/src/select.blood) chooses Xtensa operations. The [layout pass](native/src/layout.blood) places functions and resolves branch and call targets. The [encoder](native/src/encode.blood) writes 1,627 two-byte instructions and 2,213 three-byte instructions. That adds up to 9,893 bytes of machine code.

The [ELF writer](native/src/write_elf.blood) records two loadable segments. The [packager](package/src/main.blood) wraps them in the format the ESP32-S3 ROM expects. This toolchain targets the operations used by this watch. Adding unrelated Blood programs or drivers may require extending the compiler.

## Reproduce the results

Use a fresh checkout of [`main`](https://github.com/xberenguer/stopwatch-blood/tree/main). The v1.0.0 archive contains the same watch firmware but predates the verification suite, the matched Rust comparison and the [USB programmer fixes](flash/README.md#usb-verification-and-recovery).

Run the firmware checks from the repository root.

```sh
./verify
```

To rebuild both direct-boot implementations, set `ESP_RUSTC` to the Xtensa Rust compiler and run **`./verify --compare`**. This runs the same four routines from both ELFs. It compares both CPU reports and `comparison.json` in the output directory byte for byte with the [published results](docs/comparison.json). See the [matched build requirements](rust/README.md) and [desktop test instructions](desktop/README.md).

Use ARM64 Linux with Blood 0.0.22 and its host build tools, Bash, GNU coreutils, Git, Python 3.10+, Node.js 18+, host Rust 1.88+ with edition 2024 and let chains, the ESP32-S3 Xtensa GCC and binutils toolchain, and Linux user-mode QEMU for Xtensa. The commands need an executable temporary directory. No board or USB connection is required.

By default the script fetches a temporary copy of the original Rust repository and checks out its pinned inputs at `4c846ae`. For a fully offline run, pass `./verify --reference /path/to/stopwatch` with that checkout already present. Use `--out` to name a fresh results directory. Otherwise the script writes a verified build, symbol map, ELF, checksums and a JSON report under `build/`.

<details>
<summary><strong>What does a passing run establish?</strong></summary>

1. The script checks the original inputs, builds the Blood tools and regenerates the 824-byte typeface. The rebuilt image, ELF and map must match their published SHA-256 values.
2. It compares two copies of the image reconstructed from this page against the new build. It checks the [standalone viewer](docs/firmware-explorer.html) in a simulated document, including all 4,623 records and keyboard navigation in the hex grid.
3. It runs the button, compiler, font and packager tests, builds the USB programmer, then simulates programming and rollback over local sockets. The test requires exactly one reboot request after a successful write and none on failure.
4. A [traced build](trace/README.md) checks the source locations of 3,840 instructions in both listings and the viewer. The GNU assembler independently reproduces the instruction and alignment bytes.
5. The [CPU harness](testing/README.md) executes four routines from the ELF under QEMU. A freshly compiled copy of the original Rust controls supplies the button reference. The rounded Blood face supplies the reference frame hashes. The host replays 1,638 rectangles from the expected display model. Separate checks replay both [watch input timelines](testing/board/events.json) and run the illustrated digit change through the compiled selector and renderer. The generated Blood CPU report must match the [published report](docs/blood-cpu.json).

Set `BLOOD`, `RUSTC`, `XTENSA_PREFIX` and `QEMU_XTENSA` for tools outside PATH. The cross-tool prefix includes the trailing hyphen, for example `xtensa-esp32s3-elf-`. The C and assembly adapters in `testing/` run only in the emulator. They never enter the watch image. The checker exits on the first failed command.

</details>

## Verification

| Measurement | Result |
| --- | --- |
| Watch image | 10,496 bytes of instructions and constants, 844 bytes of initialized data, 84 bytes of ESP framing |
| Flash footprint | Three 4 KiB sectors, including 864 bytes left erased |
| Build on ARM64 Linux | 6.333 seconds, largest process 203.5 MiB peak RSS |
| Tool and example tests | 3 button examples, 4 font tests, 6 compiler tests and 6 packager tests passed |
| USB simulator | 176 simulated runs and 10 boundary checks passed |
| Controls | 4,188 samples matched the Rust reference |
| Drawing | 4,022 strip selections, 47,259 decoded font bytes and 41 full frames matched the rounded Blood reference |
| Watch on USB power | Flash readback passed. The ROM printed `entry 0x403801f8` on two restarts |

The build measurement covers one single-core run in a RAM-backed workspace after the driver was built. It includes building the host utilities. The watch compiler emits Xtensa code without an external target assembler, linker or LLVM backend. The host compiler, Linux and libc remain external.

The ROM message identifies the intended entry address. It cannot establish what ran after the handoff. The [QEMU results](docs/blood-cpu.json) cover four routines with scripted inputs. A separate instrumented build in the watch’s RAM completed three short timer wakes and one full interval. The illustrations are emulated. Separate [hardware trials](testing/board/README.md) confirmed panel output on USB power. Physical button response, battery-only operation, cold startup, clock drift and current draw remain unmeasured.

The firmware is a direct-boot image for the Waveshare ESP32-S3-Touch-AMOLED-1.75C. It replaces the bootloader at offset zero. **Do not write it to an OTA slot or use it as a factory installer.** The [USB utility](flash/README.md) requires an existing verified installation and a device-specific profile.

## Build

Use ARM64 Linux with [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22) and its host build tools. These commands use Bash, a writable executable temporary directory and a local checkout of this repository. They do not open a USB port.

### Try a button press

The [button tests](examples/buttons.blood) pass timestamps in microseconds to the production state machine. A press must stay down for 12 milliseconds. Once it qualifies, timing starts at first contact. A bounce that ends one microsecond too soon leaves the stopwatch at zero.

```sh
export BLOOD="${BLOOD:-$(command -v blood)}"
root="$PWD"
work=$(mktemp -d -t stopwatch.XXXXXXXX)
export TMPDIR="$work" XDG_CACHE_HOME="$work/cache"
export BLOOD_THREADS=1 BLOOD_JOBS=1 BLOOD_OBJ_CACHE=0
(
set -euo pipefail
: "${BLOOD:?Blood must be in PATH}" "${work:?Temporary directory required}"
cp -R source/firmware/controls "$work/watch"
cp examples/buttons.blood "$work/watch/src/"
(cd "$work/watch" && "$BLOOD" --db "$work/db-examples" test)
)
```

### Build the firmware

Continue in the same shell. The five input files supply the original [glyph metrics](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75/assets). The font packer uses its own [stroke paths](font/src/paths.blood). If the reference is already checked out at that revision, set `ASSETS` to its absolute assets directory before running this block. The checksum check fails if even one byte differs from the release.

```sh
(
set -euo pipefail
: "${work:?Run the button example first}"
if [[ -z "${ASSETS:-}" ]]; then
  git clone --no-checkout https://github.com/xberenguer/stopwatch.git "$work/reference"
  git -C "$work/reference" checkout 4c846ae567f5aa6c38b00ee2beea99830cd27c75 -- assets
  export ASSETS="$work/reference/assets"
fi
(cd driver && "$BLOOD" --db "$work/db" build --release --opt z -o "$work/wbuild")
"$work/wbuild" "$root" "$ASSETS" "$work/release.bin"
printf '%s  %s\n' 09cda43c397da46c14725472d68d5901132b5eb8eed75343814a20517586972b "$work/release.bin" | sha256sum -c -
)
```

The [driver](driver/src/main.blood) regenerates and checks the font, compiles the watch, then writes `release.bin.elf`, `release.bin.map` and the ESP image `release.bin`. An optional fourth argument is a reference binary that must match before any output is published.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| masks.bin | 824 | `aca067cf52ba6267b4f38bc6225830bfab003c3fd97545b7e7689ba19cae2f1d` |
| release.bin | 11,424 | `09cda43c397da46c14725472d68d5901132b5eb8eed75343814a20517586972b` |

### Run the remaining checks

```sh
(
set -euo pipefail
: "${work:?Run the build first}"
cp "$work/release.bin.elf" "$work/release.elf"
export S3_TEST_DIR="$work"
export ASSETS="${ASSETS:-$work/reference/assets}"
for unit in font native package; do
  (cd "$unit" && "$BLOOD" --db "$work/db-$unit" test)
done
)
```

Each block stops at the first failing command and returns a nonzero status. The checks cover the 824-byte table, compiler parsing and encoding, image construction, and rejection of malformed inputs. See the [offline programming tests](#offline-tests) for a simulated upgrade and rollback.

### Offline tests


From the repository root, continue in the same Bash shell as the [build](#build). The simulator uses a local socket pair. The hardware transport is excluded.

```sh
(
set -euo pipefail
: "${work:?Run the build first}"
mkdir -p "$work/sim/src"
cp flash/tests/package.blood "$work/sim/"
cp flash/tests/main.blood flash/src/{image,sha256,check,program}.blood "$work/sim/src/"
cp flash/tests/rollback.bin "$work/sim/release.bin"
cp "$work/release.bin" "$work/sim/native.bin"
(cd "$work/sim" && "$BLOOD" --db "$work/db-sim" build --release --opt z -o "$work/check")
S3_TEST_DIR="$work/sim" "$work/check"
)
```

The expected result is 176 simulated runs and 10 boundary checks. The 11,504-byte [rollback fixture](flash/tests/rollback.bin) is a reference firmware file. It contains no device backup.

## Files

The [firmware explorer](#firmware-explorer) and [raw hex](#raw-hex) above work directly on this page. The [release page](https://github.com/xberenguer/stopwatch-blood/releases/tag/v1.0.0) also offers a playable stopwatch and a searchable byte viewer as optional offline HTML files, alongside the firmware, original source archive and checksums. Use [main](https://github.com/xberenguer/stopwatch-blood/tree/main) for the current USB programmer, tests and comparisons.

[Source and attribution](THIRD_PARTY.md) · [Annotated listing](docs/bytes.md) · [Back to the watch](#stopwatch-in-blood)
