"""Independent byte-level range encoder and decoder."""

def pack(blob,pool,code,table):
 low=0;scale=1;op=prev=pos=0;words=[];hist={};trail=[0]*5
 for i,v in enumerate(blob):
  if i==pool:pos,op=0,15
  for half in range(2):
   row=72+(2*i+half)%8 if i<pool else 16*pos+op
   if i>=code:row=14+half+16*((i+27)//512%4)
   bits=sum(nib<<(4*j) for j,nib in enumerate(reversed(trail[-5:])))
   ctx=row,(bits>>(table[row]%16))%16
   prior=row,16+(bits>>(table[row]//16))%8
   assert row<88
   prev=(v>>(half*4))&15
   trail.append(prev)
   node=1
   for j in [3,2,1,0]:
    while scale < 1<<24:
     words.append(low>>24)
     low=(low&0xffffff)<<8
     scale<<=8
    stat=hist.setdefault((ctx,node),[0,0])
    ref=hist.setdefault((prior,node),[0,0])
    cut=scale//(8*sum(stat)+34)*(8*stat[0]+1+(32*ref[0]+18)//(sum(ref)+1))
    bit=(prev>>j)&1
    if bit: low+=cut; scale-=cut
    else: scale=cut
    for pair in (ref,stat):pair[bit]=min(255,pair[bit]+1)
    node=2*node+bit
   if pos==0:op=prev
   pos+=1
  if pos==6 or (pos==4 and op>=8):pos=0
  if (v==54 and i%4==0) or (v==192 and pos==2 and op==0):pos=2;op=4
  elif v==0 and pos==2 and op==0:op=3
 words.extend((low>>24,low>>16&255,low>>8&255,low&255))
 for j in range(len(words)-1,0,-1):
  words[j-1]+=words[j]>>8;words[j]&=255
 assert words[:4]==[0]*4
 return bytes(words[4:])
def unpack(b,size,pool,extent,table):
 hist=bytearray(67584);out=bytearray();history=0
 p=op=pos=prev=code=0;scale=1
 for i in range(size):
  if i==pool:pos,op=0,15
  v=0
  for half in (0,1):
   row=16*pos+op
   if i<pool:row=72+((i*2+half)&7)
   if i>=extent:row=14+half+(((i+27)>>5)&48)
   key=history>>(table[row]&15)
   primary=row*768+(key&15)*32
   prior=row*768+512+((history>>(table[row]>>4))&7)*32
   node=1
   while node<16:
    while scale<16777216:
     scale=scale<<8;code=(code<<8)+b[p];p+=1
    j=primary+node*2;k=prior+node*2
    bias=(32*hist[k]+18)//(1+hist[k]+hist[k+1])
    cut=scale//(34+8*(hist[j]+hist[j+1]))*(8*hist[j]+1+bias)
    bit=int(code>=cut)
    if bit:code-=cut;scale-=cut
    else:scale=cut
    for at in (j+bit,k+bit):hist[at]=min(255,hist[at]+1)
    node=node*2+bit
    assert 0<=code<scale<=0xffffffff
   prev=node-16;history=(history*16+prev)&0xfffff;v=(v>>4)+(prev<<4)
   if pos==0:op=prev
   pos+=1
  out.append(v)
  if pos==6 and op in (1,5) and pool+2<=i<extent:
   pc=i-2
   prior=int.from_bytes(out[-3:],'little')
   displacement=(pc+3)//4*256 if op==1 else (pc//4+1)*64
   out[-3:]=((prior-displacement)&0xffffff).to_bytes(3,'little')
  if pos==6 or (pos==4 and op>=8):pos=0
  if (v==54 and (i&3)==0) or (prev==12 and 16*pos+op==32):pos=2;op=4
  elif v==0 and pos==2 and op==0:op=3
 assert p==len(b)
 return out
