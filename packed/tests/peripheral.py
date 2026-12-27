"""Differential Xtensa I/O replay on two trusted native Blood ELF/map pairs.

Only GNU objdump, the project decoder and local scripted register values are used.
No ELF instruction is executed by the host. No calls to a physical peripheral.
"""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import tempfile

sys.dont_write_bytecode = True
M=0xffffffff
GPIO=0x60004000
INPUT=GPIO+0x3c
SPI=0x60024000
CLK=0x600c0018
RST=CLK+8
USB=0x60038004
TIMER=0x60023000
RTC=0x60008000
FB=0x3fcac000
STACK=0x3fcd0000
def signed(v):return (v^0x80000000)-0x80000000

def operand(s):
    if s.startswith('a'): return int(s[1:])
    if s.startswith('.L'): return int(s[2:],16)
    return int(s,0)&M

class Program:
    def __init__(self, elf, symbols):
        data=elf.read_bytes()
        self.sha=hashlib.sha256(data).hexdigest()
        self.map_sha=hashlib.sha256(symbols.read_bytes()).hexdigest()
        self.names={k:int(a)-I for k,a in (s.split() for s in symbols.read_text().splitlines())}
        self.bypos={v:k for k,v in self.names.items()}
        ph=struct.unpack_from('<I',data,28)[0]
        parts={}
        for n in range(2):
            kind,start,addr,phys,size,mem,flags,align=struct.unpack_from('<8I',data,ph+n*32)
            ensure(kind==1 and addr==phys and mem==size, 'load layout')
            parts[addr]=data[start:start+size]
        self.code=parts[I]
        self.ram=parts[0x3fc98000]
        with tempfile.TemporaryDirectory() as w:
            p=Path(w)
            (p/'candidate.elf').write_bytes(data)
            ops=decode(p,os.environ.get('XTENSA_PREFIX','xtensa-esp32s3-elf-')+'objdump',
                       self.code,list(self.names.values()),{})
        self.ops={}
        for pc,(size,k,args) in ops.items():
            a=[operand(v) for v in args.split(', ') if v]+[0]*4
            self.ops[pc]=(pc+size,k.removesuffix('.n'),*a[:4])

