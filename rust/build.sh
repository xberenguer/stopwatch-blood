#!/usr/bin/env bash
# Compare bare-metal code with an identical two-segment container.
set -euo pipefail
out=${1:?Pass output directory}
pack=${2:?Pass path to the Blood s3-pack executable}
mkdir -p "$out"
out=$(realpath "$out")
pack=$(realpath "$pack")
cd "$(dirname "$0")/.."
rc=${RUSTC:-rustc}
ld=${XTENSA_PREFIX:-xtensa-esp32s3-elf-}ld
lib="$out/deps"
if [[ ! -r "$lib/libcompiler_builtins.rlib" ]]; then bash rust/sysroot.sh "$lib"; fi
"$rc" --edition=2021 --crate-name stopwatch --target xtensa-esp32s3-none-elf -Cpanic=abort -Copt-level="${OPT_LEVEL:-z}" -Ccodegen-units=1 -Clto=fat -Zthreads=1 \
    --extern core="$lib/libcore.rlib" --extern compiler_builtins="$lib/libcompiler_builtins.rlib" -L dependency="$lib" \
    --remap-path-prefix "$PWD=." --emit=obj -o "$out/rust.o" rust/main.rs
"$ld" --emit-relocs --gc-sections -T rust/layout.ld -Map="$out/rust.map" -o "$out/rust.elf" "$out/rust.o"
"$pack" "$out/rust.elf" "$out/rust.bin"
"$pack" --check "$out/rust.elf" "$out/rust.bin"
wc -c "$out/rust.bin"
