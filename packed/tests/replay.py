"""Interpret the emitted loader on the host and bound every memory access.
A dedicated memory adapter isolates the loader. Execution stops at its return.
"""
from verify import *
import inspect,model
assert __debug__
app,d,sim=map(Path,sys.argv[1:])
c=read_inputs(app,d)
sys.path.insert(0,str(sim.resolve()))
import peripheral as cpu
cpu.ensure=v.ensure
cpu.I=I
src=inspect.getsource(gnu)
tag='0 <= target < len(code)'
assert src.count(tag)==1
mod={'__name__':'loader'}
exec(compile(src.replace(tag,f'(0 <= target < len(code) or (op=="call8" and target=={c.dest-LOW+c.pool}))'),'loader','exec'),mod)
cpu.decode=mod['decode']
p=cpu.Program(d/'load.elf',d/'load.map')
entry=p.names['release__unpack']
assert p.code==c.loader and p.ram==c.data
assert p.ops[entry][1:4]==('entry',1,48)
assert all(row[1]!='call8' for pos,row in p.ops.items() if pos>=entry)
# Collect the independent model's complete sequence of selected rows.
rows=[]
src=inspect.getsource(model.unpack)
assert src.count('   key=history')==1
g={'rows':rows}
exec(src.replace('   key=history','   rows.append(row)\n   key=history'),g)
buf=g['unpack'](c.stream,len(c.decoded),c.pool,len(c.code),c.table)
assert len(rows)==2*len(c.decoded) and rows[2*c.pool]==15
before=bytes(buf)
for _ in range(3):
 for i in range(len(c.code)+204,len(c.code)+666):
  buf[i]=(buf[i]+buf[i-2]-7)&255
assert buf==c.decoded
class Checked(cpu.CPU):
 def __init__(self,fail):
  super().__init__(p,{},0)
  self.fail=fail
  self.budget=6000000
  self.phys=memory(c)
  self.spills={}
  self.clear=self.stage=self.inverse=self.check=self.copy=self.readback=self.row=self.consumed=0
 def load(self,a,n):
  assert a%n==0
  if a in self.spills:
   assert n==4
   return self.spills[a]
  if D<=a<c.src and self.check!=len(buf):
   assert n==1 and self.clear==c.scratch and rows[self.row]==a-D,(self.row,rows[self.row],a-D,n,self.clear)
   self.row+=1
  elif c.src<=a<c.stop and self.check!=len(buf):
   assert n==1 and a==c.src+self.consumed
   self.consumed+=1
  elif WORK<=a<STAGE:
   assert n==1 and self.clear==c.scratch
  elif STAGE<=a<STAGE+len(buf):
   if n==4:
    assert a==STAGE+self.copy and self.check==len(buf)
   else:
    assert n==1 and self.stage==len(buf)
    if self.inverse<3*462:
     assert a in (STAGE+len(c.code)+202+self.inverse%462,STAGE+len(c.code)+204+self.inverse%462)
    else:
     assert a==STAGE+self.check
     self.check+=1
     if self.fail=='checksum' and self.check==len(buf):return self.phys[a-LOW]^1
  else:
   assert n==4 and a==c.dest+self.readback and self.readback+4==self.copy<=len(buf)
   self.readback+=4
   if self.fail=='readback' and self.readback==4:return U.unpack_from(self.phys,a-LOW)[0]^1
  assert LOW<=a and a+n<=END
  return self.phys[a-LOW] if n==1 else U.unpack_from(self.phys,a-LOW)[0]
 def store(self,a,x,n):
  assert a%n==0
  if cpu.STACK-48<=a<cpu.STACK-32:
   assert n==4
   self.spills[a]=x
   return
  if WORK<=a<STAGE:
   if n==4:
    assert a==WORK+self.clear and x==0
    self.clear+=4
   else:assert n==1 and self.clear==c.scratch
  elif STAGE<=a<STAGE+len(buf):
   assert n==1
   if self.stage<len(buf):
    assert a==STAGE+self.stage and x==before[self.stage]
    self.stage+=1
   else:
    assert self.inverse<3*462 and a==STAGE+len(c.code)+204+self.inverse%462
    self.inverse+=1
  else:
   assert self.check==len(buf) and n==4 and a==c.dest+self.copy
   assert self.copy==self.readback and self.copy+4<=len(buf) and U.unpack_from(buf,self.copy)[0]==x
   self.copy+=4
  assert LOW<=a and a+n<=END
  if n==1:self.phys[a-LOW]=x
  else:U.pack_into(self.phys,a-LOW,x)
results=[]
for fault in ('none','checksum','readback'):
 vm=Checked(fault)
 result=vm.run(entry,[c.stop])[0]
 assert result==int(fault=='none')
 assert vm.row==len(rows) and vm.consumed==len(c.stream)
 assert vm.clear==67584 and vm.stage==vm.check==len(buf) and vm.inverse==3*462
 assert vm.phys[STAGE-LOW:STAGE-LOW+len(buf)]==c.decoded
 assert vm.copy==vm.readback==dict(none=len(buf),checksum=0,readback=4)[fault]
 dest=c.dest-LOW
 assert vm.phys[dest:dest+vm.copy]==buf[:vm.copy]
 assert vm.phys[dest+vm.copy:dest+len(buf)]==memory(c)[dest+vm.copy:dest+len(buf)]
 results.append(dict(injected_read_fault=fault,accepted=bool(result),instructions=6000000-vm.budget,
  row_reads=vm.row,input_bytes=vm.consumed,stage_bytes=vm.stage,inverse_writes=vm.inverse,
  checksum_reads=vm.check,alias_bytes=vm.copy,readback_bytes=vm.readback))
print(json.dumps(dict(replays=results,all_accesses_checked=True,decoded_sha256=v.sha(buf)),indent=2))
