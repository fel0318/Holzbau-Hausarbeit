import json,struct,numpy as np
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bin_=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]; dt=np.dtype(CT[a['componentType']]); c=NC[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',0) or dt.itemsize*c
        r=np.ndarray((a['count'],c),dt,bin_,off,(st,dt.itemsize)).copy()
        if a.get('normalized'): r=r.astype('f')/np.iinfo(dt).max
        return r
    out=[]
    def M(nd):
        if 'matrix' in nd: return np.array(nd['matrix']).reshape(4,4).T
        m=np.eye(4); x,y,z,w=nd.get('rotation',[0,0,0,1]); 
        R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        m[:3,:3]=R*np.array(nd.get('scale',[1,1,1])); m[:3,3]=nd.get('translation',[0,0,0]); return m
    def walk(i,P):
        nd=j['nodes'][i]; W=P@M(nd)
        if 'mesh' in nd:
            for p in j['meshes'][nd['mesh']]['primitives']:
                A=p['attributes']; v=acc(A['POSITION']).astype('f8'); 
                V=v@W[:3,:3].T+W[:3,3]
                Nn=acc(A['NORMAL']).astype('f8')@np.linalg.inv(W[:3,:3]) if 'NORMAL' in A else None
                uv=acc(A['TEXCOORD_0']).astype('f8') if 'TEXCOORD_0' in A else None
                F=acc(p['indices']).reshape(-1,3).astype(int) if 'indices' in p else np.arange(len(V)).reshape(-1,3)
                out.append(dict(name=nd.get('name') or j['meshes'][nd['mesh']].get('name',''),mat=p.get('material',-1),V=V,N=Nn,uv=uv,F=F))
        for c in nd.get('children',[]): walk(c,W)
    for r in j['scenes'][j.get('scene',0)]['nodes']: walk(r,np.eye(4))
    def image(i):
        im=j['images'][i]; bv=j['bufferViews'][im['bufferView']]; o=bv.get('byteOffset',0); return bin_[o:o+bv['byteLength']]
    return j,out,image
if __name__=='__main__':
    import glob,os
    for f in sorted(glob.glob('assets/*/*.glb')):
        try: j,o,im=load(f)
        except Exception as e: print(f,'ERR',repr(e)[:80]); continue
        print('##',os.path.basename(f),sum(len(p['F']) for p in o),'tris',[i.get('mimeType') for i in j.get('images',[])].__len__(),'imgs')
        for p in o[:9]:
            m=j['materials'][p['mat']] if p['mat']>=0 else {}
            print('  ',p['name'][:22],len(p['F']),(p['V'].max(0)-p['V'].min(0)).round(2),m.get('name'),{k:(v if not isinstance(v,dict) else v.get('index')) for k,v in m.get('pbrMetallicRoughness',{}).items()},'nrm',m.get('normalTexture',{}).get('index'))
