# Stopwatch in Blood

A two-button stopwatch for the Waveshare ESP32-S3-Touch-AMOLED-1.75C. The firmware fits in **11,424 bytes**, including the rounded typeface.

[Try the stopwatch](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/stopwatch.html) · [Explore the bytes](docs/bytes.md) · [Build it](BUILD.md) · [Source](source/firmware/) · [Explore Blood](https://blood-lang.org/)

![Three emulated watch faces showing a paused lap at 01:23.47, a running timer at 12:34:56.78 and a battery reading of 63 percent](docs/preview.png)

The big button starts, pauses and resumes. The small one records a lap while running and resets the timer while paused. At zero, hold the small button for 0.6 seconds to blank the display. Keep holding to 1.2 seconds to see the battery.

The [offline demo](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/stopwatch.html) runs the Blood controls and renderer in your browser. Download the HTML file and open it locally. The battery reading is simulated.

## What’s written in Blood?

**All 68 functions in the watch image come from Blood source.** That includes the first instruction after the chip hands over control, the drivers that read the pins and talk to the panel, and the code that puts the watch to sleep. The image contains no hand-written C, Rust or assembly, and links no operating system, C library or vendor SDK.

[Blood](https://blood-lang.org/) is a general-purpose programming language that compiles to native code and WebAssembly. It uses compile-time ownership checks to manage memory without a garbage collector. Its *typed effects* let a function declare which services it needs. The [language and compiler](https://github.com/anomalyco/blood) are still in pre-alpha.

### One read, two buttons

```blood
@c_fn("buttons",signal_safe: true)
pub fn buttons() -> u32 needs { Reg } {
    let gpio = Reg.read(0x6000403c)
    // GPIO3 active high, GPIO0 active low. A single snapshot orders ties.
    ((gpio >> 3) & 1) | (((gpio ^ 1) & 1) << 1)
}
```

[`needs { Reg }`](source/firmware/io/src/io.blood#L5-L15) declares access to the hardware registers. One button reads high when pressed and the other reads low. The result is `1` for the big button, `2` for the small one and `3` for both together.

The name `@c_fn` describes how the function is exposed to other code. Its body is Blood. The [watch compiler](native/src/lower.blood#L391-L394) turns `Reg.read` into a direct memory access. The [stopwatch logic](source/firmware/controls/src/step.blood) receives the two bits and a timestamp, so a [test](examples/buttons.blood) can reproduce a bouncing button without a physical watch.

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

The ROM is fixed inside the chip and sits outside the firmware file. Once the ROM transfers control, the watch runs the compiled Blood code directly.

## Inside 11,424 bytes

[Explore every byte offline](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/firmware-explorer.html) · [Read the annotated listing](docs/bytes.md) · [See all 714 hex rows](docs/firmware.hex.txt)

| What the file contains | Bytes |
| --- | ---: |
| 3,840 Xtensa instructions across 68 functions | 9,893 |
| 126 shared 32-bit constants | 504 |
| Alignment between functions | 99 |
| Rounded typeface | 824 |
| Redraw tables and one alignment byte | 20 |
| Image and segment headers | 40 |
| End padding, checksum and SHA-256 digest | 44 |
| **Total** | **11,424** |

The face needs just **23 characters**, including the space. The [font packer](font/src/paths.blood) draws the 9 by turning the 6 upside down. The 824 bytes store measurements and strokes. On the watch they expand into **47,259 bytes of masks in RAM**. The table counts the stored data once. The rasterizer’s instructions are already in the first row.

Open the downloaded explorer in a browser. Try offset [`0x11DD`](docs/bytes.md#one-button-read) to see where `28 F2` reads the button pins. Select a different byte to see its instruction or data field, the corresponding Blood line, and the other bytes that share it.

## What runs on the computer?

| Part | Written in Blood | Other inputs and tools |
| --- | --- | --- |
| [Build driver](driver/src/main.blood) | Builds and runs the tools in order and verifies their output | Blood 0.0.22, the host build toolchain and ARM64 Linux |
| [Font packer](font/src/main.blood) | Converts hand-drawn paths and glyph dimensions into the 824-byte table | Five [metric files](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75/assets) from the Rust project supply dimensions and spacing |
| [Xtensa compiler and linker](native/README.md) | Reads the seven watch packages, selects instructions, assigns registers and resolves addresses | The host compiler builds this tool. The tool itself generates the watch code without LLVM, an external assembler or a GNU linker |
| [Image writer](package/src/main.blood) | Writes the ESP headers, segments, padding, checksum and digest | The chip ROM defines the required file format |
| [USB tool](flash/README.md) | Checks the target, sends ROM commands and verifies readback | Linux and libc provide the serial connection. The chip ROM performs the writes |
| [Browser demo](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/stopwatch.html) | The controls, font decoder and renderer compile to an 8,673-byte WebAssembly module | HTML and CSS supply the page. JavaScript connects the clock, input and canvas and supplies a simulated battery level |
| [Verification](BUILD.md#verification) | Tests exercise the compiler, controls, font packer and image writer | The original Rust implementation, QEMU, GNU disassembly tools and host scripts provide independent comparisons |

The [watch compiler](native/src/main.blood) understands the subset of Blood used here. The broader language’s ownership and effect checks belong to the upstream compiler. The watch compiler does not implement all of them. No browser, Linux process or build tool is installed on the watch.

## What’s been tested?

The controls matched the [Rust stopwatch](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75) across **4,188 samples**. In emulation, **41 complete frames** matched the rounded Blood reference pixel for pixel. On a USB-powered watch, the installed image passed readback and reached its entry point on two restarts.

[Measurements and limits](BUILD.md#verification) · [Emulator results](docs/checks.json) · [Attribution](THIRD_PARTY.md)

**Hardware note** — This direct-boot image replaces the normal bootloader. The [USB tool](flash/README.md) only supports a previously verified installation on this exact board.
