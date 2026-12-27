"""Replay the compiled display transaction dispatcher against the 8,192-byte fallback.
Only direct callees are stubbed. Compare memory traffic, arguments and call order
against both the old binary and an independent summary of the display protocol.
"""
from pathlib import Path
import sys,hashlib,json
assert __debug__
sys.path[:0]=sys.argv[1:3]
import peripheral as io
from gnu import decode
from validate import I,ensure
io.I,io.decode,io.ensure=I,decode,ensure
programs=[io.Program(Path(e),Path(m)) for e,m in zip(sys.argv[3::2],sys.argv[4::2])]
assert len(programs)==2
live=0x3fcb0100
frame=0x3fcb0120
rows=0x3fcb1000
font=0x3fca0000
tilebuf=0x3fcac000
words=[0x71a4bf35,2,4004,0x90000070,0xf042883a,7]
widths=dict(dirty_tiles=2,paint_window=5,panel_band=6,release__poll=0)
class Display(io.CPU):
 def load(self,a,n):
  if live<=a<live+24:
   assert n==4 and a%4==0
   self.events.append(('read',a))
   return words[(a-live)//4]
  return super().load(a,n)
 def store(self,a,v,n):
  if frame<=a<frame+24 or a==rows+2048:
   assert n==4 and a%4==0
   self.events.append(('write',a,v))
   return
  super().store(a,v,n)
 def run(self,pc,args,sp=io.STACK,depth=0):
  if depth==0:return super().run(pc,args,sp,depth)
  assert depth==1
  name=self.p.bypos[pc]
  self.events.append((name,*args[:widths[name]]))
  answer=[(0x78432a00+len(self.events)*7+i)&io.M for i in range(6)]
  if name=='dirty_tiles':answer[0]=self.mask
  elif name=='panel_band':answer[0]=self.response
  return answer
def expected(pct,mode,mask):
 ev=[]
 if mode==2:mask=(1<<30)-1
 elif mode==1:mask=sum(1<<i for i in range(4,25))
 else:ev.append(('dirty_tiles',frame,live))
 for i,value in enumerate(words):
  ev.extend([('read',live+4*i),('write',frame+4*i,value)])
 for tile in range(30):
  if mask>>tile&1:
   y=tile*16
   ev.extend([('write',rows+2048,tile),('paint_window',rows,tilebuf,font,frame,pct)])
   bands={0:[(182,102)],1:[(182,102),(88,74),(338,32)],2:[(0,466)]}[mode]
   for x,w in bands:ev.append(('panel_band',tilebuf,7456,x,y,w,min(16,466-y) if mode==2 else 16))
   ev.append(('release__poll',))
 return ev
digest=hashlib.sha256()
tests=sends=polls=0
for mode in range(3):
 for mask in ([0,0xffffffff,0x55555555,0xaaaaaaaa,0x1fffff0]+[1<<i for i in range(32)] if mode==0 else [0]):
  for pct in (io.M,0,1,50,99,100):
   for response in (0,1):
    exp=expected(pct,mode,mask)
    for p in programs:
     cpu=Display(p,{},False)
     cpu.events=[]
     cpu.response=response
     cpu.mask=mask
     cpu.run(p.names['release__draw'],[pct,mode])
     assert not cpu.counts and cpu.events==exp,(mode,mask,pct,response,p.sha,cpu.events[:22])
    tests+=1
    sends+=sum(row[0]=='panel_band' for row in exp)
    polls+=sum(row[0]=='release__poll' for row in exp)
    digest.update((json.dumps([pct,mode,mask,response,exp])+'\n').encode())
print(json.dumps(dict(cases=tests,panel_windows=sends,polls=polls,modes=[0,1,2],matched_elf=[p.sha for p in programs],sha256=digest.hexdigest(),scope='Draw dispatcher only. Four direct callees are instrumented stubs.'),indent=2))
