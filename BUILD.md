# Build the stopwatch

Use ARM64 Linux with [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22) and its host build tools. These commands use Bash, a writable executable temporary directory and a local checkout of this repository. They do not open a USB port.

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
2. It compares the image reconstructed from the [annotated listings](docs/firmware/README.md) and the [hex dump](docs/firmware/06-hex.md) against the new build. It checks the [standalone viewer](docs/firmware-explorer.html) in a simulated document, including all 4,623 records and keyboard navigation in the hex grid.
3. It runs the button, compiler, font and packager tests, builds the USB programmer, then simulates programming and rollback over local sockets. The test requires exactly one reboot request after a successful write and none on failure.
4. A [traced build](trace/README.md) checks the source locations of 3,840 instructions in both listings and the viewer. The GNU assembler independently reproduces the instruction and alignment bytes.
5. The [CPU harness](testing/README.md) executes four routines from the ELF under QEMU. A freshly compiled copy of the original Rust controls supplies the button reference. The rounded Blood face supplies the reference frame hashes. The host replays 1,638 rectangles from the expected display model. Separate checks replay both [watch input timelines](testing/board/events.json) and run the illustrated digit change through the compiled selector and renderer. The generated Blood CPU report must match the [published report](docs/blood-cpu.json).

Set `BLOOD`, `RUSTC`, `XTENSA_PREFIX` and `QEMU_XTENSA` for tools outside PATH. The cross-tool prefix includes the trailing hyphen, for example `xtensa-esp32s3-elf-`. The C and assembly adapters in `testing/` run only in the emulator. They never enter the watch image. The checker exits on the first failed command.

</details>

## Try a button press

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

## Build the firmware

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

## Run the remaining checks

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

Each block stops at the first failing command and returns a nonzero status. The checks cover the 824-byte table, compiler parsing and encoding, image construction, and rejection of malformed inputs. See the [offline programming tests](flash/README.md#offline-tests) for a simulated upgrade and rollback.

## Verification

| Measurement | Result |
| --- | --- |
| Watch image | 10,496 bytes of instructions and constants, 844 bytes of initialized data, 84 bytes of ESP framing |
| Flash footprint | Three 4 KiB sectors, including 864 bytes left erased |
| Build on ARM64 Linux | 6.333 seconds, largest process 203.5 MiB peak RSS |
| Controls | 4,188 samples matched the Rust reference |
| Drawing | 4,022 strip selections, 47,259 decoded font bytes and 41 full frames matched the rounded Blood reference |
| Watch on USB power | Flash readback passed. The ROM printed `entry 0x403801f8` on two restarts |

The build measurement covers one single-core run in a RAM-backed workspace after the driver was built. It includes building the host utilities. The watch compiler emits Xtensa code without an external target assembler, linker or LLVM backend. The host compiler, Linux and libc remain external.

The ROM message identifies the intended entry address. It cannot establish what ran after the handoff. The [QEMU results](docs/blood-cpu.json) cover four routines with scripted inputs. A separate instrumented build in the watch’s RAM completed three short timer wakes and one full interval. The illustrations are emulated. Separate [hardware trials](testing/board/README.md) confirmed panel output on USB power. Physical button response, battery-only operation, cold startup, clock drift and current draw remain unmeasured.

The firmware is a direct-boot image for the Waveshare ESP32-S3-Touch-AMOLED-1.75C. It replaces the bootloader at offset zero. **Do not write it to an OTA slot or use it as a factory installer.** The [USB utility](flash/README.md) requires an existing verified installation and a device-specific profile.
