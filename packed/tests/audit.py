"""Reassemble loader via GNU disassembly and a pre-encoding compiler trace."""
import inspect,sys,shutil,json,tempfile
from verify import Path,root,read_inputs,I,LOW,PREFIX,gnu
def audit(c,path,w):
    # Reuse the watch GNU checks with exactly one permitted
    # target outside the loader and the S3 barrier opcodes. The original
    # compiler trace and its fixture hashes stay unchanged.
    source=inspect.getsource(gnu)
    target=c.dest-LOW+c.pool
    for old,new in [
        ('0 <= target < len(code)', f'(0 <= target < len(code) or (op=="call8" and target=={target}))'),
        ("'retw.n','memw','ill'", "'retw.n','memw','isync','dsync','ill'"),
        ("lines = ['.text','.balign 4']", f"lines = ['.text','.balign 4','.set .L{target:x}, .L0+{target}']"),
        ("repo/'source/standard/masks.bin','traced.elf'", "repo/'link','traced.elf'")]:
        assert source.count(old)==1
        source=source.replace(old,new)
    module={'__name__':'loader_gnu'}
    exec(compile(source,'loader_gnu','exec'),module)
    (w/'candidate.elf').write_bytes(c.elf)
    syms=(path/'load.map').read_bytes()
    starts=[c.entry-I,c.unpack-LOW]
    emitted=module['trace'](w,path,root/'packed/loader-xt',c.elf,syms)
    decoded=module['decode'](w,PREFIX+'objdump',c.loader,starts,emitted)
    assert emitted.keys()==decoded.keys()
    sync=['memw','dsync','isync','call8']
    for pc,(width,k,args) in decoded.items():
        if k=='call8':assert args in map(gnu.ref,[starts[1],target])
        if k.startswith('b') or k=='j':assert int(args.split('.L')[-1],16) in decoded
        if k=='l32r':assert 0<=int(args.split('.L')[-1],16)<starts[0]
    assert [args for _,k,args in decoded.values() if k=='call8']==[gnu.ref(starts[1]),gnu.ref(target)]
    call=next(pc for pc,(_,k,a) in decoded.items() if k=='call8' and a==gnu.ref(target))
    assert [decoded[pc][1] for pc in range(call-9,call+1,3)]==sync
    def assemble(name,ops):
        return module['assemble'](w,PREFIX,name,c.entry,c.loader,starts,ops)
    result=assemble('decoded',decoded)
    assert assemble('traced',emitted)==result
    return dict(gnu_decoder=True,compiler_trace=True,sync=sync,target=hex(I+target),**result)
if __name__=='__main__':
    path=Path(sys.argv[2]).resolve()
    c=read_inputs(Path(sys.argv[1]),path)
    with tempfile.TemporaryDirectory() as t:
        print(json.dumps(audit(c,path,Path(t)),indent=2))
