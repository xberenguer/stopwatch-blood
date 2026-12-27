# USB verification and recovery

This [Blood utility](src/main.blood) supports a previously identified ESP32-S3 revision 0.2 with 32 MiB of flash and a verified direct-boot stopwatch. It cannot install onto an unrecognized board. The tool uses Linux terminal operations through libc and speaks the [Espressif ROM protocol](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/serial-protocol.html) without a helper stub.

**Every device command restarts the watch and clears the current time and laps.** Interrupting an erase can require manual ROM recovery. There is no automatic retry.

## Offline tests

From the repository root, continue in the same Bash shell as the [build](../BUILD.md). The simulator uses a local socket pair. The hardware transport is excluded.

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

The expected result is 167 simulated runs and 10 boundary checks. The 11,504-byte [rollback fixture](tests/rollback.bin) is a reference firmware file. It contains no device backup.

## On a provisioned board

Build the tool from the repository root.

```sh
(cd flash && "$BLOOD" --db "$work/db-flash" build --release --opt z -o "$work/s3-flash")
```

The interface is `s3-flash MODE PORT PROFILE IMAGE`. The port is a terminal name such as `ttyACM0`. The profile must come from independent verification of the same board with the rollback image installed. The five lines are its USB serial followed by four lowercase MD5 values, in order, for the first 32 KiB, the 4 KiB partition table at 0x8000, the 8 KiB boot selector at 1,101,824 and 20,080 bytes at 0x200000. Profiles are device-specific and excluded from this repository.

| Mode | Required input and effect |
| --- | --- |
| probe | Verify either known image, reset and check entry |
| ram | Load a pinned diagnostic from the rollback installation into SRAM, then reboot from flash |
| upgrade | Replace the rollback image with the 11,424-byte firmware |
| rollback | Restore the 11,504-byte image from the 11,424-byte installation |

The [rollback](src/image.blood) and [release](src/check.blood) validators pin input images by SHA-256. The ROM’s MD5 response checks readback for accidental mismatches. Before writing, the tool repeats the installation checks. It erases only the first three sectors and verifies the image, erased padding, remaining boot area, partition table, selector and inactive application before restart. The upgrade was verified on hardware. Rollback was tested in simulation only.
