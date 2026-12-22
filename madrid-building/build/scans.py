"""Scanned materials and models from Poly Haven (CC0): download, normalise, write page textures.
usage: scans.py <cache dir> <tex out>"""
import sys,os,json,urllib.request,concurrent.futures as cf,numpy as np
from PIL import Image
C,OUT=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True); UA={'User-Agent':'building-viewer'}
get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300).read()
def D(u,p):
    if not os.path.exists(p): os.makedirs(os.path.dirname(p),exist_ok=True); b=get(u); open(p+'.tmp','wb').write(b); os.rename(p+'.tmp',p)
    return p
def J(k):
    return json.load(open(D('https://api.polyhaven.com/files/'+k,f'{C}/j/{k}.json')))
def tx(k,m,res): return D(J(k)[m][res]['jpg']['url'],f'{C}/t/{k}_{m}_{res}.jpg')
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
H=lambda c:lin(np.array([int(c[i:i+2],16)/255 for i in(1,3,5)]))
# name: source, target mean colour (None = keep; 'g' = neutral detail, mean .5 linear, tinted by the material), saturation, contrast, colour px, relief px
S=dict(
 oakh=('herringbone_parquet','#a8845f',.9,1.1,2048,1024), oak=('laminate_floor_02','#b6997a',.9,1.15,1024,1024), walnut=('walnut_veneer_02','#6d4c36',.9,1.25,1024,512), oakp=('oak_veneer_01','#b38f64',.9,1.1,1024,512), teak=('teak_veneer','#94694a',.8,1.1,1024,512),
 ashlar=('sandstone_blocks_08','#ddd0b8',.75,.95,2048,1024), limestone=('beige_wall_001','#ddd2bd',.8,1.3,1024,1024), plaster=('white_plaster_02','g',.0,.35,512,1024), concrete=('concrete_wall_007','#a9a69e',.5,1.,1024,512), floorc=('concrete_floor_02','#8f8f8d',.2,.5,1024,512),
 linen=('rough_linen','g',0,1.3,512,512), velvet=('velour_velvet','g',0,1.4,512,512), boucle=('curly_teddy_natural','g',0,1.,1024,1024), satin=('crepe_satin','g',0,1.,512,512), leather=('brown_leather','g',0,.8,512,512),
 asphalt=('asphalt_04','#58585b',.3,1.2,1024,1024), paving=('concrete_pavement','#b2aba0',.5,1.,1024,1024), slabs=('granite_tile_04','#aaa399',.5,.85,1024,1024), travertine=('marble_01','#d9ccb3',.7,1.,1024,512), rooftile=('clay_roof_tiles_02','#a9674a',.72,1.,1024,1024), grass=('leafy_grass','#5f7338',.6,1.1,1024,1024), bark=('bark_platanus','#8f8674',.6,1.,512,512), brick=('red_brick','g',.25,1.,1024,1024))
def one(n):
    k,mean,sat,con,r,rn=S[n]; q='2k' if r>1024 else '1k'; a=lin(np.asarray(Image.open(tx(k,'Diffuse',q)).convert('RGB').resize((r,r),Image.LANCZOS))/255.); L=a@np.array([.2126,.7152,.0722]); a=L[...,None]+(a-L[...,None])*(1 if mean is None else max(sat,0)); a=np.clip(a,1e-4,None); m=a.mean((0,1)); 
    a=np.exp(np.log(a/m)*con); a/=a.mean((0,1)); a*=(m if mean is None else np.full(3,.5) if mean=='g' else H(mean)); Image.fromarray((np.clip(srgb(a),0,1)*255+.5).astype('u1')).save(f'{OUT}/x_{n}.webp',quality=82,method=6)
    Image.open(tx(k,'nor_gl','1k')).convert('RGB').resize((rn,rn),Image.LANCZOS).save(f'{OUT}/x_{n}_n.webp',quality=84,method=6); g=Image.open(tx(k,'Rough','1k')).convert('L').resize((512,512),Image.LANCZOS); g.save(f'{OUT}/x_{n}_r.webp',quality=78,method=6); return n,float(np.asarray(g).mean()/255),[round(float(v),3) for v in m]
