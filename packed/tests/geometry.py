"""Check the boundary with canonical input ELFs. Do not execute the generated samples."""
from verify import Path,sys,v,sp,tempfile,json,re
assert __debug__
app=Path(sys.argv[1])
entry,ram,code=v.image_parts(app.read_bytes())
assert len(ram)==844 and len(code)==6940
sizes=[8188,8192,8196,14912]
examples=[]
for size in sizes:
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp)
  payload=ram+bytes(size-len(code)-len(ram))
  elf=v.canonical_elf(entry,payload,code)
  a=d/'example.elf';a.write_bytes(elf)
  # The host packager must first accept the ELF. This separates stage
  # size rejection from malformed test objects. No guest is executed.
  r=sp.run(['./s3-pack',a,d/'check.bin'],capture_output=True)
  assert r.returncode==0 and v.image_parts((d/'check.bin').read_bytes())==(entry,payload,code)
  s=d/'source.blood';link=d/'link'
  r=sp.run(['./encode',a,'packed/decode.blood',s,link],capture_output=True)
  if size>8192:
   assert r.returncode==1 and not s.exists() and not link.exists()
   examples.append([size,'rejected'])
  else:
   assert r.returncode==0 and s.exists() and link.exists()
   c={k:int(n) for k,n in re.findall(r'priv const (\w+):u32 = (\d+)',s.read_text())}
   assert c['SIZE']==size and c['TEMP']+size==0x3fcae000 and c['WORK']+72248==c['TEMP']
   assert 0x3fc9a5bc<=c['WORK'] and c['TEMP']>=0x3fcac000 and c['STOP']<=0x3fc9a5bc
   examples.append([size,'accepted',hex(c['TEMP']),hex(c['WORK'])])
print(json.dumps(dict(canonical_inputs=examples,executed=0),indent=2))
