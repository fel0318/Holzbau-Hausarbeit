"""courtyard walls: two plain windows taken from the rendered strips.  usage: patio.py <folder with fac2/fac4> """
import sys; from PIL import Image
D=sys.argv[1]; y0,y1=round(1024*.7/25.9),round(1024*7.5/25.9)
for e in('','_m'):
    a,b=[Image.open(f'{D}/fac{k}{e}.webp') for k in(2,4)]; o=Image.new(a.mode,(256,y1-y0)); o.paste(a.crop((128,y0,256,y1)),(0,0)); o.paste(b.crop((384,y0,512,y1)),(128,0)); o.resize((256,256),Image.LANCZOS).save(f'{D}/patio{e}.webp',quality=88)
