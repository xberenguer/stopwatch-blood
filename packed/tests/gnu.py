#!/usr/bin/env python3
"""Independently reassemble the native Xtensa watch code with GNU binutils."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import resource
import shutil
import struct
import subprocess as sp
import sys
import tempfile

sys.dont_write_bytecode = True
from validate import I, HERE, ensure, sha, image_parts, canonical_elf, inspect_code


def run(work, *cmd):
    p = sp.run(cmd, cwd=work, stdout=sp.PIPE, stderr=sp.PIPE, text=True, timeout=120)
    if p.returncode:
        msg = p.stderr.strip() or p.stdout.strip()
        raise ValueError(f'{Path(cmd[0]).name} exited {p.returncode}\n{msg[-1800:]}')
    return p


def ref(pc):
    return f'.L{pc:x}'


def decode(work, tool, code, starts, emitted):
    """Decode each mapped function separately so padding never consumes an ENTRY."""
    ops = {}
    for start, end in zip(starts, starts[1:]+[len(code)]):
        text = run(work, tool, '-Dz', '-j', '.iram', f'--start-address={I+start:#x}',
                   f'--stop-address={I+end:#x}', 'candidate.elf').stdout
        targets = set()
        pc = start
        for line in text.splitlines():
            match = re.fullmatch(r'\s*([0-9a-f]+):\s+([0-9a-f]+)\s+(.*)', line)
            if not match:
                continue
            addr, raw, asm = match.groups()
            ensure(int(addr,16) == I+pc, f'Disassembly discontinuity at {I+pc:#x}')
            # An untargeted trailing ILL and three zero bytes of padding
            # have identical encodings. Only the source trace resolves this.
            if end-pc <= 3 and not any(code[pc:end]) and pc not in targets and pc not in emitted:
                break
            fields = asm.strip().split(None,1)
            op = fields[0]
            ensure(re.fullmatch(r'[a-z][a-z0-9.]*',op) and len(raw) in (4,6),
                   f'Unrecognized instruction {I+pc:#x}: {asm}')
            size = len(raw)//2
            ensure(int(raw,16).to_bytes(size,'little') == code[pc:pc+size],
                   f'GNU listing word mismatch at {I+pc:#x}')
            operands = fields[1].split(', ') if len(fields)>1 else []
            if op.startswith('b') or op in {'call8','j','l32r'}:
                target = int(operands[-1],0)-I
                ensure(0 <= target < len(code), f'Unknown target at {I+pc:#x}')
                operands[-1] = ref(target)
                targets.add(target)
            ops[pc] = (size, op, ', '.join(operands))
            pc += size
        ensure(pc > start and 0 <= end-pc <= 3 and not any(code[pc:end]),
               f'Incomplete GNU decode at {I+pc:#x}')
    return ops


def source_op(pc, k, d, x, y, imm):
    # Operands are captured *before* the independent Blood encoder runs.
    a, b, c = f'a{d}', f'a{x}', f'a{y}'
    dest = ref(pc+imm)
    if k in {'retw.n','memw','ill','nop','nop.n'}:
        args = []
    elif k in {'j','call8'}:
        args = [dest]
    elif k in {'beqz','bnez','bltz','bgez','beqz.n','bnez.n','l32r'}:
        args = [a,dest]
    elif k in {'blt','bltu','bge','bgeu','beq','bne','bany','bnone','ball','bnall'}:
        args = [a,b,dest]
    elif k in {'bbci','bbsi'}:
        args = [a,x,dest]
    elif k in {'beqi','bnei','bltui','bgeui'}:
        table = [32768,65536] if k.endswith("ui") else [-1,1]
        table += [2,3,4,5,6,7,8,10,12,16,32,64,128,256]
        args = [a,table[x],dest]
    elif k in {'entry','movi','movi.n'}:
        args = [a,imm]
    elif k == 'extui':
        args = [a,b,y,imm]
    elif k == 'srli' and imm > 15:
        k, args = 'extui', [a,b,imm,32-imm]
    elif k in {'ssl','ssr'}:
        args = [a]
    elif k in {'mov.n','sll','srl','sra','neg','abs'}:
        args = [a,b]
    elif k in {'add','sub','and','or','xor','mull','quou','remu','moveqz','movnez','min','max',
               'minu','maxu','add.n','addx2','addx4','addx8','subx2','subx4','subx8','src'}:
        args = [a,b,c]
    elif k in {'slli','srli','srai','addi','addi.n','addmi','l32i','s32i','l32i.n','s32i.n',
               'l16ui','l16si','s16i','l8ui','s8i'}:
        args = [a,b,imm]
    else:
        raise ValueError(f'No operand convention for {k} in optional source trace')
    return (2 if k.endswith('.n') else 3,k,', '.join(map(str,args)))


def trace(work, repo, native, elf, symbols):
    package = work/'native'
    shutil.copytree(native/'src', package/'src')
    shutil.copyfile(native/'package.blood', package/'package.blood')
    file = package/'src/layout.blood'
    text = file.read_text()
    key = '    let word=encode(k,d,x,y,imm,pc)'
    ensure(text.count(key) == 1, 'Cannot locate the native encoder invocation')
    file.write_text(text.replace(key, '    std.sys.Stdio.eprintln("@ $pc $k $d $x $y $imm")\n'+key))
    blood = shutil.which(os.environ.get('BLOOD','blood'))
    ensure(blood, 'Set BLOOD to the host compiler executable for --trace')
    run(package, Path(blood).absolute(), '--db', work/'db', 'build','--release','--opt','z','-o',work/'xt')
    exe = run(work, work/'xt', repo/'source', repo/'source/standard/masks.bin','traced.elf','traced.map')
    ensure((work/'traced.elf').read_bytes() == elf and (work/'traced.map').read_bytes() == symbols,
           'Traced compiler does not reproduce this ELF and map. Use matching compiler sources.')
    ops = {}
    for line in exe.stderr.splitlines():
        if line.startswith('@ '):
            _, pc, k, *nums = line.split()
            pc = int(pc)
            ensure(pc not in ops, 'Duplicate trace position')
            ops[pc] = source_op(pc,k,*map(int,nums))
    return ops


def assemble(work, prefix, name, entry, code, starts, ops):
    # Only literal data and alignment gaps use directives. Instruction rows
    # are all real mnemonics with symbolic relative operands.
    lines = ['.text','.balign 4']
    for pc in range(0, starts[0], 4):
        literal = struct.unpack_from('<I',code,pc)[0]
        lines.append(f'{ref(pc)}: .word {literal:#x}')
    used = padding = 0
    for start, stop in zip(starts, starts[1:]+[len(code)]):
        ensure(ops[start][1] == 'entry', 'Missing ENTRY at '+hex(I+start))
        pc = start
        while pc < stop and pc in ops:
            size, op, operands = ops[pc]
            lines.append(f'{ref(pc)}: {op} {operands}')
            pc += size
            used += 1
        gap = stop-pc
        ensure(0 <= gap <= 3 and not any(code[pc:stop]), f'Instruction coverage gap at {I+pc:#x}')
        if gap:
            lines.append(f'.space {gap},0')
            padding += gap
    ensure(used == len(ops), 'Overlapping instruction records')
    (work/(name+'.s')).write_text('\n'.join(lines)+'\n')
    run(work,prefix+'as','--fatal-warnings','--no-transform','--no-target-align','-o',name+'.o',name+'.s')
    run(work,prefix+'ld','--no-relax','--entry',hex(entry),'-Ttext',hex(I),'-o',name+'.elf',name+'.o')
    run(work,prefix+'objcopy','-O','binary','-j','.text',name+'.elf',name+'.bin')
    raw = (work/(name+'.bin')).read_bytes()
    ensure(len(raw) == len(code), f'{name}: reassembled length {len(raw)} != {len(code)}')
    if raw != code:
        pos = next(i for i in range(len(code)) if code[i] != raw[i])
        raise ValueError(f'{name}: byte mismatch at {I+pos:#x}')
    return dict(instructions=used, instruction_bytes=len(code)-starts[0]-padding,
                alignment_bytes=padding, literal_bytes=starts[0], iram_sha256=sha(raw))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for field in ('repo','original','image','elf','symbols'):
        ap.add_argument(field,type=Path)
    ap.add_argument('--trace', action='store_true', help='Additionally reassemble compiler operands before encoding')
    ap.add_argument('--native', type=Path, help='Use an archived native/ package for --trace')
    args = ap.parse_args()
    if args.native and not args.trace:
        ap.error('--native requires --trace')
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    image, elf, symbols = (f.read_bytes() for f in (args.image,args.elf,args.symbols))
    entry, ram, code = image_parts(image)
    ensure(elf == canonical_elf(entry,ram,code), 'ELF does not match ESP image')
    ensure(ram[:824] == (args.repo/'source/standard/masks.bin').read_bytes()
           and sha(ram[:824]) == 'aca067cf52ba6267b4f38bc6225830bfab003c3fd97545b7e7689ba19cae2f1d',
           'Packed font mismatch')
    # Keep the same input convention as validate.py. No host Rust compiler required here.
    refs = (args.repo/'testing/reference.sha256').read_bytes()
    pins = json.loads((HERE/'fixtures.json').read_text())
    ensure(sha(refs) == pins['testing/reference.sha256'], 'Changed reference manifest')
    for line in refs.decode().splitlines():
        digest, name = line.split('  ')
        ensure(sha((args.original/name).read_bytes()) == digest, 'Original input mismatch: '+name)
    names, stats = inspect_code(code, entry, symbols)
    starts = [addr-I for addr in names.values()]
    prefix = os.environ.get('XTENSA_PREFIX', 'xtensa-esp32s3-elf-')
    with tempfile.TemporaryDirectory(prefix='watch-gnu-') as tmp:
        work = Path(tmp).resolve()
        os.environ.update(TMPDIR=str(work),XDG_CACHE_HOME=str(work/'cache'), BLOOD_THREADS='1',
                          BLOOD_JOBS='1',BLOOD_OBJ_CACHE='0',LC_ALL='C')
        (work/'candidate.elf').write_bytes(elf)
        emitted = trace(work,args.repo.resolve(),args.native or args.repo/'native',elf,symbols) if args.trace else {}
        ops = decode(work, prefix+'objdump',code,starts,emitted)
        result = assemble(work,prefix,'decoded',entry,code,starts,ops)
        extra = result['instructions'] - stats['instructions']
        ensure(0 <= extra <= stats['ambiguous_zero_tails'], 'Independent instruction counts differ')
        if args.trace:
            other = assemble(work,prefix,'emitted',entry,code,starts,emitted)
            ensure(other == result and ops.keys() == emitted.keys(), f'GNU stats {result}, trace stats {other}, differing boundaries {sorted(ops.keys() ^ emitted.keys())[:20]}')
        summary = dict(status='passed', image_bytes=len(image), image_sha256=sha(image),
                       entry=hex(entry),symbols=len(names),gnu_decoder=True,compiler_trace=args.trace,
                       unresolved_zero_tails=0 if args.trace else stats['ambiguous_zero_tails'],
                       assembler=run(work,prefix+'as','--version').stdout.splitlines()[0], **result,
                       mnemonics=dict(sorted(Counter(x[1] for x in ops.values()).items())))
        print(json.dumps(summary,indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, struct.error, sp.SubprocessError) as exc:
        sys.exit(f'FAIL: {exc}')
