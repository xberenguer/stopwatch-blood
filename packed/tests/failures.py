"""Compare the compiled inflate_masks input and checksum guards offline.
The peripheral model interprets the GNU disassembly.
"""
import hashlib,json,sys
from pathlib import Path
assert __debug__
sys.path[:0]=sys.argv[1:3]
import peripheral as io
from gnu import decode
from validate import I,ensure
io.I,io.decode,io.ensure=I,decode,ensure
programs=[io.Program(Path(f+'.elf'),Path(f+'.map')) for f in sys.argv[3:]]
assert len(programs)==2 and programs[0].ram[:824]==programs[1].ram[:824]
assert programs[0].ram[824:]==b'DF I, OQ TVdg kn ru\x00'
assert programs[1].ram[824:]==b'VT+QO*,I*FDur+nk*gd\x00'
dest,cap,src,size,flags=args=[0x3fca0000,47259,0x3fc98000,824,0]
class Probe(io.CPU):
 def load(self,a,n):
  if io.STACK-8192<=a<io.STACK:return super().load(a,n)
  assert n==1 and a==src+self.reads and self.reads<size
  self.reads+=1
  return super().load(a,n)^(1 if self.corrupt==a else 0)
 def store(self,a,v,n):
  assert io.STACK-8192<=a<io.STACK
  return super().store(a,v,n)
def run(test,off=-1):
 for p in programs:
  cpu=Probe(p,{},False)
  cpu.corrupt=src+off
  cpu.reads=0
  result=cpu.run(p.names['inflate_masks'],test)
  assert result[0]==0 and cpu.reads==(0 if off<0 else size)
  assert not cpu.counts
count=0
for i,original in enumerate(args):
 for value in sorted(set([0,1,0xffffffff,(original-1)&io.M,original+1,original^0x80000000])-{original}):
  trial=args[:];trial[i]=value
  run(trial);count+=1
for i in range(size):run(args,i)
print(json.dumps(dict(bad_arguments=count,flipped_low_bit_in_each_byte=size,elf_sha256=[p.sha for p in programs],
    face_sha256=hashlib.sha256(programs[0].ram[:size]).hexdigest(),
    image_writes=0,scope='Both compiled routines rejected all cases before any non-stack write. All corruptions read exactly the 824 bytes in order. Invalid parameters did not read the face.'),indent=2))
