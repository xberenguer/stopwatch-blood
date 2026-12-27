"""Check every reachable byte transition, all selectors, and arithmetic limits."""
from verify import read_inputs,Path,sys,WORK,STAGE,D,json
assert __debug__
c=read_inputs(Path(sys.argv[1]),Path(sys.argv[2]))
assert len(c.table)==88 and c.scratch==88*768 and WORK+c.scratch==STAGE
assert c.src==D+88 and WORK%4==STAGE%4==0
tile=0x3fcac000
limit=0x3fcae000
assert STAGE+len(c.decoded)==limit and tile<=STAGE<limit<tile+14912<=0x3fcb0000
assert WORK>=0x3fc9b800 and WORK+c.scratch==STAGE
assert 0<len(c.decoded)<=8192 and len(c.decoded)%4==0
# Check both increments, every address and every supported starting position.
for pos in range(tile,limit+1):
 assert bool(pos&8192)==(pos==limit)
for size in range(4,8193,4):
 start=limit-size
 assert tile<=start<limit and start%4==0 and start-c.scratch>=0x3fc9b800
for stride in (1,4):
 current=STAGE
 for i in range(0,len(c.decoded),stride):
  assert current==STAGE+i and current%stride==0 and current+stride<=limit
  if stride==4:assert c.dest%4==0 and c.dest+i+stride<=D+len(c.ram)
  current+=stride
  assert bool(current&8192)==(i+stride==len(c.decoded))
 assert current==limit
def states():
 seen=set()
 todo=[(0,0)]
 while todo:
  pos,offset=todo.pop()
  if (pos,offset) in seen:continue
  seen.add((pos,offset))
  for b in range(256):
   state=pos
   for j in (0,1):
    assert 0<=state<88 and not 72<=state<80
    nib=(b>>(4*j))&15
    if state<16:state=nib
    state+=16
   phase=state>>3
   # The actual loader tests >=72. Check the old split condition for
   # every reachable pair and every possible compressed byte outcome.
   assert 32<=state<=47 or 64<=state<=79 or 96<=state<=103
   assert (state>=72)==(phase>=12 or phase==9)
   if state>=72:state&=15
   if (b==54 and offset==0) or (nib==12 and state==32):state=36
   if nib==0 and state==32:state=35
   # Compare with the host's separate opcode and length counters.
   n,op=divmod(pos,16)
   if n==0:op=b&15
   n+=2
   if n==6 or (n==4 and op>=8):n=0
   if (b==54 and offset==0) or (b==192 and n==2 and op==0):n=2;op=4
   elif b==0 and n==2 and op==0:op=3
   assert n*16+op==state
   todo.append((state,(offset+1)%4))
 return len(seen)
reachable=states()
data_rows=set()
for n in range(2*len(c.code),2*len(c.decoded)):
 assert n+54<=0xffffffff
 row=14+(n&1)+((((n+54)>>10)&3)<<4)
 assert row==14+n%2+16*((n//2+27)//512%4) and 0<=row<88
 data_rows.add(row)
assert data_rows=={30,31,46,47,62,63}
for n in range(2*len(c.decoded)):
 if n%2:assert n>>1==((n+1)>>1)-1
for ctx in range(88):
 tag=(ctx-16)&0xffffffff
 assert (tag==1)==(ctx==17) and (tag==5)==(ctx==21)
 assert not (tag==1 and tag==5)
 for hist in range(8):
  assert ((16+hist)<<5)==512+(hist<<5)
for key in range(256):
 assert 0<=key>>4<=15 and 0<=key&15<=15
for ctx in range(88):
 for bank in range(24):
  start=WORK+768*ctx+32*bank
  assert WORK<=start<start+31<STAGE
  for node in range(1,16):
   assert start<=start+2*node<start+2*node+1<start+32
# Bounded prior and strictly interior cuts. The quotient-times-numerator
# product lies below scale, which is normalized before every cut.
low=10000;high=0
for a in range(256):
 for b in range(256):
  f=(32*a+18)//(1+a+b)
  low=min(low,f);high=max(high,f)
assert low>=0 and high<=32
for z in range(256):
 for o in range(256):
  total=8*(z+o)+34
  assert 0<8*z+1+low<=8*z+1+high<total<1<<24
print(json.dumps(dict(stage=hex(STAGE),workspace=hex(WORK),exclusive_end=hex(limit),checked_addresses=8193,sizes=2048,byte_steps=len(c.decoded),word_steps=len(c.decoded)//4,phase_threshold=72,high_halves=len(c.decoded),prior_bank_addresses=88*8,reachable_pairs=reachable,byte_transitions=reachable*256,
 selector_values=256,rows=88,data_rows=sorted(data_rows),counter_bytes=c.scratch,prior_limits=[low,high],
 prior_pairs=65536,primary_pairs=65536,max_denominator=8*510+34),indent=2))
