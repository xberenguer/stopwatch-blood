# Stopwatch in Blood

**How much firmware does a two-button ESP32-S3 stopwatch need?** On the Waveshare ESP32-S3-Touch-AMOLED-1.75C, **11,424 bytes** include the rounded typeface, AMOLED and battery drivers, timing logic and light sleep. The bare-metal watch boots directly from the chip’s factory ROM.

Follow [one GPIO read](#from-a-blood-line-to-eight-bytes) from [Blood](https://blood-lang.org/) source to eight bytes of machine code. The [native Xtensa compiler and linker](native/README.md), [ESP image packager](package/src/main.blood) and [USB programmer](flash/README.md) are written in Blood too. The watch compiler handles the subset of Blood used here.

[On one USB-powered watch](#what-happened-on-the-actual-watch), Blood and the [matched Rust build](#blood-vs-rust) (**9,952 bytes**) both drew the face from RAM. Only Blood was installed in flash.

[Get the offline demo](https://github.com/xberenguer/stopwatch-blood/releases/tag/v1.0.0) · [Build on ARM64 Linux](#build) · [Offline tests](#offline-tests) · [Firmware explorer](#firmware-explorer)

![The Blood renderer animates a recorded lap, a timer with hours and a simulated battery reading on three round charcoal-backed displays](docs/states.gif)

*The watch renderer in motion. Left to right, the stopwatch pauses at 01:23.47 with a 01:14.32 lap, the timer runs past twelve hours, and a long press reveals a simulated 63% battery level.* [View still frames](docs/preview.png)

[How it works](#from-blood-to-the-watch) · [Controls](#controls) · [Blood vs Rust](#blood-vs-rust) · [Inside the watch](#inside-the-watch) · [Raw hex](#raw-hex) · [Toolchain](#toolchain) · [Reproduce](#reproduce-the-results) · [Verification](#verification)

## From Blood to the watch

### Is the firmware 100% Blood?

**Yes. All 68 functions come from nine Blood source files in [seven packages](native/src/parse.blood#L575-L595).** That includes the first instruction after the ROM handoff. The image links no hand-written assembly, C, Rust, OS, C library or vendor SDK.

The [3,840 Xtensa instructions](#firmware-explorer) take **9,893 bytes**. The other [1,531 bytes](#where-the-bytes-go) hold the typeface, redraw tables, constants, alignment and ESP framing. The factory ROM, host tests, [Rust comparison](#blood-vs-rust) and HTML viewer all sit outside the image.

Blood configures the pins and sends pixels over SPI. If a transfer times out, the [panel driver](source/firmware/panel/src/panel.blood#L226-L253) can replay the region by driving the pins directly.

### How does Blood build its own target?

The [upstream Blood compiler](https://github.com/anomalyco/blood) builds the host tools on ARM64 Linux. Open [`compile_watch`](native/src/main.blood#L3-L34) to follow the compiler from parsing to a linked ELF. This [specialized compiler](native/README.md) uses a fixed memory map and trusts the seven watch packages. It lacks the upstream compiler’s full ownership and effect checks and provides no general runtime or heap allocator.

![The Blood build driver runs the font packer, Xtensa compiler and ESP image packager. The USB programmer can install the result on a provisioned device.](docs/pipeline.svg)

### From source to silicon

| Step | What to look for in the source |
| --- | --- |
| [Build driver](driver/src/main.blood#L60-L81) | Build and run the font packer, native compiler and image writer on the host. |
| [Font packer](font/src/main.blood#L74-L95) | Combine glyph dimensions and spacing with the [stroke paths](font/src/paths.blood). Check all 824 bytes against the selected face. |
| [Parser](native/src/parse.blood#L575-L595) | Read nine Blood files, check the manifests and build a tree of declarations and expressions. |
| [Lowerer](native/src/lower.blood#L387-L398) | Turn a register read into a memory operation. Keep the target name for a normal call. |
| [Optimizer](native/src/optimize.blood#L121-L143) | Fold constants, remove unused values and share peripheral base addresses. |
| [Register allocator](native/src/alloc.blood#L16) | Keep live values in registers or save them on the stack across calls. |
| [Instruction selector](native/src/select.blood#L9) | Choose short Xtensa instructions where the registers and operands allow. |
| [Linker](native/src/layout.blood#L7) | Place the constant pool and functions, expand long branches and resolve calls. |
| [Xtensa encoder](native/src/encode.blood#L77) | Write two or three bytes per instruction. The [ELF writer](native/src/write_elf.blood#L34) describes two RAM segments. |
| [Firmware packager](package/src/main.blood#L13-L35) | Add ESP headers, checksum, padding and SHA-256 digest. |
| [USB programmer](flash/README.md) | Check the device profile before writing and verify the result by readback. |
| [ESP32-S3 startup](source/firmware/release/src/main.blood#L158-L175) | The ROM loads both segments and jumps to `0x403801F8`. Blood sets up the timer, reads both pins, expands the font and draws the first frame. |

**Who writes to flash?** The [Blood USB programmer](flash/src/program.blood#L9) checks the installation, sends twelve blocks to Espressif’s ROM and verifies readback. Each block carries 1,024 data bytes and 16 command bytes before framing. The ROM writes flash. At reset it loads 844 data bytes and 10,496 instruction RAM bytes. The firmware runs from SRAM. The tools, ELF metadata and symbol map stay on the host.

**Board support.** Direct boot replaces the usual bootloader at offset zero. The USB tool upgrades previously verified installations only. A new board needs separate provisioning. All [verification steps](#reproduce-the-results) run without a board.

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

**Matched Rust saves 1,472 bytes.** Both direct-boot images fit in three 4 KiB flash sectors. The original Rust app relies on an existing bootloader and a full framebuffer.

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

These checks leave cold boot, SPI timing, wake behavior, battery life and clock accuracy open.

</details>

### What happened on the actual watch?

On [one USB-powered Waveshare](testing/board/README.md#exact-image-segments), the ROM loaded each release’s two unmodified segments into SRAM. Both times the panel went dark and redrew `00:00.00`. After each trial the host verified the installed Blood image and protected flash ranges, then restarted Blood from flash. Rust ran only in RAM.

**Why did the second pause differ by one hundredth?** In [two separate diagnostic builds](testing/board/inputs.patch), seven scripted button presses replaced physical switch readings. The watch kept its normal timer, polling, 12 ms debounce and display routines. Each build logged the first poll that saw a press and the poll that accepted it. Here’s what appeared on the physical panel.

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

The display drops fractions of a hundredth. The second pause was scheduled for 7,810,000 µs. Blood sampled it 6,039 µs later and Rust 23 µs later. Those are individual observations with instrumentation. The [scripted inputs](testing/board/README.md#scripted-controls) bypassed the physical switches. The panel and the watch’s timer were real.

With `./verify --compare`, the [replay test](testing/check.py) feeds each timeline to both linked releases in QEMU and to the original Rust controls. It checks all 14 elapsed and lap pairs per implementation. The [trial notes](testing/board/README.md) separate the exact binaries, the instrumented builds and the limits of this evidence.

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

[Blood](https://blood-lang.org/) is a general-purpose language for native programs and WebAssembly. The upstream compiler checks ownership at compile time without a garbage collector. Blood also lets a function declare the services it needs. On this watch, that makes it easy to see where the code touches a physical pin and where it just manipulates values.

The ROM copies two segments to RAM and jumps to [`blood_entry`](source/firmware/release/src/main.blood#L158-L175). All 189 call instructions in this release target functions inside the image.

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

## Firmware explorer

[**Download the full interactive hex explorer**](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/firmware-explorer.html) · [Expandable listing](#explore-by-component) · [Raw hex](#raw-hex)

[![Screenshot of the live offline inspector. The selected 28 F2 instruction at 0x11DD points to line 12 of the Blood input driver. Select the image to download the interactive HTML.](docs/inspector.png)](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/firmware-explorer.html)

Select the screenshot to download the original viewer, then open `firmware-explorer.html` in a browser. A checkout includes the [complete viewer](docs/firmware-explorer.html). It works offline without a server.

Try `0x11DD`. Select either byte to see the instruction, its address in RAM and the Blood line that produced it. Switch to **Blood source** to go the other way. Select **0x11D7** and follow the constant to see which other instructions reuse it. The arrow keys move through bytes and rows. The inspector arrows step through instructions and data fields.

**11,424 bytes · 68 functions · 3,840 instructions.** Each [instruction row](docs/firmware/README.md#reading-a-row) begins with a hexadecimal file offset.

### From a Blood line to eight bytes

```blood
let gpio = Reg.read(0x6000403c)
```

```
Offset    00 01 02 03 04 05 06 07  08 09 0A 0B 0C 0D 0E 0F
000011D0  F0 00 00 00 36 41 00 21  85 FC C0 20 00 28 F2 20
```

This [line in the input driver](source/firmware/io/src/io.blood#L12) becomes the eight bytes at `11D7–11DE`. Expand each instruction to follow the value through the processor.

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

[Open the listing and key](docs/firmware/README.md) or jump to a range. To see the [complete button read](docs/listing/input.md#buttons) in the compact listing, choose `11D4–1D8B` and expand **Buttons and clock** → **buttons**.

* `0000–056B` [Headers, typeface and constants](docs/firmware/01-data.md)
* `056C–11D3` [Startup and sleep](docs/firmware/02-startup.md)
* `11D4–1D8B` [Buttons, timing and the watch face](docs/firmware/03-stopwatch.md)
* `1D8C–2703` [AMOLED and battery drivers](docs/firmware/04-drivers.md)
* `2704–2C9F` [Font rasterizer and image trailer](docs/firmware/05-rasterizer.md)

### Raw hex

[Browse all 714 rows](docs/firmware/06-hex.md) · [Plain text](docs/firmware.hex.txt) · [How the source mapping was verified](docs/firmware/06-hex.md#source-mapping)

The first two bytes, `E9 02`, tell the ROM to load an ESP image with two segments. Bytes 4–7 give the entry address `0x403801F8`. The [first instruction](docs/listing/startup.md#blood_entry) begins at file offset `056C`.

[Back to the explorer](#firmware-explorer) · [Back to the watch](#stopwatch-in-blood)

## Toolchain

| Part | What it uses |
| --- | --- |
| ARM64 Linux | Blood 0.0.22 builds the [driver](driver/src/main.blood) and tools. The [font packer](font/src/main.blood) reads five [metric files](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75/assets) from the original Rust watch. Linux and libc provide the [USB tool’s](flash/README.md) serial connection. |
| ESP32-S3 target | The [watch compiler](native/README.md) emits Xtensa code without LLVM, an external assembler or a GNU linker. The [image writer](package/src/main.blood) packages both RAM segments for the ROM. |
| [Browser demo](https://github.com/xberenguer/stopwatch-blood/releases/tag/v1.0.0) | The controls, font decoder and renderer compile to 8,673 bytes of WebAssembly. HTML and CSS supply the page. JavaScript connects the clock, input and canvas and simulates the battery. |
| [Verification](#verification) | The original Rust code, QEMU, GNU tools and host scripts provide independent comparisons. |

### How Blood makes the watch code

The [parser](native/src/parse.blood) reads the packages. The [lowerer](native/src/lower.blood) gives temporary values virtual registers, using pairs for wide integers. The [optimizer](native/src/optimize.blood#L132-L142) can split a register address into a shared base and a small offset.

```blood
        f.code[p].imm=addr&0xfffffc00
        f.code[i].imm=addr&1023
```

In the [eight-byte read](#from-a-blood-line-to-eight-bytes), `0x6000403C` becomes a shared GPIO base of `0x60004000` plus `0x3C`. Across the image, 386 loads share 126 constant words.

The [allocator](native/src/alloc.blood) works backward to find live values. After [instruction selection](native/src/select.blood) and [layout](native/src/layout.blood), the [encoder](native/src/encode.blood) writes 1,627 two-byte and 2,213 three-byte instructions, totaling 9,893 bytes.

The [ELF writer](native/src/write_elf.blood) records two loadable segments. The [packager](package/src/main.blood) wraps them in the format the ESP32-S3 ROM expects. Other Blood programs or drivers may require compiler changes.

## Reproduce the results

Use [`main`](https://github.com/xberenguer/stopwatch-blood/tree/main). The v1.0.0 archive has the same firmware but predates the verification suite, matched Rust build and [USB programmer fixes](flash/README.md#usb-verification-and-recovery).

Run [`verify`](verify) from the repository root on **ARM64 Linux**. No board or USB connection is required.

Use Blood 0.0.22 with its host tools, Bash, GNU coreutils, Git, Python 3.10+, Node.js 18+, host Rust 1.88+ with edition 2024 and let chains, ESP32-S3 Xtensa GCC and binutils, Linux user-mode QEMU for Xtensa and an executable temporary directory.

```sh
./verify
```

By default the script fetches the original Rust repository at `4c846ae`. To work **offline**, use a local checkout with the [pinned inputs](testing/reference.sha256) already present.

```sh
./verify --reference /path/to/stopwatch
```

For [matched Rust](rust/README.md#repeat-the-build-and-cpu-checks), set `ESP_RUSTC` to Espressif’s Xtensa compiler and run `./verify --compare`. Add `--reference /path/to/stopwatch` to stay offline. QEMU runs the same four routines from both ELFs. The CPU reports and [comparison.json](docs/comparison.json) must match the published files byte for byte. The script saves the results, build outputs and checksums under `build/` or in a new directory specified with `--out`. The [desktop tests](desktop/README.md) run separately.

<details>
<summary><strong>What does a passing run establish?</strong></summary>

1. The script checks the original inputs, builds the Blood tools and regenerates the 824-byte typeface. The rebuilt image, ELF and map must match their published SHA-256 values.
2. The [byte check](testing/bytes.py) compares the build with two copies of the image reconstructed from the [annotated listing](docs/firmware/README.md) and [raw hex](docs/firmware/06-hex.md). The [viewer test](testing/viewer.cjs) checks the [standalone viewer](docs/firmware-explorer.html) in a simulated document, including all 4,623 records and hex grid keyboard navigation.
3. The script runs the button, compiler, font and packager tests, builds the USB programmer, then simulates programming and rollback over local sockets. The test requires exactly one reboot request after a successful write and none on failure.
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

The measurement covers one single-core build in a RAM-backed workspace. Timing began after the driver was built and includes the host utilities.

The ROM message identifies the jump target. It cannot show what ran after the handoff. The [QEMU results](docs/blood-cpu.json) cover four routines with scripted inputs. A separate diagnostic in RAM completed three short timer wakes and one full interval. The illustrations are emulated. [Hardware trials](testing/board/README.md) confirmed panel output on USB power. Physical button response, battery-only operation, cold startup, clock drift and current draw remain unmeasured.

**Do not write this image to an OTA slot or use it as a factory installer.** It replaces the bootloader at offset zero. The [USB utility](flash/README.md) needs a verified installation and device-specific profile. The original upgrade was verified on hardware. The revised failure handling and rollback were tested in simulation.

## Build

For a [step-by-step build](BUILD.md), use **ARM64 Linux**, [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22), its host tools and a writable temporary directory that allows execution. Start in the repository root and run all four blocks in the same Bash shell. No USB port is opened.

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

The checks cover the 824-byte table, parsing, encoding, image construction and malformed inputs. Each subshell exits on failure. Continue with the [offline programming tests](#offline-tests).

### Offline tests

After the [build](#build), test programming and rollback over a local socket pair. The simulator excludes the hardware transport.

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

## Reusing the compiler

Start with the [eight-byte GPIO walkthrough](https://xn--sg8hhb.ws/projects/blood-xtensa/) or go straight to the [Xtensa encoder](native/src/encode.blood). The [compiler guide](native/README.md) describes the supported subset and the assumptions specific to this watch.

My original contributions are public domain where I control the rights. You can reuse an individual example or a component. The [upstream MIT notice and third-party terms](THIRD_PARTY.md) still apply to the material they cover.

## Files

The [release page](https://github.com/xberenguer/stopwatch-blood/releases/tag/v1.0.0) offers a playable stopwatch and a searchable byte viewer as optional offline HTML files, alongside the firmware, original source archive and checksums. Use [main](https://github.com/xberenguer/stopwatch-blood/tree/main) for the current USB programmer, tests and comparisons.

[Source and attribution](THIRD_PARTY.md) · [Annotated listing](docs/bytes.md) · [Back to the watch](#stopwatch-in-blood)
