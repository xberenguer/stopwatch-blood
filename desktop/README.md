# Linux desktop comparison

[Blood](blood/src) and the [Rust adapter](rust/main.rs) use the same [C host](host/desktop.c) for timestamps, keyboard input and SDL3 presentation. Rust compiles the unmodified library from a separate [stopwatch 1.1.6 checkout](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75). Each implementation draws a 466 × 466 RGB565 buffer with the same five original raster masks. The desktop tests do not exercise the rounded stroke font, strip renderer, board I/O or startup code of the direct-boot firmware.

## Run offline

Start at the repository root. Set `REF` to the folder containing the original project's `src`, `tests`, `assets` and `previews` directories at commit `4c846ae567f5aa6c38b00ee2beea99830cd27c75`. The runner checks [16 input hashes](reference.sha256) before and after use. It creates temporary symlinks to those inputs and leaves the checkout unchanged.

Use a local Linux toolchain and an executable scratch directory. The measured system ran AArch64 Linux with glibc, Python 3.14, Blood 0.0.22, rustc 1.100.1, GCC 16.1.1, LLD 23.1.7, GNU binutils 2.46 and SDL 3.4.22. The runner also accepts x86-64 Linux, which has not been measured here. Use Python 3.10 or newer, Rust 1.88+ with edition 2024 and let chains, `gcc`, `ld.lld`, GNU `ar` and `strip`, `pkg-config`, SDL3 development files, and a linker and glibc that support packed relative relocations. Ensure the installed compilers and their standard libraries are available offline. Set `BLOOD` or `RUSTC` to override the executables on PATH.

```sh
REF=/path/to/stopwatch
work=$(mktemp -d)
python3 -B desktop/run.py --reference "$REF" --out "$work/desktop" --rounds 3
```

The runner selects the highest numbered CPU in the current affinity mask. Use `--cpu N` to pick another allowed CPU. Set `WATCH_MIN_MIB` to defer builds and trials when Linux reports less available memory than requested. One build round is the default. Three rounds reproduce the build schedule used for the comparison. No command above opens a window or downloads files.

To repeat just the headless timing tests, use the output of a trusted local build. This executes the four stripped files in its `bin` directory.

```sh
python3 -B desktop/run.py --retime "$work/desktop" --out "$work/again"
```

Both commands accept `--quick` for two benchmark samples, four startup samples and one ten-second clock run per build. Use a fresh or empty output folder each time.

## What is measured

| Phase | Procedure | Results under the selected output folder |
| --- | --- | --- |
| Build | Fast uses level 3, small uses z. Both use full LTO and GNU strip. The C host is built once at O2. | `bin/`, `results/build.json` |
| Unit tests | Compile the Rust library's unit tests directly with rustc and run Blood's release tests. | `results/rust-tests.txt`, `results/blood-tests.txt` |
| Behavior | Compare 3,396 state replies, 109 panel buffers and six original previews per build. Check the complete trace hash. | `results/tests.md`, `results/parity.json`, `results/frames/` |
| File size | Reconcile executable code, initialized data and overhead. Resolve startup libraries separately. | `results/bytes.md`, `results/elf.json` |
| Timing | Rotate the run order, check the benchmark checksums and verify live timestamps. | `results/timing.json`, `results/system.json` |

Build times cover compilation and linking, with strip and the shared archive timed separately. Rust uses one code generation unit, overflow checks and panic abort. Blood receives the masks from [a separate archive member](host/fonts.c). Rust embeds them through the original library's `include_bytes!`. Different compilers, runtimes, host configurations, debug information and linker build IDs can affect the files. The reports retain raw measurements for each run.

The timing table prints medians after a discarded warmup for each benchmark and startup series. It also shows the largest absolute clock difference.

* **Controls** average two million synthetic timestamp steps per sample, including periodic button actions and checksum arithmetic. This excludes keyboard polling and debouncing.
* **Panel draws** average 1,500 incremental frames per sample, including state updates and periodic laps. The timer advances 20 ms per frame. Neither SDL presentation nor a physical display transfer occurs. The normal schedule collects 12 paired benchmark samples per build.
* **Trace startup** measures process launch through the first reset reply over pipes, 24 times per build. The historical window startup, CPU use, memory and refresh figures in the main README come from separate live sessions. This runner does not reproduce them.
* **Live timer** checks 21 readings over ten seconds with one pause, twice per build. Each result must equal the active time computed from the supplied monotonic timestamps. The second comparison uses the midpoint of two Linux `CLOCK_MONOTONIC_RAW` reads around each sample. Both clocks share the same machine. This cannot establish external accuracy or long-term drift.

For manual use on a Linux desktop with a display server, run `"$work/desktop/bin/blood-fast"` or `"$work/desktop/bin/rust-fast"`. Left or Space starts and pauses. Right or L records a lap or resets. Hold Right at zero for the simulated battery, then release to sleep. Escape quits.
