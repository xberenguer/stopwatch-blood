"""Validate exact source, data layout, ranges and division operands in the face.
Positive rendering and negative compiled-entry checks are performed separately.
"""
from pathlib import Path
import sys,hashlib,json
assert __debug__
f=Path(sys.argv[1]).read_bytes()
assert len(f)==824 and hashlib.sha256(f).hexdigest()=='aca067cf52ba6267b4f38bc6225830bfab003c3fd97545b7e7689ba19cae2f1d'
assert f==Path(sys.argv[2]).read_bytes()[32:856]
firmware=Path(sys.argv[3]).read_text().lower()
for value in (0x3fc98000,0x3fc98000+199,0x3fc98000+666,0x3fc98000+824,0x3fca0000,0x3fca0000+47259):
 assert hex(value) in firmware
p=0;spans=[];glyphs=0;reads=set()
while p<199:
 pos=int.from_bytes(f[p:p+2],'little')
 count,used,width,advance,radius=f[p+2:p+7];p+=7
 assert 10<=used<=count
 ptr=199;offset=0
 for i in range(used):
  if i==10 and count!=11:ptr=666
  if i<10:
   w,h,r=width,f[p]&63,radius
   p+=1
  else:
   w,h,r=f[p+1],f[p+2],f[p+5]
   p+=6
  assert p<=199 and min(w,h,r)>0 and offset<=65535
  offset+=(w*h+1)//2
  after=ptr+1+2*f[ptr]
  assert 199<=ptr<after<=824
  reads.update(range(ptr,after));ptr=after;glyphs+=1
 end=pos+1+7*count+offset
 assert end<=47259 and all(b<=pos or end<=a for a,b in spans)
 spans.append([pos,end])
assert len(spans)==5 and p==199 and reads==set(range(199,824))
print(json.dumps(dict(checked_input_bytes=len(f),metadata_bytes=p,point_bytes=len(reads),glyphs=glyphs,
    disjoint_output_ranges=spans,output_capacity=47259,positive_width_height_radius=True),indent=2))
