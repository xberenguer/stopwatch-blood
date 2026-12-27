#!/usr/bin/env python3
"""Validate a trusted Blood watch candidate against the original pinned test suite."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import re
import resource
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
D, I = 0x3fc98000, 0x40380000
FUNCS = ('step', 'inflate_masks', 'dirty_tiles', 'paint_window')
LAYOUT = {'elf_sha256', 'entry', 'dram_bytes', 'iram_bytes', 'functions'}
LIMIT = 0x7000


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def image_parts(image):
    """Independently parse all fields and check the two SRAM ranges."""
    ensure(896 <= len(image) <= LIMIT and len(image) % 16 == 0, 'ESP file size')
    magic, entry, *ext = struct.unpack_from('<6I', image)
    ensure(magic == 0x5f0202e9 and ext == [0xee, 9, 0xffff00, 0x01000000],
           'ESP header, chip, boot parameters or flags')
    pos, xor = 24, 0xef
    parts = []
    for addr in (D, I):
        a, n = struct.unpack_from('<II', image, pos)
        pos += 8
        ensure(a == addr and 0 < n <= 0x8000 and n % 4 == 0 and pos+n <= len(image)-33,
               f'Invalid SRAM segment {hex(addr)}')
        parts.append(image[pos:pos+n])
        for v in parts[-1]:
            xor ^= v
        pos += n
    ram, code = parts
    ensure(824 <= len(ram) <= 0x7000 and I+len(code)-0x6f0000 <= D,
           'SRAM alias or data extent')
    ensure(entry % 4 == 0 and I <= entry <= I+len(code)-3, 'Invalid entry')
    ensure(len(image) == (pos//16 + 1)*16 + 32 and not any(image[pos:-33]),
           'ESP tail length or padding')
    ensure(image[-33] == xor, 'ESP payload checksum')
    ensure(image[-32:] == hashlib.sha256(image[:-32]).digest(), 'ESP SHA-256 trailer')
    return entry, ram, code


def canonical_elf(entry, ram, code):
    """Reconstruct the full native ELF32, including zero fill and section headers."""
    data, text = 300, (300+len(ram)+63) & ~63
    buf = bytearray(text + len(code))
    struct.pack_into('<16sHH5I6H', buf, 0, b'\x7fELF\1\1\1', 2, 94, 1,
                     entry, 52, 116, 0, 52, 32, 2, 40, 4, 3)
    for index, start, addr, part, flags, align in (
        (0, data, D, ram, 4, 4), (1, text, I, code, 5, 64)
    ):
        n = len(part)
        struct.pack_into('<8I', buf, 52+32*index, 1, start, addr, addr, n, n, flags, align)
        struct.pack_into('<10I', buf, 156+40*index, 1+index*6, 1, 2+4*index,
                         addr, start, n, 0, 0, align, 0)
        buf[start:start+n] = part
    struct.pack_into('<10I', buf, 236, 13, 3, 0, 0, 276, 23, 0, 0, 1, 0)
    buf[276:299] = b'\0.dram\0.iram\0.shstrtab\0'
    return buf


def signed(v, width):
    return v-(1 << width) if v >> (width-1) else v


def inspect_code(code, entry, symbols):
    """Check the native emitter's instruction boundaries and relative targets."""
    names = {}
    starts = []
    for line in symbols.decode('ascii').splitlines():
        m = re.fullmatch(r'([A-Za-z_][A-Za-z_0-9]*) ([1-9][0-9]*)', line)
        ensure(m, 'Invalid symbol record')
        name, addr = m[1], int(m[2])
        offset = addr-I
        ensure(name not in names and 0 <= offset <= len(code)-3 and not offset%4
               and (not starts or starts[-1] < offset), 'Duplicate or misplaced symbol '+name)
        ensure(code[offset] == 0x36 and code[offset+1]&15 == 1, 'Missing ENTRY a1 at '+name)
        names[name] = addr
        starts.append(offset)
    ensure(names.get('blood_entry') == entry and set(FUNCS) <= names.keys(),
           'Missing or wrong watch exports')
    count = calls = literals = branches = padding = ambiguous = 0
    targets = set(starts)
    for start, stop in zip(starts, starts[1:]+[len(code)]):
        pc, seen, jumps = start, set(), []
        while pc < stop:
            # Three zero bytes can also be an ILL trap at the end of a
            # function. A bounds check jumping there identifies that trap.
            if stop-pc <= 3 and not any(code[pc:stop]) and pc not in jumps:
                ambiguous += int(stop-pc == 3)
                padding += stop-pc
                break
            seen.add(pc)
            op = code[pc] & 15
            width = 2 if op >= 8 else 3
            ensure(op < 14 and pc+width <= stop, f'Invalid instruction length at {I+pc:#x}')
            word = int.from_bytes(code[pc:pc+width], 'little')
            if op == 5:
                dst = (pc&~3)+4+4*signed(word>>6, 18)
                ensure(word&63 == 0x25 and dst in targets, f'Invalid CALL8 at {I+pc:#x}')
                calls += 1
            elif op == 1:
                dst = ((pc+3)&~3) + 4*((word>>8)-65536)
                ensure(0 <= dst < starts[0], f'Invalid literal at {I+pc:#x}')
                literals += 1
            elif op == 7:
                jumps.append(pc+4+signed(word>>16, 8))
            elif word&0x8f == 0x8c:
                jumps.append(pc+4+(word>>12)+(word&48))
            elif word&255 in (0x26,0x66,0xb6,0xf6):
                jumps.append(pc+4+signed(word>>16, 8))
            elif word&63 == 6:
                jumps.append(pc+4+signed(word>>6, 18))
            elif word&63 == 0x16:
                jumps.append(pc+4+signed(word>>12, 12))
            elif word&255 == 0x36:
                ensure(pc == start, f'Unmapped ENTRY at {I+pc:#x}')
            count += 1
            pc += width
        for dst in jumps:
            ensure(dst in seen, f'Branch target outside instruction boundaries at {I+dst:#x}')
        branches += len(jumps)
    return names, dict(symbols=len(names), literal_bytes=starts[0], alignment_bytes=padding,
                       instructions=count, call8=calls, l32r=literals, branches=branches,
                       ambiguous_zero_tails=ambiguous,
                       classification='Untargeted trailing zero triples counted as padding. Use gnu.py --trace for exact ILL counts.')


