"""Run in the root of the extracted kit with Python 3 and unicorn==2.1.4."""
from qualify import *
import binascii
from collections import Counter
if not __debug__:
    raise RuntimeError("Run without -O so assertions are active")

own='YF9UAG-3*'
cases=[
 ('WIDE1-1',own),
 ('WIDE1-1,WIDE2-1',own+',WIDE2-1'),
 ('WIDE1-1,WIDE2-2',own+',WIDE2-2'),
 ('WIDE2-1',own),
 ('WIDE2-2',own+',WIDE2-1'),
 ('YB0ABC-2*,WIDE1-1','YB0ABC-2*,'+own),
 ('WIDE1-1*,WIDE2-1','WIDE1-1*,'+own),
 ('YF9UAG-3',own),
 ('WIDE1-1*',''),
 ('WIDE1-2',''),
 ('WIDE1',''),
 ('WIDE1-15',''),
 ('WIDE10-1',''),
 ('WIDE3-1',''),
 ('NOCALL,WIDE1-1',''),
 ('YF9UAG-3*,WIDE1-1',''),
 ('','')
]
def mk(path,body=b'!0233.09S/14042.61E>RX2',src='YF9UAG-4',pid=240):
    calls=['APZUAG',src]+(path.split(',') if path else [])
    p=b''.join(addr(a,i+1==len(calls)) for i,a in enumerate(calls))+bytes([3,pid])+body
    return p+crc(p)

def check(d,x,expected,raw=None,valid=True):
    rx,tx=d.feed(raw if raw is not None else enc(x))
    assert rx==(x if valid else None),(d.name,'decode',len(x),rx)
    assert tx==expected,(d.name,hex(d.flags),fields(x[:-2])[0],tx,expected)
    if tx:
        assert fields(x[:-2])[1]==fields(tx[:-2])[1]
        send(d,tx)
    return tx

def exercise_settings(m):
    # Simulate ALL possible first bytes of the saved DIGI page. The old
    # variants always select WIDE2, even with WIDE1 in the input record.
    a=Decoder(m,rev=1)
    b=Decoder(m,rev=2)
    for f in range(256):
        p=bytes([f,3])+b'YF9UAG'
        for radio in (a,b):
            radio.load(p)
        old,new=a.readflag(),b.readflag()
        assert new==old|4 and old&12==8 and old&3!=3
        if f!=255:
            assert new&3==(f&3 if f&3!=3 else 0)
            pa,pb=a.save(),b.save()
            assert pa[1:]==pb[1:]==p[1:] and pb[0]==pa[0]|4
            b.load(pb)
            assert b.readflag()==new
            a.load(pb)
            assert a.readflag()==old
        else:
            assert old==8 and new==12
        for mode in (0,1,2):
            a.mode(mode)
            b.mode(mode)
            assert a.readflag()==(old&240)|8|mode
            assert b.readflag()==(old&240)|12|mode
            a.aliases()
            b.aliases()
            assert b.readflag()==a.readflag()|4
        if m=='S':
            a.standalone()
            b.standalone()
            assert a.readflag()==(old&240)|9 and b.readflag()==(old&240)|13
    print(m,"settings: 256 first-byte values, save/reload, RX1 rollback, mode and alias handlers PASS")
    for f in [0,8,9,13,0x59,0x79,0x0a,0x0b,0xff]:
        d=Decoder(m,record=f)
        x=mk('WIDE1-1')
        expected={0:None,1:mk(own),2:x}[d.flags&3]
        check(d,x,expected)
    check(Decoder(m,station=b''),mk('WIDE1-1'),None)
    check(Decoder(m,station=b'YB1A',ssid_value=0),mk('WIDE1-1'),mk('YB1A*'))
    check(Decoder(m,station=b'YB1ABC',ssid_value=15),mk('WIDE1-1,WIDE2-1'),mk('YB1ABC-15*,WIDE2-1'))

