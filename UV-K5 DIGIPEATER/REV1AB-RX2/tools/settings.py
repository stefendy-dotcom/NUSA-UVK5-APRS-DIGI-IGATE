"""Run real Thumb configuration blocks. Supply a synthetic 8-byte EEPROM page,
never a preselected live alias mask. All runs stop before physical I/O.
"""
from unicorn.arm_const import (UC_ARM_REG_PC, UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_SP)
import struct

RAM=0x20000000
PAGE=RAM+0x3300
class Settings:
    def runblock(self,start,end):
        self.u.emu_start(start|1,end,count=3000)
        assert self.u.reg_read(UC_ARM_REG_PC)==end
    def readflag(self):
        return self.u.mem_read(RAM+self.fl,1)[0]
    def load(self,page):
        u=self.u
        u.mem_write(PAGE,page)
        u.reg_write(UC_ARM_REG_SP,PAGE)
        if self.name=='N':
            u.reg_write(UC_ARM_REG_R5,PAGE)
            self.runblock(0x8952,0x8966)
        else:
            self.runblock(0x5834,0x584a)
    def save(self):
        u=self.u
        u.reg_write(UC_ARM_REG_R4,PAGE+0x20)
        u.reg_write(UC_ARM_REG_R5,RAM+0x18)
        u.mem_write(PAGE+0x20,bytes([255])*8)
        self.runblock(*((0x929c,0x92c4) if self.name=='N' else (0x1d14,0x1d42)))
        return bytes(u.mem_read(PAGE+0x20,8))
    def mode(self,mode):
        n=self.name=='N'
        self.u.mem_write(RAM+(0xf0 if n else 0x1e4),struct.pack("<I",mode))
        self.runblock(*((0x2184,0x219e) if n else (0x6c0c,0x6c26)))
    def aliases(self):
        self.runblock(*((0x21a0,0x219e) if self.name=='N' else (0x6c28,0x6c26)))
    def standalone(self):
        assert self.name=='S'
        self.runblock(0x9786,0x9796)
    def configure(self,record,entry,station,ssid):
        assert len(station)<=6
        page=bytes([record,ssid])+station.ljust(6,bytes(1))
        self.load(page)
        if entry=="mode":
            self.mode(1)
        elif entry=="aliases":
            self.aliases()
        elif entry=="restart":
            self.mode(1)
            page=self.save()
            self.u.mem_write(RAM,bytes(0x4000))
            self.load(page)
        elif entry=="standalone":
            self.standalone()
        else:
            assert entry=='load'
        self.flags=self.readflag()
        self.u.mem_write(PAGE,bytes(0x38))
        if record!=255:
            assert bytes(self.u.mem_read(RAM+self.call,len(station)+1))==station+bytes(1)
            assert self.u.mem_read(RAM+self.ssid,1)[0]==ssid