class CPU:
    def __init__(self, p, inputs, delay):
        self.p=p
        self.regs={INPUT:1}
        self.stream={}
        for addr,value in inputs.items():
            if isinstance(value,(tuple,list)): self.stream[addr]=collections.deque(value)
            else:self.regs[addr]=value
        self.trace=hashlib.sha256()
        self.counts=collections.Counter()
        self.timer=delay
        self.sar=0
        self.budget=2000000
        self.mem={}
        self.writes=[]
        self.delays=[]
        self.calls=set()
    def event(self,kind,addr,value):
        self.counts[kind]+=1
        if kind=='W':self.writes.append((addr,value))
        if kind=='D':self.delays.append(value)
        self.trace.update(struct.pack('<cII',kind.encode(),addr,value))
    def load(self,address,n):
        ensure(address%n==0, f'unaligned read {address:x}')
        if address>=0x60000000:
            ensure(n==4 and address<0x600d0000,'unexpected register read')
            seq=self.stream.get(address)
            ensure(seq is None or seq,f'read past scripted input {address:x}')
            value=seq.popleft() if seq else self.regs.get(address,0)
            self.event('R',address,value)
            return value
        if FB<=address<FB+14912:
            # A different 16-bit value per column and row, in wire order.
            off=(address-FB)//2
            word=lambda i: (0x872d*i+0x13ee)&65535
            ensure(n in (2,4) and address+n<=FB+14912,'tile read bounds')
            return word(off) | (word(off+1)<<16 if n==4 else 0)
        if 0x3fc98000<=address and address+n<=0x3fc98000+len(self.p.ram):
            off=address-0x3fc98000
            return int.from_bytes(self.p.ram[off:off+n],'little')
        ensure(address in self.mem,f'unknown read {address:x}')
        return self.mem[address]
    def store(self,address,v,n):
        ensure(address%n==0, f'unaligned write {address:x}')
        if address>=0x60000000:
            ensure(n==4 and address<0x600d0000,'unexpected register write')
            self.event('W',address,v)
            if address==RTC+0x4c:
                self.regs[RTC+0x44]=self.regs.get(RTC+0x44,0) & ~v
            self.regs[address]=0 if address==SPI else v
            return
        ensure(STACK-8192<=address<STACK, f'unknown write {address:x}')
        self.mem[address]=v
    def run(self,pc,args,sp=STACK,depth=0):
        ensure(depth<31,'unexpected call depth')
        self.calls.add(self.p.bypos[pc])
        if self.timer and self.p.bypos.get(pc)=='delay_us':
            self.event('D',0,args[0])
            return [0]*6
        r=[0xbad0000+i for i in range(16)]
        r[1]=sp
        r[2:2+len(args)]=args
        fence=False
        while True:
            self.budget-=1
            if self.budget<0:raise ValueError(f'Execution budget at {I+pc:x}')
            pc,k,d,x,y,z=self.p.ops[pc]
            if k=='entry':
                r[1]-=x
                continue
            if k=='retw':return r[2:8]
            if k=='memw':
                fence=True
                continue
            if k=='call8':
                fence=False
                values=self.run(d,r[10:16],r[1],depth+1)
                r[8:10]=[0xbad0008,0xbad0009]
                r[10:16]=values
                continue
            if k=='j':pc=d;continue
            if k[0]=='b':
                l=r[d]
                if k in ('beqz','bnez','bgez','bltz'):
                    cond={'beqz':l==0,'bnez':l!=0,'bgez':signed(l)>=0,'bltz':signed(l)<0}[k]
                    if cond:pc=x
                    continue
                h=x if k.endswith('i') else r[x]
                cmp=k.removesuffix('i')
                if cmp=='beq':cond=l==h
                elif cmp=='bne':cond=l!=h
                elif cmp=='bge':cond=signed(l)>=signed(h)
                elif cmp=='blt':cond=signed(l)<signed(h)
                elif cmp=='bgeu':cond=l>=h
                elif cmp=='bltu':cond=l<h
                elif cmp=='bbc':cond=not(l&(1<<h))
                elif cmp=='bbs':cond=bool(l&(1<<h))
                elif cmp=='bany':cond=bool(l&h)
                elif cmp=='bnone':cond=not(l&h)
                else:raise ValueError(k)
                if cond:pc=y
                continue
            if k=='l32r':
                ensure(x%4==0 and x<min(self.p.bypos),'invalid literal')
                r[d]=struct.unpack_from('<I',self.p.code,x)[0]
                continue
            if k in ('l32i','l16ui','l8ui','s32i','s16i','s8i'):
                addr=(r[x]+y)&M
                if addr>=0x60000000:ensure(fence,f'No barrier at {I+pc:x}')
                fence=False
                n=4 if '32' in k else 2 if '16' in k else 1
                if k[0]=='l':r[d]=self.load(addr,n)
                else:self.store(addr,r[d]&((1<<(n*8))-1),n)
                continue
            if k=='ssl' or k=='ssr':
                self.sar=r[d]&31
                continue
            if k=='movi':r[d]=x;continue
            a=r[x]
            if k=='mov':v=a
            elif k=='extui':v=(a>>y)&((1<<z)-1)
            elif k=='slli':v=a<<y
            elif k=='sll':v=a<<self.sar
            elif k=='srli':v=a>>y
            elif k=='srl':v=a>>self.sar
            elif k=='addi':v=a+y
            elif k=='addmi':v=a+y
            elif k=='add':v=a+r[y]
            elif k=='sub':v=a-r[y]
            elif k.startswith('addx'):v=a*int(k[4])+r[y]
            elif k.startswith('subx'):v=a*int(k[4])-r[y]
            elif k=='mull':v=a*r[y]
            elif k=='or':v=a|r[y]
            elif k=='xor':v=a^r[y]
            elif k=='and':v=a&r[y]
            elif k=='minu':v=min(a,r[y])
            elif k=='maxu':v=max(a,r[y])
            elif k=='quou':v=a//r[y]
            elif k=='remu':v=a%r[y]
            elif k=='movnez':v=a if r[y] else r[d]
            elif k=='moveqz':v=r[d] if r[y] else a
            else:raise ValueError(f'Unexpected {k} at {I+pc:x}')
            r[d]=v&M


VALID=TIMER+4
TLO=TIMER+0x44
THI=TIMER+0x40
IRQ=0x600c2000
READY=1<<29
LOW=GPIO+0x24
RELEASE=GPIO+0x28
SDA=0x8000
SCL=0x4000
BOTH=SDA|SCL