def matrix(m,w):
    n=0
    for entry in ['load','mode','aliases','restart']+(['standalone'] if m=='S' else []):
        for rev in (1,2):
            record=8 if entry in ('mode','standalone','restart') else 9
            d=Decoder(m,rev,record,entry)
            assert d.flags==(9 if rev==1 else 13)
            for path,target in cases:
                incoming=mk(path)
                w1='WIDE1-1' in path.split(',')
                goal=target if rev==2 or not w1 else ''
                expected=mk(goal) if goal else None
                out=check(d,incoming,expected)
                actual=','.join(fields(out[:-2])[0][2:]) if out else 'SKIP'
                w.writerow([m,'RX'+str(rev),entry,hex(record),hex(d.flags),path or 'DIRECT',actual,'PASS'])
                n+=1
    print(m,n,'before/after path checks, RX, FCS, path, queue and generated TX bits PASS')

def protections(m):
    d=Decoder(m)
    x=mk('WIDE1-1,WIDE2-1')
    out=check(d,x,mk(own+',WIDE2-1'))
    check(d,out,None)
    check(d,mk('WIDE1-1',src=own[:-1]),None)
    check(d,mk('WIDE1-1',pid=0xcf),None)
    check(d,x,None,enc(x[:-1]+bytes([x[-1]^1])),False)
    check(d,x,None,enc(x)[:-12],False)
    check(d,x,mk(own+',WIDE2-1'))
    h,age,key=(0x23c,0x23e,0x242) if m=='N' else (0x172,0x174,0x178)
    digest=bytes(d.u.mem_read(RAM+h,2))
    assert digest!=bytes(2)
    b=bytearray(d.ram)
    b[age]=5
    b[key:key+2]=digest
    d.ram=bytes(b)
    check(d,x,None)
    check(d,mk('WIDE2-1'),None)
    check(d,mk('WIDE1-1',b'>Next #2'),mk(own,b'>Next #2'))
    b[age]=0
    d.ram=bytes(b)
    check(d,x,mk(own+',WIDE2-1'))
    print(m,'WIDE1 loop, self, bad PID, bad FCS, truncated, duplicate across paths, different info, expiry PASS')

def lengths(m):
    d=Decoder(m)
    old=Decoder(m,rev=1)
    counts=Counter()
    rnd=random.Random(4819)
    for path,target in cases[:5]:
        for n in range(len(mk(path,b''))-2+1,163):
            body=bytes(rnd.randrange(256) for _ in range(n-len(mk(path,b''))+2))
            x=mk(path,body)
            assert len(x)==n+2
            valid=n<=160
            y=mk(target,body) if valid else None
            raw=enc(x,32).ljust(240,b'\0')
            tx=check(d,x,y,raw,valid)
            prev=check(old,x,None if path.startswith('WIDE1-1') else y,raw,valid)
            if path.startswith('WIDE2'):assert prev==tx
            counts['over_limit' if not valid else 'WIDE1_fixed' if path.startswith('WIDE1-1') else 'WIDE2_identical']+=1
    print(m,'paired lengths',dict(counts),'PASS')
    for path,target in cases[:3]:
        for i in range(32):
            n=rnd.choice([90,92,93,159,160])
            body=bytes([rnd.choice([0,255,126,85,248,31])])*(n+2-len(mk(path,b'')))
            x=mk(path,body)
            lead=i%8
            bits='0'*lead+''.join(f'{v:08b}' for v in enc(x,8))+'0'*(8-lead)
            if i&8:bits=bits.translate(str.maketrans('01','10'))
            raw=int(bits,2).to_bytes(len(bits)//8,'big')
            check(d,x,mk(target,body),raw)
    print(m,'96 WIDE1 alignment and polarity tests PASS')

def main():
    with open('path_tests.csv','w',newline='') as dest:
        w=csv.writer(dest)
        w.writerow(['variant','firmware','configuration_block','record_in','runtime','path_in','queued_path','result'])
        for m in 'NS':
            mode='NORMAL' if m=='N' else 'STANDALONE'
            image,report=make.build(mode,(Path('base')/make.filename(mode,1)).read_bytes())
            assert image==(Path('fw')/make.filename(mode)).read_bytes()
            print(mode,report['rx2_sha256'])
            boot(m)
            exercise_settings(m)
            matrix(m,w)
            protections(m)
            lengths(m)
            paths(m)
            random_checks(m)
    print('PASS. Emulated ARM code with synthetic EEPROM records and HDLC frames. No RF transmissions.')
if __name__=='__main__':main()