def prepare(repo, original, work):
    # Snapshot the test programs and pinned inputs. The checkout remains untouched.
    files = json.loads((HERE/'fixtures.json').read_text())
    for name, expected in files.items():
        blob = (repo/name).read_bytes()
        ensure(sha(blob) == expected, 'Test fixture changed: '+name)
        path = work/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(blob)
    for line in (work/'testing/reference.sha256').read_text().splitlines():
        expected, name = line.split('  ')
        blob = (original/name).read_bytes()
        ensure(sha(blob) == expected, 'Original Rust input changed: '+name)
        path = work/'reference'/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(blob)


def extra(check, work, names):
    """Send fresh deterministic samples through the real guest and upstream oracle."""
    seed = 0x57415443
    rng = random.Random(seed)
    t = (1 << 32)-500000
    controls = [(t, 0)]
    for i in range(8192):
        t += rng.choice((1, 11999, 12000, 12001, 20000, 599999, 600000, 1200000,
                         rng.randrange(1, 3000000)))
        controls.append((t, rng.randrange(4)))
    dirty = [(rng.randrange(359999990001), rng.randrange(359999990001)) for _ in range(2048)]
    def payload(rows):
        return b''.join(check.PAIR.pack(*row) for row in rows)
    raw = payload(controls)
    args = struct.pack('<5I', *(check.GUEST+names[f]-I for f in FUNCS), 0)
    req = (args + struct.pack('<II', 1, len(controls)) + raw +
           struct.pack('<II', 3, len(dirty)) + payload(dirty) + bytes(8))
    qemu = check.command(os.environ.get('QEMU_XTENSA') or shutil.which('qemu-xtensa-static') or 'qemu-xtensa')
    got = subprocess.check_output([qemu, '-cpu', 'dc233c', '-s', '1048576', '-tb-size', '8',
                                   work/'guest.elf'], input=req, cwd=work, timeout=45)
    ref = subprocess.check_output([work/'oracle'], input=raw, cwd=work, timeout=10)
    ensure(len(ref) == len(controls)*check.STATE.size and got[:len(ref)] == ref,
           'Extra seeded controls differ from upstream Rust')
    masks = b''.join(check.U32.pack(check.vectors.mask(a, b)) for a, b in dirty)
    ensure(got[len(ref):] == masks, 'Extra dirty-tile tests differ from model')
    return dict(seed=seed, controls=len(controls), selectors=len(dirty), sha256=sha(got))


