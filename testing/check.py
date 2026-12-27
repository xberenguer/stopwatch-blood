#!/usr/bin/env python3
"""Offline CPU tests for the four stopwatch routines in an Xtensa ELF."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import struct
import subprocess as sp
import sys
import tempfile

import vectors

HERE = Path(__file__).resolve().parent
IRAM, DRAM, GUEST = 0x40380000, 0x3fc98000, 0x00380000
FUNCS = ('step', 'inflate_masks', 'dirty_tiles', 'paint_window')
U32 = struct.Struct('<I')
PH = struct.Struct('<8I')
PAIR = struct.Struct('<QQ')
STATE = struct.Struct('<QQII')
FRAME = struct.Struct('<QQIIiI')
FRAME_BYTES = 466 * 466 * 2
FONT_BYTES = 47259
UPSTREAM = '8b26c8462967773f3a6127e2797d1a4e8a3948813a7a796d42ccea87ebe104c6'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def match(value, expected, name):
    require(value == expected, f'{name} is {value}, expected {expected}')


def command(tool):
    path = shutil.which(str(tool))
    require(path, f'Missing executable {tool}')
    return str(Path(path).absolute())


def compile_reference(root, tmp):
    source = root.resolve() / 'src/lib.rs'
    match(sha(source.read_bytes()), UPSTREAM, 'Upstream Rust controls SHA-256')
    compiler = command(os.environ.get('RUSTC', 'rustc'))
    args = [compiler, '--edition=2024', '-Ccodegen-units=1']
    sp.run(args + ['--crate-name', 'stopwatch', '--crate-type', 'rlib', source,
                   '-o', 'libstopwatch.rlib'], cwd=tmp, check=True, timeout=60)
    sp.run(args + [HERE/'reference.rs', '--extern', 'stopwatch=libstopwatch.rlib',
                   '-o', 'oracle'], cwd=tmp, check=True, timeout=60)
    return tmp/'oracle'


def segments(data):
    require(len(data) >= 52, 'Truncated ELF')
    require(data[:7] == b'\x7fELF\x01\x01\x01' and
            struct.unpack_from('<HH', data, 16) == (2, 94), 'Expected Xtensa ELF32')
    start = U32.unpack_from(data, 28)[0]
    size, count = struct.unpack_from('<HH', data, 42)
    require(size == PH.size and start+count*size <= len(data), 'Invalid program table')
    result = {}
    for i in range(count):
        kind, pos, addr, phys, length, mem, flags, align = PH.unpack_from(data, start+size*i)
        if kind == 1:
            require(addr == phys and length <= mem and pos+length <= len(data)
                    and addr not in result, 'Invalid load')
            result[addr] = data[pos:pos+length]
    return result


def symbols(path):
    values = {}
    for line in path.read_text().splitlines():
        name, address = line.split()
        require(name not in values, f'Duplicate map symbol {name}')
        values[name] = int(address)
    return values


def rust_layout(data, code, ram):
    # Locate the actual loaded sections, linker symbols and retained relocation
    # records. A similar-looking integer is insufficient evidence of a pointer.
    sections = U32.unpack_from(data, 32)[0]
    size, count = struct.unpack_from('<HH', data, 46)
    require(size == 40 and sections + size*count <= len(data), 'Invalid ELF sections')
    table = [struct.unpack_from('<10I', data, sections + size*i) for i in range(count)]

    def contents(i):
        require(0 < i < count, 'Invalid section index')
        pos, length = table[i][4:6]
        require(pos+length <= len(data), 'Truncated section')
        return data[pos:pos+length]

    def unique(kind, addr, label):
        matches = [i for i, sec in enumerate(table) if sec[1] == kind and sec[3] == addr]
        require(len(matches) == 1, 'Expected one ' + label)
        return matches[0]

    text = unique(1, IRAM, 'IRAM section')
    dram = unique(1, DRAM, 'DRAM section')
    require(contents(text) == code and contents(dram) == ram, 'ELF section/load mismatch')
    sym = unique(2, 0, 'symbol table')
    require(table[sym][9] == 16, 'Invalid symbol size')
    strings = contents(table[sym][6])
    entries = list(struct.iter_unpack('<IIIBBH', contents(sym)))
    funcs = set()
    names = {}
    for index, address, length, info, _, section in entries:
        if section not in (text, dram):
            continue
        name = strings[index:strings.index(0, index)].decode()
        if section == text and info & 15 == 2:  # STT_FUNC
            require(IRAM <= address < IRAM+len(code) and address+length <= IRAM+len(code),
                    'Function outside IRAM')
            funcs.add(address)
        if name in (*FUNCS, 'rust_entry', '__literal_end', 'MASKS'):
            require(name not in names, 'Duplicate Rust symbol ' + name)
            if name == 'MASKS':
                require(section == dram and address == DRAM and length == 824, 'Unexpected mask layout')
            else:
                require(section == text and (name == '__literal_end' or info & 15 == 2),
                        'Invalid Rust symbol ' + name)
            names[name] = address
    match(names.get('MASKS'), DRAM, 'Rust font location')
    match(names.get('rust_entry'), U32.unpack_from(data, 24)[0], 'Rust image entry')
    end = names.get('__literal_end', 0)
    require(funcs and IRAM < end <= min(funcs) and end%4 == 0, 'Missing or unsafe __literal_end')

    rela = [i for i, sec in enumerate(table) if sec[1] == 4 and sec[7] == text]
    require(len(rela) == 1, 'Keep Rust ELF relocation records with --emit-relocs')
    index = rela[0]
    require(table[index][6] == sym and table[index][9] == 12, 'Invalid IRAM relocation table')
    adjusted = bytearray(code)
    seen = set()
    pointers = 0
    for addr, info, addend in struct.iter_unpack('<IIi', contents(index)):
        if info & 255 != 1:  # R_XTENSA_32
            continue
        require(IRAM <= addr < end and addr%4 == 0 and addr not in seen, 'Bad literal relocation')
        seen.add(addr)
        require(0 < info >> 8 < len(entries), 'Invalid relocation symbol')
        _, symbol, _, kind, _, section = entries[info >> 8]
        target = U32.unpack_from(code, addr-IRAM)[0]
        if section == dram:
            require(DRAM <= target < DRAM+len(ram), 'Bad literal data pointer')
            continue
        # GNU ld can retain a section relocation with the final target already
        # in the loaded word. Cross-check the destination against STT_FUNC.
        require(section == text and kind & 15 in (2, 3) and target in funcs
                and target%4 == 0 and code[target-IRAM] == 0x36, 'Unproven code literal')
        if kind & 15 == 2:
            match(target, symbol+addend, 'Function relocation')
        U32.pack_into(adjusted, addr-IRAM, GUEST+target-IRAM)
        pointers += 1
    for pos in range(0, end-IRAM, 4):
        target = U32.unpack_from(code, pos)[0]
        require(not (IRAM <= target < IRAM+len(code)) or IRAM+pos in seen,
                'IRAM address without a retained relocation')
    return names, bytes(adjusted), end-IRAM, pointers


def adapter(tmp, args, expected):
    data = args.elf.read_bytes()
    seg = segments(data)
    require(set(seg) == {IRAM, DRAM}, 'Expected the two watch load segments')
    code, ram = seg[IRAM], seg[DRAM]
    require(0 < len(code) <= 0x8000 and 824 <= len(ram) <= 0x7000, 'Unexpected segment lengths')
    pool_bytes = pointers = 0
    if args.rust:
        names, code, pool_bytes, pointers = rust_layout(data, code, ram)
    else:
        names = symbols(args.map)
    entry = U32.unpack_from(data, 24)[0]
    require(IRAM <= entry < IRAM+len(code), 'Entry outside IRAM')
    if not args.rust:
        match(names.get('blood_entry'), entry, 'Blood entry')
    for name in FUNCS:
        addr = names.get(name, 0)
        require(IRAM <= addr < IRAM+len(code) and addr%4 == 0 and code[addr-IRAM] == 0x36,
                'Missing or unaligned function ' + name)
    require(len({names[f] for f in FUNCS}) == len(FUNCS), 'Overlapping function addresses')
    info = dict(elf_sha256=sha(data), abi='rust-c' if args.rust else 'native',
                entry=hex(entry), guest_code_base=hex(GUEST),
                iram_bytes=len(code), dram_bytes=len(ram), packed_sha256=sha(ram[:824]),
                functions={f:hex(names[f]) for f in FUNCS})
    match(info['packed_sha256'], expected['packed_sha256'], 'Packed masks SHA-256')
    if not args.rust:
        for key in ('elf_sha256', 'entry', 'iram_bytes', 'dram_bytes', 'functions'):
            match(info[key], expected[key], key)

    # Compile only the Linux test adapter. No firmware object is relinked.
    prefix = os.environ.get('XTENSA_PREFIX', 'xtensa-esp32s3-elf-')
    gcc = command(prefix + 'gcc')
    host = tmp/'adapter.elf'
    sp.run([gcc, '-ffreestanding', '-fno-builtin', '-nostdlib', '-Os', '-Wl,-Ttext=0x10000',
            '-o', host, HERE/'qemu.S', HERE/'guest.c'], cwd=tmp, check=True, timeout=30)
    buf = bytearray(host.read_bytes())
    table = U32.unpack_from(buf, 28)[0]
    count = struct.unpack_from('<H', buf, 44)[0]

    # Linux user-mode Xtensa has a lower address ceiling than the chip. A
    # single translation preserves aligned PC-relative loads and calls.
    for address, payload, flags, mem in ((GUEST, code, 5, len(code)),
                                        (DRAM, ram, 4, len(ram)),
                                        (0x3fc9f000, b'', 6, 0x10000)):
        pos = table + count*PH.size
        require(pos+PH.size < 4096 and not any(buf[pos:pos+PH.size]), 'No spare program header')
        buf.extend(bytes(-len(buf) % 4096))
        PH.pack_into(buf, pos, 1, len(buf), address, address, len(payload), mem, flags, 4096)
        buf.extend(payload)
        count += 1
    struct.pack_into('<H', buf, 44, count)
    guest = tmp/'guest.elf'
    guest.write_bytes(buf)
    guest.chmod(0o700)
    check = segments(guest.read_bytes())
    require(check[GUEST] == code and check[DRAM] == ram, 'Guest mapping changed firmware')
    require(check[GUEST][pool_bytes:] == seg[IRAM][pool_bytes:], 'Changed instruction bytes')
    info.update(instructions_unchanged=True, adjusted_code_pointers=pointers)
    if args.rust:
        info.update(literal_bytes=pool_bytes)
    # Hash the original ELF bytes before any emulator-only relocations.
    info.update(iram_sha256=sha(seg[IRAM]), dram_sha256=sha(seg[DRAM]))
    config = struct.pack('<5I', *(GUEST+names[f]-IRAM for f in FUNCS), int(args.rust))
    return guest, config, info


def verify(args, tmp):
    expected = json.loads((HERE/'expected.json').read_text())
    qemu = command(os.environ.get('QEMU_XTENSA') or shutil.which('qemu-xtensa-static') or 'qemu-xtensa')
    guest, config, report = adapter(tmp, args, expected)
    report.update(emulator='Linux user-mode QEMU Xtensa dc233c',
                  scope='Four exported CPU routines with scripted inputs. No board boot, display I/O or timing.')

    def run(requests, nbytes):
        raw = bytearray(config)
        for op, n, payload in requests:
            raw.extend(struct.pack('<II', op, n))
            raw.extend(payload)
        raw.extend(bytes(8))
        proc = sp.run([qemu, '-cpu', 'dc233c', '-s', '1048576', '-tb-size', '8', guest],
                      input=raw, cwd=tmp, stdout=sp.PIPE, timeout=45)
        require(proc.returncode == 0, f'Guest exit {proc.returncode} after {len(proc.stdout)} bytes')
        match(len(proc.stdout), nbytes, 'Output length')
        return proc.stdout

    def record(**results):
        for key, value in results.items():
            match(value, expected[key], key)
        report.update(results)

    oracle = compile_reference(args.reference, tmp) if args.reference else None
    digest = hashlib.sha256()
    states = 0
    for name, samples in vectors.datasets():
        payload = b''.join(PAIR.pack(*sample) for sample in samples)
        got = run([(1, len(samples), payload)], STATE.size*len(samples))
        if oracle:
            ref = sp.check_output([oracle], input=payload, cwd=tmp, timeout=10)
            match(len(ref), len(got), 'Rust output length')
            if got != ref:
                row = next(i for i, item in enumerate(zip(got, ref)) if item[0] != item[1]) // STATE.size
                match(STATE.unpack_from(got, row*STATE.size), STATE.unpack_from(ref, row*STATE.size),
                      f'{name} sample {row} {samples[row]}')
        digest.update(got)
        states += len(samples)
    record(states=states, controls_sha256=digest.hexdigest())
    report['controls_reference'] = 'upstream source and pinned digest' if oracle else 'pinned digest'
    print(f'{states} button samples matched ({report["controls_reference"]})', file=sys.stderr)

    # Each diagnostic logged seven presses. Replay both timelines through
    # each release so that the choice of language and of inputs vary separately.
    traces = json.loads((HERE/'board/events.json').read_text())
    schedule = (505000, 2040000, 3840000, 5010000, 6235000, 7810000, 9010000)
    for origin in ('blood', 'rust'):
        rows = traces[origin]['events']
        match(tuple(r['scheduled'] for r in rows), schedule, origin + ' input schedule')
        match([r['button'] for r in rows], [1, 2, 1, 1, 2, 1, 2], origin + ' keys')
        timeline = [(0, 0)]
        checks = []
        for row in rows:
            down, accepted = row['sampled'], row['accepted']
            up = row['scheduled'] + 125000
            require(row['scheduled'] <= down <= accepted - 12000 and accepted < up,
                    origin + ' invalid sample or debounce interval')
            timeline.extend([(down, row['button']), (accepted, row['button'])])
            checks.append(len(timeline)-1)
            # The diagnostic logs presses only. Supply two release samples
            # inside the long idle gap so the next press is eligible.
            timeline.extend([(up, 0), (up+12000, 0)])
        data = b''.join(PAIR.pack(*sample) for sample in timeline)
        response = run([(1, len(timeline), data)], STATE.size*len(timeline))
        if oracle:
            match(response, sp.check_output([oracle], input=data, cwd=tmp, timeout=10),
                  origin + ' button trace against original Rust')
        for pos, row in zip(checks, rows):
            pair = STATE.unpack_from(response, pos*STATE.size)[:2]
            match(pair, (row['elapsed'], row['lap']), origin + ' ' + row['event'])
    print('Both scripted Waveshare timelines replayed, 14 elapsed and lap pairs matched', file=sys.stderr)

    font = run([(2, 1, b'')], FONT_BYTES)
    record(mask_bytes=len(font), expanded_sha256=sha(font))
    print(f'{len(font)} expanded mask bytes matched', file=sys.stderr)

    probes = vectors.selector_cases()
    raw = run([(3, len(probes), b''.join(PAIR.pack(*p) for p in probes))], 4*len(probes))
    for (a, b), (actual,) in zip(probes, U32.iter_unpack(raw)):
        match(actual, vectors.mask(a, b), f'Tile selection {a} to {b}')
    record(selectors=len(probes), selectors_sha256=sha(raw))
    print(f'{len(probes)} tile selections matched the changed-digit model', file=sys.stderr)

    cases = json.loads((HERE/'frames.json').read_text())
    display = bytearray(FRAME_BYTES)
    digest = hashlib.sha256()
    previous = 0
    rectangles = 0
    # Bound the memory used by each replay. The partial-update reconstruction
    # continues across batches, independently of the guest's full renders.
    for pos in range(0, len(cases), 4):
        batch = cases[pos:pos+4]
        data = b''.join(FRAME.pack(*row[1:7]) for row in batch)
        raw = run([(2, 1, b''), (4, len(batch), data)], FONT_BYTES + len(batch)*FRAME_BYTES)
        require(raw[:FONT_BYTES] == font, 'Mask decoder changed output between runs')
        for i, (label, elapsed, lap, count, flags, percent, mode, target) in enumerate(batch):
            start = FONT_BYTES + i*FRAME_BYTES
            frame = raw[start:start+FRAME_BYTES]
            match(sha(frame), target, 'Frame ' + label)
            digest.update(frame)
            bits = [vectors.mask(previous, elapsed), 0x1fffff0, 0x3fffffff][mode]
            regions = [[(182, 102)], [(182, 102), (88, 74), (338, 32)], [(0, 466)]][mode]
            for tile in range(30):
                if bits & (1 << tile):
                    for x, width in regions:
                        rectangles += 1
                        for line in range(tile*16, min(466, tile*16+16)):
                            off = 2*(466*line+x)
                            display[off:off+2*width] = frame[off:off+2*width]
            require(display == frame, 'Stale pixels after partial update in ' + label)
            previous = elapsed
    record(frames=len(cases), windows=30*len(cases), frame_bytes=FRAME_BYTES,
           frames_sha256=digest.hexdigest(), host_replay_rectangles=rectangles)
    report['reference_elf_sha256'] = expected['reference_elf_sha256']
    report['round_face_reference'] = 'pinned per-frame and aggregate digests'
    print(f'{len(cases)} rounded frames and {rectangles} replay rectangles matched', file=sys.stderr)

    # Replay the README animation separately from the historical frame stream.
    # Start at 0.10 s, split at 74.42 s, then sample two ticks 20 ms apart.
    events = [(0, 0), (100_000, 1), (115_000, 1), (140_000, 0), (155_000, 0),
              (74_420_000, 2), (74_435_000, 2), (74_460_000, 0), (74_475_000, 0),
              (83_550_000, 0), (83_570_000, 0)]
    payload = b''.join(PAIR.pack(*event) for event in events)
    output = run([(1, len(events), payload)], len(events)*STATE.size)
    samples = list(STATE.iter_unpack(output))[-2:]
    match(samples, [(83_450_000, 74_320_000, 1, 1), (83_470_000, 74_320_000, 1, 1)],
          'README running samples')
    pair = PAIR.pack(samples[0][0], samples[1][0])
    shots = b''.join(FRAME.pack(*sample, -1, 0) for sample in samples)
    raw = run([(3, 1, pair), (2, 1, b''), (4, 2, shots)],
              U32.size + FONT_BYTES + 2*FRAME_BYTES)
    bits = U32.unpack_from(raw)[0]
    match(bits, 0xf << 21, 'README selector for strips 21 through 24')
    before, after = raw[-2*FRAME_BYTES:-FRAME_BYTES], raw[-FRAME_BYTES:]
    match(sha(after), next(row[-1] for row in cases if row[0] == 'Lap'), 'README final frame')

    # Apply only the selected 102-column bands in native controller order.
    # A byte-for-byte match proves no changed pixel lies outside those bands.
    replay = bytearray(before)
    transferred = 0
    for tile in range(30):
        if bits & (1 << tile):
            for line in range(tile*16, tile*16+16):
                start = 2*(466*line + 182)
                band = after[start:start+2*102]
                replay[start:start+len(band)] = band
                transferred += len(band)
    require(replay == after, 'README tick changed pixels outside the selected regions')
    # Compare whole RGB565 words. Only equality matters, so either host byte order works.
    changed = sum(a != b for a, b in zip(memoryview(before).cast('H'), memoryview(after).cast('H')))
    match(changed, 926, 'README changed pixels')
    match(transferred//2 - changed, 5602, 'README unchanged pixels transferred')
    match(transferred, 13056, 'README pixel bytes before commands')
    print('01:23.45 → 01:23.47 matched strips 21–24, 926 changed and 5,602 unchanged '
          'pixels in 13,056 bytes', file=sys.stderr)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('elf', type=Path, help='Linked stopwatch ELF')
    parser.add_argument('--map', type=Path, help='Symbol name and decimal address per line')
    parser.add_argument('--rust', action='store_true', help='Use C ABI and the Rust ELF symbol table')
    parser.add_argument('--reference', type=Path, help='Compile the pinned upstream Rust controls from this checkout')
    parser.add_argument('--out', type=Path, help='Also save the verified JSON report')
    args = parser.parse_args()
    if args.rust == bool(args.map):
        parser.error('Use --map for Blood or --rust for an unstripped Rust ELF')
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if args.out:
        for src in (args.elf, args.map):
            if src and src.resolve() == args.out.resolve():
                parser.error('Report path must differ from the input files')
    with tempfile.TemporaryDirectory(prefix='watch-cpu-') as tmp:
        os.environ['TMPDIR'] = tmp
        report = verify(args, Path(tmp))
    text = json.dumps(report, indent=2) + '\n'
    if args.out:
        with tempfile.NamedTemporaryFile(mode='w', dir=args.out.parent, delete=False) as out:
            out.write(text)
        Path(out.name).replace(args.out)
    sys.stdout.write(text)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, struct.error, sp.SubprocessError) as error:
        sys.exit(f'FAIL: {error}')
