#!/usr/bin/env python3
"""Account for each file byte in the trusted, locally built Linux stopwatch ELFs."""
from hashlib import sha256
import json
import os
from pathlib import Path
from struct import Struct
import subprocess

LABEL = {
    'code': 'Executable code',
    'ro': 'Read-only data',
    'rw': 'Writable data',
    'link': 'Dynamic linking',
    'unwind': 'Unwind and exceptions',
    'symbols': 'Symbols, debug and names',
    'metadata': 'Other metadata',
    'headers': 'ELF and tables',
    'gaps': 'Gaps and tail',
}
EHDR = Struct('<16sHHIQQQIHHHHHH')
SHDR = Struct('<IIQQQQIIQQ')
DYN = Struct('<qQ')
LOADER = Path('/lib/ld-linux-aarch64.so.1' if os.uname().machine == 'aarch64'
              else '/lib64/ld-linux-x86-64.so.2')
PROFILES = ('fast', 'small')
LANGS = ('blood', 'rust')


def category(name, kind, flags):
    if kind == 8:  # SHT_NOBITS, including the linker's RELRO padding
        return 'memory'
    if flags & 4:  # SHF_EXECINSTR
        return 'code'
    if name.startswith(('.eh_frame', '.gcc_except_table', '.sframe', '.ARM.ex')):
        return 'unwind'
    if name.startswith(('.dyn', '.got', '.gnu.hash', '.gnu.version', '.hash',
                        '.interp', '.rela.', '.rel.', '.relr.', '.init_array',
                        '.fini_array', '.preinit_array', '.tm_clone_table')):
        return 'link'
    if kind in (2, 3) or name.startswith(('.debug', '.zdebug', '.gnu_debug')):
        return 'symbols'
    if kind == 7 or not flags & 2 or name.startswith('.blood_blame'):
        return 'metadata'
    return 'rw' if flags & 1 else 'ro'


def cstring(table, offset):
    return table[offset:table.index(b'\0', offset)].decode()


def parse(raw):
    ident, _, machine, _, _, phoff, shoff, _, hsize, phsize, phnum, shsize, shnum, shstr = EHDR.unpack_from(raw)
    if (ident[:6], hsize, shsize) != (b'\x7fELF\x02\x01', EHDR.size, SHDR.size) or not shnum or machine not in (183, 62):
        raise ValueError('Expected an AArch64 or x86-64 ELF64 LE with section headers')
    headers = [SHDR.unpack_from(raw, shoff + i * shsize) for i in range(shnum)]

    def section(index):
        offset, size = headers[index][4:6]
        return raw[offset:offset + size]

    names = section(shstr)
    needed, sections, gaps = [], [], []
    spans = [(0, hsize, 'ELF header'), (phoff, phsize * phnum, 'program headers'),
             (shoff, shsize * shnum, 'section headers')]
    totals = dict.fromkeys(LABEL, 0)
    totals['headers'] = sum(size for _, size, _ in spans)
    for i, (n, kind, flags, _, offset, size, link, _, _, _) in enumerate(headers):
        if kind == 0:
            continue
        name = cstring(names, n)
        group = category(name, kind, flags)
        file_size = 0 if group == 'memory' else size
        if file_size:
            totals[group] += size
            spans.append((offset, size, name))
        sections.append(dict(name=name, category=group, offset=offset, file_bytes=file_size,
                             memory_bytes=size if flags & 2 else 0))
        if kind == 6:  # SHT_DYNAMIC
            strings = section(link)
            for tag, val in DYN.iter_unpack(section(i)):
                if tag == 0:
                    break
                if tag == 1:  # DT_NEEDED
                    needed.append(cstring(strings, val))

    cursor = 0
    for start, size, name in sorted(spans) + [(len(raw), 0, 'EOF')]:
        if start < cursor:
            raise ValueError(f'Overlapping spans at {name}')
        if start > cursor:
            gaps.append(dict(offset=cursor, file_bytes=start-cursor, before=name))
            totals['gaps'] += start-cursor
        cursor = start + size
    if sum(totals.values()) != len(raw):
        raise ValueError('ELF spans do not reconcile')
    return totals, sections, gaps, needed


