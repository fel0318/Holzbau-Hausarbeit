"""Procedural PBR textures (tileable) + pieces extracted from the CC-BY/CC0 Khronos sample assets."""
import numpy as np, sys, io, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
import glbread
OUT=sys.argv[1]; AS=os.environ.get('ASSETS','assets'); os.makedirs(OUT,exist_ok=True); R=np.random.default_rng(3)
def sv(n,a,q=84): Image.fromarray((np.clip(a,0,1)*255).astype('u1')).save(f'{OUT}/{n}',quality=q,method=6) if n.endswith('webp') else Image.fromarray((np.clip(a,0,1)*255).astype('u1')).save(f'{OUT}/{n}',quality=q)
def H(c): c=c.lstrip('#'); return np.array([int(c[i:i+2],16)/255 for i in(0,2,4)])
def noise(h,w,fy,fx,oct=5,p=.5,seed=0):
    """tileable fractal noise via periodic value grids"""
    r=np.random.default_rng(seed); o=np.zeros((h,w)); a=1;t=0
    for i in range(oct):
        gy,gx=max(1,int(fy*2**i)),max(1,int(fx*2**i)); 
        if gy>h or gx>w: break
        g=r.random((gy,gx)); y=np.arange(h)*gy/h; x=np.arange(w)*gx/w; o+=a*ndimage.map_coordinates(g,np.meshgrid(y,x,indexing='ij'),order=3,mode='grid-wrap'); t+=a; a*=p
    o/=t; return (o-o.min())/(o.max()-o.min())
