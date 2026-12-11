"""Static AVM1 function inventory. No Flash runtime, no execution, no source reconstruction.
Covers DoAction, DoInitAction and nested DefineSprite; not button/clip events or AVM2.
Function bodies follow the action record (Open Flash DefineFunction / DefineFunction2 docs).
"""
import json, struct, sys, zlib, hashlib
from collections import Counter
from pathlib import Path

def action_blocks(data):
    if len(data)<9:raise ValueError('truncated SWF')
    size=struct.unpack_from('<I',data,4)[0]
    if not 9<=size<=64*1024*1024:raise ValueError('invalid size')
    if data[:3]==b'FWS':b=data[8:]
    elif data[:3]==b'CWS':
        d=zlib.decompressobj();b=d.decompress(data[8:],size-7)
        if not d.eof or d.unused_data:raise ValueError('invalid compressed stream')
    else:raise ValueError('unsupported SWF')
    if len(b)!=size-8:raise ValueError('size mismatch')
    def walk(p,end,depth):
        if depth>32:raise ValueError('sprite depth')
        while p+2<=end:
            h=struct.unpack_from('<H',b,p)[0];p+=2;kind,n=h>>6,h&63
            if n==63:
                if p+4>end:raise ValueError('truncated tag')
                n=struct.unpack_from('<I',b,p)[0];p+=4
            if p+n>end:raise ValueError('tag bounds')
            if kind in (12,59):
                start=p+(2 if kind==59 else 0)
                if start>p+n:raise ValueError('invalid action block')
                yield b[start:p+n],start+8
            elif kind==39:
                if n<4:raise ValueError('invalid sprite')
                yield from walk(p+4,p+n,depth+1)
            p+=n
            if kind==0:break
    return list(walk((5+4*(b[0]>>3)+7)//8+4,len(b),0))

def scan_actions(buf,offset=0):
    functions=[];counts=Counter()
    def u16(p,end):
        if p+2>end:raise ValueError('truncated ui16')
        return struct.unpack_from('<H',buf,p)[0]
    def cstring(p,end):
        q=buf.find(b'\0',p,end)
        if q<0:raise ValueError('unterminated string')
        return buf[p:q].decode('latin-1'),q+1
    def visit(p,end,depth):
        if depth>32:raise ValueError('function depth')
        while p<end:
            at=p;op=buf[p];p+=1
            if op==0:break
            n=0
            if op>=128:n=u16(p,end);p+=2
            stop=p+n
            if stop>end:raise ValueError('action bounds')
            counts[op]+=1
            if op in (0x9b,0x8e):
                name,q=cstring(p,stop);num=u16(q,stop);q+=2
                if op==0x8e:q+=3
                args=[]
                for _ in range(num):
                    if op==0x8e:q+=1
                    arg,q=cstring(q,stop);args.append(arg)
                if q+2!=stop:raise ValueError('function header size')
                length=u16(q,stop)
                if stop+length>end:raise ValueError('function body bounds')
                functions.append({'offset':offset+at,'name':name or '(anonymous)','args':args,'bytes':length,'depth':depth,'opcode':'DefineFunction' if op==0x9b else 'DefineFunction2'})
                visit(stop,stop+length,depth+1);p=stop+length
            else:p=stop
    visit(0,len(buf),0)
    return functions,counts

def inspect(data):
    functions=[];counts=Counter();errors=[];blocks=action_blocks(data)
    for buf,offset in blocks:
        try:f,c=scan_actions(buf,offset);functions+=f;counts.update(c)
        except ValueError as e:errors.append({'offset':offset,'error':str(e)})
    return {'git_blob_sha':hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest(),'actionBlocks':len(blocks),'actions':sum(counts.values()),'pools':counts[0x88],'functions':len(functions),'named':sum(x['name']!='(anonymous)' for x in functions),'nested':sum(x['depth']>0 for x in functions),'errors':errors,'definitions':functions}
if __name__=='__main__':
    root=Path(sys.argv[1]);print(json.dumps([{'path':str(p.relative_to(root)),**inspect(p.read_bytes())} for p in sorted(root.rglob('*')) if p.suffix.lower()=='.swf'],ensure_ascii=False,indent=2))
