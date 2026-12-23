"""Loads one Overture Maps layer for a bounding box from the public bucket (no account needed).
usage: fetch.py <theme> <type> <west,south,east,north>      writes <type>.parquet into the current folder
themes/types used by realcity.py: buildings building|building_part, transportation segment, base land_use|water|land"""
import sys,time,json,urllib.request,re,pyarrow.parquet as pq,pyarrow as pa,pyarrow.compute as pc,pyarrow.fs as fs
from concurrent.futures import ThreadPoolExecutor
th,ty=sys.argv[1:3]; bb=[float(v) for v in sys.argv[3].split(',')]; R='release/2026-12-16.0'
f=fs.S3FileSystem(anonymous=True,region='us-west-2',connect_timeout=20,request_timeout=60)
P=f'overturemaps-us-west-2/{R}/theme={th}/type={ty}/'; fl=[i.path for i in f.get_file_info(fs.FileSelector(P)) if i.path.endswith('.parquet')]; print(len(fl),'files',flush=True); t=time.time()
def scan(p):
    m=pq.ParquetFile(p,filesystem=f); o=[]
    names=[m.metadata.row_group(0).column(c).path_in_schema for c in range(m.metadata.num_columns)] if m.metadata.num_row_groups else []
    ix={k:names.index('bbox.'+k) for k in('xmin','xmax','ymin','ymax')}
    for r in range(m.metadata.num_row_groups):
        g=m.metadata.row_group(r); s={k:g.column(i).statistics for k,i in ix.items()}
        if s['xmin'].min<=bb[2] and s['xmax'].max>=bb[0] and s['ymin'].min<=bb[3] and s['ymax'].max>=bb[1]: o.append(r)
    return p,o
with ThreadPoolExecutor(24) as ex: H=[(p,o) for p,o in ex.map(scan,fl) if o]
print(H and [(p[-40:],o) for p,o in H],round(time.time()-t),flush=True); T=[]
for p,o in H:
    q=pq.ParquetFile(p,filesystem=f)
    for r in o:
        a=q.read_row_group(r); b=a['bbox'].combine_chunks(); k=pc.and_(pc.and_(pc.less_equal(b.field('xmin'),bb[2]),pc.greater_equal(b.field('xmax'),bb[0])),pc.and_(pc.less_equal(b.field('ymin'),bb[3]),pc.greater_equal(b.field('ymax'),bb[1]))); a=a.filter(k); 
        if a.num_rows: T.append(a)
T=pa.concat_tables(T,promote_options='default'); pq.write_table(T,f'{ty}.parquet'); print(ty,T.num_rows,T.schema.names,round(time.time()-t))
