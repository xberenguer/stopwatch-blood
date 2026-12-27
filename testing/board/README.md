# Reading the stopwatch on a real Waveshare

These observations come from one ESP32-S3-Touch-AMOLED-1.75C on USB power. The same board ran Blood and Rust in separate trials. Its installed firmware was Blood throughout.

## Exact image segments

A local Blood utility checked the board profile, the installed release and the protected flash ranges. It transferred the unmodified data and instruction segments from each [verified file](../../docs/comparison.json) to their linked SRAM addresses. The host used the ROM’s RAM transfer commands. Its command list excluded flash programming and erase. There was no emulation address translation.

| Image | Data at `0x3FC98000` | Instructions and constants at `0x40380000` | Entry |
| --- | ---: | ---: | --- |
| Blood | 844 B | 10,496 B | `0x403801F8` |
| Matched Rust | 968 B | 8,908 B | `0x40381AC0` |

For both builds the ROM acknowledged the launch. During a 4.8-second observation window the panel blanked and redrew the zero-time face. A camera recorded the watch at 30 frames per second. No return to the installed entry was detected during that window. After each run, the host returned to the ROM downloader, verified the installed image, padding, boot tail, partition table, selector and inactive application, then observed the Blood entry message after reset.

The camera verifies a visible redraw. Both watch faces look alike, so the launch evidence also depends on the pinned inputs and the USB command sequence. A RAM launch skips the ROM’s flash boot path. Only Blood was tested from flash.

## Scripted controls

The [source changes](inputs.patch) show how the two instrumented builds supplied scheduled key masks in place of GPIO samples. The tests set time zero after display initialization, held each press for 125 ms and kept the normal polling, debounce, timer and display routines. The test code used two unused words in the watch state allocation and sent a short USB record on each accepted press. Instrumentation changes code size and timing. Its images are excluded from the size table.

| Diagnostic image | Bytes | Entry |
| --- | ---: | --- |
| Blood | 11,936 | `0x40380230` |
| Matched Rust | 10,384 | `0x40381C74` |

The [recorded samples](events.json) contain image hashes and seven records per implementation. All timestamps and durations are integer microseconds. Each record gives the requested time, the first sample that saw the key down, the sample that accepted it and the resulting elapsed and lap times. Button 1 means start, pause or resume. Button 2 means lap or reset.

For each timeline the [CPU harness](../check.py) starts with both buttons released and supplies the two recorded samples per press. Release edges were not logged. The replay inserts a release at the scheduled end of each 125 ms pulse and a second sample 12 ms later to complete debounce. Every gap is long enough for these releases. The harness compares the recorded elapsed and lap values after each accepted press. Running `./verify --compare` also checks the reconstructed inputs against the original Rust library.

The reported difference measures two individual polling histories. On the same input history the three implementations agree. The watch clock scheduled the presses and measured elapsed time, so these tests cannot measure its drift. They also cannot establish physical switch latency, display refresh rate, power use, cold boot or battery-only wake reliability. The automated verifier needs no hardware and does not repeat the board trial.