# models: textures as m_<short>[part]
MOD=dict(armc=('modern_arm_chair_01',{'legs':('legs',512),'pillow':('pillow',512)}),lounge=('mid_century_lounge_chair',{'':('',1024)}),ctab=('coffee_table_round_01',{'':('',512)}),
 pp1=('potted_plant_01',{'pot':('pot',512),'leaves':('leaf',512)}),pp2=('potted_plant_02',{'pot':('pot',512),'leaves':('leaf',512)}),pp4=('potted_plant_04',{'':('',512)}),pach=('pachira_aquatica_01',{'bark':('bark',256),'leaves':('leaf',512)}),cala=('calathea_orbifolia_01',{'':('',512)}),anth=('anthurium_botany_01',{'':('',512)}),
 cabt=('modern_wooden_cabinet',{'':('',1024)}),oset=('outdoor_table_chair_set_01',{'chair':('ch',512),'table':('tb',512)}),bust=('marble_bust_01',{'':('',512)}),bowl=('wooden_bowl_01',{'':('',512)}),pears=('food_pears_asian_01',{'':('',512)}),otto=('Ottoman_01',{'':('',512)}),
 v1=('ceramic_vase_01',{'':('',256)}),v2=('ceramic_vase_02',{'':('',256)}),v3=('ceramic_vase_03',{'':('',256)}),v4=('ceramic_vase_04',{'':('',256)}),horse=('horse_statue_01',{'':('',512)}),bvase=('brass_vase_01',{'':('',512)}))
def mdl(n):
    k,parts=MOD[n]; g=J(k)['gltf']['1k']['gltf']; D(g['url'],f'{C}/m/{k}/{k}.gltf'); [D(x['url'],f'{C}/m/{k}/{f}') for f,x in g['include'].items()]; f=J(k)
    j=json.load(open(f'{C}/m/{k}/{k}.gltf')); im=lambda i:f"{C}/m/{k}/"+j['images'][j['textures'][i]['source']]['uri']; o=[]
    for m in j['materials']:
        p=next((v for a,v in parts.items() if a in m['name'][len(k):]),None)
        if p is None: continue
        s,r=p; b=m['pbrMetallicRoughness']; t=f'm_{n}{s}'; c=Image.open(im(b['baseColorTexture']['index'])).convert('RGB').resize((r,r),Image.LANCZOS)
        if m.get('alphaMode')=='MASK':
            key=[q for q in f if q.lower().endswith('alpha')or'alpha' in q.lower()or q.lower().endswith('mask')]; q=next((q for q in key if s in q.lower() or 'lea' in q.lower()),key[0] if key else None)
            if q is None: print(n,'no alpha',list(f)); 
            else: u=f[q]['1k']; u=u.get('jpg') or u['png']; A=Image.open(D(u['url'],f'{C}/t/{k}_{q}.'+u['url'].split('.')[-1])).convert('L').resize((r,r),Image.LANCZOS); a=np.asarray(c).astype(float); w=np.asarray(A)/255.; 
            from scipy import ndimage as nd
            ix=nd.distance_transform_edt(w<.5,return_distances=False,return_indices=True); c=Image.fromarray(a[ix[0],ix[1]].astype('u1')); c.putalpha(A)
        c.save(f'{OUT}/{t}.webp',quality=82,method=6); 
        if m.get('normalTexture'): Image.open(im(m['normalTexture']['index'])).convert('RGB').resize((min(r,512),)*2,Image.LANCZOS).save(f'{OUT}/{t}_n.webp',quality=82,method=6)
        mr=Image.open(im(b['metallicRoughnessTexture']['index'])).convert('RGB'); mr=mr.split()[1] if 'arm' in j['images'][j['textures'][b['metallicRoughnessTexture']['index']]['source']]['uri'] else mr.convert('L'); mr.resize((256,256),Image.LANCZOS).save(f'{OUT}/{t}_r.webp',quality=80,method=6); o.append(t)
    return n,o
if __name__=='__main__':
    with cf.ThreadPoolExecutor(4) as ex:
        for r in list(ex.map(one,S))+list(ex.map(mdl,MOD)): print(*r)