class Bus:
    """Construct samples AND expected open-drain operations from byte transactions."""
    def __init__(self):
        self.samples=[]
        self.ops=[]

    def clock(self, stretch=0):
        self.ops.append((RELEASE,SCL))
        self.samples.extend([0]*stretch)
        if stretch>=250:
            return False
        self.samples.append(SCL)
        return True

    def bit(self, sent, observed, stretch=0):
        self.ops.append((RELEASE if sent else LOW,SDA))
        if not self.clock(stretch):
            return False
        self.samples.append(SCL|(SDA if observed else 0))
        if sent==2:
            if not observed:
                return False
            self.ops.append((LOW,SDA))
        self.ops.append((LOW,SCL))
        return True

    def send(self, value, ack=True, conflict=False):
        for shift in range(7,-1,-1):
            bit=(value>>shift)&1
            if bit and conflict:
                self.bit(1,0)
                return False
            self.bit(bit,bit)
        self.bit(1,int(not ack))
        return ack

    def transfer(self, addr, reg, value, write=False, fault='', stretch=0):
        if not self.bit(2,fault!='busy',250 if fault=='start timeout' else stretch):
            self.ops.append((RELEASE,BOTH))
            return
        if self.send(2*addr,fault!='address nack',fault=='conflict') and self.send(reg,fault!='register nack'):
            if write:
                self.send(value,fault!='data nack')
            elif self.bit(2,fault!='restart busy') and self.send(2*addr+1,fault!='read nack'):
                for shift in range(7,-1,-1):
                    if not self.bit(1,(value>>shift)&1,250 if fault=='data timeout' and shift==3 else 0):
                        break
                else:
                    self.bit(1,fault!='last bit low')
        self.ops.extend(((LOW,SCL),(LOW,SDA)))
        high=self.clock(250 if fault=='stop timeout' else 0)
        self.ops.append((RELEASE,SDA))
        if high:
            self.samples.append(SCL if fault=='stuck data' else BOTH)


