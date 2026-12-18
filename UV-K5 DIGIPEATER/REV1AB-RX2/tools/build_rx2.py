"""Rebuild RX2 from the two exact published REV1AB-RX1 DIGI test images.
Only the WIDE policy constants and build identifiers are edited.
Usage from the kit: python3 tools/build_rx2.py base rebuilt
"""
from pathlib import Path
from itertools import cycle
from struct import pack
import binascii, hashlib, sys, json

# UV-K5 packing constants and XMODEM CRC from the RX1 builder.
KEY=bytes.fromhex('4722c0525d574894b16060db6fe34c7cd84ad68b30ec25e04cd9007fbfe35405e93a976bb06e0cfbb11ae2c9c15647e9baf142b6675f0f96f7c93c841b26e14e3b6f66e6a06ab0bfc6a5703aba189e271a535b71b1941e18f2d6810222fd5a2891dbba5d64c6fe86839c501c730311d6af30f42c77b27dbb3f29285722d6928b')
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
# Thumb-1 halfwords, except default flags in the initialized RAM image.
# Bits 0..1 = mode (0 off, 1 n-N, 2 echo). Bit 2 = WIDE1. Bit 3 = WIDE2.
# Keep the upper nibble, mode selection and all path/FCS/duplicate code intact.
inputs = {
    "NORMAL": ("4aadf39efd0445afb35c9018aa676dc2aa73e2aa6ad2f78355dcdb5520e25ae1", [
        (0x2198, "043a", "0c22", "DgPeat menu: set WIDE1 + WIDE2 mask"),
        (0x21aa, "0823", "0c23", "path settings: set both WIDE bits"),
        (0x895e, "f73b", "f33b", "empty record: 0xff - 0xf3 = 0x0c, still OFF"),
        (0x8b0a, "0821", "0c21", "load existing record: enable both aliases"),
        (0x92a6, "0823", "0c23", "serialize existing settings with both aliases"),
        (0xefd2, "08",   "0c",   "initialized flags, mode still OFF"),
    ]),
    "STANDALONE": ("342a49ffc05a3e3dca7521f8390bbff84886e61c2a340a45e7330e9c6df8f84c", [
        (0x1d22, "0823", "0c23", "serialize existing settings with both aliases"),
        (0x5840, "f73a", "f33a", "empty record: keep initial mode OFF"),
        (0x593e, "0820", "0c20", "load existing record: enable both aliases"),
        (0x6c20, "043a", "0c22", "mode handler: set WIDE1 + WIDE2 mask"),
        (0x6c32, "0823", "0c23", "path handler: set both WIDE bits"),
        (0x9790, "0923", "0d23", "standalone DIGI entry: n-N with both aliases"),
        (0xd1a2, "08",   "0c",   "initialized flags, mode still OFF"),
    ])
}
def filename(mode,rev=2):
    extra = "WIDE1_" if rev==2 else ""
    return f"NUSA_UVK5_V1_DIGI_REV1AB_RX{rev}_{extra}{mode}_TEST.packed.bin"

def image_id(mode,rev):
    return f"NUSA 1ABRX{rev}{mode[0]}".encode("ascii")

def build(mode,image):
    digest,patches=inputs[mode]
    require(sha(image)==digest, "wrong input or variant")
    data,version=unpack(image)
    old,new=image_id(mode,1),image_id(mode,2)
    require(version==b"*"+old+bytes(3) and data.count(old)==2,"unexpected RX1 identity")
    require(encode(data,version)==image,"packing mismatch")
    result=bytearray(data)
    log=[]
    def change(offset,before,after,reason):
        require(len(before)==len(after) and result[offset:offset+len(before)]==before,"layout mismatch")
        result[offset:offset+len(before)]=after
        log.append(dict(raw_offset=hex(offset),before=before.hex(),after=after.hex(),reason=reason))
    for at,a,b,reason in patches:
        change(at,bytes.fromhex(a),bytes.fromhex(b),reason)
    for _ in range(2):
        change(result.index(old),old,new,"firmware identifier")
    newversion=b"*"+new+bytes(3)
    output=encode(bytes(result),newversion)
    require(len(output)==len(image) and result[:0xc0]==data[:0xc0],"size or vector mismatch")
    require(unpack(output)==(result,newversion) and result.count(new)==2,"CRC or tag mismatch")
    return output,dict(variant=mode,source_sha256=digest,rx2_sha256=sha(output),
                       packed_bytes=len(output),identifier=new.decode(),changes=log)

if __name__=="__main__":
    src,dst=map(Path,sys.argv[1:])
    dst.mkdir(exist_ok=True,parents=True)
    for mode in inputs:
        image,report=build(mode,(src/filename(mode,1)).read_bytes())
        (dst/filename(mode)).write_bytes(image)
        (dst/(mode+"_changes.json")).write_text(json.dumps(report,indent=2)+"\n")
        print(filename(mode),len(image),sha(image))
