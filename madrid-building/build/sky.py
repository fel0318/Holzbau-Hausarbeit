"""Photographed skies from Poly Haven (CC0). usage: sky.py <cache> <out>  -> sky_<t>.webp (upper half, cube-root encoded), sky.json, sky_<t>.npy (light source for the bake)"""
import bpy,numpy as np,os,sys,json,urllib.request; from PIL import Image; from scipy import ndimage as nd
C,OUT=sys.argv[1:3]; os.makedirs(f'{C}/h',exist_ok=True)
# source, sun direction in page space (x east, y up, z south), azimuth of the sun in the photo, scale, tint, max kept
SUN=dict(day=(-.605,.613,.508),dusk=(-.86,.15,.44),night=(.45,.62,.60))
S=dict(day=('kloofendal_38d_partly_cloudy_puresky',216.,1.7,(1.,1.02,1.08),7.),dusk=('belfast_sunset_puresky',217.8,.30,(1.12,.90,.92),6.),night=('evening_road_01_puresky',218.8,.0125,(.62,.80,1.45),2.))
J={}
for t,(k,az,sc,ti,mx) in S.items():
    p=f'{C}/h/{k}_4k.hdr'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/{k}_4k.hdr',headers={'User-Agent':'building-viewer'}),timeout=300).read())
    im=bpy.data.images.load(os.path.abspath(p)); w,h=im.size; a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]*sc*np.array(ti,'f'); s=SUN[t]
    u=np.arctan2(s[2],s[0])/(2*np.pi)+.5; a=np.roll(a,int(round((u-az/360)*w)),1); M=mx*float(np.median(a[:h//2])); up=np.clip(a[:h//2],0,M)
    # soften the hard clip around the sun
    e=np.cbrt(up/M); n=np.random.default_rng(1).uniform(-.5,.5,e.shape); Image.fromarray((e*255+n+.5).clip(0,255).astype('u1')).save(f'{OUT}/sky_{t}.webp',quality=88,method=6)
    hz=up[int(h/2*.93):int(h/2*.985)].mean((0,1)); half=np.concatenate([up,np.repeat(hz[None,None]*.45,h//2,0).repeat(w,1)]); q=half.reshape(h//8,8,w//8,8,3).mean((1,3)); np.save(f'{C}/sky_{t}.npy',q.astype('f4'))
    th=(np.arange(h//2)+.5)/h*np.pi; E=(up*(np.sin(th)*np.cos(th))[:,None,None]).sum((0,1))*(np.pi/h)*(2*np.pi/w); J[t]=dict(max=round(M,4),hor=[round(float(v),4) for v in hz],E=[round(float(v),3) for v in E],sun=s); print(t,J[t],os.path.getsize(f'{OUT}/sky_{t}.webp')//1000,'KB')
json.dump(J,open(f'{OUT}/sky.json','w'))
