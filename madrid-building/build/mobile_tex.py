"""Half-size versions of the large textures and light maps for phones.
usage: mobile_tex.py <assets> <assets>/m       prints the names, which belong in PHONE_TEX in site/js/data.js"""
import sys,glob,os; from PIL import Image
A,O=sys.argv[1:3]; os.makedirs(O+'/tex',exist_ok=True); L=[]; g0=g1=s0=s1=0
for f in sorted(glob.glob(A+'/tex/*.webp')+glob.glob(A+'/*_[dl].webp')):
    im=Image.open(f); w,h=im.size; n=os.path.basename(f)[:-5]; tex='/tex/' in f
    if max(w,h)<1024 or n.startswith('sky'): continue
    lm=not tex; k=2; o=im.convert(im.mode if im.mode!='P' else 'RGBA').resize((w//k,h//k),Image.LANCZOS if not lm else Image.BOX); p=f"{O}/{'tex/' if tex else ''}{n}.webp"; o.save(p,quality=90 if lm or n.endswith(('_n','_m')) else 82,method=6)
    if tex: L.append(n)
    s0+=os.path.getsize(f); s1+=os.path.getsize(p); g0+=w*h*4; g1+=w*h
print(len(L),'textures',s0//1000,'->',s1//1000,'kB;',g0//10**6,'->',g1//10**6,'MB on the graphics card'); print(L)