def nrm(h,s): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n*.5+.5
def mix(a,b,t): t=np.asarray(t)[...,None]; return a*(1-t)+b*t
def woodstrip(h,w,seed,ring=5.):
    """grain runs along width"""
    r=np.random.default_rng(seed); w1=noise(h,w,3,1,4,.5,seed)*1.6; y=np.linspace(0,1,h)[:,None]; g=.5+.5*np.sin((y*ring+w1+r.random())*2*math.pi*1.3); fine=noise(h,w,h//3,5,2,.6,seed+1); pores=noise(h,w,h//2,14,1,.5,seed+2)**5; return np.clip(.34*g+.5*fine+.16*noise(h,w,6,2,3,.5,seed+3),0,1),pores
def wood(name,lo,hi,planks=8,S=1024,seed=1,ringk=3):
    a=np.zeros((S,S,3)); ht=np.zeros((S,S)); ph=S//planks
    for i in range(planks):
        off=R.integers(S); g,p=woodstrip(ph,S,seed*100+i,ringk); g=np.roll(g,off,1); t=R.uniform(-.07,.07); c=mix(H(lo),H(hi),np.clip(g+t,0,1))*(1-.35*np.roll(p,off,1)[...,None]); j=R.integers(S); a[i*ph:(i+1)*ph]=c; ht[i*ph:(i+1)*ph]=.9+.1*g-.3*p*0
        a[i*ph:i*ph+2]*=.45; a[i*ph:(i+1)*ph,j:j+2]*=.5; ht[i*ph:i*ph+2]=.5; ht[i*ph:(i+1)*ph,j:j+2]=.5
    sv(name+'.webp',a); return a,ht
def herring(name,lo,hi,S=2048,nw=16,ratio=5,seed=5):
    """herringbone, tile = nw plank widths. grid method"""
    pw=S//nw; L=pw*ratio; a=np.zeros((S,S,3)); ht=np.ones((S,S)); st=[woodstrip(pw,L,seed*100+i,1.2) for i in range(26)]
    n=nw
    for i in range(-ratio*2,n+ratio*2):
        for k in range(-n//(ratio)-3,n//ratio+4):
            for o in(0,1):
                g,p=st[R.integers(26)]; g=g[:,::R.choice([-1,1])]; b=R.uniform(-.13,.13); c=mix(H(lo),H(hi),np.clip(g+b,0,1))*(1-.3*p[...,None]); c[:1]*=.4;c[-1:]*=.55;c[:,:1]*=.4;c[:,-1:]*=.55
                if o: c=c.transpose(1,0,2)
                x=(i+k*ratio*2 if o==0 else i+k*ratio*2+ratio)*pw if True else 0; y=(i if o==0 else i)*pw
                if o==1: y=(i-ratio+1)*pw+0; 
                hh,ww=c.shape[:2]
                ys=(np.arange(hh)+y)%S; xs=(np.arange(ww)+x)%S; a[np.ix_(ys,xs)]=c
    return a
def main_a():
    # herringbone tileability: period along x must be 2*ratio planks -> nw multiple of 10
    a=herring('oakh','#8f6a45','#c9a27a',2000,20,5); sv('oakh.webp',np.asarray(Image.fromarray((a*255).astype('u1')).resize((2048,2048),Image.LANCZOS))/255.,82)
    a,h=wood('oak','#94714d','#cfab82',6,1024,2); a,h=wood('walnut','#3a2415','#7a5334',4,1024,3,4); a,h=wood('teak','#7d5836','#b98a5c',10,1024,4); sv('plank_n.webp',nrm(ndimage.gaussian_filter(h,.8,mode='wrap'),3.),86)
def main_b():
    S=1024
    def marble(name,base,vein,seed,k=1.,S=1024,th=.045):
        w=noise(S,S,2,2,6,.55,seed); w2=noise(S,S,3,3,6,.55,seed+1); y,x=np.mgrid[0:S,0:S]/S; f=np.abs(((x+y)*1+w*2.2)%1-.5)*2; f2=np.abs(((x*2-y)+w2*2.6)%1-.5)*2; v=np.exp(-f/th)*.75+np.exp(-f2/(th*.6))*.4; v*=.35+noise(S,S,3,3,3,.5,seed+4); c=mix(H(base),H(base)*.94,noise(S,S,3,3,5,.6,seed+2)); c=mix(c,H(vein),np.clip(v*k,0,1)); sv(name+'.webp',c)
    marble('marble','#eeebe5','#8d8a88',11,.8); marble('marquina','#141416','#d9d6d0',21,.9,1024,.018); marble('viola','#e9e0d8','#6b3a40',31,.9)
    n=noise(S,S,40,3,4,.6,41); p=noise(S,S,60,22,2,.5,42)**7; c=mix(H('#cdbb9d'),H('#e6d9c2'),n); c=mix(c,H('#9c8868'),np.clip(p*2.2,0,1)); sv('travertine.webp',c)
    n=noise(S,S,6,6,7,.62,43); f=R.random((S,S)); c=mix(H('#cfc2a8'),H('#e3d8c2'),n*.8+.2*f); sv('limestone.webp',c); sv('limestone_n.webp',nrm(n+.05*f,1.5),84)
    # travertine/limestone floor slabs w/ joints
    n=noise(S,S,5,5,7,.6,44); c=mix(H('#b9b2a4'),H('#d6d0c3'),n); 
    for i in range(2):
        for j in range(2): c[i*512:(i+1)*512,j*512:(j+1)*512]*=R.uniform(.95,1.03)
    for q in(0,512): c[q:q+2]*=.7; c[:,q:q+2]*=.7
    sv('slabs.webp',c)
    # terrazzo
    im=Image.new('RGB',(S,S),(226,219,206)); d=ImageDraw.Draw(im)
    for i in range(2600):
        x,y=R.integers(0,S,2); r=R.choice([3,4,5,7,10,15],p=[.3,.25,.2,.13,.08,.04]); col=[(176,140,104),(120,104,92),(245,240,232),(86,92,88),(188,120,92),(150,150,140)][R.integers(6)]; pts=[(r*R.uniform(.6,1.1)*math.cos(a),r*R.uniform(.6,1.1)*math.sin(a)) for a in np.linspace(0,6.28,7)[:-1]]
        for ox in(-S,0,S):
            for oy in(-S,0,S): d.polygon([(x+ox+a,y+oy+b) for a,b in pts],fill=col)
    im.save(f'{OUT}/terrazzo.webp',quality=84)
    # Madrid hydraulic cement tiles: 2x2 repeat, 512 per tile
    T=512; im=Image.new('RGB',(T*2,T*2)); 
    def tile():
        t=Image.new('RGB',(T,T),(222,214,198)); d=ImageDraw.Draw(t); C=T//2; g=(74,92,86); b=(38,46,52); o=(178,112,78)
        d.rectangle((0,0,T,T),fill=(222,214,198)); 
        for q in((0,0),(T,0),(0,T),(T,T)): d.ellipse((q[0]-190,q[1]-190,q[0]+190,q[1]+190),fill=g); d.ellipse((q[0]-150,q[1]-150,q[0]+150,q[1]+150),fill=(222,214,198)); d.ellipse((q[0]-105,q[1]-105,q[0]+105,q[1]+105),fill=b); d.ellipse((q[0]-60,q[1]-60,q[0]+60,q[1]+60),fill=o)
        for k in range(8): a=k*math.pi/4; r1,r2=150,52; d.polygon([(C+r1*math.cos(a),C+r1*math.sin(a)),(C+r2*math.cos(a+.39),C+r2*math.sin(a+.39)),(C,C),(C+r2*math.cos(a-.39),C+r2*math.sin(a-.39))],fill=g if k%2 else b)
        d.ellipse((C-34,C-34,C+34,C+34),fill=o); return t
    t=tile()
    for i in(0,1):
        for j in(0,1): im.paste(t,(i*T,j*T))
    a=np.asarray(im)/255.; a=a*(.9+.16*noise(1024,1024,8,8,5,.6,51)[...,None]); 
    for q in(0,512): a[q:q+2]*=.72; a[:,q:q+2]*=.72
    sv('hidra.webp',a,86)
    # bathroom zellige
    a=np.zeros((S,S,3)); h=np.ones((S,S)); n=8; s=S//n
    for i in range(n):
        for j in range(n): c=mix(H('#c9d3cc'),H('#eef0ea'),np.full((s,s),R.random())); a[i*s:(i+1)*s,j*s:(j+1)*s]=c; gy,gx=np.mgrid[0:s,0:s]/s-.5; h[i*s:(i+1)*s,j*s:(j+1)*s]=.8+gy*R.uniform(-.12,.12)+gx*R.uniform(-.12,.12)
    for i in range(n): a[i*s:i*s+3]=H('#cfcabf'); a[:,i*s:i*s+3]=H('#cfcabf'); h[i*s:i*s+3]=.4; h[:,i*s:i*s+3]=.4
    sv('zellige.webp',a); sv('zellige_n.webp',nrm(ndimage.gaussian_filter(h+.06*noise(S,S,12,12,3,.5,61),1.2,mode='wrap'),7),86)
    m=np.ones((512,512,3))*0; n=16; s=32
    for i in range(n):
        for j in range(n): m[i*s:(i+1)*s,j*s:(j+1)*s]=mix(H('#3f97a3'),H('#8fd0d2'),np.full((s,s),R.random()**1.3))
    for i in range(n): m[i*s:i*s+2]=H('#cfe6e4'); m[:,i*s:i*s+2]=H('#cfe6e4')
    sv('pooltile.webp',m)
def main_c():
    S=512; y,x=np.mgrid[0:S,0:S]
    # linen weave, boucle/velvet normal
    n=64; u=np.sin(x*2*math.pi*n/S); v=np.sin(y*2*math.pi*n/S); ck=((x*n//S)+(y*n//S))%2; h=np.where(ck,np.abs(u),np.abs(v))*.7+.3*noise(S,S,90,90,2,.5,71); sv('weave_n.webp',nrm(ndimage.gaussian_filter(h,.7,mode='wrap'),1.6),88); c=.80+.2*(.55*h+.45*noise(S,S,64,8,3,.6,72)); sv('weave.webp',np.dstack([c]*3))
    h=noise(S,S,26,26,4,.6,73); sv('leather_n.webp',nrm(h,5.),86); 
    # rug
    b=noise(S,S,120,120,2,.6,74); st=noise(S,S,128,3,3,.6,75); c=.72+.2*b+.14*st; a=np.dstack([c,c,c]); sv('rug.webp',a); sv('rug_n.webp',nrm(b,3.),84)
    # patterned rug : full 0..1 uv not used -> tile medallions
    im=Image.new('RGB',(S,S),(214,200,178)); d=ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4): X,Y=i*128+64,j*128+64; d.polygon([(X,Y-58),(X+58,Y),(X,Y+58),(X-58,Y)],outline=(118,74,58),width=5); d.polygon([(X,Y-34),(X+34,Y),(X,Y+34),(X-34,Y)],fill=(74,84,92)); d.polygon([(X,Y-16),(X+16,Y),(X,Y+16),(X-16,Y)],fill=(190,140,90))
    a=np.asarray(im)/255.*(.74+.3*b[...,None]); sv('rug2.webp',a)
    # plaster normal, asphalt, paving, concrete, grass
    h=noise(S,S,8,8,6,.62,81); sv('plaster_n.webp',nrm(h,2.2),84)
    S=1024; f=R.random((S,S)); n=noise(S,S,4,4,6,.6,82); g=ndimage.gaussian_filter(f,.8,mode='wrap'); g=(g-g.min())/(g.max()-g.min()); c=.20+.10*n+.16*(g-.5); cr=np.exp(-np.abs(noise(S,S,3,3,5,.55,83)-.5)/.0025)*.08; c=np.clip(c-cr,0,1); sv('asphalt.webp',np.dstack([c*1.0,c*1.0,c*1.03]),80); sv('asphalt_n.webp',nrm(g,2.),82)
    a=np.zeros((S,S,3)); nn=16; s=S//nn
    for i in range(nn):
        for j in range(nn): a[i*s:(i+1)*s,j*s:(j+1)*s]=mix(H('#9d978d'),H('#bdb6aa'),np.full((s,s),R.random()))
    a*=.88+.2*noise(S,S,60,60,3,.6,84)[...,None]; a*=(.86+.2*noise(S,S,3,3,4,.6,85))[...,None]
    for i in range(nn): a[i*s:i*s+2]*=.62; a[:,i*s:i*s+2]*=.62
    sv('paving.webp',a,82)
    n=noise(S,S,5,5,7,.62,86); c=mix(H('#8d8b86'),H('#b7b5af'),n); 
    for q in(0,512): c[q:q+3]*=.75
    sv('concrete.webp',c,80)
    n=noise(S,S,60,60,3,.7,87); n2=noise(S,S,4,4,4,.6,88); sv('grass.webp',mix(mix(H('#3c4f24'),H('#74873f'),n),H('#8c8450'),n2**3*.6),80)
    # terracotta roof tiles: rows run down slope (v), channels in u
    y,x=np.mgrid[0:S,0:S]/S; N=16; M=10; u=(x*N)%1; v=(y*M)%1; ro=np.floor(y*M).astype(int); co=np.floor(x*N).astype(int); t=R.random((M,N)); prof=np.where(u<.62,np.sin(u/.62*math.pi),-.35*np.sin((u-.62)/.38*math.pi)); hh=prof*.5+.25*(1-v); base=mix(H('#8e4f33'),H('#c98c62'),t[ro,co]); base=mix(base,H('#b9a37e'),(t[co%M,ro%N]>.86)*.6); a=base*(.62+.42*np.clip(prof,0,1))[...,None]*(.72+.28*np.clip(v*6,0,1))[...,None]*(.85+.25*noise(S,S,30,30,4,.6,89))[...,None]; sv('rooftile.webp',a,82); sv('rooftile_n.webp',nrm(hh,14),84)
    w=np.asarray(Image.open(io.BytesIO(open(f'{AS}/waternormals.jpg','rb').read())).convert('RGB').resize((512,512),Image.LANCZOS))/255. if os.path.exists(f'{AS}/waternormals.jpg') else nrm(noise(512,512,6,6,4,.5,90),6); sv('water_n.webp',w,86)
def main_d():
    # art atlas 4x4, original generative abstract pieces
    C=512; at=Image.new('RGB',(C*4,C*4)); pals=[['#efe6d6','#c65d3b','#2f3e46','#d9a441','#84a59d'],['#f3ede2','#1d3557','#e76f51','#e9c46a','#2a9d8f'],['#e8e0d2','#22223b','#9a8c98','#c9ada7','#bc4749'],['#f0e9dc','#5e503f','#a3b18a','#d4a373','#0a0908']]
    def px(c): return tuple(int(v*255) for v in H(c))
    for k in range(16):
        r=np.random.default_rng(100+k); p=pals[k%4]; im=Image.new('RGB',(C*2,C*2),px(p[0])); d=ImageDraw.Draw(im); T=k%5; S=C*2
        if T==0:
            for i in range(6): x,y=r.uniform(.1,.9,2)*S; q=r.uniform(.1,.34)*S; d.ellipse((x-q,y-q,x+q,y+q),fill=px(p[1+i%4]))
            for i in range(5): y=r.uniform(.1,.9)*S; d.line([(S*.05,y),(S*.95,y+r.uniform(-90,90))],fill=px('#1b1b1b'),width=5)
        elif T==1:
            y=0
            while y<S: h=int(r.uniform(.05,.22)*S); d.rectangle((0,y,S,y+h),fill=px(p[r.integers(5)])); y+=h
            im=im.filter(ImageFilter.GaussianBlur(26))
        elif T==2:
            for i in range(5):
                pts=[(S*r.uniform(-.1,1.1),S*r.uniform(-.1,1.1)) for _ in range(3)]; a=np.array(pts); c=a.mean(0); pp=[]
                for t in np.linspace(0,1,60): q=(1-t)**2*a[0]+2*t*(1-t)*a[1]+t*t*a[2]; pp.append(tuple(q))
                d.line(pp,fill=px(p[1+i%4]),width=int(r.uniform(40,130)),joint='curve')
        elif T==3:
            for i in range(4):
                for j in range(4): x,y=i*S/4,j*S/4; q=S/4; f=px(p[1+r.integers(4)]); s=r.integers(4); d.pieslice((x-q*(s in(1,2)),y-q*(s>1),x+q*(2-(s in(1,2))),y+q*(2-(s>1))),[0,90,180,270][[0,1,2,3][s]],[90,180,270,360][s],fill=f) if r.random()<.8 else d.rectangle((x,y,x+q,y+q),fill=f)
        else:
            # abstract skyline
            for l in range(4):
                b=S*(.45+.14*l); pts=[(0,S)]; x=0
                while x<S: h=r.uniform(.0,.2)*S; w=r.uniform(.05,.14)*S; pts+= [(x,b-h),(x+w,b-h)]; x+=w
                d.polygon(pts+[(S,S)],fill=px(p[1+l]))
            d.ellipse((S*.62,S*.1,S*.82,S*.3),fill=px(p[1]))
        a=np.asarray(im.resize((C,C),Image.LANCZOS)).astype(float); a*=(.93+.12*noise(C,C,40,40,3,.6,200+k))[...,None]; at.paste(Image.fromarray(a.clip(0,255).astype('u1')),((k%4)*C,(k//4)*C))
    at.save(f'{OUT}/art.webp',quality=86,method=6)
    # leaf cluster with alpha for city trees
    S=512; ims=Image.new('RGBA',(S*2,S*2),(66,86,40,0)); d=ImageDraw.Draw(ims)
    for i in range(210):
        a=R.uniform(0,6.28); rr=S*.92*math.sqrt(R.random()); x,y=S+rr*math.cos(a),S+rr*math.sin(a); th=a+R.uniform(-1,1); L=R.uniform(60,105); w=L*.62; g=R.uniform(.62,1.25); c=(int(84*g),int(108*g),int(46*g),255); pts=[]
        for t in np.linspace(0,2*math.pi,21)[:-1]: rad=1+.28*math.cos(5*t); X=L*.5*math.cos(t)*rad; Y=w*.5*math.sin(t)*rad; pts.append((x+X*math.cos(th)-Y*math.sin(th),y+X*math.sin(th)+Y*math.cos(th)))
        d.polygon(pts,fill=c); d.line([(x-L*.45*math.cos(th),y-L*.45*math.sin(th)),(x+L*.45*math.cos(th),y+L*.45*math.sin(th))],fill=(int(120*g),int(140*g),int(80*g),255),width=3)
    ims.resize((S,S),Image.LANCZOS).save(f'{OUT}/leaves.webp',quality=88)
    # wrought iron balcony railing (alpha), 1.2m x 1m tile
    im=Image.new('RGBA',(1024,512),(18,19,20,0)); d=ImageDraw.Draw(im); I=(18,19,20,255); d.rectangle((0,0,1024,20),fill=I); d.rectangle((0,58,1024,68),fill=I); d.rectangle((0,440,1024,452),fill=I); d.rectangle((0,496,1024,511),fill=I)
    for i in range(16): x=i*64+32; d.rectangle((x-5,0,x+5,511),fill=I)
    for i in range(8): x=i*128+64; d.ellipse((x-44,200,x+44,288),outline=I,width=9); d.ellipse((x-20,224,x+20,264),outline=I,width=7); d.ellipse((x-26,28,x-2,54),outline=I,width=4); d.ellipse((x+2,28,x+26,54),outline=I,width=4)
    im.resize((512,256),Image.LANCZOS).save(f'{OUT}/iron.webp',quality=90)
def main_e():
    def tex(n,i,name,sz=512,q=82,rgba=False):
        j,p,im=glbread.load(f'{AS}/{n}/{n}.glb'); t=j['textures'][i]; s=t.get('source'); 
        if s is None: s=t['extensions']['EXT_texture_webp']['source']
        a=Image.open(io.BytesIO(im(s))); a=a.convert('RGBA' if rgba else 'RGB').resize((sz,sz),Image.LANCZOS); a.save(f'{OUT}/{name}.webp',quality=q,method=6)
    N='SheenWoodLeatherSofa'; [tex(N,i,f'k_{k}',512) for i,k in((7,'fringe'),(10,'frame'),(13,'ffab'),(3,'paisley'),(5,'stripe'),(0,'brown'),(1,'brown_n'),(11,'frame_n'))]; tex('DiffuseTransmissionPlant',0,'k_leaf',512,86,True); tex('DiffuseTransmissionPlant',2,'k_pot',512); tex('GlassVaseFlowers',1,'k_flower',512,84,True); tex('GlamVelvetSofa',1 if False else 0,'k_x',64); tex('ABeautifulGame',18,'k_board',512); tex('LightsPunctualLamp',0,'k_lamp',256)
dict(a=main_a,b=main_b,c=main_c,d=main_d,e=main_e)[sys.argv[2]]()
