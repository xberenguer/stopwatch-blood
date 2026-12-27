# Stopwatch in Blood

A two-button stopwatch for the Waveshare ESP32-S3-Touch-AMOLED-1.75C. The whole firmware fits in **11,424 bytes**, including the rounded typeface.

[Try the stopwatch](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/stopwatch.html) · [Build it](BUILD.md) · [Read the firmware](source/firmware/) · [Explore Blood](https://blood-lang.org/)

![Three emulated watch faces showing a paused lap at 01:23.47, a running timer at 12:34:56.78 and a battery reading of 63 percent](docs/preview.png)

The big button starts, pauses and resumes. The small one records a lap while running and resets the timer while paused. At zero, hold the small button for 0.6 seconds to blank the display. Keep holding to 1.2 seconds to see the battery.

The [offline demo](https://github.com/xberenguer/stopwatch-blood/releases/download/v1.0.0/stopwatch.html) runs the Blood controls and renderer in your browser. Download the HTML file and open it locally. The battery reading is simulated.

## Why Blood?

[Blood](https://github.com/anomalyco/blood) is a general-purpose language that compiles to native code and WebAssembly. It checks ownership at compile time and has no garbage collector. A function can say exactly which services it needs.

Here’s how the watch reads **both buttons in one operation**.

```blood
@c_fn("buttons",signal_safe: true)
pub fn buttons() -> u32 needs { Reg } {
    let gpio = Reg.read(0x6000403c)
    // GPIO3 active high, GPIO0 active low. A single snapshot orders ties.
    ((gpio >> 3) & 1) | (((gpio ^ 1) & 1) << 1)
}
```

[`needs { Reg }`](source/firmware/io/src/io.blood) tells you this function touches hardware. One pin reads high when pressed, the other reads low. The result is a pair of bits. Press both and you get `3`.

The [stopwatch logic](source/firmware/controls/src/step.blood) takes those bits and a timestamp. That makes it possible to [test a bouncing button](examples/buttons.blood) without a watch, or advance the clock by an hour without waiting.

## How much fits in 11,424 bytes?

| Inside the image | Bytes |
| --- | ---: |
| Xtensa instructions and constants | 10,496 |
| Rounded typeface | 824 |
| Other initialized data | 20 |
| ESP image headers, padding and integrity checks | 84 |
| **Total** | **11,424** |

The face uses just **23 characters**, including the space. The [font packer](font/src/paths.blood) even draws the 9 by turning the 6 upside down. At startup, the [rasterizer](source/standard/src/main.blood) expands the strokes into 47,259 bytes of masks in RAM. As the hundredths tick by, the [renderer](source/firmware/roundtiles/src/main.blood) updates only the strips that change.

## Blood builds the watch, too

A [compiler written in Blood](native/README.md) turns seven packages into Xtensa machine code. It places the code and data in SRAM and writes an ELF file. The [image writer](package/src/main.blood) packages it for the ESP32-S3. On reset, the chip’s fixed boot ROM loads the image and jumps straight into [Blood](source/firmware/release/src/main.blood).

This compiler supports the subset of Blood used by the watch. The host tools use Blood 0.0.22 on ARM64 Linux. Blood is still in pre-alpha.

## What’s been tested?

The controls matched the [Rust stopwatch](https://github.com/xberenguer/stopwatch/tree/4c846ae567f5aa6c38b00ee2beea99830cd27c75) across **4,188 samples**. In emulation, **41 complete frames** matched the rounded Blood reference pixel for pixel. On a USB-powered watch, the installed image passed readback and reached its entry point on two restarts.

[Measurements and limits](BUILD.md#verification) · [Emulator results](docs/checks.json) · [Attribution](THIRD_PARTY.md)

**Hardware note** — This direct-boot image replaces the normal bootloader. The [USB tool](flash/README.md) only supports a previously verified installation on this exact board.
