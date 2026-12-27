"""Paired headless measurements. No SDL window or input devices are used."""
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import time

APPS = ["blood-fast", "rust-fast", "blood-small", "rust-small"]


def order(i):
    # Rotate profile pairs and reverse languages across trials.
    return [APPS[j ^ ((i % 2) + 2 * ((i // 2) % 2))] for j in range(4)]


def clock_test(exe):
    lines = subprocess.check_output([exe, "--clock"], timeout=25).decode().splitlines()
    if len(lines) != 21:
        raise ValueError("Incomplete live clock trace")
    rows = []
    raw_total_ns = bank = 0
    active = False
    for i, line in enumerate(lines):
        step, op, lo, hi, mono, elapsed, running, count, lap, screen, label = line.split()
        lo, hi, mono, elapsed = map(int, (lo, hi, mono, elapsed))
        if int(step) != i or op != ("A" if i in (0, 6, 8, 20) else "T") or hi < lo:
            raise ValueError(f"Unexpected clock event {line}")
        midpoint_twice = lo + hi
        if op == "A":
            if active:
                raw_total_ns += (midpoint_twice - anchor) / 2
                bank += mono - start
            else:
                anchor, start = midpoint_twice, mono
            active = not active
        raw_us = (raw_total_ns + ((midpoint_twice-anchor)/2 if active else 0)) / 1000
        expected = bank + (mono-start if active else 0)
        if (int(running) != active or elapsed != expected or (count, lap, screen) != ("0",)*3
                or label != f"00:{elapsed//1000000:02}.{elapsed//10000%100:02}"):
            raise ValueError(f"Timer disagrees with supplied timestamp at event {i}: {line}")
        rows.append(dict(step=i, event=op, raw_before_ns=lo, raw_after_ns=hi, mono_us=mono,
                         elapsed_us=elapsed, raw_active_us=raw_us, delta_us=elapsed-raw_us,
                         display=label))
    return rows


def startup(exe):
    start = time.monotonic_ns()
    with subprocess.Popen([exe, "--trace"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        p.stdin.write(b"Z\n")
        p.stdin.flush()
        reply = p.stdout.readline()
        ms = (time.monotonic_ns()-start) / 1e6
        p.stdin.close()
        if p.wait(timeout=10) or reply != b"0 0 0 0 0 00:00.00\n":
            raise ValueError(f"Bad trace startup reply from {exe}")
    return ms


def main(bin_dir, quick, check):
    exe = {name: bin_dir / name for name in APPS}
    result = {a: dict(bench=[], trace_start_ms=[], clock=[],
                      sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                      size=path.stat().st_size) for a, path in exe.items()}
    trials, starts, runs = (2, 4, 1) if quick else (12, 24, 2)
    expected = [100667010411, 240225992]
    for i in range(-1, trials):
        check()
        for name in order(i):
            values = list(map(int, subprocess.check_output([exe[name], "--bench"], timeout=20).split()))
            if values[2:] != expected:
                raise ValueError(f"Incorrect control or final panel checksum from {name}: {values}")
            if i >= 0:
                result[name]["bench"].append(dict(controls_ns_per_step=values[0] / 2_000_000,
                                                   draw_us_per_frame=values[1] / 1_500_000))
    for i in range(-1, starts):
        for name in order(i):
            ms = startup(exe[name])
            if i >= 0:
                result[name]["trace_start_ms"].append(ms)
    print("Checking live clocks for", runs * 40, "seconds", flush=True)
    for i in range(runs):
        for name in order(i):
            check()
            rows = clock_test(exe[name])
            result[name]["clock"].append(rows)
            print(name, "last difference vs raw", round(rows[-1]["delta_us"], 3), "µs", flush=True)
    raw = dict(checksums=expected, apps=result)
    Path("results/timing.json").write_text(json.dumps(raw, indent=2) + "\n")
    print("build           bytes   control ns   draw µs   trace start ms   max |Δ| µs")
    for name, item in result.items():
        controls = statistics.median(v["controls_ns_per_step"] for v in item["bench"])
        draw = statistics.median(v["draw_us_per_frame"] for v in item["bench"])
        start = statistics.median(item["trace_start_ms"])
        error = max(abs(r["delta_us"]) for run in item["clock"] for r in run)
        print(f"{name:<12}{item['size']:>9}{controls:>13.2f}{draw:>10.2f}{start:>17.3f}{error:>13.3f}")