def cases():
    for pin in (0,1,8,9,M,0xa5a5):
        buttons=((pin>>3)&1)|((1-(pin&1))<<1)
        yield 'buttons','buttons',(),{INPUT:pin},buttons
        for usb in (0,4):
            yield 'wake inputs','release__rtc_inputs',(),{INPUT:pin,USB:usb},buttons|usb
    for us in (0,1,5,128,256,120000):
        start=M-31
        times=[start]
        if us: times.append((start+16*us-1)&M)
        times.append((start+16*us)&M)
        yield 'delay wrap','delay_us',(us,),{VALID:[READY]*len(times),TLO:times},None
    yield 'delay stalled','delay_us',(1,),{VALID:[READY]*273,TLO:0},None
    for retries in (0,1,255,256):
        mask=0x7fffffff
        reads=[0]*retries
        if retries<256:reads.append(READY)
        yield 'timer latch','timer_low',(mask,M),{VALID:reads,TLO:0x8000001c},28 if retries<256 else M
    yield 'timer split','now_us',(),{VALID:[0,READY],TLO:[M,16,16],THI:[0xff,0x100]},(1,16)
    yield 'timer stable','now_us',(),{VALID:[READY],TLO:[0xa8,0xa8],THI:0x1f},(0xf000000a,1)
    for delta in (0,3583,3584,4096,4864,4865):
        ok=int(3584<=delta<=4864)
        lo=[0x7ffffff0,0x7ffffff0+delta]+([] if ok else [0,0])
        yield 'startup ticks','release__cold_start',(),{VALID:[READY]*len(lo),TLO:lo},ok
    # Nonzero, enabled watchdog, peripheral reset and unrelated fields.
    yield 'startup preserve','release__cold_start',(),{
        VALID:[READY]*2,TLO:[1,4097],RTC+0xb4:0x2234,RTC+0x98:0x81001234,
        0x6001f048:0x81004567,0x60020048:0xc0004789,CLK:0x313,RST:0x20004123,
        CLK+4:0x122,RST+4:0x411},1
    yield 'startup retry','release__cold_start',(),{VALID:[0]*256+[READY]*2,TLO:[8,4104]},1
    yield 'startup timeout','release__cold_start',(),{},0
    for slot in (0,22,98):
        yield 'startup IRQ','release__cold_start',(),{IRQ+4*slot:[0]},0
    for addr,bad in ((RTC+0x98,0x1000),(RTC+0x98,1<<31),(0x6001f048,0x4000),
                     (0x60020048,1<<31),(RTC+0xb4,0),(CLK,0),(RST,0x20000000),
                     (CLK+4,0),(RST+4,0x400)):
        yield 'startup guard','release__cold_start',(),{addr:[0,0,bad] if addr==CLK+4 else [0,bad]},0
    yield 'GPIO setup','release__setup_io',(),{},None
    yield 'panel init','panel_init',(),{},None
    yield 'panel gated','panel_init',(),{CLK:[0,0]},None
    yield 'panel on','panel_show',(),{},None
    yield 'panel off','panel_hide',(),{},None
    for dims in ((0,0,466,16),(2,15,2,2),(182,336,102,16),(88,64,74,16),(338,64,32,16),
                 (0,464,466,2),(464,465,2,1)):
        yield 'SPI window','panel_band',(FB,7456,*dims),{CLK:64},1
    for dims in ((0,0,0,1),(0,0,1,2),(1,1,10,3),(466,0,2,1),(0,466,2,1),(0,0,10,17),
                 (0,0,M,5),(0,0,2,0),(0,0,2,M),(462,0,6,1)):
        yield 'window guard','panel_band',(FB,7456,*dims),{CLK:64},0
    yield 'window guard','panel_band',(FB,7455,0,0,2,1),{CLK:64},0
    yield 'GPIO window','panel_band',(FB,7456,2,15,4,2),{},1
    yield 'SPI timeout','panel_band',(FB,7456,0,0,2,1),{CLK:64,SPI:[0x800000]*4096},1
    yield 'SPI partial','panel_band',(FB,7456,0,0,34,1),{CLK:64,SPI:[0,0,0]+[0x1000000]*4096},1

    for error in ('busy','start timeout','conflict','address nack','register nack','restart busy',
                  'read nack','data timeout','last bit low','stop timeout','stuck data','data nack'):
        bus=Bus()
        write=error=='data nack'
        bus.transfer(0x34,0x18,0x57,write=write,fault=error)
        yield 'I2C fault','battery__transaction',(0x34,0x18,0x57 if write else M),bus,M
    for stretch in (0,1,249):
        bus=Bus()
        bus.transfer(0x34,0x18,0xa5,stretch=stretch)
        yield 'I2C read','battery__transaction',(0x34,0x18,M),bus,0xa5
    for status,expected in ((0,0),(8,1),(40,0),(32,0),(0xdf,1),(0xff,0),(None,0)):
        bus=Bus()
        bus.transfer(0x34,0,status or 0,fault='address nack' if status is None else '')
        yield 'power source','battery_only',(),bus,expected
    for values,expected in (((8,8,0),0),((40,8,99),99),((8,8,100),100),((8,8,101),M),((8,8,255),M),
                            ((0,),M),((8,0),M),((None,),M),((8,None),M),((8,8,None),M)):
        bus=Bus()
        for reg,value in zip((0,0x18,0xa4),values):
            bus.transfer(0x34,reg,value or 0,fault='address nack' if value is None else '')
        yield 'battery gauge','battery_percent',(),bus,expected
    for present in (False,True):
        bus=Bus()
        bus.ops.append((RELEASE,BOTH))
        fail='' if present else 'address nack'
        bus.transfer(0x6b,0,5,fault=fail)
        if present:
            for reg,first,want in ((8,0x77,0x74),(2,0x80,0x82)):
                bus.transfer(0x6b,reg,first)
                bus.transfer(0x6b,reg,want,write=True)
        bus.transfer(0x40,1,7,fault=fail)
        if present:
            for reg in range(0x47,0x4d):bus.transfer(0x40,reg,255,write=True)
            bus.transfer(0x40,1,127,write=True)
            bus.transfer(0x40,6,7,write=True)
        yield 'sensor setup','battery_init',(),bus,None

    for gap in (7,8,28,40,41):
        start=0xfffffffc
        times=(start,start+gap)
        data={RTC+0x14:[x>>32 for x in times],RTC+0x10:[x&M for x in times]}
        ok=8<=gap<=40
        if ok:data.update({RTC+0x44:[0,1],RTC+0x130:8})
        yield 'RTC range','release__rtc_light',(),data,8 if ok else 64
    for addr,flag in ((RTC,0x1540),(RTC+0x74,0xca000000),(RTC+0x90,8),(RTC+0x88,0x40000),
                      (RTC+0x84,1<<30),(GPIO+0x74,0x400),(GPIO+0x80,0x400),(RTC+0x18,1<<31),
                      (RTC+0x40,0x403),(USB,4),(INPUT,0),(INPUT,9)):
        event={USB:4,INPUT:2 if not flag else 1}.get(addr,0)
        yield 'RTC guard','release__rtc_light',(),{addr:flag},64|event
    for flag,cause,expected in ((2,0,32),(1,0,64),(1,4,16),(1,8,8),(1,12,24),(0,0,128)):
        yield 'RTC response','release__rtc_light',(),{RTC+0x10:[5,32],RTC+0x44:[0,flag] if flag else 0,RTC+0x130:cause},expected
    yield 'RTC preserve','release__rtc_light',(),{
        RTC:0x200,RTC+4:0xdeadbeef,RTC+8:0x1234,RTC+0x74:0x4000,RTC+0x84:0x50,
        RTC+0x7c:0x200000,RTC+0x88:0x100000,RTC+0x90:0x10,RTC+0x1c:0x20,
        RTC+0x3c:0x29,RTC+0x68:0x808,GPIO+0x74:0x32,GPIO+0x80:0x41,
        RTC+0x10:[5,32],RTC+0x44:[0,1],RTC+0x130:8},8
    yield 'RTC overflow','release__rtc_light',(),{RTC+0x14:65535,RTC+0x10:[M-31,M-3]},64
    yield 'RTC pending','release__rtc_light',(),{RTC+0x10:[5,32],RTC+0x44:[0x400]},64
    yield 'RTC late input','release__rtc_light',(),{RTC+0x10:[5,32],INPUT:[1,0,0]},66
    yield 'RTC late input','release__rtc_light',(),{RTC+0x10:[5,32],USB:[0,4,4]},68
    yield 'RTC bad readback','release__rtc_light',(),{RTC+0x90:[0,0]},64


