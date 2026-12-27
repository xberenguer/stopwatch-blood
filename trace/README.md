# Check the instruction listings

Run this optional test from the repository root after the [firmware build](../BUILD.md). Use the same shell so `BLOOD` and `work` are set. The test uses Python 3.9 or newer with its standard library and the same Blood 0.0.22 host compiler. It runs offline and needs no watch.

```sh
python3 -B trace/check.py "$work/release.bin.elf" "$work/release.bin.map"
```

The test copies the compiler to a temporary directory and adds line tracking there. It recompiles the watch from `source/` and `source/standard/masks.bin`. It requires both the ELF and the symbol map to match your build byte for byte. It also compares both load segments with the [published firmware bytes](../docs/firmware.hex.txt) after verifying the image digest.

The trace records each instruction after branch expansion. It checks the [compact listings](../docs/firmware/README.md) and the [detailed listings](../docs/bytes.md) against the source file, line, expression text, assembly operands, file offset and machine bytes. This covers 68 functions, 3,840 instructions occupying 9,893 bytes, and 99 alignment bytes. If the checkout includes `docs/firmware-explorer.html`, the test also verifies its embedded image, traced source files and instruction records. The prose explanations remain for human review.

The parser supplies the line of the active expression. Generated code such as a function entry can point to its declaration. An expanded long branch produces two instructions with the same origin. Several instructions can share a source location, and optimized expressions can disappear.

## Independently check the encoding

If you also have ESP32-S3 GNU binutils, add the tool prefix. An absolute prefix works too.

```sh
python3 -B trace/check.py "$work/release.bin.elf" "$work/release.bin.map" \
  --gnu-prefix xtensa-esp32s3-elf-
```

The test gives the traced mnemonics and operands to GNU `as`, resolves labels with `ld` and extracts the bytes with `objcopy`. Transformations and linker relaxation are disabled. The 126 literal words use placeholder values at the original addresses. Only the following 9,992 bytes are compared in this pass, including alignment. The earlier ELF comparison covers the literal values too.
