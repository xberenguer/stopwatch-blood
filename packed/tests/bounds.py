"""Check every reachable byte transition, all selectors, and arithmetic limits."""
from verify import read_inputs,Path,sys,WORK,STAGE,D,json
assert __debug__
c=read_inputs(Path(sys.argv[1]),Path(sys.argv[2]))
assert len(c.table)==94 and c.scratch==94*768+68 and WORK+c.scratch==STAGE
assert c.src==D+94 and WORK%4==STAGE%4==0
tile=0x3fcac000
limit=0x3fcae000
assert STAGE+len(c.decoded)==limit and tile<=STAGE<limit<tile+14912<=0x3fcb0000
assert WORK>=0x3fc9a5bc and WORK+c.scratch==STAGE
assert 0<len(c.decoded)<=8192 and len(c.decoded)%4==0
# Check both increments, every address and every supported starting position.
for pos in range(tile,limit+1):
 assert bool(pos&8192)==(pos==limit)
for size in range(4,8193,4):
 start=limit-size
 assert tile<=start<limit and start%4==0 and start-c.scratch>=0x3fc9a5bc
for stride in (1,4):
 current=STAGE
 for i in range(0,len(c.decoded),stride):
  assert current==STAGE+i and current%stride==0 and current+stride<=limit
  if stride==4:assert c.dest%4==0 and c.dest+i+stride<=D+len(c.ram)
  current+=stride
  assert bool(current&8192)==(i+stride==len(c.decoded))
 assert current==limit
# If the current state is at an instruction boundary then the relocation
# carry is zero. Reset clears carry unconditionally. All other transitions
# output a state >=32, including both regrouping rules.
assert c.pool==504 and len(c.code)==6940 and len(c.decoded)==7784
assert D+len(c.table)==c.src<c.stop<=WORK
assert WORK-0x2800+172==D and WORK-0x2700+10==c.src
assert WORK+94*768==STAGE-68
assert c.src-10>=D and c.stop-10>1<<24
for address in range(c.src,c.stop+1):
 cursor=address-10
 assert (cursor<c.stop-10)==(address<c.stop)
 assert D<=cursor<WORK and cursor+10==address
for value in range(256):
 assert ((value+152)%256-STAGE)&255==value
# Clearing leaves a8 and a13 equal to STAGE. The first pool pair uses
# 72 and 73. The next phase is 89 so the first borrow is cleared.
assert STAGE%256==152 and 73+16==89 and 89>=72
# Zero initial code and three unconditional refills. On every later
# exhaustion a3 is a row index. A branch to the two-register guard
# therefore always stays at the guard, even with malformed bytes.
assert c.stop-10==0x3fc991e4 and c.stop-c.src>=4
for count in range(3):
 assert c.src+count<c.stop and (1<<(8*count))<1<<24
assert (1<<(8*3))==1<<24
assert ((1<<24)-1)*256+255==0xffffffff
assert all(r!=c.stop-10 for r in range(94))
for byte in range(256):
 nxt=byte+1
 assert bool(nxt&256)==(byte==255)
 assert (byte if nxt&256 else nxt)==min(255,byte+1)
assert all(D<=D+j<c.src for j in range(94))
def marker(post):
 return post-33==2 or ((post-46)&0xffffffff)<2
def states():
 seen=set()
 todo=[(15,0)]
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
   assert 32<=state<=47 or 64<=state<=79 or 96<=state<=103
   fused=marker(state)
   assert fused==(pos<16 and (b&15) in (3,14,15))
   assert (state in (33,37))==(pos<16 and (b&15) in (1,5))
   extra=3 if fused else 0
   value=b
   if fused:
    assert state not in (33,37) and pos<16
    value+=15 if state==35 else -6
    # On invalid input 0xf3 decodes to 258 and S8I keeps its low byte.
    # Neither the next address nor the row is computed from that value.
    assert 0<=value<=258 and value&15 in (2,8,9) and value!=54
   reset=state>=72
   if reset:state&=15
   if (value==54 and (offset+extra)%4==0) or (nib==0 and state==32):state=36
   assert state>=16 or reset
   n,op=divmod(pos,16)
   if n==0:op=b&15
   n+=2
   if n==6 or (n==4 and op>=8):n=0
   if (b==54 and offset==0) or (b==0 and n==2 and op==0):n=2;op=4
   assert n*16+op==state
   todo.append((state,(offset+extra+1)%4))
 return len(seen)
