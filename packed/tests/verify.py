#!/usr/bin/env python3
"""Offline verification of the packed ESP image and emulator handoff."""
from pathlib import Path
from collections import Counter
import argparse, os, struct, re, subprocess as sp, sys, json, resource, hashlib, tempfile
resource.setrlimit(resource.RLIMIT_CORE, (0,0))
assert __debug__
root=Path.cwd()
import validate as v, gnu
I,D=v.I,v.D
LOW=I-0x6f0000
WORK=0x3fc9a760
STAGE=0x3fcac198
END=0x3fcb0000
PREFIX=os.environ['XTENSA_PREFIX']
Q=[os.environ.get('QEMU_XTENSA','qemu-xtensa-static'),'-cpu','dc233c','-s','1048576','-tb-size','8']
U=struct.Struct('<I')
PH=struct.Struct('<8I')
def readmap(p):
    return {k:int(a) for k,a in (row.split() for row in p.read_text().splitlines())}

def segment(buf, start, data, flags):
    i=struct.unpack_from('<H',buf,44)[0]
    pos=U.unpack_from(buf,28)[0]+PH.size*i
    assert pos+32<=4096 and not any(buf[pos:pos+32]) and start%4096==0
    buf.extend(bytes(-len(buf)%16384))
    PH.pack_into(buf,pos,1,len(buf),start,start,len(data),len(data),flags,4096)
    buf.extend(data)
    struct.pack_into('<H',buf,44,i+1)

def stub(w, asm):
    sp.run([PREFIX+'as','--no-transform','-o','gate.o','-'],input=asm.encode(),cwd=w,check=True)
    sp.run([PREFIX+'ld','-Ttext=0x10000000','--no-relax','-e','_start','-o','gate.elf','gate.o'],cwd=w,check=True)
    gate=(w/'gate.elf').read_bytes()
    assert struct.unpack_from('<H',gate,44)[0]==1
    ph=PH.unpack_from(gate,U.unpack_from(gate,28)[0])
    return U.unpack_from(gate,24)[0],ph[2],gate[ph[1]:ph[1]+ph[4]]

def guest(w,addr,ram,entry,gate=None):
    # Test adapter only. The hardware I/D alias is one physical buffer here.
    h=bytearray((w/'gate.elf').read_bytes()[:52])
    struct.pack_into('<III',h,24,entry,52,0)
    struct.pack_into('<HHHH',h,44,0,0,0,0)
    h.extend(bytes(4096-len(h)))
    if gate:segment(h,gate[1],gate[2],5)
    segment(h,addr,ram,7)
    (w/'probe.elf').write_bytes(h)
    (w/'probe.elf').chmod(0o700)
    return [*Q,'probe.elf']

def memory(c):
    buf=bytearray([0xa5])*(END-LOW)
    buf[:len(c.loader)]=c.loader
    buf[D-LOW:D-LOW+len(c.data)]=c.data
    return buf

# The probe and behavior guests need a result from a non-returning
# image. Provide return points in a separate read-only instruction
# view after the final barriers and at the failure loop. The tested
# image remains intact in the physical window. The boot guest uses
# the actual terminal instructions, including CALL8.
RX=0x10004000
def returning(c,gate,stop):
    pc,base,code=gate
    assert c.entry-I==24 and len(c.loader)==512 and base+len(code)<RX-8
    view=bytearray(c.loader)
    assert view[24:30]==bytes.fromhex('36410021f9ff')
    assert view[497:]==bytes.fromhex('c02000302000002000254e0606ffff')
    assert view[39:42]==bytes.fromhex('3792fc')
    # Isolate the injected limit in its own word. Redirect only the
    # taken edge of the early fail loop to MOVI.N a2,0 and RETW.N.
    if stop!=c.stop:view[28]-=1
    view[41]=(-8-39-4)&255
    assert view[30:41]==c.loader[30:41] and view[42:506]==c.loader[42:506]
    # The normal terminal path returns one, late failures return zero.
    view[506:]=bytes.fromhex('c600000c021df00c121df0')
    assert len(view)==517
    head=code.ljust(RX-base-8,b'\0')+bytes.fromhex('0c021df0')
    return (pc,base,head+U.pack((stop-254)&0xffffffff)+view)

