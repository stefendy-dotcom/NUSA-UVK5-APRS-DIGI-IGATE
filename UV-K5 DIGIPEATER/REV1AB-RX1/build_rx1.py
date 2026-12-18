#!/usr/bin/env python3
"""NUSA UV-K5 V1 DIGI REV1AB-RX1. Binary-specific, reproducible build.
Usage: python3 build_rx1.py <directory of two official packed REV1AB DIGI images> <output>
Standard library only. Does not connect to hardware.
"""
from pathlib import Path
from itertools import cycle
import binascii, hashlib, json, struct, sys
from struct import pack, unpack_from

KEY=bytes.fromhex('4722c0525d574894b16060db6fe34c7cd84ad68b30ec25e04cd9007fbfe35405e93a976bb06e0cfbb11ae2c9c15647e9baf142b6675f0f96f7c93c841b26e14e3b6f66e6a06ab0bfc6a5703aba189e271a535b71b1941e18f2d6810222fd5a2891dbba5d64c6fe86839c501c730311d6af30f42c77b27dbb3f29285722d6928b')
# DP32 UV-K5 uses identical XOR transport and XMODEM check to upstream fw-pack.py.
RAM=0x20000000
MAX_BODY=160   # AX.25 bytes including addresses, control, PID, data, excluding FCS
RX_MAX=MAX_BODY+2
SCRATCH=RX_MAX+1   # 7 uncommitted ones/zero bits of HDLC closing flag
TX_MAX=RX_MAX+7
RESERVE=176
specs={
 'NORMAL':dict(
    sha='0b0611bb6bdbd5f07f12e5b51c4ad438b190e526edc790e717ecef97a9196afe',
    oldtag=b'NUSA APRS1AB',tag=b'NUSA 1ABRX1N',rawlen=61408,
    stack=0x44,enter=0x6d9c,leave=0x8112,oldoff=0x49,
    rxrefs=[(0x6e04,0),(0x705a,1),(0x70ce,6),(0x7124,7),(0x7156,3),(0x749a,4),
            (0x7516,2),(0x756e,3),(0x7588,4),(0x760e,3),(0x7764,1),(0x797a,7),(0x7a28,0)],
    own=(0x7510,0x488d,0x7554),clear=(0x6e00,0x7a24),cmp=0x70be,
    limits=[(0x7044,0x7046),(0x7a34,0x7a36)],
    bss=(0x7fc,0x11c0),tx=(0x982,0x7750,0x7ac0,0x7754,0x7758)),
 'STANDALONE':dict(
    sha='7cec5d4422556113032eb34e1f86d338b0b0a5ccb6e31bf53ef74ebfa887879a',
    oldtag=b'NUSA DGST1AB',tag=b'NUSA 1ABRX1S',rawlen=53676,
    stack=0xcc,enter=0x90ce,leave=None,oldoff=0x16,
    rxrefs=[(0x9ee0,0),(0x9f42,0),(0x9ff6,6),(0xa050,6),(0xa07e,3),(0xa3ba,7),
            (0xa432,2),(0xa48a,3),(0xa4a4,4),(0xa52e,6),(0xa660,1),(0xa798,4),(0xa848,0)],
    own=(0xa42c,0x48aa,0xa470),clear=(0x9ede,0xa844),cmp=0x9fea,
    limits=[(0x9f2c,0x9f2e),(0xa854,0xa858)],
    bss=(0x8a8,0xd18),tx=(0xc76,0xa6f0,0xaaac,0xa6f4,0xa6f8))}
def require(c,why):
    if not c: raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def trans(b):return bytes(x^y for x,y in zip(b,cycle(KEY)))
def unpack(b):
    require(len(b)>8208 and binascii.crc_hqx(b[:-2],0)==int.from_bytes(b[-2:],'little'),'packed CRC mismatch')
    data=trans(b[:-2])
    return data[:8192]+data[8208:],data[8192:8208]
def encode(d,t):
    require(len(t)==16,'tag length')
    b=trans(d[:8192]+t+d[8192:])
    return b+pack('<H',binascii.crc_hqx(b,0))
