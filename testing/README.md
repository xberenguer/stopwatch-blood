# Replay the stopwatch on an emulated CPU

Run the actual `step`, `inflate_masks`, `dirty_tiles` and `paint_window` routines from a linked watch ELF. This test runs offline. It uses no serial port, prebuilt test executable or background service.

## Run

Use Linux, Python 3.9 or later, Xtensa ESP32-S3 GCC and Linux user-mode QEMU with the `dc233c` Xtensa CPU. The tested versions were GCC 8.4.0 (esp-2021r2-patch5) and QEMU 11.1.3. Put `xtensa-esp32s3-elf-gcc` and `qemu-xtensa-static` or `qemu-xtensa` on PATH. Alternatively set `XTENSA_PREFIX` to the full path ending in `xtensa-esp32s3-elf-` and `QEMU_XTENSA` to the emulator executable. Temporary storage must allow execution.

From the repository root, continue in the shell used to [build the firmware](../BUILD.md).

```sh
python3 -B testing/check.py "$work/release.bin.elf" \
  --map "$work/release.bin.map" --out "$work/blood-cpu.json"
```

For the optimized Rust port, use the unstripped ELF produced by [its build script](../rust/build.sh). The symbol table and retained linker relocations are required for emulation. Supply the actual path to that build.

```sh
python3 -B testing/check.py --rust "$work/rust.elf" --out "$work/rust-cpu.json"
```

Both commands compare the outputs to the same pinned values. Progress goes to standard error. Success prints JSON and optionally saves it with `--out`. A mismatch, missing tool or guest failure exits nonzero. Only run trusted builds. QEMU user mode translates Linux system calls.

### Compare every sample with the original Rust code

Add `--reference "$work/reference"` to either command for a second, independent control check. Use a local checkout of [the original stopwatch](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75) with both `src` and `assets` present. For an existing assets-only checkout, restore the three source files at the same revision first.

```sh
git -C "$work/reference" checkout 4c846ae567f5aa6c38b00ee2beea99830cd27c75 -- src
python3 -B testing/check.py "$work/release.bin.elf" --map "$work/release.bin.map" \
  --reference "$work/reference" --out "$work/blood-cpu.json"
```

The checker pins the SHA-256 of `src/lib.rs`, compiles that unmodified library with a host Rust compiler supporting edition 2024 and let chains, then links [reference.rs](reference.rs). Set `RUSTC` to select the host compiler. No Cargo packages are needed. The reference starts each sequence with fresh debouncers, applies simultaneous accepted presses in timestamp order with the large button first on ties, and calls the original clock and screen logic. The checker compares every returned byte against this new run. Without `--reference` it checks the recorded aggregate Rust digest.

## What is checked

| Routine | Input and independent checks |
| --- | --- |
| `step` | 4,188 raw button samples across ten sequences, including debounce boundaries, laps, a long press, wake, rollover, saturation and a seeded mixed sequence |
| `inflate_masks` | The first 824 DRAM bytes must match the packed face. Check 47,259 expanded bytes by SHA-256, plus the returned length and guard bytes |
| `dirty_tiles` | 4,022 time pairs. Compute each expected bitmask from changed digits and their pixel positions |
| `paint_window` | Assemble 1,230 strips into 41 frames of 466 × 466 RGB565 pixels. Check each frame digest and the combined stream, then verify that replaying 1,638 expected update rectangles leaves no stale pixels |

[Expected values](expected.json) mirror the [published measurements](../docs/checks.json). The control digest came from the original Rust library. The rounded mask and frame digests came from an earlier independently compiled Blood implementation of the rounded face. Its ELF digest is recorded for provenance. This replay uses those saved hashes. The original Rust watch uses different glyphs.

[Input generation](vectors.py) uses integer microseconds and the low two key bits. Records use little-endian integers. Each control output contains elapsed and lap microseconds as two 64-bit words, then lap count and flags as two 32-bit words. Bit zero means running. The remaining bits identify timer, sleep, blackout or battery. [Frame vectors](frames.json) list the label, elapsed time, lap time, lap count, flags, battery percentage, replay mode and expected SHA-256. Modes 0, 1 and 2 update the timer, timer plus labels or whole display. The host reproduces these rectangles independently of the full-frame calls.

### Replay the watch inputs

Each run also replays both [scripted input timelines](board/README.md). The real board supplied the first sampled and debounced timestamps for each press. The harness inserts release samples and checks all 14 elapsed and lap pairs in each production ELF. With `--reference` it compares every reconstructed control output against the original Rust library. These extra samples stay separate from the original 4,188-sample digest.

### Replay one digit change

Each run also checks the [illustrated update](../README.md#what-changes-when-the-last-digit-ticks) separately from the recorded totals. The guest starts the timer, records a 74.32-second lap and produces running samples at 01:23.45 and 01:23.47. The linked selector must choose exactly strips 21 through 24. Both frames come from the linked renderer. The final frame must match the pinned lap image.

The host copies only the four 102 × 16 rectangles into the older frame and checks that the result equals the entire newer frame. It counts 926 changed RGB565 pixels and 5,602 unchanged ones in those rectangles, totaling 13,056 pixel bytes before commands. The success line goes to standard error. This models the transfer area without running the display driver or measuring bus traffic.

## Why the test works

GCC builds only [the guest adapter](guest.c) and [its Linux entry point](qemu.S). Linux user-mode Xtensa cannot map instruction RAM at its hardware address. The test places the entire code segment at `0x00380000` instead of `0x40380000`, preserving PC-relative addressing. It checks all instruction bytes and the entire data segment against the input ELF. The packed font remains at `0x3fc98000` and the decoder writes to `0x3fca0000`.

Blood uses PC-relative calls, so its whole instruction segment is byte-identical. Rust also uses absolute code pointers. Only in the temporary Rust guest, the checker adjusts individual 32-bit pointer words in the literal pool before `__literal_end`. Each adjustment requires a retained `R_XTENSA_32` relocation into IRAM, an exact function-symbol destination and an aligned Xtensa entry instruction. An unmarked code address fails the check. The ELF and the bootable image on disk are untouched. The JSON reports the number of adjusted pointers.

The Blood map supplies symbol names and decimal addresses. The checker pins the Blood ELF, entry and four function addresses. Rust builds can have different function positions and code sizes. Their ELF digest is reported for identification. Both use register windows. Blood passes the two wide inputs of `step` as four consecutive words. Rust uses the C ABI with aligned 64-bit arguments. The adapters and reference code stay outside both firmware images.

This checks CPU behavior with scripted inputs. It does not boot the board or measure button wiring, physical display output, SPI traffic, oscillator accuracy, battery life or speed.
