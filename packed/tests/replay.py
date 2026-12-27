"""Interpret the emitted loader on the host and bound every memory access.
The loader uses a separate memory adapter. The interpreter stops at the watch call.
"""
from verify import *
import inspect,model
assert __debug__
app,d,sim=map(Path,sys.argv[1:])
c=read_inputs(app,d)
sys.path.insert(0,str(sim.resolve()))
import peripheral as cpu
# Extend the CPU model for the loader arithmetic and branch instructions.
import textwrap
method=textwrap.dedent(inspect.getsource(cpu.CPU.run))
# Stop at the watch call or after observing either rejection loop.
step='        pc,k,d,x,y,z=self.p.ops[pc]'
assert method.count(step)==1
method=method.replace(step,step+'''
        if k in ('dsync','isync'):continue
        if self.fail=='short' and pc==30:
            assert k=='l32r' and d==2 and x==0
            r[2]=self.injected
            continue
        if self.fail=='empty' and pc==161:
            assert k=='bgeu' and d==12 and x==2 and y==39
            assert r[2]==self.injected and 0<=r[3]<94
            r[12]=self.injected
        if pc==42 and r[2]!=r[3]:
            assert k=='bne' and d==2 and x==3 and y==39
            assert self.fail in ('short','empty')
            self.visits+=1
            if self.visits==3:return [0]
        if k=='call8':
            assert pc==509 and r[1]==STACK-32 and d==0x66dc
            return [1]
        if k=='j' and pc==512:
            assert d==509
            return [0]''')
shift="elif k=='srli':v=a>>y"
assert method.count(shift)==1
method=method.replace(shift,shift+"\n        elif k=='srai':v=((a^0x80000000)-0x80000000)>>y\n        elif k=='neg':v=-a")
needle="elif cmp=='bnone':cond=not(l&h)"
assert method.count(needle)==1
exec(compile(method.replace(needle,needle+"\n            elif cmp=='bnall':cond=(l&h)!=h"),'loader_cpu','exec'),cpu.__dict__)
cpu.CPU.run=cpu.run
cpu.ensure=v.ensure
cpu.I=I
src=inspect.getsource(gnu)
tag='0 <= target < len(code)'
assert src.count(tag)==1
mod={'__name__':'loader'}
exec(compile(src.replace(tag,f'(0 <= target < len(code) or (op=="call8" and target=={c.dest-LOW+c.pool}))'),'loader','exec'),mod)
cpu.decode=mod['decode']
p=cpu.Program(d/'load.elf',d/'load.map')
entry=p.names['blood_entry']
assert p.code==c.loader and p.ram==c.data
assert p.ops[entry][1:4]==('entry',1,32)
assert [k for k,v0 in p.ops.items() if v0[1]=='call8']==[506]
assert p.ops[506][2]==c.dest-LOW+c.pool and p.ops[509][1:3]==('j',509)
assert [p.ops[pc][1] for pc in (497,500,503)]==['memw','dsync','isync']
# Collect the independent model's complete sequence of selected rows.
rows=[]
src=inspect.getsource(model.unpack)
assert src.count('   key=history')==1
# The host uses the original counter order. Remap every active byte
# into the reversed physical banks, preserving the logical operation.
events=[]
saturated=[]
def event(j,k,z,u,one,other,bit):
 p=WORK+j+256
 q=WORK+k-512
 assert WORK<=q<q+1<p<p+1<STAGE
 x=(z,one)[bit]
 y=(u,other)[bit]
 events.extend([(q,u,False),(q+1,other,False),(p,z,False),(p+1,one,False),
                (p+bit,x,False)])
 if x<255:events.append((p+bit,x+1,True))
 else:saturated.append(p+bit)
 events.append((q+bit,y,False))
 if y<255:events.append((q+bit,y+1,True))
 else:saturated.append(q+bit)
mark='    bit=int(code>=cut)'
assert src.count(mark)==1
src=src.replace(mark, mark+'\n    event(j,k,hist[j],hist[k],hist[j+1],hist[k+1],bit)')
g={'rows':rows,'event':event}
exec(src.replace('   key=history','   rows.append(row)\n   key=history'),g)
buf=g['unpack'](c.stream,len(c.decoded),c.pool,len(c.code),c.table)
assert len(rows)==2*(len(c.decoded)-171*3) and rows[2*c.pool]==15
assert len(events)+len(saturated)==(len(c.decoded)-171*3)*8*8
before=bytes(buf)
for _ in range(3):
 for i in range(len(c.code)+204,len(c.code)+666):
  buf[i]=(buf[i]+buf[i-2]-7)&255
assert buf==c.decoded
class Checked(cpu.CPU):
 def __init__(self,fail):
  super().__init__(p,{},0)
  self.fail=fail
  self.ev=0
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
   assert events[self.ev]==(a,self.phys[a-LOW],False)
   self.ev+=1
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
   else:
    assert n==1 and self.clear==c.scratch
    assert events[self.ev]==(a,x,True)
    self.ev+=1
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
# Exercise the production branch, with no observation adapter in the binary.
# Perturb a single register before its comparison, then require three
# consecutive visits to the same rejecting branch. No alias stores allowed.
invalid=(0,9,10,11,253,254,255,c.src,c.src+1,c.src+3,c.src+4,(c.src+c.stop)//2,c.stop-1,c.stop+1,0xffffffff)
for end in (*invalid,c.stop):
 vm=Checked('empty' if end==c.stop else 'short')
 vm.injected=(end-254)&0xffffffff
 vm.visits=0
 assert vm.run(entry,[])==[0] and vm.visits==3
 assert not vm.spills and vm.copy==vm.readback==vm.stage==vm.consumed==vm.ev==0
 assert (vm.clear,vm.row)==((c.scratch,1) if end==c.stop else (0,0))
 assert vm.phys[:WORK-LOW]==memory(c)[:WORK-LOW]
 assert vm.phys[STAGE-LOW:]==memory(c)[STAGE-LOW:]
assert all(row!=c.stop-254 for row in range(len(c.table)))
early=dict(invalid_limits=len(invalid),exhaustion=1,guard_visits_per_test=3,alias_bytes=0)
results=[]
for fault in ('none','checksum','readback'):
 vm=Checked(fault)
 result=vm.run(entry,[])[0]
 assert not vm.spills
 assert result==int(fault=='none')
 assert vm.ev==len(events)
 assert vm.row==len(rows) and vm.consumed==len(c.stream)
 assert vm.clear==72248 and vm.stage==vm.check==len(buf) and vm.inverse==3*462
 assert vm.phys[STAGE-LOW:STAGE-LOW+len(buf)]==c.decoded
 assert vm.copy==vm.readback==dict(none=len(buf),checksum=0,readback=4)[fault]
 dest=c.dest-LOW
 assert vm.phys[dest:dest+vm.copy]==buf[:vm.copy]
 assert vm.phys[dest+vm.copy:dest+len(buf)]==memory(c)[dest+vm.copy:dest+len(buf)]
 results.append(dict(injected_read_fault=fault,accepted=bool(result),instructions=6000000-vm.budget,
  row_reads=vm.row,input_bytes=vm.consumed,stage_bytes=vm.stage,inverse_writes=vm.inverse,
  checksum_reads=vm.check,alias_bytes=vm.copy,readback_bytes=vm.readback))
print(json.dumps(dict(replays=results,early_faults=early,counter_events_per_replay=len(events),unchanged_writes_skipped=len(saturated),all_accesses_checked=True,decoded_sha256=v.sha(buf)),indent=2))
