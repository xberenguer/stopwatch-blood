#!/usr/bin/env python3
"""Compare four native executables, including the full panel buffer. Invoked by run.py."""
import hashlib
import json
import math
import random
import struct
import subprocess
import zlib
from dataclasses import dataclass
from pathlib import Path

APPS = ("rust-fast", "blood-fast", "rust-small", "blood-small")
OUT = Path("results")
W, SIZE = 466, 530
FRAME = W * W * 2
CAP = 359_999_990_000
SEED = 46612
TIMER, SLEEP, BLACKOUT, BATTERY = range(4)


def display(us):
    seconds, fraction = divmod(us // 10_000, 100)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    prefix = f"{hours:02}:" if hours else ""
    return f"{prefix}{minutes:02}:{seconds:02}.{fraction:02}"


@dataclass
class Step:
    command: str
    expected: bytes | None = None  # F returns binary pixels, all other commands return ASCII
    preview: str = ""
    dark: bool = False
    compare_to: int | None = None


class Case:
    def __init__(self, title):
        self.title = title
        self.steps = []
        self.state("Z")

    def state(self, cmd, elapsed=0, running=False, count=0, lap=0, screen=TIMER):
        line = f"{elapsed} {int(running)} {count} {lap} {screen} {display(elapsed)}\n"
        self.steps.append(Step(cmd, line.encode()))

    def draw(self, t, preview="", *, percent=63, dark=False):
        self.steps.append(Step(f"F {t} {percent}", preview=preview, dark=dark))

    def replay_fresh(self):
        # Replay all state changes from reset, omitting prior renders. Compare the resulting
        # fresh draw to the corresponding incremental frame from the continuous pass.
        history = []
        for index, step in enumerate(self.steps.copy()):
            if step.expected is not None:
                if step.command == "Z":
                    history = []
                history.append(step)
            else:
                self.steps.extend(history)
                self.steps.append(Step(step.command, dark=step.dark, compare_to=index))


def scenarios():
    c = Case("Official previews and pause")
    c.draw(0, "ready")
    c.state("A 0", 0, True)
    c.draw(83_470_000, "running")
    c.state("B 74320000", 74_320_000, True, 1, 74_320_000)
    c.draw(83_470_000, "lap")
    c.state("A 83470000", 83_470_000, False, 1, 74_320_000)
    c.state("T 100000000 0", 83_470_000, False, 1, 74_320_000)
    c.draw(100_000_000, "paused")
    c.state("B 102000000")
    c.draw(102_000_000)
    c.replay_fresh()
    yield c

    c = Case("Truncation, hours and time limit")
    c.state("A 0", 0, True)
    for t in [9_999, 10_000, 59_999_999, 60_000_000, 3_599_999_999,
              3_600_000_000, 45_296_780_000, CAP - 1, CAP]:
        c.state(f"T {t} 0", t, t < CAP)
        c.draw(t, "hours" if t == 45_296_780_000 else "")
    c.state(f"A {CAP + 2}", CAP)
    c.state(f"B {CAP + 3}")
    c.state(f"A {CAP + 4}", 0, True)
    c.replay_fresh()
    yield c

    c = Case("Lap at the limit and saturating time")
    c.state("A 0", 0, True)
    c.state(f"B {CAP-100_000}", CAP-100_000, True, 1, CAP-100_000)
    c.draw(CAP-100_000)
    c.state(f"T {CAP+600_000} 1", CAP, False, 1, CAP-100_000)
    c.draw(CAP+600_000)
    c.state("Z")
    c.state("A 12345", 0, True)
    c.state("T 12000 0", 0, True)
    c.state("T 18446744073709551615 0", CAP)
    yield c

    c = Case("Laps exclude paused time")
    c.state("A 1000000", 0, True)
    c.state("B 2000000", 1_000_000, True, 1, 1_000_000)
    c.draw(2_000_000)
    c.state("A 2234567", 1_234_567, False, 1, 1_000_000)
    c.state("T 9000000 0", 1_234_567, False, 1, 1_000_000)
    c.state("A 10000000", 1_234_567, True, 1, 1_000_000)
    c.state("B 11000000", 2_234_567, True, 2, 1_234_567)
    c.state("T 12500000 1", 3_734_567, True, 2, 1_234_567)
    c.draw(12_500_000)
    c.state("A 13000000", 4_234_567, False, 2, 1_234_567)
    c.state("B 14000000")
    c.state("T 16000000 1")
    c.draw(16_000_000)
    c.replay_fresh()
    yield c

    c = Case("Button bounce, held boot key and timestamp recovery")
    for t, mask in [(0, 0), (1000, 1), (3000, 0), (5000, 1), (16999, 1)]:
        c.state(f"P {t} {mask}")
    for t, mask in [(17000, 1), (9000000, 1), (9001000, 0), (9013000, 0), (9020000, 1)]:
        c.state(f"P {t} {mask}", t-5000, True)
    c.state("P 9032000 1", 9_015_000)
    c.state("Z")
    for t, mask in [(0, 3), (1000000, 3), (2000000, 0), (2012000, 0), (3000000, 1)]:
        c.state(f"P {t} {mask}")
    c.state("P 3012000 1", 12_000, True)
    yield c

    c = Case("Two accepted edges in one poll")
    for mask, count, lap in [(1, 1, 1000), (2, 0, 0), (3, 1, 0)]:
        c.state("Z")
        c.state("P 0 0")
        c.state(f"P 1000 {mask}")
        c.state("P 2000 3")
        c.state("P 14000 3", 12_000 if mask == 2 else 13_000, True, count, lap)
        c.draw(14_000)
    yield c

    c = Case("Battery hold, release and small wake")
    c.draw(0)
    c.state("B 2000000")
    c.state("T 2599999 1")
    c.state("T 2600000 1", screen=BLACKOUT)
    c.draw(2_600_000, dark=True)
    c.state("T 3199999 1", screen=BLACKOUT)
    c.state("T 3200000 1", screen=BATTERY)
    c.draw(3_200_000, "battery")
    c.state("T 10000000 1", screen=BATTERY)
    c.state("T 10000001 0", screen=SLEEP)
    c.draw(10_000_001, dark=True)
    c.state("B 11000000")
    c.state("T 13000000 1")
    c.draw(13_000_000)
    c.replay_fresh()
    yield c

    c = Case("Missing, empty and full battery")
    for percent in [-1, 0, 100]:
        c.state("Z")
        c.state("B 0")
        c.state("T 600000 1", screen=BLACKOUT)
        c.state("T 1200000 1", screen=BATTERY)
        c.draw(1_200_000, percent=percent, dark=percent == -1)
        c.state("T 1300000 0", screen=SLEEP)
        c.state("A 1500000", 0, True)
        c.draw(1_500_000)
    c.replay_fresh()
    yield c

    c = Case("Start from blackout, battery and sleep")
    for screen in [BLACKOUT, BATTERY, SLEEP]:
        c.state("Z")
        c.state("B 2000000")
        c.state("T 2600000 1", screen=BLACKOUT)
        if screen == BATTERY:
            c.state("T 3200000 1", screen=BATTERY)
        if screen == SLEEP:
            c.state("T 3199999 0", screen=SLEEP)
            c.state("T 3200000 0", screen=SLEEP)
        c.state("A 3300000", 0, True)
        c.state("T 4534567 0", 1_234_567, True)
    yield c

    c = Case("Short taps and cancelled holds")
    for cmd in ["B 0", "T 599999 0", "T 600000 1", "B 1000000",
                "T 1400000 0", "B 1500000", "T 1900000 1", "T 2000000 0", "B 2100000"]:
        c.state(cmd)
    c.state("A 2200000", 0, True)
    c.state("T 2800000 1", 600_000, True)
    c.state("B 3000000", 800_000, True, 1, 800_000)
    c.state("T 4400000 1", 2_200_000, True, 1, 800_000)
    yield c

    c = Case("Debounced hold, battery and wake")
    c.state("P 0 0")
    c.state("P 1000 2")
    c.state("P 13000 2")
    c.state("P 600999 2")
    c.state("P 601000 2", screen=BLACKOUT)
    c.state("P 1201000 2", screen=BATTERY)
    c.state("P 1250000 0", screen=SLEEP)
    c.state("P 1262000 0", screen=SLEEP)
    c.state("P 1300000 1", screen=SLEEP)
    c.state("P 1312000 1", 12_000, True)
    yield c

    # Independent arithmetic model. Only active spans contribute, regardless of pause duration.
    rng = random.Random(SEED)
    for run in range(4):
        c = Case(f"Random interval sequence {run+1}")
        t = total = last = lap = n = 0
        c.state("A 0", 0, True)
        for i in range(512):
            dt = rng.randint(1, 60_000_000)
            t += dt
            total += dt
            event = rng.randrange(4)
            if event == 0:
                c.state(f"A {t}", total, False, n, lap)
                t += rng.randint(1, 120_000_000)
                c.state(f"T {t} 0", total, False, n, lap)
                t += rng.randint(1, 100_000)
                c.state(f"A {t}", total, True, n, lap)
            elif event == 1:
                lap = total-last
                last = total
                n += 1
                c.state(f"B {t}", total, True, n, lap)
            else:
                c.state(f"T {t} 0", total, True, n, lap)
            if i % 47 == 0:
                c.draw(t)
        c.state(f"A {t+1}", total+1, False, n, lap)
        c.state(f"B {t+2}")
        c.draw(t+2)
        yield c


# Reproduce examples/preview.rs from the actual panel output. The panel's top row is
# the final column in memory. No source PNG supplies any pixels to a generated preview.
def rgb_preview(raw):
    bg = bytes((19, 24, 30))
    out = bytearray(bg * SIZE**2)
    for y in range(W):
        for x in range(W):
            distance = math.hypot(x-232.5, y-232.5)
            if distance >= 233.5:
                continue
            j = (x*W+W-1-y)*2
            v = raw[j] * 256 + raw[j+1]
            rgb = bytes(((v >> 11)*255//31, (v >> 5 & 63)*255//63, (v & 31)*255//31))
            if distance > 232.5:
                a = 233.5 - struct.unpack("f", struct.pack("f", distance))[0]
                rgb = bytes(int(p*a + b*(1-a) + .5) for p, b in zip(rgb, bg))
            i = ((y+32)*SIZE+x+32)*3
            out[i:i+3] = rgb
    return bytes(out)


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))


PNG = b"\x89PNG\r\n\x1a\n"
HEADER = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
STRIDE = SIZE * 3


def write_preview(path, rgb):
    rows = b"".join(b"\0" + rgb[i:i+STRIDE] for i in range(0, len(rgb), STRIDE))
    path.write_bytes(PNG + chunk(b"IHDR", HEADER) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def read_original(path):
    """Decode the repository's 8-bit RGB, non-interlaced PNGs with the standard library."""
    data = path.read_bytes()
    if not data.startswith(PNG + chunk(b"IHDR", HEADER)):
        raise ValueError(f"Expected a {SIZE} x {SIZE} RGB PNG in {path}")
    pos, packed = len(PNG), bytearray()
    while pos < len(data):
        n, tag = struct.unpack_from(">I4s", data, pos)
        if tag == b"IDAT":
            packed.extend(data[pos+8:pos+8+n])
        pos += n+12
    pixels = zlib.decompress(packed)
    out = bytearray()
    prev = bytearray(STRIDE)
    for pos in range(0, len(pixels), STRIDE+1):
        mode = pixels[pos]
        row = bytearray(pixels[pos+1:pos+1+STRIDE])
        if mode > 4:
            raise ValueError(f"Unknown PNG filter {mode}")
        for i in range(STRIDE):
            a = row[i-3] if i >= 3 else 0
            b = prev[i]
            c = prev[i-3] if i >= 3 else 0
            if mode == 4:  # Paeth
                p = a+b-c
                da, db, dc = abs(p-a), abs(p-b), abs(p-c)
                prediction = a if da <= db and da <= dc else b if db <= dc else c
            else:
                prediction = (0, a, b, (a+b)//2)[mode]
            row[i] = (row[i]+prediction) & 255
        out.extend(row)
        prev = row
    return bytes(out)


def demand(ok, message):
    if not ok:
        raise AssertionError(message)


def execute(app, case, commands, previews):
    run = subprocess.run([f"bin/{app}", "--trace"], input=commands, stdout=subprocess.PIPE,
                         timeout=20, check=True)
    data, pos, frames = run.stdout, 0, {}
    for k, step in enumerate(case.steps):
        where = f"{app}, {case.title}, event {k} ({step.command})"
        if step.expected is not None:
            line = data[pos:data.find(b"\n", pos)+1]
            demand(line == step.expected, f"{where}, expected {step.expected!r}, got {line[:120]!r}")
            pos += len(line)
        else:
            buf = memoryview(data)[pos:pos+FRAME]
            demand(len(buf) == FRAME, f"{where}, incomplete panel")
            demand((buf == BLACK) == step.dark, f"{where}, incorrect panel visibility")
            frames[k] = buf
            if step.compare_to is not None:
                demand(buf == frames[step.compare_to], f"{where}, stale pixels after incremental redraw")
            if step.preview and app.endswith("-fast"):
                name = step.preview
                rgb = rgb_preview(buf)
                if name not in previews:
                    src = read_original(Path(f"original/previews/{name}-charcoal.png"))
                    demand(len(src) == len(rgb), f"{where}, invalid reference PNG")
                    diff = sum(src[i:i+3] != rgb[i:i+3] for i in range(0, len(rgb), 3))
                    previews[name] = {"reference_different_pixels": diff,
                                      "panel_sha256": hashlib.sha256(buf).hexdigest()}
                language = app.split("-")[0]
                write_preview(OUT / "frames" / f"{language}-{name}.png", rgb)
            pos += FRAME
    demand(pos == len(data), f"{app} returned {len(data)-pos} unexpected bytes")
    return data


BLACK = bytes(FRAME)


def main():
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    report = {"seed": SEED, "cases": [], "previews": {}, "states": 0, "frames": 0, "fresh_pairs": 0}
    streams = {a: hashlib.sha256() for a in APPS}
    for case in scenarios():
        commands = "".join(step.command+"\n" for step in case.steps).encode()
        reference = None
        for app in APPS:
            data = execute(app, case, commands, report["previews"])
            streams[app].update(data)
            if reference is None:
                reference = data
            elif data != reference:
                k = next(i for i, (a, b) in enumerate(zip(data, reference)) if a != b)
                raise AssertionError(f"{case.title}, {app} differs from {APPS[0]} at output byte {k}")
        n = sum(s.expected is not None for s in case.steps)
        f = len(case.steps)-n
        m = sum(s.compare_to is not None for s in case.steps)
        report["cases"].append({"name": case.title, "states": n, "frames": f, "fresh_pairs": m})
        report["states"] += n
        report["frames"] += f
        report["fresh_pairs"] += m
    report["suites"] = len(report["cases"])
    report["fixtures"] = len(report["previews"])
    report["stream_sha256"] = {app: h.hexdigest() for app, h in streams.items()}
    report["different_pixels"] = sum(p["reference_different_pixels"] for p in report["previews"].values())
    # SHA-256 of the complete mixed state and binary frame stream at the pinned revision.
    expected = "ba0275d9d94655fc974b4ddba3cc2c1a19044267688d558add8a6bbce9b0e855"
    demand(set(report["stream_sha256"].values()) == {expected}, "Unexpected trace stream")
    report["passed"] = report["different_pixels"] == 0
    (OUT / "parity.json").write_text(json.dumps(report, indent=2)+"\n")
    rows = [f"| {c['name']} | {c['states']} | {c['frames']} | {c['fresh_pairs']} |" for c in report["cases"]]
    png_rows = [f"| {k.title()} | [Rust](frames/rust-{k}.png) | [Blood](frames/blood-{k}.png) | {v['reference_different_pixels']} |"
                for k, v in report["previews"].items()]
    notes = [
        "# Stopwatch verification", "",
        f"Both profiles of each language returned identical bytes for {report['states']:,} state checks "
        f"and {report['frames']} panel frames per build. Counts include replay from reset. "
        "Each state check covers elapsed microseconds, running status, lap count, last interval, screen and formatted time.", "",
        "| Test | States | Frames | Fresh pairs |", "|---|---:|---:|---:|", *rows, "",
        "The test supplies timestamps directly. A fresh pair checks a continuous redraw against a replay "
        "with no earlier drawing. A panel comparison covers all 434,312 bytes in native order, "
        "including the corners outside the visible circle. The random sequences use seed 46612 "
        "and four sets of 512 active intervals with pauses and laps.", "",
        "## Repository previews", "",
        "Each PNG comes from its own fast executable's panel output. All four builds returned identical panel buffers. "
        "The comparison decodes each reference PNG and checks all 530 × 530 RGB pixels including the circular edge. "
        "Battery readings are fixtures. The battery preview shows 63%.", "",
        "| View | Rust | Blood | Different pixels vs reference |", "|---|---|---|---:|", *png_rows, "",
        "Use the desktop runner with a verified reference checkout. [Raw counts and hashes](parity.json) "
        "cover only the simulated inputs and output buffers. Physical buttons, panel transfers, "
        "electrical sleep and battery sensing require device tests.", ""
    ]
    (OUT / "tests.md").write_text("\n".join(notes))
    demand(report["passed"], f"{report['different_pixels']} preview pixels differ from upstream, see results/tests.md")
    print(f"{len(APPS)} binaries, {report['states']} states, {report['frames']} frames, "
          f"{report['fresh_pairs']} fresh pairs, {report['fixtures']} reference PNGs matched")


if __name__ == "__main__":
    main()