def panel(group,args,cpu):
    writes=cpu.writes
    if group=='window guard':
        ensure(not cpu.counts,'invalid band performed I/O')
        return
    if group.startswith('panel '):
        if group in ('panel init','panel gated'):
            ensure(cpu.delays==[10000,200000,200000,120000],'panel reset waits')
            ensure(((SPI+0xe8,7) in writes)==(group=='panel init'),'SPI gate')
        return
    _,_,x,y,width,height=args
    words=[(0x872d*((row%16)*466+col)+0x13ee)&65535
           for row in range(y,y+height) for col in range(x,x+width)]
    fifo=[v for a,v in writes if SPI+0x98<=a<SPI+0xd8]
    if group=='SPI window':
        wanted=[lo|(hi<<16) for lo,hi in zip(words[::2],words[1::2])]
        ensure(fifo==wanted,'SPI pixel order')
        bursts=[v for a,v in writes if a==SPI+0x1c]
        ensure(bursts==[min(16,len(wanted)-i)*32-1 for i in range(0,len(wanted),16)],
               'SPI burst lengths')
    else:
        if group in ('SPI timeout','SPI partial'):
            ensure((RST,64) in writes,'missing SPI reset')
            writes=writes[writes.index((RST,64))+1:]
        else:
            ensure(not fifo,'unexpected FIFO write')
        # A transfer retry must issue the entire address window and all pixels.
        wire=[]
        for reg,start,stop in ((0x2a,x+6,x+width+5),(0x2b,y,y+height-1)):
            wire.extend([2,0,reg,0,start>>8,start&255,stop>>8,stop&255])
        wire.extend([2,0,0x2c,0,0x32,0,0x3c,0])
        bits=[(b>>j)&1 for b in wire for j in range(7,-1,-1)]
        nibbles=[(v>>shift)&15 for v in words for shift in (4,0,12,8)]
        data=0
        samples=[]
        for addr,value in writes:
            if addr==GPIO+8:data|=value
            if addr==GPIO+12:data&=~value
            if (addr,value)==(GPIO+20,64):
                ensure(data&0x1000==0,'clock with CS inactive')
                samples.append((data>>4)&15)
        ensure(samples==bits+nibbles,'incorrect GPIO transaction')
    if group.startswith('SPI '):
        for pin in (4,5,6,7,38):
            ensure(cpu.regs[0x60004554+4*pin]==0x500,'SPI left connected')