def filename(mode):return f'NUSA_UVK5_V1_DIGI_REV1AB_RX1_{mode}_TEST.packed.bin'
def build(mode,b):
    cfg=specs[mode]
    require(sha(b)==cfg['sha'],'Input must be the exact verified DIGI REV1AB '+mode+' binary')
    src,old=unpack(b)
    require(len(src)==cfg['rawlen'] and len(src)<=0xf000 and encode(src,old)==b,'length/codec')
    require(old==b'*'+cfg['oldtag']+b'\0'*3 and src.count(cfg['oldtag'])==2,'unexpected version')
    d=bytearray(src)
    changes=[]
    def put(at,oldv,newv,why):
        require(len(oldv)==len(newv) and d[at:at+len(oldv)]==oldv,'layout mismatch at '+hex(at))
        changes.append(dict(offset=hex(at),original=oldv.hex(),rx1=newv.hex(),purpose=why))
        d[at:at+len(oldv)]=newv
    def hw(at,before,after,n):put(at,pack('<H',before),pack('<H',after),n)
    def word(at,before,after,n):put(at,pack('<I',RAM+before),pack('<I',RAM+after),n)
    # Extend the existing task frame without changing saved registers, call alignment
    # or any offset of the old locals. Standalone is the non-returning main loop.
    stack=cfg['stack']
    buf=stack+4
    require(RESERVE%8==0 and stack+RESERVE<=508 and buf+SCRATCH<=stack+RESERVE,'stack room')
    hw(cfg['enter'],0xb080+stack//4,0xb080+(stack+RESERVE)//4,'extend local storage')
    if cfg['leave'] is not None:
        hw(cfg['leave'],0xb000+stack//4,0xb000+(stack+RESERVE)//4,'restore stack')
    # Thumb-1 ADD Rd,SP,#imm. No change to service flags, pointers or function sizes.
    for at,rd in cfg['rxrefs']:
        hw(at,0x3000+(rd<<8)+cfg['oldoff'],0xa800+(rd<<8)+buf//4,'RX frame address')
    at,oldload,add=cfg['own']
    hw(at,oldload,0xa800+buf//4,'RX base for loop rejection')
    hw(add,0x3000+cfg['oldoff']+7,0x3007,'source address = RX + 7')
    for at in cfg['clear']: hw(at,0x225f,0x2200+SCRATCH,'clear frame and flag byte')
    for mov,shift in cfg['limits']:
        hw(mov,0x22be,0x2200+SCRATCH,'raw bit bound in octets')
        hw(shift,0x0092,0x00d2,'octets x 8 for both bit paths')
    hw(cfg['cmp'],0x2b5f,0x2b00+RX_MAX,'allow 160 octets plus FCS, exclude flag byte')
    # A pending frame must survive a function return. Reserve 176 bytes at .bss end.
    # Old RX/TX regions stay reserved, unmodified. All other RAM addresses stay fixed.
    clear,base=cfg['bss']
    tx=base+4
    require(tx+TX_MAX<=base+RESERVE and base+RESERVE+0x2000<0x3ff0,'TX room')
    word(clear,base,base+RESERVE,'zero expanded BSS during init')
    oldtx,ref1,ref2,flo,fhi=cfg['tx']
    for k in (ref1,ref2):word(k,oldtx,tx,'TX data and queued RF pointer')
    word(flo,oldtx-2,tx-2,'TX FCS low indexed from len')
    word(fhi,oldtx-1,tx-1,'TX FCS high indexed from len')
    for ptr in (oldtx,oldtx-1,oldtx-2):
        require(pack('<I',RAM+ptr) not in d,'unpatched TX reference')
    for _ in range(2):put(d.index(cfg['oldtag']),cfg['oldtag'],cfg['tag'],'version string')
    tag=b'*'+cfg['tag']+b'\0'*3
    result=encode(bytes(d),tag)
    require(unpack(result)==(d,tag) and len(result)==len(b),'image integrity')
    require(src[:0xc0]==d[:0xc0] and src[-16:]==d[-16:],'vectors or initialized data changed')
    return result,dict(variant=mode,base_sha256=sha(b),output_sha256=sha(result),packed_bytes=len(result),
                        raw_bytes=len(d),crc_tail=result[-2:].hex(),rx_sp_plus=buf,tx_ram=hex(RAM+tx),
                        rx_max_body=MAX_BODY,tx_max_incl_fcs=TX_MAX,changes=changes)
def main():
    src=Path(sys.argv[1]);dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
    for mode in specs:
        b=(src/f'NUSA_UVK5_APRS_DIGI_REV1AB_{mode}.packed.bin').read_bytes()
        result,report=build(mode,b)
        (dest/filename(mode)).write_bytes(result)
        (dest/(mode+'_changes.json')).write_text(json.dumps(report,indent=2)+'\n')
        print(filename(mode),len(result),sha(result))
if __name__=='__main__':main()