def probe(w,c):
    gate=stub(w,f""".text
.align 4
fn: .word {RX+c.entry-I}
stop: .word {c.stop}
address: .word {LOW}
length: .word {END-LOW}
.global _start
_start:
 l32r a10,stop
 l32r a8,fn
 callx8 a8
 mov.n a7,a10
 l32r a3,address
 l32r a4,length
 movi a6,1
 movi a2,13
 syscall
 mov.n a6,a7
 movi a2,118
 syscall
 ill
""")
    initial=memory(c)
    tests=[(None,c.stop)]+[(None,stop) for stop in (0,9,10,11,253,254,255,c.src,c.src+1,c.src+3,c.src+4,
                            (c.src+c.stop)//2,c.stop-1,c.stop+1,0xffffffff)]
    tests+=[((j,1<<k),c.stop) for j in (c.src,c.src+3,(c.src+c.stop)//2,c.stop-1) for k in range(8)]
    tests+=[((j,0x81),c.stop) for j in range(c.src,c.stop,173)]
    tests.append(((c.stop-3,0x81),c.stop))
    tests+=[((D+j,0xff),c.stop) for j in (0,1,16,17,32,33,48,49,64,80,72,73,30,31,46,47,62,63,88,89,90,91,92,93)]
    for n,(change,stop) in enumerate(tests):
        raw=initial.copy()
        if change:raw[change[0]-LOW]^=change[1]
        code=bytearray(gate[2])
        U.pack_into(code,0x10000000-gate[1]+4,stop)
        cmd=guest(w,LOW,raw,gate[0],returning(c,(*gate[:2],code),stop))
        r=sp.run(cmd,cwd=w,stdout=sp.PIPE,stderr=sp.PIPE,timeout=5)
        ok=n==0
        assert r.returncode==int(ok) and len(r.stdout)==len(raw),(n,stop,r.returncode,len(r.stdout),r.stderr,r.stdout[:80])
        # Every byte in the 128 KiB physical window must still match, except
        # workspace and staging, plus the verified destination on success.
        if stop!=c.stop:
            # A wrong end address must fail before clearing workspace or staging.
            assert not ok and r.stdout==initial
        if ok:
            assert r.stdout[STAGE-LOW:STAGE-LOW+len(c.decoded)]==c.decoded
            raw[c.dest-LOW:c.dest-LOW+len(c.decoded)]=c.decoded
        for addr,size in ((WORK,c.scratch),(STAGE,len(c.decoded))):
            raw[addr-LOW:addr-LOW+size]=r.stdout[addr-LOW:addr-LOW+size]
        assert raw==r.stdout,(n,next(i for i,t in enumerate(zip(raw,r.stdout)) if t[0]!=t[1]))
    return dict(positive=1,negative=len(tests)-1,range_checks=15,checked_physical_bytes=len(initial),
                staged_and_copied_sha256=v.sha(c.decoded),unchanged_destination_on_failure=True)

def boot(w,c):
    # Read-only Linux instruction view. Use the actual loader and its
    # PC-relative CALL8. At the first peripheral store in the separate
    # test copy only, compare the computed address and value and exit
    # without attempting to access a device. The independent probe checks
    # the actual decoded data alias, and behavior executes from that alias.
    rx=0x10000000
    start=c.names['release__cold_start']-I
    # R20 schedules MOVI.N a4,16 before L32R/ADDX4. Pin the entire
    # first call, the address literal, and the complete startup prefix
    # through the first store and read, including both MEMW operations.
    assert c.pool==504 and c.code[c.pool:c.pool+6]==bytes.fromhex('36610025a000')
    assert start==0xbfc and c.code[0x124:0x128]==struct.pack('<I',0x600c2000)
    prefix=bytes.fromhex('3641000c0252a0630cf337122f1c7337122a2c133712252c233712202ce337121b'
                         '1c043141fd3032a0c02000')
    marker=prefix+bytes.fromhex('4903c020003803')
    hits=[n for n in range(start,start+64) if c.code.startswith(marker,n)]
    assert hits==[start], 'unrecognized cold start, do not run'
    stop=start+len(prefix)
    assert stop==0xc28 and c.code[stop:stop+2]==bytes.fromhex('4903')
    entry,base,code=stub(w,""".text
.global _start
_start:
 movi a5, 1536
 slli a5, a5, 20
 movi a6, 194
 slli a6, a6, 12
 add.n a5, a5, a6
 bne a3, a5, fail
 bnei a4, 16, fail
 movi a6, 73
 j done
fail:
 movi a6, 74
done:
 movi a2, 118
 syscall
 j done
""")
    trap=code[entry-base:]
    assert len(trap)>20
    offset=c.dest-LOW
    view=c.loader.ljust(offset,b'\0')+c.code[:stop]+trap
    # The only executed test addition is the comparison at the first
    # peripheral instruction. The production image is never modified.
    assert c.pool<stop and start<stop and view[offset:offset+stop]==c.code[:stop]
    ram=memory(c)
    cmd=guest(w,LOW,ram,c.entry-I+rx,(0,rx,view))
    proc=sp.run([*cmd[:-1],'-d','in_asm','-D','boot.trace',cmd[-1]],cwd=w,
                 stdout=sp.PIPE,stderr=sp.PIPE,timeout=8)
    trace=(w/'boot.trace').read_text()
    assert proc.returncode==73,(proc.returncode,proc.stderr,trace[-1000:])
    seen=[int(x,16) for x in re.findall(r'^0x([a-fA-F0-9]+):',trace,re.M)]
    addresses=[c.entry-I+rx,rx+30,rx+offset+c.pool,rx+offset+start,rx+offset+stop]
    assert [seen.index(pc) for pc in addresses]==sorted(seen.index(pc) for pc in addresses)
    assert all(k in trace for k in ('memw','dsync','isync'))
    return dict(guest_pcs=[hex(a) for a in addresses],sync=['memw','dsync','isync'],
                simulated_stop='clean Linux exit before first MMIO, address 0x600c2000 and value 16 matched',
                watch_entry=hex(c.dest+0x6f0000+c.pool))

def read_inputs(app,path):
    c=argparse.Namespace()
    c.app=app
    c.image=(path/'load.bin').read_bytes()
    c.elf=(path/'load.elf').read_bytes()
    c.entry,c.data,c.loader=v.image_parts(c.image)
    assert c.elf==v.canonical_elf(c.entry,c.data,c.loader)
    syms=readmap(path/'load.map')
    assert list(syms)==['blood_entry'] and syms['blood_entry']==c.entry==I+24
    c.names=readmap(Path(str(app)+'.map'))
    c.orig=app.read_bytes()
    ep,c.ram,c.code=v.image_parts(c.orig)
    assert ep==c.names['blood_entry'] and c.ram[:824]==(root/'base/source/standard/masks.bin').read_bytes()
    assert v.canonical_elf(ep,c.ram,c.code)==Path(str(app)+'.elf').read_bytes()
    c.pool=ep-I
    c.src=D+94
    c.table=c.data[:94]
    c.dest=D-len(c.code)
    c.scratch=72248
    c.decoded=c.code+c.ram
    consts=dict((k,int(val,0)) for k,val in re.findall(r'priv const (\w+):u32 = (\w+)',(path/'source/firmware/release/src/main.blood').read_text()))
    c.stop=consts['STOP']
    assert U.unpack_from(c.loader)[0]+254==c.stop
    assert len(c.table)==94 and D==consts['SRC'] and c.dest==consts['ALIAS'] and c.pool==consts['POOL'] and consts['SIZE']==len(c.decoded)
    assert LOW+len(c.loader)<=c.dest and len(c.loader)<=4096 and c.dest+len(c.code)<=D
    assert c.src+4<=c.stop<=D+len(c.data)<=WORK and 0<=len(c.data)-(c.stop-D)<4
    assert WORK==consts["WORK"] and STAGE==consts["TEMP"]
    assert WORK+c.scratch<=STAGE and len(c.decoded)<=14912 and STAGE+len(c.decoded)<=END
    assert consts["CODE"]==len(c.code) and not any(c.data[c.stop-D:])
    assert D+len(c.data)<=0x3fc9a5bc<=WORK and WORK+c.scratch==STAGE
    assert 0x3fcac000<=STAGE and STAGE+len(c.decoded)==0x3fcae000<0x3fcac000+14912<=END
    assert 0<len(c.decoded)<=8192 and len(c.decoded)%4==0
    c.stream=c.data[c.src-D:c.stop-D]
    return c

def behavior(w,c):
    # Retain every pinned test and expected hash. Replace only the Linux
    # mapping adapter, so each guest starts with the actual compressed
    # image and no preloaded watch code or off-image copy of its data.
    base=root/'base'
    v.prepare(base,base/'reference',w)
    sys.path.insert(0,str(w/'testing'))
    import check
    original=check.adapter
    check.GUEST=c.dest
    def packed_adapter(tmp,args,expected):
        guest,config,report=original(tmp,args,expected)
        buf=bytearray((tmp/'adapter.elf').read_bytes())
        target=U.unpack_from(buf,24)[0]
        gate=stub(tmp,f""".text
.align 4
fn: .word {RX+c.entry-I}
stop: .word {c.stop}
adapter: .word {target}
.global _start
_start:
 l32r a10,stop
 l32r a8,fn
 callx8 a8
 beqz a10,failed
 memw
 dsync
 isync
 l32r a8,adapter
 jx a8
failed:
 ill
""")
        gate=returning(c,gate,c.stop)
        U.pack_into(buf,24,gate[0])
        segment(buf,gate[1],gate[2],5)
        segment(buf,LOW,memory(c),7)
        guest.write_bytes(buf)
        mapped=check.segments(buf)
        assert mapped[LOW][:len(c.loader)]==c.loader
        assert mapped[LOW][c.dest-LOW:c.dest-LOW+len(c.code)]==bytes([165])*len(c.code)
        assert mapped[LOW][D-LOW:D-LOW+len(c.data)]==c.data
        return guest,config,report
    check.adapter=packed_adapter
    args=argparse.Namespace(repo=base,original=base/'reference',image=c.app,
                            elf=Path(str(c.app)+'.elf'),symbols=Path(str(c.app)+'.map'))
    report=v.validate(args,w)
    assert report['cpu']['guest_code_base']==hex(c.dest)
    return dict(cpu=report['cpu'],board_replay=report['board_replay'],extra=report['extra'])

def relocation(w,c):
    # GNU decodes each function at both bases. Validate all relative
    # edges including the literal loads and reject absolute code pointers.
    src=Path(str(c.app)+'.elf').read_bytes()
    (w/'candidate.elf').write_bytes(src)
    starts=[a-I for a in c.names.values()]
    delta=c.dest-LOW
    assert not any(I<=x<I+0x8000 for x, in struct.iter_unpack('<I',c.code[:c.pool]))
    a=gnu.decode(w,PREFIX+'objdump',c.code,starts,{})
    run=gnu.run
    try:
        gnu.I=I+delta
        gnu.run=lambda work,tool,*args: run(work,tool,'--adjust-vma='+hex(delta),*args)
        b=gnu.decode(w,PREFIX+'objdump',c.code,starts,{})
    finally:
        gnu.I=I
        gnu.run=run
    assert a==b
    edges=Counter()
    for _,k,args in b.values():
        if k.startswith('b') or k in ('call8','l32r','j'):
            target=int(args.split('.L')[-1],16)
            if k=='call8':assert target in starts
            elif k=='l32r':assert target%4==0 and 0<=target<c.pool
            else:assert target in b
            edges[k if k[0]!='b' else 'branch']+=1
    return dict(delta=delta,instructions=len(a),edges=sum(edges.values()),counts=dict(edges))

def roundtrip(c):
    import model
    data=bytearray(c.ram)
    for _ in range(3):
        for j in range(665,203,-1):data[j]=(data[j]-data[j-2]+7)&255
    # Independent forward conversion from actual GNU instruction
    # boundaries. Check all the operands against the target address.
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'candidate.elf').write_bytes(Path(str(c.app)+'.elf').read_bytes())
        ops=gnu.decode(d,PREFIX+'objdump',c.code,[v-I for v in c.names.values()],{})
    normalized=bytearray(c.code)
    for pc,(_,k,args) in ops.items():
        if k not in ('call8','l32r'):continue
        target=int(args.split('.L')[-1],16)
        assert target%4==0
        if k=='call8':
            normalized[pc:pc+3]=((target//4)*64+37).to_bytes(3,'little')
        else:
            normalized[pc+1:pc+3]=(target//4).to_bytes(2,'little')
    # Ground every combined marker in actual GNU instruction starts.
    sites=[i for i,(_,k,t) in ops.items() if k=='memw']
    assert len(sites)==171
    assert Counter(ops[i+3][1] for i in sites)==dict(zip(('l32i.n','s32i.n','l32i','s32i'),(43,81,20,27)))
    stream=model.pack(normalized+data,c.pool,len(c.code),c.table,sites)
    assert stream==c.stream
    out=model.unpack(c.stream,len(c.decoded),c.pool,len(c.code),c.table)
    data=out[len(c.code):]
    for _ in range(3):
        for j in range(204,666):data[j]=(data[j]+data[j-2]-7)&255
    assert out[:len(c.code)]==c.code and data==c.ram
    return dict(table_sha256=v.sha(c.table),bytes=len(stream),sha256=v.sha(stream),restored_bytes=len(c.decoded),restored_sha256=v.sha(c.decoded))

def audit_image(c):
    check=[]
    for i in [32,119,120,125,126,0,4,8,24,28,32,32+len(c.data),40+len(c.data),len(c.image)-34,len(c.image)-33,len(c.image)-1]:
        b=bytearray(c.image)
        b[i]^=1
        check.append(b)
    check.extend([c.image[:-1],c.image[:-16],c.image+bytes(16)])
    for b in check:
        try:v.image_parts(b)
        except ValueError:continue
        raise AssertionError('bad image accepted')
    # The comparison uses the pinned result for the existing matched Rust build.
    rust=json.loads((root/'base/docs/comparison.json').read_text())['matched_rust']
    assert rust['image']==9952 and rust['sha256']=='b094162c25d504bc6b6ddd1b7737b5e9a7d47c8bf7cf55282c89271db956a5a8'
    t=len(c.image)
    parts=dict(header_and_descriptors=40,loader_including_literals=len(c.loader),raw_watch_data=0,history_selectors=c.src-D,
               packed_stream=len(c.stream),data_padding=D+len(c.data)-c.stop,
               tail_padding=t-40-len(c.data)-len(c.loader)-33,xor=1,sha256=32)
    assert sum(parts.values())==t and min(parts.values())>=0
    return dict(total_bytes=t,sha256=v.sha(c.image),parts=parts,sectors=(t+4095)//4096,
                over_one_sector=t-4096,optimized_rust_bytes=rust['image'],smaller_than_rust=rust['image']-t,
                smaller_than_fallback=8192-t,invalid_images_rejected=len(check))

def main():
    path=Path(sys.argv[2])
    c=read_inputs(Path(sys.argv[1]).resolve(),path)
    with tempfile.TemporaryDirectory() as temp:
        w=Path(temp)
        result=dict(status='offline only',payload_bytes=len(c.orig),payload_sha256=v.sha(c.orig),
                    image=audit_image(c),stream=roundtrip(c),guard_checks=probe(w,c),handoff=boot(w,c),
                    relocation=relocation(w,c),behavior=behavior(w,c))
        print(json.dumps(result,indent=2))

if __name__=='__main__':main()