def libraries(path, needed, catalog, identities):
    """Resolve startup libraries without calling the app entry point."""
    if not needed:
        return []
    env = {k: v for k, v in os.environ.items() if not k.startswith('LD_')}
    out = subprocess.check_output([LOADER, '--list', path.resolve()], text=True,
                                  env=dict(env, LC_ALL='C'))
    paths = set()
    for line in out.splitlines():
        value = line.strip().split(' => ')[-1].rsplit(' (0x', 1)[0]
        if value.startswith('linux-vdso'):
            continue
        file = Path(value).resolve(strict=True)
        stat = file.stat()
        key = identities.setdefault((stat.st_dev, stat.st_ino), str(file))
        if key not in catalog:
            catalog[key] = dict(file_bytes=stat.st_size, sha256=sha256(file.read_bytes()).hexdigest())
        paths.add(key)
    return sorted(paths)


def measure(path, assets, catalog, identities):
    raw = path.read_bytes()
    totals, sections, gaps, needed = parse(raw)
    libs = libraries(path, needed, catalog, identities)
    fonts = {}
    for name, content in assets.items():
        count = raw.count(content)
        offset = raw.find(content)
        location = next((s['name'] for s in sections
                         if s['offset'] <= offset and offset + len(content) <= s['offset'] + s['file_bytes']), None)
        fonts[name] = dict(copies=count, first_offset=offset, section=location)
    nobits = {s['name']: s['memory_bytes'] for s in sections if s['category'] == 'memory'}
    data = totals['ro'] + totals['rw']
    return dict(
        file_bytes=len(raw), sha256=sha256(raw).hexdigest(), code_bytes=totals['code'],
        ro_bytes=totals['ro'], rw_bytes=totals['rw'], data_bytes=data,
        overhead_bytes=len(raw) - totals['code'] - data,
        bss_bytes=nobits.get('.bss', 0), tbss_bytes=nobits.get('.tbss', 0), nobits=nobits,
        font_bytes=sum(len(assets[n]) * m['copies'] for n, m in fonts.items()), fonts=fonts,
        categories=totals, gaps=gaps, sections=sections, needed=needed, shared_files=libs,
        shared_bytes=sum(catalog[f]['file_bytes'] for f in libs)
    )


def table(lines, headings, rows):
    def line(row):
        lines.append('| ' + ' | '.join(f'{x:,}' if isinstance(x, int) else x for x in row) + ' |')
    line(headings)
    line(['---'] + ['---:'] * (len(headings) - 1))
    for row in rows:
        line(row)
    lines.append('')


