"""Validasi saat reset, stack, antrian DIGI dan pembentukan bit TX tanpa perangkat RF."""
import random,struct,csv
from radio import *
def fields(b):
    a=[]
    for i in range(0,len(b)-6,7):
        part=b[i:i+7]; n=part[6]>>1&15
        cl=''.join(chr(c>>1) for c in part[:6]).rstrip()
        cl+=('-'+str(n)) if n else ''
        if i>=14 and part[6]&0x80:cl+='*'
        a.append(cl)
        if part[6]&1:break
    return a,b[i+7:]

from unicorn.arm_const import UC_ARM_REG_LR,UC_ARM_REG_R0,UC_ARM_REG_R1
def boot(m):
    d=Decoder(m)
    u=d.u
    raw=bytes(u.mem_read(0,0xf000))
    data,nb,top,task,nextpc,localsz=(0xefd0,16,0x1270,0x6d98,0x6da0,0xf4) if m=='N' else (0xd194,24,0xdc8,0x90c8,0x90d2,0x17c)
    u.mem_write(RAM,b'\x5c'*0x4000)
    stack,start=struct.unpack('<II',raw[:8])
    u.emu_start(start,0x116,count=60000)
    assert u.reg_read(UC_ARM_REG_PC)==0x116
    assert u.reg_read(UC_ARM_REG_SP)==stack==RAM+0x3ff0
    assert bytes(u.mem_read(RAM,nb))==raw[data:data+nb]
    assert bytes(u.mem_read(RAM+nb,top-nb))==bytes(top-nb)
    assert bytes(u.mem_read(RAM+top,64))==b'\x5c'*64
    u.reg_write(UC_ARM_REG_LR,0xeff1)
    u.emu_start(task|1,nextpc,count=20)
    sp=u.reg_read(UC_ARM_REG_SP)
    assert sp==stack-20-localsz and sp%8==0 and sp+localsz>sp+(d.rx+RAM-SP)+163
    if m=='N':
        u.emu_start(0x8113,0xeff0,count=4)
        assert u.reg_read(UC_ARM_REG_SP)==stack and u.reg_read(UC_ARM_REG_PC)==0xeff0
    print(m,'reset data, BSS, stack OK, first task SP',hex(sp))
def addr(call,end):
    a=call.rstrip('*').split('-')
    return bytes(ord(ch)<<1 for ch in a[0].ljust(6))+bytes([0x60|(int(a[1])<<1 if len(a)>1 else 0)|int(end)|(0x80 if call.endswith('*') else 0)])
def pkt(path=('WIDE2-2',),src='YF9UAG-4',length=160,fill=0xff):
    add=['APRS',src]+list(path)
    p=b''.join(addr(a,i+1==len(add)) for i,a in enumerate(add))+b'\x03\xf0'
    assert length>=len(p)
    p=p.ljust(length,bytes([fill]))
    return p+crc(p)
def send(d,out):
    # Start at the queued frame load. Stop before the call to the physical RF stage.
    u=d.u
    if d.name=='N':
        entry,end,delay=0x7a86,0x683e,3
    else:
        entry,end,delay=0xa892,0x4d9e,0xf
    u.mem_write(SP+8,struct.pack('<I',len(out)))
    u.mem_write(RAM+delay,bytes([15,2]))
    u.emu_start(entry|1,end,count=500000)
    assert u.reg_read(UC_ARM_REG_PC)==end
    sp=u.reg_read(UC_ARM_REG_SP)
    assert struct.unpack('<II',u.mem_read(sp+8,8))==(RAM+d.tx,len(out))
    n=struct.unpack('<H',u.mem_read(sp+0x14,2))[0]
    msg=''.join(f'{x:08b}'[::-1] for x in out).replace('11111','111110')
    expected='01111110'*45+msg+'01111110'*6
    assert n==len(expected) and n<=3840
    raw=bytes(u.mem_read(RAM+d.fifo,(n+7)//8))
    bits=''.join(f'{x:08b}' for x in raw)[:n]
    actual=''.join('1' if x==y else '0' for x,y in zip('1'+bits,bits))
    assert expected==actual and bytes(u.mem_read(RAM+d.tx,len(out)))==out
    return n
def paths(m):
    d=Decoder(m)
    own='YF9UAG-3'
    full=['A1*','A2*','A3*','A4*','A5*','WIDE2-2']
    for path,expected in [
        (['WIDE1-1'],[own+'*']),(['WIDE2-1'],[own+'*']),(['WIDE2-2'],[own+'*','WIDE2-1']),
        (['WIDE1-1','WIDE2-1'],[own+'*','WIDE2-1']),([own],[own+'*']),
        (full,full[:-1]+['WIDE2-1']),([own+'*','WIDE2-1'],None),([],None),(['NOCALL'],None)]:
        x=pkt(path)
        rec,out=d.feed(enc(x))
        assert rec==x and bool(out)==bool(expected),(m,path,out)
        if out:
            a,dat=fields(out[:-2])
            assert a[2:]==expected and fields(x[:-2])[1]==dat,(path,a)
            send(d,out)
    assert d.feed(enc(pkt(src=own)))[1] is None
    assert Decoder(m,record=8).feed(enc(pkt()))==(pkt(),None)
    assert Decoder(m,record=10).feed(enc(pkt()))==(pkt(),pkt())
    tx=d.feed(enc(pkt()))[1]
    assert len(tx)==169
    h,age,key=(0x23c,0x23e,0x242) if m=='N' else (0x172,0x174,0x178)
    digest=bytes(d.u.mem_read(RAM+h,2))
    assert digest!=b'\0\0'
    b=bytearray(d.ram)
    b[age]=5;b[key:key+2]=digest;d.ram=bytes(b)
    assert d.feed(enc(pkt()))==(pkt(),None)
    print(m,'WIDE1-1, WIDE2-1/2, full path, directed, self, OFF, echo, duplicate, TX 169 B OK')
def random_checks(m):
    d=Decoder(m);rnd=random.Random(1701)
    for i in range(300):
        L=rnd.choice([92,93,94,135,156,157,158,159,160,161,162,163,177,245,300])
        f=pkt(length=L,fill=rnd.choice([0,0xff,0x7e,0x55,0xf8,0x80,0x1f]))
        r=enc(f,8)
        lead=rnd.randrange(8)
        bits='0'*lead+''.join(f'{v:08b}' for v in r)+'0'*(8-lead)
        if i&1:bits=bits.translate(str.maketrans('01','10'))
        r=int(bits,2).to_bytes(len(bits)//8,'big')
        got,out=d.feed(r)
        if L<=160:
            assert got==f and len(out)==L+9
            send(d,out)
        else:assert (got,out)==(None,None)
    for i in range(150):
        bad=pkt(length=rnd.choice([45,160,161,210]))
        bad=bad[:-1]+bytes([bad[-1]^4])
        good=pkt(length=160,fill=0xf8)
        assert d.feed(enc(bad)+enc(good))[0]==good
        assert d.feed(enc(good)[:-12])==(None,None)
    print(m,'alignment/polarity/stuffing 300, recovery after invalid data 150, incomplete 150 OK')
