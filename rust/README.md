# Matched direct-boot Rust comparison

This separate bare-metal implementation tests how small Rust can get with the same design constraints as the Blood stopwatch. The original [Rust 1.1.6 project](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75) supplies the reference binary, assets and control outputs. The Blood release remains the watch firmware under test.

**Tested in SRAM on one USB-powered watch.** The [hardware trials](../testing/board/README.md) used a separate RAM loader. Rust was never written to flash. The production programmer accepts the verified Blood images only. Treat the Rust build as a comparison target. Its cold boot and battery operation remain unverified.

## Repeat the build and CPU checks

Follow the [verification prerequisites](../BUILD.md#reproduce-the-results). Add Espressif’s Xtensa Rust distribution including its own rust-src tree. The tested compiler is `rustc 1.97.0-nightly (8ea53bcd7 2026-07-08)`, Espressif 1.97.0.0 with LLVM 21.1.3. The ESP32-S3 linker reports GNU ld 2.35.1.20201223 from esp-2021r2-patch5. A different compiler revision can change the image and will fail the pinned release check. Run from the repository root.

```sh
export ESP_RUSTC=/absolute/path/to/esp/bin/rustc
export XTENSA_PREFIX=/absolute/path/to/bin/xtensa-esp32s3-elf-
./verify --compare --reference /path/to/stopwatch
```

The ordinary `RUSTC` is the host compiler for the reference controls. `ESP_RUSTC` builds the comparison firmware. Leave out `--reference` to fetch the pinned inputs. The command writes both firmware files, ELFs, CPU reports, a comparison JSON and checksums to a new output directory. It never opens a serial device.

## Match the design

| Area | Implementation |
| --- | --- |
| [Controls and rendering](core.rs) | Four exported routines handle debouncing, elapsed time and laps, strip selection, font expansion and painting. The linked table is the same checked 824-byte asset. |
| [Reset and sampling](main.rs) | The ROM supplies the initial stack. The entry function initializes clocks, prepares pins, reads the system counter and polls input between transfers. |
| [AMOLED](panel.rs) | SPI2 sends pixel pairs from one reusable strip. A timed-out transfer falls back to manual pin control for that region. |
| [Battery](battery.rs) | Open-drain I²C with bounded clock stretching. The gauge supplies charge status and percentage. |
| [Sleep](sleep.rs) | Recheck power and buttons, retain SRAM, arm GPIO and a periodic alarm, then restore the original configuration on return. |
| [Linking](layout.ld) | The data segment begins at `0x3FC98000` and instruction memory at `0x40380000`. The linker checks for overlap and preserves the exported routines. |
| [Image](../package/src/main.blood) | The same host-side Blood packager emits both ESP containers. Its code is external to both images. |

[Build flags](build.sh) include `-Copt-level=z`, one code generation unit, full LTO and panic abort. The [sysroot script](sysroot.sh) compiles core and compiler intrinsics from the same toolchain sources in a temporary directory. The linker records relocations for the emulator. These are ELF metadata and occupy no image space.

The compiled image uses 8,908 bytes of instruction memory, including 860 bytes of literals. A shared timer latch, a shared pin configuration routine, register setup tables and aligned paired pixel loads reduced a 10,384-byte intermediate build to 9,952 bytes. The tables trade data for a shorter instruction sequence.

## Limits

The four emulated routines validate the CPU work performed on the provided inputs. They cannot validate physical pins, power transitions or the panel. The code assumes a single active core, the pinned font, disjoint SRAM buffers, the specified alignment and the board’s little-endian pixel order. The raw pointer operations depend on these assumptions. The Rust and Blood compilers implement different safety checks. This is a comparison of two particular implementations with closely matched constraints.

The Rust image, its ELF and the four routines’ outputs are checked by [the build](../verify), [the emulator](../testing/check.py) and [the byte report](../testing/compare.py). The two images differ in instruction choice, literal pools, code layout, and the balance between loop instructions and stored tables.