def report(bins, assets, libs, comparisons):
    names = [k for k in bins if not k.endswith('.unstripped')]
    lines = [
        '# What occupies the executable?', '',
        'All figures are logical bytes. Each stripped file equals executable code plus data plus overhead. '
        'The original firmware image targets a different processor and is excluded.', ''
    ]
    table(lines, ['Build', 'Before strip', 'Removed', 'Stripped', 'Code', 'Data', 'Overhead'],
          ((k, bins[k+'.unstripped']['file_bytes'], bins[k+'.unstripped']['file_bytes']-v['file_bytes'],
            v['file_bytes'], v['code_bytes'], v['data_bytes'], v['overhead_bytes'])
           for k in names for v in [bins[k]]))
    lines += ['## Stripped files', '']
    table(lines, ['Category', *names], ([label, *(bins[k]['categories'][g] for k in names)] for g, label in LABEL.items()))
    lines += [
        'Code covers executable sections, including startup, runtime, the host adapter and linker stubs. '
        'Data covers initialized bytes by section write flag. The loader can protect some writable data after relocation. '
        'The six remaining rows are overhead. Dynamic linking includes imports, relocations, address tables and constructor lists. '
        'Other metadata includes notes, compiler tags and any `.blood_blame` section. Gaps include alignment between sections. '
        'Padding inside a section stays in its category. These totals cannot isolate language cost from toolchain and runtime choices.', '',
        '## Original glyph masks', '',
        f'The five inputs total **{sum(len(v) for v in assets.values()):,} bytes**. Counts below are exact, contiguous matches '
        'in each stripped file. Embedded masks are already in the section totals.', ''
    ]
    table(lines, ['Mask', 'Source bytes', *(k+' copies' for k in names)],
          ([n, len(content), *(bins[k]['fonts'][n]['copies'] for k in names)] for n, content in assets.items()))
    lines += ['## Zero-filled memory', '',
              'These sections reserve memory without contributing payload bytes to the file. '
              'Thread-local storage is per thread. None of these figures measures process memory use.', '']
    table(lines, ['Section', *names], ([n, *(bins[k]['nobits'].get(n, 0) for k in names)]
         for n in sorted(set().union(*(bins[k]['nobits'] for k in names)))))
    lines += ['## Shared dependencies', '',
              'Direct imports come from the ELF dynamic table. The Linux loader’s `--list` resolves the startup libraries '
              'including indirect dependencies and the interpreter, with `LD_*` overrides removed. '
              'Totals count each underlying file once. They exclude the virtual kernel library and optional libraries loaded later. '
              'These are installed file sizes, separate from the executable, download size and resident memory.', '']
    for k in names:
        v = bins[k]
        direct = ', '.join(f'`{n}`' for n in v['needed']) or 'none'
        lines.append(f"- **{k}** directly requests {direct}. Its {len(v['shared_files'])} resolved files total {v['shared_bytes']:,} bytes.")
    lines.append('')
    table(lines, ['Profile', 'Common', 'Blood only', 'Rust only', 'Union'],
          ((p, v['common_bytes'], v['blood_only_bytes'], v['rust_only_bytes'], v['union_bytes']) for p, v in comparisons.items()))
    table(lines, ['Resolved file', 'Bytes', *names],
          ([f'`{lib}`', libs[lib]['file_bytes'], *('yes' if lib in bins[k]['shared_files'] else '–' for k in names)]
           for lib in sorted(libs) if any(lib in bins[k]['shared_files'] for k in names)))
    for suffix, heading in [('', 'After stripping'), ('.unstripped', 'Before stripping')]:
        lines += ['## ' + heading, '',
                  'Sections in file bytes. A dash marks an absent section. Headers and unassigned bytes appear last.', '']
        mappings = [{s['name']: s for s in bins[k+suffix]['sections']} for k in names]
        rows = []
        for n in sorted(set().union(*mappings)):
            group = next(m[n]['category'] for m in mappings if n in m)
            rows.append([f'`{n}`', LABEL.get(group, 'Memory only'), *(m[n]['file_bytes'] if n in m else '–' for m in mappings)])
        for group in ('headers', 'gaps'):
            rows.append([LABEL[group], 'Overhead', *(bins[k+suffix]['categories'][group] for k in names)])
        rows.append(['**Total**', '', *(bins[k+suffix]['file_bytes'] for k in names)])
        table(lines, ['Section', 'Category', *names], rows)
    lines += ['[Machine-readable accounting](elf.json) includes offsets, individual gaps, library paths, '
              'SHA-256 hashes and mask locations for all eight builds.', '']
    return '\n'.join(lines)


def main():
    assets = {p.name: p.read_bytes() for p in sorted(Path('original/assets').glob('*.bin'))}
    if len(assets) != 5 or sum(map(len, assets.values())) != 47259:
        raise ValueError('Expected five upstream masks totaling 47,259 bytes')
    bins, libs, identities, comparisons = {}, {}, {}, {}
    for p in PROFILES:
        for lang in LANGS:
            for suffix in ('', '.unstripped'):
                k = f'{lang}-{p}{suffix}'
                bins[k] = measure(Path('bin') / k, assets, libs, identities)
        blood, rust = (set(bins[f'{lang}-{p}']['shared_files']) for lang in LANGS)
        groups = {'common': blood & rust, 'blood_only': blood-rust, 'rust_only': rust-blood, 'union': blood | rust}
        comparisons[p] = {g+'_bytes': sum(libs[f]['file_bytes'] for f in files) for g, files in groups.items()}
    sources = {n: dict(file_bytes=len(data), sha256=sha256(data).hexdigest()) for n, data in assets.items()}
    results = dict(binaries=bins, assets=sources, libraries=libs, comparisons=comparisons)
    out = Path('results')
    out.mkdir(exist_ok=True)
    (out/'elf.json').write_text(json.dumps(results, indent=2) + '\n')
    (out/'bytes.md').write_text(report(bins, assets, libs, comparisons))


if __name__ == '__main__':
    main()
