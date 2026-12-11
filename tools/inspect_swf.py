"""Static SWF inventory (no execution). Input local checked-out legacy tree."""
import hashlib, struct, zlib, json, sys
from pathlib import Path

def inspect(data):
    if len(data)<8: raise ValueError('header truncated')
    sig=data[:3]; version=data[3]; size=struct.unpack_from('<I',data,4)[0]
    if not 8<=size<=64*1024*1024: raise ValueError('invalid length')
    if sig==b'CWS':
        dec=zlib.decompressobj(); body=dec.decompress(data[8:],size-7)
        if not dec.eof or dec.unused_data or len(body)!=size-8: raise ValueError('invalid compressed stream')
    elif sig==b'FWS': body=data[8:]
    else: raise ValueError('unsupported SWF compression')
    if len(body)+8!=size: raise ValueError('length mismatch')
    pos=(5+4*(body[0]>>3)+7)//8+4
    tags={}; action_count=0; refs=[]
    def actions(buf):
        nonlocal action_count
        p=0
        while p<len(buf):
            op=buf[p]; p+=1
            if op==0: break
            n=0
            if op>=128:
                if p+2>len(buf): raise ValueError('short action')
                n=int.from_bytes(buf[p:p+2],'little'); p+=2
            if p+n>len(buf): raise ValueError('short action data')
            action_count+=1
            if op==0x83:
                refs.append([s.decode('latin1') for s in buf[p:p+n].split(b'\0')[:2]])
            p+=n
    def walk(buf,p=0,depth=0):
        if depth>32: raise ValueError('sprite depth')
        while p+2<=len(buf):
            h=int.from_bytes(buf[p:p+2],'little'); p+=2; code=h>>6; n=h&63
            if n==63:
                if p+4>len(buf): raise ValueError('short tag')
                n=int.from_bytes(buf[p:p+4],'little'); p+=4
            if p+n>len(buf): raise ValueError('short tag data')
            payload=buf[p:p+n]; p+=n; tags[code]=tags.get(code,0)+1
            if code==12: actions(payload)
            if code==59: actions(payload[2:])
            if code==39: walk(payload,4,depth+1)
            if code==0: break
    walk(body,pos)
    return {'version':version,'bytes':len(data),'expanded':size,'tags':tags,'direct_actions':action_count,'geturl':refs,'git_blob_sha':hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()}
if __name__=='__main__':
    root=Path(sys.argv[1]); results=[]
    for p in sorted(root.rglob('*')):
        if p.suffix.lower()=='.swf':
            try: results.append({'path':str(p.relative_to(root)),**inspect(p.read_bytes())})
            except Exception as e: results.append({'path':str(p.relative_to(root)),'error':str(e)})
    print(json.dumps(results,indent=2,ensure_ascii=False))