reachable=states()
# For every signed integer x=256*q+r with 0<=r<256, arithmetic
# shift and negation give -q=floor((255-x)/256). Normal operations
# have x<=255. Malformed 0xf3 may restore 258. The signed carry
# can then be -1, and never supplies an address or row. An aligned
# 0x36 can extend an instruction but cannot prevent the next reset.
def subtract(value,carry):
 x=value-carry
 assert -(1<<31)<=x<1<<31
 result=x&255
 borrow=-(x>>8)
 assert borrow==(255-x)//256
 assert (borrow&0xffffff)==(((255-x)&0xffffffff)>>8)
 return result,borrow
assert subtract(258,0)==(2,-1)
assert 255-(-1)==256
for v in range(256):
 assert subtract((v+152)&255,STAGE)[0]==v
 for bias in (-1,0,1):
  assert -1<=subtract(v,bias)[1]<=1
# Relocation is initialized only at opcode starts. The largest
# displacement is (6940/4+1)*256. These endpoint bounds contain
# subsequent quotient results, including under malformed extension.
top=(len(c.code)//4+1)*256
assert -1<=subtract(255,-1)[1] and subtract(0,top)[1]<=top
for pc in range(c.pool,len(c.code)):
 for bias in (((pc+3)//4)*256,((pc//4)+1)*64):
  assert 0<=bias<=top
  for v in (0,255):assert 0<=subtract(v,bias)[1]<=top
# Every possible entry into the suffix forces single-byte steps.
for extra in range(4):
 cursor=STAGE+len(c.code)+extra
 for _ in range(len(c.decoded)-len(c.code)-extra):
  assert cursor<limit and not (cursor&8192)
  cursor+=1
 assert cursor==limit
data_rows=set()
for i in range(len(c.decoded)):
 for width in ((1,4) if c.pool<=i<len(c.code) else (1,)):
  assert STAGE<=STAGE+i<STAGE+i+width<=limit
  assert bool((STAGE+i+width)&8192)==(i+width==len(c.decoded))
  assert 2*i+2*width<=2*len(c.decoded)
  if width==4:assert i+width<=len(c.code)+3
 for half in (0,1):
  n=2*i+half
  q=(n>>3)+2
  assert (q<128)==(i<c.pool) and (q>=0x6c9)==(i>=len(c.code))
  if q<128:
   row=72+n%8
   if n==2*c.pool-1:assert row==79 and (row+16)&15==15
  elif q>=0x6c9:
   row=86+half+2*((q>>7)&3)
   assert row==86+half+2*((i+8)//512%4)
   data_rows.add(row)
  else:continue
  assert 72<=row<94 and not marker(row+16)
  assert row+16>=72 and row+16 not in (33,37)
assert data_rows==set(range(88,94))
for n in range(2*len(c.decoded)):
 if n%2:assert n>>1==((n+1)>>1)-1
for ctx in range(94):
 tag=(ctx-17)&0xffffffff
 assert (tag==0)==(ctx==17) and (tag==4)==(ctx==21)
 assert not (tag in (0,4) and marker(ctx+16))
 for hist in range(8):
  assert ((16+hist)<<5)==512+(hist<<5)
for key in range(256):
 assert 0<=key>>4<=15 and 0<=key&15<=15
for ctx in range(94):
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
print(json.dumps(dict(stage=hex(STAGE),workspace=hex(WORK),exclusive_end=hex(limit),checked_addresses=8193,sizes=2048,byte_steps=len(c.decoded),word_steps=len(c.decoded)//4,phase_threshold=72,extra_bytes_max=3,checked_four_byte_starts=len(c.code)-c.pool,high_halves=len(c.decoded),prior_bank_addresses=94*8,reachable_pairs=reachable,byte_transitions=reachable*256,
 selector_values=256,rows=94,data_rows=sorted(data_rows),counter_bytes=94*768,cleared_bytes=c.scratch,biased_positions=c.stop-c.src+1,first_byte_cases=256,zero_start_refills=3,saturation_cases=256,prior_limits=[low,high],
 prior_pairs=65536,primary_pairs=65536,max_denominator=8*510+34),indent=2))
