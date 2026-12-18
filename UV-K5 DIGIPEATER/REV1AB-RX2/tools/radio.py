"""Replay ARM DIGI RX1/RX2 after the actual firmware settings loader. Setiap tangkapan diuji terpisah."""
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC,UC_ARM_REG_R4,UC_ARM_REG_SP,UC_ARM_REG_R5
import struct,hashlib,re,sys, json
import build_rx2 as make
RAM=0x20000000
SP=RAM+0x3800
# entry, exit, FCS-ok, count, FIFO, RX, flags, mycall, ssid, pending, TX, length-index
maps={
 'N': (0x6dfa,0x7784,0x70f6,0xe8,0x7a2,0x259,0x2,0x120,0x114,0x208,0x982,8),
 'S': (0x9ed8,0xa67a,0xa01e,0x50,0x2fd,0xb12,0xe,0x6e,0x6d,0x15e,0xc76,8)}
def crc(b):
    v=0xffff
    for x in b:
        v^=x
        for _ in range(8):
            v=(v>>1)^((v&1)*0x8408)
    return struct.pack('<H',v^0xffff)
def enc(b,n=3):
    """Tangkapan ideal HDLC untuk uji kontrol. b memuat FCS."""
    bits='01111110'*n+''.join(f'{x:08b}'[::-1] for x in b).replace('11111','111110')+'01111110'*2
    level=0
    out=bytearray((len(bits)+15)//16*2)
    for i,v in enumerate(bits):
        level^=int(v=='0')
        out[i//8]|=level<<(7-i%8)
    return bytes(out)
from settings import Settings
class Decoder(Settings):
    def __init__(self,name,rev=2,record=9,entry="load",station=b"YF9UAG",ssid_value=3):
        self.name=name
        (self.start,self.end,self.ok,self.count,self.fifo,self.rx,fl,call,ssid,self.pending,self.tx,self.li)=maps[name]
        u=self.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
        u.mem_map(0,65536)
        self.guards=[]
        m='NORMAL' if name=='N' else 'STANDALONE'
        image=(Path("fw" if rev==2 else "base")/make.filename(m,rev)).read_bytes()
        raw,tag=make.unpack(image)
        assert tag.rstrip(bytes(1))==b'*'+make.image_id(m,rev)
        assert raw.count(make.image_id(m,rev))==2
        u.mem_write(0,raw)
        oldrx=self.rx; oldtx=self.tx
        self.rx=(SP-RAM)+(0x48 if name=='N' else 0xd0)
        self.tx=0x11c4 if name=='N' else 0xd1c
        self.guards=[(self.rx-4,4),(self.rx+163,9),(self.tx-4,4),(self.tx+169,3),(oldrx,95),(oldtx,160)]
        u.mem_map(RAM,0x4000)
        self.fl,self.call,self.ssid=fl,call,ssid
        self.configure(record,entry,station,ssid_value)
        u.reg_write(UC_ARM_REG_SP,SP)
        if name=='S':
            u.reg_write(UC_ARM_REG_R4,RAM+0xafc)
            u.reg_write(UC_ARM_REG_R5,0)
        u.hook_add(UC_HOOK_CODE,self.hit,begin=self.ok,end=self.ok)
        for addr,n in self.guards:u.mem_write(RAM+addr,b'\xa7'*n)
        self.init=u.context_save()
        self.ram=bytes(u.mem_read(RAM,0x4000))
    def hit(self,u,address,size,unused):
        n=struct.unpack('<I',u.mem_read(SP+self.li,4))[0]
        self.got=bytes(u.mem_read(RAM+self.rx,n))
        assert crc(self.got[:-2])==self.got[-2:]
        self.endbit=u.reg_read(UC_ARM_REG_R5 if self.name=='N' else UC_ARM_REG_R4+3)
    def feed(self,raw):
        assert len(raw)<=480
        u=self.u
        u.context_restore(self.init)
        u.mem_write(RAM,self.ram)
        u.mem_write(RAM+self.count,struct.pack('<H',len(raw)))
        u.mem_write(RAM+self.fifo,raw)
        self.got=None
        self.endbit=None
        try:
            u.emu_start(self.start|1,self.end,count=2000000)
        except Exception:
            print('PC =',hex(u.reg_read(UC_ARM_REG_PC)))
            raise
        assert u.reg_read(UC_ARM_REG_PC)==self.end
        for addr,n in self.guards:assert bytes(u.mem_read(RAM+addr,n))==b'\xa7'*n,(addr,n)
        send,n=bytes(u.mem_read(RAM+self.pending,2))
        out=bytes(u.mem_read(RAM+self.tx,n)) if send else None
        if out:
            assert len(out)<=169
            assert crc(out[:-2])==out[-2:]
        return self.got,out