def check(program,group,name,args,source,want):
    bus=source if isinstance(source,Bus) else None
    inputs={INPUT:bus.samples} if bus else source
    cpu=CPU(program,inputs,name!='delay_us')
    raw=cpu.run(program.names[name],args)
    value=None if want is None else tuple(raw[:2]) if isinstance(want,tuple) else raw[0]
    ensure(value==want,f'return {value} expected {want}')
    ensure(not any(cpu.stream.values()),'unused scripted reads')
    if bus:
        ensure([w for w in cpu.writes if w[0] in (LOW,RELEASE)]==bus.ops,'I2C line sequence')
        ensure(all(x in (1,5) for x in cpu.delays),'unexpected I2C wait')
    if name=='release__cold_start':
        if group!='startup IRQ':
            expected=[(IRQ+4*i,16) for i in range(99) if i not in (15,23,33,34,46)]
            ensure(cpu.writes[:94]==expected,'interrupt routing')
        if want:
            for protect in (RTC+0xb8,RTC+0xb0,0x6001f064,0x60020064):
                ensure([v for a,v in cpu.writes if a==protect]==
                       [0x8f1d312a if protect==RTC+0xb8 else 0x50d83aa1,0],'watchdog key or lock')
            ensure(cpu.delays==[256],'SYSTIMER test delay')
            ensure(cpu.regs[CLK+4]&0x400 and not (cpu.regs.get(RST+4,0)&0x400),'clock safeguard')
            if group=='startup preserve':
                expected={RTC+0xb4:0x80002234,RTC+0x98:0x01000234,
                          0x6001f048:0x01000567,0x60020048:0x40000789,
                          CLK:0x2000a313,RST:0x4123,CLK+4:0x522,RST+4:0x11}
                for addr,want_reg in expected.items():
                    ensure(cpu.regs[addr]==want_reg,f'startup clobber at {addr:x}')
    if name.startswith('panel_'):
        panel(group,args,cpu)
    if group=='RTC guard':
        ensure(not cpu.writes,'guard permitted register writes')
    elif name=='release__rtc_light':
        alarm=[v for a,v in cpu.writes if a==RTC+8 and v&65536]
        request=any(a==RTC+0x18 and v>>31 for a,v in cpu.writes)
        should_request=group in ('RTC response','RTC preserve') or (group=='RTC range' and want==8)
        ensure(request==should_request,'sleep eligibility')
        if request:
            hi=inputs.get(RTC+0x14,[0,0])[1]
            target=(hi<<32)+inputs[RTC+0x10][1]+81920
            ensure(alarm==[(target>>32)|65536] and (RTC+4,target&M) in cpu.writes,
                   'RTC alarm interval')
        ensure(cpu.regs[RTC+8]&65536==0,'RTC alarm left armed')
        for a in (RTC,RTC+4,RTC+8,RTC+0x74,RTC+0x84,RTC+0x7c,RTC+0x88,
                  RTC+0x90,RTC+0x1c,RTC+0x3c,RTC+0x68,GPIO+0x74,GPIO+0x80):
            old=inputs.get(a,0)
            initial=old[0] if isinstance(old,list) else old
            ensure(cpu.regs[a]==initial,f'unrestored register {a:x}')
    return dict(result=value,events=dict(cpu.counts),sha256=cpu.trace.hexdigest()), cpu.calls


def main():
    global I,decode,ensure
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checks',type=Path,required=True)
    for key in ('original','original_map','candidate','candidate_map'):
        parser.add_argument(key,type=Path)
    opt=parser.parse_args()
    sys.path.insert(0,str(opt.checks.resolve()))
    from gnu import decode
    from validate import I,ensure
    programs=[Program(opt.original,opt.original_map),Program(opt.candidate,opt.candidate_map)]
    traces=hashlib.sha256()
    totals=collections.Counter()
    groups=collections.Counter()
    calls=[set(),set()]
    for index,case in enumerate(cases(),1):
        group,name,args,_,want=case
        results=[]
        for i,program in enumerate(programs):
            try:
                trace,called=check(program,*case)
            except Exception as e:
                raise ValueError(f'case {index} {group} {name} {args} image {i}: {e}') from e
            results.append(trace)
            calls[i].update(called)
        ensure(results[0]==results[1],f'trace mismatch at {index} {group} {results}')
        row=[index,group,name,args,results[0]]
        traces.update((json.dumps(row,sort_keys=True)+'\n').encode())
        totals.update(results[0]['events'])
        groups[group]+=1
    out=dict(status='passed',cases=sum(groups.values()),groups=dict(groups),
             register_reads=totals['R'],register_writes=totals['W'],simulated_delays=totals['D'],
             traces_sha256=traces.hexdigest(),model_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             inputs=[dict(elf_sha256=p.sha,map_sha256=p.map_sha,called=sorted(c))
                     for p,c in zip(programs,calls)],
             scope='Scripted Xtensa register model. Delay calls logged except direct delay tests. '
                   'No board, full boot, ROM, cache, wall timing, physical bus or power validation.')
    print(json.dumps(out,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