def validate(args, work):
    prepare(args.repo, args.original, work)
    image, elf, symbols = (p.read_bytes() for p in (args.image, args.elf, args.symbols))
    entry, ram, code = image_parts(image)
    ensure(canonical_elf(entry, ram, code) == elf, 'Native ELF does not match image or canonical layout')
    names, stats = inspect_code(code, entry, symbols)
    cfg = work/'testing/expected.json'
    expected = json.loads(cfg.read_text())
    ensure(sha(ram[:824]) == expected['packed_sha256']
           and ram[:824] == (args.repo/'source/standard/masks.bin').read_bytes(), 'Packed face mismatch')
    layout = dict(elf_sha256=sha(elf), entry=hex(entry), iram_bytes=len(code), dram_bytes=len(ram),
                  functions={f:hex(names[f]) for f in FUNCS})
    ensure(layout.keys() == LAYOUT, 'Unexpected reference override')
    cfg.write_text(json.dumps({**expected, **layout}))
    (work/'candidate.elf').write_bytes(elf)
    (work/'candidate.map').write_bytes(symbols)
    sys.path.insert(0, str(work/'testing'))
    import check
    opts = argparse.Namespace(elf=work/'candidate.elf', map=work/'candidate.map',
                              reference=work/'reference', rust=False)
    report = check.verify(opts, work)
    ensure(sha(code) == report['iram_sha256'] and sha(ram) == report['dram_sha256'],
           'CPU report differs from image')
    for lang in ('blood', 'rust'):
        original = json.loads((work/f'docs/{lang}-cpu.json').read_text())
        for k in expected.keys()-LAYOUT:
            ensure(report[k] == original[k], lang+' CPU mismatch: '+k)
    baseline = json.loads((work/'docs/comparison.json').read_text())
    same = sha(image) == baseline['blood']['sha256']
    if same:
        ensure(sha(symbols) == 'ca0dbd647092ec08758a7b1f6ef36e1c5cf0de51897bae421958dd15d2851b18',
               'Published baseline map changed')
    events = work/'testing/board/events.json'
    return dict(status='passed', image_bytes=len(image), image_sha256=sha(image),
                map_sha256=sha(symbols), framing_bytes=len(image)-len(code)-len(ram),
                same_as_published_blood=same, saved_bytes={k:v['image']-len(image)
                for k,v in baseline.items() if isinstance(v,dict) and 'image' in v},
                static=stats, cpu=report, board_replay=dict(pairs=14, events_sha256=sha(events.read_bytes())),
                extra=extra(check, work, names))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('repo', 'original', 'image', 'elf', 'symbols'):
        ap.add_argument(name, type=Path)
    args = ap.parse_args()
    sys.dont_write_bytecode = True
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    with tempfile.TemporaryDirectory(prefix='watch-candidate-') as tmp:
        work = Path(tmp).resolve()
        os.environ.update(TMPDIR=str(work), XDG_CACHE_HOME=str(work/'cache'), PYTHONDONTWRITEBYTECODE='1')
        print(json.dumps(validate(args, work), indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError, struct.error) as exc:
        sys.exit(f'FAIL: {exc}')
