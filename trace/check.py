"""Rebuild with line tracking and verify both published instruction listings."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile

from instrument import instrument

ROOT = Path.cwd()
BASE = 0x40380000
IMAGE_SHA = '09cda43c397da46c14725472d68d5901132b5eb8eed75343814a20517586972b'
SECTIONS = 'startup input controls display panel battery rasterizer'.split()


def build(work, sources, args):
    pkg = work / 'native'
    shutil.copytree(ROOT / 'native/src', pkg / 'src')
    shutil.copy(ROOT / 'native/package.blood', pkg)
    instrument(pkg / 'src', sources)
    blood = shutil.which(os.environ.get('BLOOD', 'blood'))
    if not blood:
        raise SystemExit('Set BLOOD to the Blood 0.0.22 executable.')
    env = dict(os.environ, BLOOD_THREADS='1', BLOOD_JOBS='1', BLOOD_OBJ_CACHE='0',
               TMPDIR=str(work), XDG_CACHE_HOME=str(work / 'cache'))
    tool = work / 'xt'
    subprocess.run([Path(blood).resolve(), '--db', work / 'db', 'build', '--release',
                    '--opt', 'z', '-o', tool], cwd=pkg, env=env, check=True)
    elf, symbols = work / 'watch.elf', work / 'watch.map'
    run = subprocess.run([tool, ROOT / 'source', ROOT / 'source/standard/masks.bin',
                          elf, symbols], cwd=work, env=env, text=True, stderr=subprocess.PIPE)
    if run.returncode:
        raise SystemExit(run.stderr)
    assert elf.read_bytes() == args.elf.read_bytes(), 'Traced ELF differs'
    assert symbols.read_bytes() == args.map.read_bytes(), 'Traced map differs'
    print('Traced ELF and symbol map match byte for byte.')
    return run.stderr


def image(elf):
    # Derive the firmware file offsets from the two load segments and check
    # both payloads against the published ESP image before using any offsets.
    rows = (ROOT / 'docs/firmware.hex.txt').read_text().splitlines()
    raw = b''.join(bytes.fromhex(row[10:].split('|', 1)[0]) for row in rows)
    assert hashlib.sha256(raw).hexdigest() == IMAGE_SHA
    entry, ph = struct.unpack_from('<II', elf, 24)
    assert entry == struct.unpack_from('<I', raw, 4)[0]
    pos = 24
    for n in range(2):
        kind, start, addr, phys, size, mem = struct.unpack_from('<6I', elf, ph+32*n)
        assert (kind, addr, size) == (1, phys, mem)
        assert (addr, size) == struct.unpack_from('<II', raw, pos)
        pos += 8
        assert raw[pos:pos+size] == elf[start:start+size]
        pos += size
    assert (addr, size) == (BASE, 10496)
    return pos-size, raw[pos-size:pos], entry-BASE


def assembly(pc, op, d, x, y, imm):
    # Resolve PC-relative operands and use the Xtensa listing's numeric notation.
    rd, rx, ry = f'a{d}', f'a{x}', f'a{y}'
    value = str(imm) if -255 <= imm <= 255 else hex(imm & 0xffffffff)
    dest = hex(BASE+pc+imm)
    if op in ('memw', 'retw.n', 'ill'):
        return op
    if op in ('j', 'call8'):
        operands = [dest]
    elif op in ('l32r', 'beqz', 'bnez'):
        operands = [rd, dest]
    elif op.startswith('b'):
        operands = [rd, rx, dest]
    elif op in ('movi', 'movi.n', 'entry'):
        operands = [rd, value]
    elif op == 'extui':
        operands = [rd, rx, str(y), value]
    elif op == 'srli' and imm > 15:
        op, operands = 'extui', [rd, rx, value, str(32-imm)]
    elif op in ('ssl', 'ssr'):
        operands = [rd]
    elif op in ('mov.n', 'sll', 'srl'):
        operands = [rd, rx]
    elif op in ('add.n', 'sub', 'mull', 'quou', 'remu', 'and', 'or', 'xor'):
        operands = [rd, rx, ry]
    else:
        operands = [rd, rx, value]
    return op + ' ' + ', '.join(operands)


def listings():
    # Read the function blocks rather than counting rows in prose examples.
    summary = re.compile(r'^<summary><code>([0-9A-F]{4})–([0-9A-F]{4})</code> [^\n]*?'
                         r'<strong>(\w+)</strong> [^\n]*?</summary>\n\n'
                         r'([^\n]+ · \d+ instructions)\n\n```\n(.*?)\n```', re.M | re.S)
    small = []
    for path in sorted((ROOT / 'docs/firmware').glob('0[1-5]-*.md')):
        small.extend(summary.findall(path.read_text()))
    large = []
    for name in SECTIONS:
        text = (ROOT / f'docs/listing/{name}.md').read_text()
        large += re.findall(r'^## (\w+)\n\n([^\n]+)\n\n```text\n(.*?)\n```', text, re.M | re.S)
    assert len(small) == len(large) == 68, (len(small), len(large))
    return small, large


def verify(trace, symbols, sources, offset, code, entry):
    short, full = listings()
    files = list(sources)
    layout = sources['native/src/layout.blood']
    pad_line = layout.index('        while code.len()%4!=0 {code.push_byte(0)}') + 1
    rows = {}
    for record in trace.splitlines():
        if not record.startswith('@ '):
            continue
        _, pc, origin, op, d, x, y, imm = record.split()
        pc = int(pc)
        number, ln = divmod(int(origin), 1 << 32)
        assert pc not in rows and 1 <= number <= len(files)
        path = files[number-1]
        assert 1 <= ln <= len(sources[path])
        text = sources[path][ln-1].strip()
        assert text and not text.startswith('//')
        asm = assembly(pc, op, int(d), int(x), int(y), int(imm))
        rows[pc] = (path, ln, text, asm, 2 if op.endswith('.n') else 3)
    assert len(rows) == 3840
    names = [(name, int(address)-BASE) for name, address in
             (line.split() for line in symbols.splitlines())]
    assert len(names) == len(dict(names)) == 68 and names[0] == ('blood_entry', entry)
    asm_lines = ['.text', '.balign 4'] + [f'.L{i}: .word 0' for i in range(0, entry, 4)]
    expected_viewer = []
    done = pad = 0
    for i, (name, start) in enumerate(names):
        stop = names[i+1][1] if i+1 < len(names) else len(code)
        first, last, label, link, compact = short[i]
        title, detail, listing = full[i]
        assert title == name and label == name.split('__')[-1], name
        assert (int(first, 16), int(last, 16)+1) == (offset+start, offset+stop), name
        src, line, decl, op, _ = rows[start]
        assert 'fn ' in decl and op.startswith('entry ')
        filename = src.removeprefix('source/firmware/').removeprefix('source/')
        a, b, prev, pc, count = [], [], 0, start, 0
        while pc in rows and pc < stop:
            path, ln, text, asm, width = rows[pc]
            assert path == src
            if ln != prev:
                a.append(f'L{ln}  {text}')
                b.append(f'{filename}  ·  L{ln}   {text}')
                prev = ln
            pos = offset+pc
            expected_viewer.append((name, src, ln, pos, width, asm))
            data = code[pc:pc+width].hex(' ').upper()
            a.append(f'{pos:04X}  {data:<8}  {asm}')
            b.append(f'{pos:04X}  {data:<11}  {asm}')
            # Relative targets need symbolic labels for the independent assembler.
            asm = re.sub(r'0x4038([0-9a-f]{4})$', lambda m: f'.L{int(m[1],16)}', asm)
            asm_lines.append(f'.L{pc}: {asm}')
            pc += width
            count += 1
        n = stop-pc
        assert 0 <= n < 4 and code[pc:stop] == bytes(n)
        if n:
            raw = code[pc:stop].hex(' ').upper()
            a.append(f'{offset+pc:04X}  {raw:<8}  Align next function to 4 bytes')
            b.append(f'native/src/layout.blood  ·  L{pad_line}   ' + layout[pad_line-1].strip())
            b += [f'{offset+p:04X}  00           Function alignment' for p in range(pc,stop)]
            asm_lines.append(f'.space {n},0')
        done += count
        pad += n
        assert link == f"[{filename.replace('/src/', '/')} · L{line}](../../{src}#L{line}) · {count} instructions", name
        assert detail == (f'[{filename} · line {line}](../../{src}#L{line}) · '
                          f'{pc-start} instruction bytes · {n} alignment bytes'), name
        # Prose explaining instructions is intentionally outside this test.
        actual_a = [s.split('  | ', 1)[0] if not s.startswith('L') else s for s in compact.splitlines() if s]
        actual_b = [s[:45].rstrip() if re.match('[A-F0-9]{4}  ', s) else s for s in listing.splitlines() if s]
        for where, expected, actual in [('compact listing', a, actual_a), ('listing', b, actual_b)]:
            assert len(expected) == len(actual), (name, where, len(expected), len(actual))
            for want, got in zip(expected, actual):
                assert want == got, (name, where, want, got)
    assert (done, len(code)-entry-pad, pad) == (3840, 9893, 99)
    print('Both listings match 68 functions, 3,840 source locations, 9,893 instruction bytes and 99 alignment bytes.')
    viewer = ROOT / 'docs/firmware-explorer.html'
    if viewer.exists():
        payload, = re.findall(r'<script type="application/json" id="payload">(.*?)</script>',
                              viewer.read_text(), re.S)
        data = json.loads(payload)
        assert hashlib.sha256(base64.b64decode(data['raw'], validate=True)).hexdigest() == IMAGE_SHA
        for path in {r[1] for r in expected_viewer}:
            assert data['files'][path] == sources[path], path
        assert [(r['fn'], r['src'], r['line'], r['off'], r['n'], r['asm'])
                for r in data['records'] if r['kind'] == 'code'] == expected_viewer
        print('Offline viewer matches the image, traced source files and all 3,840 instruction mappings.')
    return asm_lines


def main():
    if not __debug__:
        raise SystemExit('Run Python without -O so all checks are active.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('elf', type=Path)
    parser.add_argument('map', type=Path)
    parser.add_argument('--gnu-prefix', help='Optionally reassemble with Xtensa GNU binutils')
    args = parser.parse_args()
    offset, code, entry = image(args.elf.read_bytes())
    paths = sorted(Path('source').glob('**/src/*.blood'))
    sources = {p.as_posix(): p.read_text().splitlines() for p in paths}
    with tempfile.TemporaryDirectory(prefix='watch-trace-') as folder:
        work = Path(folder).resolve()
        trace = build(work, sources, args)
        sources['native/src/layout.blood'] = Path('native/src/layout.blood').read_text().splitlines()
        asm = verify(trace, args.map.read_text(), sources, offset, code, entry)
        if args.gnu_prefix:
            (work/'watch.s').write_text('\n'.join(asm)+'\n')
            def gnu(tool, *params):
                subprocess.run([args.gnu_prefix+tool, *params], cwd=work, check=True,
                               env=dict(os.environ, TMPDIR=str(work)))
            gnu('as', '--no-transform', '--no-target-align', '-o', 'test.o', 'watch.s')
            gnu('ld', '--no-relax', '--entry', hex(BASE+entry), '-Ttext', hex(BASE), '-o', 'test.elf', 'test.o')
            gnu('objcopy', '-O', 'binary', '-j', '.text', 'test.elf', 'text.bin')
            assert (work/'text.bin').read_bytes()[entry:] == code[entry:], 'GNU bytes differ'
            print('GNU reassembly matches all 9,992 bytes after the literal pool.')


if __name__ == '__main__':
    main()
