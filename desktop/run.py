#!/usr/bin/env python3
"""Offline Linux build, pixel comparison and timing runner."""
import argparse
import json
import os
from pathlib import Path
import platform
import tempfile
import time

import build
import elf
import measure
import parity

HERE = Path(__file__).resolve().parent


def guard():
    # A minimum can be requested on shared or memory-constrained machines.
    mib = int(os.environ.get("WATCH_MIN_MIB", 0))
    while mib:
        free = int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0])
        if free // 1024 >= mib:
            return
        print("Waiting for available memory", flush=True)
        time.sleep(10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference", type=Path, help="original Rust checkout at the pinned revision")
    mode.add_argument("--retime", type=Path, help="trusted earlier output containing bin/")
    parser.add_argument("--out", type=Path, required=True, help="new or empty output folder")
    parser.add_argument("--rounds", type=int, default=1, help="build rounds, final binaries retained")
    parser.add_argument("--cpu", type=int, help="logical CPU, defaults to last allowed CPU")
    parser.add_argument("--quick", action="store_true", help="shorten repeated timings")
    args = parser.parse_args()
    if platform.system() != "Linux" or platform.machine() not in ("aarch64", "x86_64"):
        parser.error("Linux on AArch64 or x86-64 is required")
    if args.rounds <= 0 or (args.retime and args.rounds != 1):
        parser.error("Use a positive --rounds count only with --reference")
    cpus = os.sched_getaffinity(0)
    cpu = max(cpus) if args.cpu is None else args.cpu
    if cpu not in cpus:
        parser.error("Requested CPU is outside the process affinity mask")
    os.sched_setaffinity(0, {cpu})
    guard()
    if args.reference:
        root = args.reference.resolve(strict=True)
        files = build.verify(root)
    else:
        previous = (args.retime / "bin").resolve(strict=True)
    out = args.out.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error("Use an empty output folder")
    out.mkdir(parents=True, exist_ok=True)
    (out / "results").mkdir()
    system = dict(arch=platform.machine(), kernel=platform.release(), cpu=cpu,
                  abbreviated=args.quick, retimed=bool(args.retime))
    (out / "results/system.json").write_text(json.dumps(system, indent=2) + "\n")
    os.chdir(out)
    if args.reference:
        (out / "bin").mkdir()
        with tempfile.TemporaryDirectory(prefix="build-", dir=out) as tmp:
            try:
                os.chdir(tmp)
                for name in ("host", "rust"):
                    Path(name).symlink_to(HERE / name, target_is_directory=True)
                for name in ("bin", "results"):
                    Path(name).symlink_to(out / name, target_is_directory=True)
                # Expose only the inputs listed in the checksum manifest.
                for name in files:
                    path = Path("original") / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.symlink_to(root / name)
                build.main(args.rounds, guard)
                guard()
                parity.main()
                elf.main()
                build.verify(root)
            finally:
                os.chdir(out)
        previous = out / "bin"
    measure.main(previous, args.quick, guard)
    print("Reports saved under", out / "results")


if __name__ == "__main__":
    main()
