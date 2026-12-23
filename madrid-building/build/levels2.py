from levels import *
def atico():
    h=3.3; s=newL(h,4.2); H=3.8; shell(s,H,i=4.2,fins=False); D=2.3
    s.layer='shell'; glazing(s,4.2,29.65,21.65,h); s.extwall(4.2,21.65,29.65,21.65,[(4.2,3.4,.4,2.8),(18.0,1.6,1.1,2.7),(22.0,3.6,.4,2.8)],('wall','stone')); s.extwall(29.65,22,29.65,4.2,[(3.0,2.2,.4,2.8),(7.5,2.6,.9,2.8),(14.0,3.8,.4,2.9)],('wall','stone')); s.layer='base'
    w=s.wall
    w(20.9,4.2,20.9,12,[(7.1,.9,0,D,'door')],('wallx','wall'),.34); w(4.2,12,29.65,12,[(10.3,3.4,0,2.9,'open'),(15.6,1.2,0,2.7,'open'),(19.6,1.0,0,D,'door')],('wall','wall')); 
    w(12.5,12,12.5,14.5,[(1.25,1.6,0,2.7,'open')]); w(4.2,17,12.5,17,[(4.2,2.6,0,2.7,'slide')]); w(18.5,14.5,18.5,12); w(20.9,12,20.9,21.65,(),('wall','tile'),.34); w(18.5,16.5,21,16.5,[(1.25,.9,0,D,'door')],('wall','tile')); w(21,17,29.65,17,[(1.6,1.0,0,D,'door')],('tile','wall')); core(s,h)
    w(21,12.0,21,12.0+.001) if False else None
    floors(s,[('floor',4.2,4.2,21,12),('floor',21,4.2,29.65,12),('floor_h',12.5,12,18.5,14.5),('floor',4.2,12,12.5,17),('floor',4.2,17,12.5,21.65),('floor',18.5,12,21,16.5),('marble',18.5,16.5,21,21.65),('marble',21,12,29.65,17),('floor',21,17,29.65,21.65)])
    ceiling(s,[(4.2,4.2,13,12),(13,4.2,21,12),(21,4.2,29.65,12),(12.5,12,18.5,14.5),(4.2,12,12.5,17),(4.2,17,12.5,21.65),(18.5,12,21,16.5),(18.5,16.5,21,21.65),(21,12,29.65,17),(21,17,29.65,21.65),(12.5,14.5,18.5,21.65)],h-.015)
    with at(s,8.6,8.0): rug(s,5.2,4.0)
    with at(s,8.7,10.2): sofa(s,3.6,1.05,3,chaise=.7)
    with at(s,8.6,8.1): coffee(s,.6)
    with at(s,6.1,7.4,60): k_sheenchair(s,'fab_b')
    with at(s,8.0,5.9,165): k_glam(s,'fab_c')
    with at(s,11.6,7.0,-80): armchair(s)
    with at(s,8.6,11.92): art(s,2.2,1.5,13,1.85)
    with at(s,5.0,11.0): plant(s,2.4,2,keep=(0.7,9,9,0.9))
    with at(s,12.0,5.2): plant(s,2.0,1)
    with at(s,6.45,11.3): flamp(s)
    dining(s,14.8,6.6,90,3,2.9,1.15,'fab_b')
    with at(s,14.8,6.6): rug(s,2.9,4.2,'rug2')
    with at(s,20.72,6.7,-90): cabrun(s,4.2,True,3.0,sink=0)
    with at(s,20.72,9.76,-90): tallunit(s,3.0)
    with at(s,18.2,6.9,-90): island(s,3.2,1.2,4,True)
    with at(s,20.6,5.2,-90,.915): coffee_m(s)
    with at(s,20.5,8.4,-90,.915): jamon(s)
    curtains_s(s,[(9.2,10.0),(19.0,19.8),(21.2,22.0),(28.7,29.5)],4.5,h); curtains_w(s,[(11.1,11.8),(12.2,12.9),(16.2,16.9),(20.8,21.6)],4.5,h)
    # suite
    with at(s,21.35+.85,8.0,90): bed(s,2.0,'fab_a',1.3,2.2)
    for y in(6.3,9.7):
        with at(s,21.08,y,90): nightstand(s)
    with at(s,24.2,8.0): rug(s,3.8,4.4)
    with at(s,27.8,5.7,-130): k_sheenchair(s,'fab_c')
    with at(s,28.7,10.4): plant(s,2.1,0)
    with at(s,26.6,11.92): tvwall(s,3.0,h)
    with at(s,24.55,8,-90): bench(s,1.5,'fab_b')
    # bano + vestidor
    with at(s,25.3,16.92,0): vanity(s,2.8,2)
    with at(s,28.4,14.4,90): tub(s,1.95,.9)
    with at(s,22.2,12.09,180): None
    with at(s,24.6,12.09,180): shower(s,2.4,1.4)
    with at(s,21.09,13.4,90): toilet(s)
    with at(s,21.09,14.4,90): toilet(s,True)
    with at(s,29.0,16.3): plant(s,1.7,2,keep=(9,9,0.55,0.6))
    with at(s,26.6,14.6): rug(s,1.0,1.6)
    with at(s,21.09,19.3,90): wardrobe(s,3.8,3.0)
    with at(s,24.3,17.09,180): mirror(s,1.4,2.3,1.25)
    with at(s,26.6,17.09,180): art(s,1.5,1.1,9,1.7)
    with at(s,25.6,19.3): rug(s,3.6,2.6)
    with at(s,25.6,19.3): s.box('cab',-.8,-.5,0,1.6,1.0,.86,r=.006); s.box('counter',-.82,-.52,.86,1.64,1.04,.03); s.box('leather',-.6,-.2,.89,.42,.26,.14,r=.03,col='#7a4a2a'); towel(s.P(.4,0,.89)); s.pop()
    with at(s,28.3,18.0,-60): armchair(s,'fab_a')
    # biblioteca-bar, gimnasio
    with at(s,8.3,12.09,180): None
    with at(s,12.42,16.0,-90): shelf(s,1.8,3.1,.36,2,6)
    with at(s,5.6,16.92): shelf(s,2.4,3.1,.36,3,6)
    with at(s,8.2,14.6): rug(s,3.4,2.6,'rug2')
    with at(s,6.2,14.4,70): armchair(s,'leatherc')
    with at(s,10.4,14.9,-70): armchair(s,'leatherc')
    with at(s,8.3,14.5): side(s,'counter',.35,.42); k_chess(s.P(0,0,.42)); s.pop()
    with at(s,11.0,12.09,180): winewall(s,2.0,2.6)
    with at(s,6.2,19.4,0): treadmill(s)
    with at(s,8.0,19.4,0): bike(s)
    with at(s,10.6,21.55): dumbbells(s,2.6)
    with at(s,10.6,18.8,90): s.box('rubberm',-.9,-.35,0,1.8,.7,.012,r=.005)
    with at(s,12.42,19.0,-90): mirror(s,3.0,2.4,1.4)
    # hall + aseo
    with at(s,15.5,13.2): rug(s,3,1.8,'rug2')
    with at(s,18.42,13.3,-90): console(s,1.5); art(s,1.1,1.1,14,1.8)
    with at(s,19.75,21.47): vanity(s,1.6,1)
    with at(s,18.59,18.6,90): toilet(s)
    with at(s,19.7,14.3): pass
    with at(s,20.72,14.6,-90): shelf(s,2.6,3.1,.36,3,6)
    # terraza
    with at(s,2.4,16.6,90): outsofa(s,3.2)
    with at(s,3.6,18.9,180): None
    with at(s,3.35,16.6): s.box('teak',-.3,-.6,.28,.6,1.2,.05,r=.01); legs(s,.6,1.2,.28,.02,'teak'); bowl(s,0,.2,.33); candle(s,0,-.25,.33)
    with at(s,1.0,21.2): plant(s,1.7,1)
    with at(s,2.2,11.2): firepit(s)
    for a in(60,150,290):
        x,y=2.2+1.35*math.cos(math.radians(a)),11.2+1.35*math.sin(math.radians(a))
        with at(s,x,y,a-90): dchair(s,'fab_c','teak')
    with at(s,3.4,3.6,45): None
    dining(s,17.5,2.1,0,4,3.2,1.0,'fab_c')
    with at(s,17.5,2.1): parasol(s,1.8,2.7)
    for x in(23.6,24.9): 
        with at(s,x,2.3,180): lounger(s)
    with at(s,27.6,2.1): hottub(s)
    for x in(6.5,11.5,21.3):
        with at(s,x,.75): planter(s,2.4,.5,.5,kind='lav' if x<9 else 'box')
    for y in(9.0+.6,13.8,19.0):
        with at(s,.75,y+.0,90): planter(s,1.6,.5,.5)
    with at(s,8.2,2.4,20): outsofa(s,2.4)
    with at(s,11.0,2.6): plant(s,2.1,1)
    ceil(s)
    with at(s,8.6,8.1): ringlamp(s,h,.95,.8)
    with at(s,14.8,6.6,90): globes(s,h,7,2.0,1.0)
    for y in(5.8,6.9,8.0):
        with at(s,18.2,y): pendant(s,h,1.05,.16)
    with at(s,8.3,14.5): pendant(s,h,1.2,.3,BLK)
    s.layer='base'; R=s.room
    R('salon','Gran salón',(4.2,4.2,13,12),(12.6,11.2,1.62),(7,6,1.0),'Living room'); R('cocina','Cocina y comedor',(13,4.2,21,12),(13.6,11.4,1.62),(18.8,6.4,1.0),'Kitchen & dining'); R('master','Suite principal',(21,4.2,29.65,12),(28.9,11.2,1.62),(22.6,7,.9),'Master suite'); R('bano','Baño principal',(21,12,29.65,17),(21.8,16.2,1.62),(27.6,13.8,.8),'Master bathroom'); R('vestidor','Vestidor',(21,17,29.65,21.65),(28.8,21,1.62),(22.6,18.8,1.0),'Dressing room'); R('hall','Recibidor',(12.5,12,18.5,14.5),(13.1,14.0,1.62),(17.2,12.9,1.3),'Entrance hall')
    R('biblio','Biblioteca y bodega',(4.2,12,12.5,17),(5.0,12.8,1.62),(10.4,15.6,1.0),'Library & wine'); R('gym','Gimnasio',(4.2,17,12.5,21.65),(4.9,21,1.62),(10,18.6,1.0),'Private gym'); R('aseo','Aseo',(18.5,16.5,21,21.65),(19.6,17.0,1.62),(19.7,21.4,1.2),'Guest WC'); R('terraza','Terraza sur',(9,.1,29.6,4.1),(12.6,3.3,1.65),(21,1.6,1.0),'South terrace'); R('terrazaw','Terraza oeste',(.1,9,4.1,21.6),(2.6,21.2,1.65),(2.4,12.5,.9),'West terrace')
    return s
def hottub(s):
    s.poly('teak',rrect(-1.1,-1.0,2.2,2.0,.25),0,.62,holes=[rrect(-.85,-.75,1.7,1.5,.25)[::-1]]) ; s.poly('water2',rrect(-.86,-.76,1.72,1.52,.25),.5,0); s.box('teak',-.5,-1.35,0,1,.35,.3)
def baja():
    h=4.4; s=newL(h); s.layer='shell'; glazing(s,INS,29.65,21.65,h,1.8); D=2.4
    pav=np.array(fp(-.0)); s.poly('granite',fp(-.05),-.3,.285,bottom=False)
    s.extwall(INS,21.65,29.65,21.65,[(4,4,.9,3.4),(21,3.6,.9,3.4),(25.8,1.6,1.6,3.2)],('wall','stone')); s.extwall(29.65,22,29.65,1.4,[(4,3,.9,3.4),(9,3,.9,3.4),(16.5,3.6,.02,3.4)],('wall','stone'))
    for y in(9.5,11.2,14.8,18.4,21.72): s.box('stone',-.04,y-.3,.0,.6,.6,4.6,r=.02)
    for x in(9.6,11.4,18.8,22.5,26.2,29.72): s.box('stone',x-.3,-.04,.0,.6,.6,4.6,r=.02)
    for a in(205,225,245): x,y=9+8.7*math.cos(math.radians(a)),9+8.7*math.sin(math.radians(a)); s.cyl('stone',x,y,0,.3,4.6,28)
    # bronze entrance canopy and doors
    s.box('bronze',12.6,-1.6,3.3,5.2,3.0,.16,r=.02); s.box('emis',12.9,-1.3,3.285,4.6,.05,.02); s.box('emis',12.9,.9,3.285,4.6,.05,.02); s.light(15.2,-.3,3.1,30,1.); s.layer='base'
    w=s.wall
    w(12.45,1.4,12.45,14.5,[(9.6,2.0,0,2.8,'slide')],('stone2','wallx')); w(22,14.5,22,1.4,[(5.5,2.2,0,2.8,'open')],('stone2','wall')); w(1.4,14.5,12.5,14.5,[(8.6,1.6,0,2.6,'open')],('wallx','tile')); w(22,12,29.65,12,[(.75,1.0,0,D,'door')]); w(18.5,14.5,29.65,14.5,[(1.8,1.2,0,D,'door'),(9.3,1.0,0,D,'door')]); w(24.6,14.5,24.6,21.65); s.box('stone2',20.65-.24,9.61-.24,0,.48,.48,h,r=.03,seg=3); s.box('brass',20.65-.245,9.61-.245,0,.49,.49,.10); core(s,h,ap=False)
    floors(s,[('floor_cafe',1.4,1.4,12.45,14.5),('marble_l',12.45,1.4,22,14.5),('floor',22,1.4,29.65,12),('floor',22,12,29.65,14.5),('hydraulic',1.4,14.5,12.5,21.65),('travertine',18.5,14.5,24.6,21.65),('travertine',24.6,14.5,29.65,21.65)])
    ceiling(s,[(1.4,1.4,12.45,14.5),(12.45,1.4,22,14.5),(22,1.4,29.65,12),(22,12,29.65,14.5),(1.4,14.5,12.5,21.65),(18.5,14.5,24.6,21.65),(24.6,14.5,29.65,21.65),(12.5,14.5,18.5,21.65)],h)
    # lobby
    with at(s,19.9,8.6,-90): s.box('marble_d',-2,-1.9,0,4,.25,1.12,r=.01); s.box('counter',-2.1,-2.0,1.12,4.2,.75,.05,r=.005); s.box('emis',-1.9,-1.915,.12,3.8,.01,.02); s.box(BLK,.5,-1.6,1.17,.5,.05,.32); vase(s,-1.4,-1.65,1.17,.45); ochair(s.P(0,-.7)); s.pop()
    with at(s,21.92,8.6-3.2,-90): None
    with at(s,21.9,11.6,-90): shelf(s,2.8,3.4,.34,3,7)
    with at(s,15.4,5.0): rug(s,4.4,3.4)
    with at(s,14.1,5.0,90): sofa(s,2.6,.95,2,m='fab_c',pil=('fab_b','fab_a'))
    with at(s,17.0,6.0,-80): armchair(s)
    with at(s,17.0,4.2,-100): armchair(s)
    with at(s,15.6,5.0): coffee(s,.5)
    with at(s,13.2,2.6): plant(s,3.2,2,keep=(0.65,1.1,9,9))
    with at(s,21.2,2.6): plant(s,3.2,1)
    with at(s,13.3,13.6): plant(s,2.6,0)
    with at(s,12.53,7.4,90): art(s,2.2,1.6,6,2.2)
    with at(s,18.0,12.6): pouf(s); 
    # cafe
    with at(s,6.6,14.42): winewall(s,5.5,3.4)
    with at(s,6.0,12.2): s.box('marble_d',-3,-.35,0,6,.3,1.05,r=.008); s.box('counter',-3.1,-.45,1.05,6.2,.75,.05,r=.006); s.box('emis',-2.9,-.365,.1,5.8,.012,.02); [bottle(s,-2.6+i*.12,.1,1.1,['#1c2e1a','#5c3a12','#7a1c1c','#d9d2b8'][i%4]) for i in range(8)]; coffee_m(s.P(1.4,.05,1.1,180,1.5)); s.pop(); jamon(s.P(-.6,0,1.1,0,1.2)); s.pop()
    for i in range(6):
        with at(s,3.6+i*.95,11.4,180): stool(s,'fab_b',.78)
    for x,y in((5.0,4.6),(8.2,3.0),(3.0,8.2),(6.6,7.0),(9.9,6.6),(10.9,3.2),(10.2,9.6)):
        with at(s,x,y,rng.uniform(0,90)):
            s.cyl('marble_d',0,0,.72,.38,.03,32,bev=.006); s.lathe(BRASS,0,0,0,[(.24,0),(.23,.02),(.03,.05),(.03,.72)],20); mug(s,.12,.1,.75); mug(s,-.14,-.06,.75); vase(s,0,-.16,.75,.14)
            for r in(0,120,240):
                a=math.radians(r+90); 
                with at(s,.68*math.cos(a),.68*math.sin(a),r): dchair(s,'fab_b')
    # cocina cafe
    with at(s,4.2,21.0): cabrun(s,4.4,True,3.2,sink=-1,hob=1)
    with at(s,8.9,21.55): None
    with at(s,10.6,21.55): tallunit(s,2.9)
    with at(s,6.0,17.8): s.box('steel',-1.8,-.45,.86,3.6,.9,.04,r=.004); legs(s,3.6,.9,.86,.025,'steel'); s.box('steel',-1.7,-.4,.25,3.4,.8,.03); board(s,-.8,0,.9); board(s,.6,.1,.9); bowl(s,.0,0,.9,.18)
    # boutique
    for y in(3.4,7.4):
        with at(s,26,y): s.box('counter',-.9,-.5,.0,1.8,1.0,.8,r=.006); [s.box('leather',-.7+i*.5,-.2,.8,.34,.2,.24,r=.04,seg=2,col=['#7a4a2a','#1d1d20','#a8321f'][i%3]) for i in range(3)]
    with at(s,26.6,11.92): wardrobe(s,5.2,2.8)
    with at(s,29.55,3.2,-90): display(s,2.6,2.6)
    with at(s,22.1,3.2,90): mirror(s,1.2,2.4,1.4)
    with at(s,28.6,9.2,-60): k_sheenchair(s,'fab_b')
    # buzones / conserjeria / bicis
    with at(s,4.6,14.62,180):   # steel racking
        for x in(-2,-.7,.66,1.96): s.box('steel',x,-.45,0,.04,.04,2.1); s.box('steel',x,-.06,0,.04,.04,2.1)
        for k,z in enumerate((.25,.8,1.35,1.9)):
            s.box('steel',-2,-.46,z,4,.44,.025)
            for i in range(9):
                x=-1.75+i*.43
                if (i+k)%4==0: s.box('matte',x-.17,-.4,z+.025,.34,.32,.26,r=.01,col='#b98f5f')
                elif (i+k)%4==1: bowl(s,x,-.24,z+.025,.15,'ceramic','#efe9dd',False)
                elif (i+k)%4==2: [bottle(s,x-.1+j*.1,-.24,z+.025,['#1c2e1a','#5c3a12','#d9d2b8'][j]) for j in range(3)]
                else: s.cyl('steel',x,-.24,z+.025,.14,.22,24)
    with at(s,9.6,18.9,90): s.box('steel',-1.3,-.4,.86,2.6,.8,.04,r=.004); legs(s,2.6,.8,.86,.025,'steel'); s.box('steel',-1.2,-.35,.25,2.4,.7,.03); board(s,-.6,0,.9); bowl(s,.3,.05,.9,.2); s.cyl('steel',.85,0,.9,.16,.2,28); s.cyl('steel',-.2,.1,.28,.2,.3,28)
    s.box('steel',3.2,19.95,2.15,2.2,1.5,.5,r=.02); s.box('steel',4.0,20.6,2.65,.6,.5,1.75); s.box('emis',3.5,20.2,2.146,1.6,.04,.006)
    for i in range(6): s.rod('steel',(4.6+i*.45,17.8,2.35),(4.6+i*.45,17.8,2.12),.008); s.cyl('copper' if False else BRASS,4.6+i*.45,17.8,2.0,.11+.02*(i%3),.1,24)
    s.rod('steel',(4.3,17.8,2.35),(7.2,17.8,2.35),.014); s.rod('steel',(4.4,17.8,2.35),(4.4,17.8,4.4),.01); s.rod('steel',(7.1,17.8,2.35),(7.1,17.8,4.4),.01)
    with at(s,21.6,18.0): rug(s,2.6,1.8,'rug2'); bench(s,1.6,'leather')
    for x,y,z,a,q,c in((23.6,20.9,0,.6,.45,'#b98f5f'),(23.7,20.95,.45,.45,.32,'#c49a68'),(22.9,21.1,0,.42,.35,'#a9804f'),(19.0,15.2,0,.5,.5,'#b98f5f'),(19.05,15.25,.5,.4,.28,'#c8a373')): s.box('matte',x-a/2,y-a/2,z,a,a*.8,q,r=.006,col=c); s.box('matte',x-.03,y-a/2-.001,z,.06,a*.8+.002,q+.001,col='#d9c39a')
    with at(s,18.62,18.6,90): [s.box('brass',-1.5+i*.5+.01,-.36,.7+k*.32,.48,.34,.30,r=.006) for i in range(6) for k in range(5)]
    with at(s,24.5,17.5,-90): console(s,1.6); art(s,1.4,1.0,7,1.8)
    with at(s,27.4,18.6,0): desk(s,1.8,.8)
    with at(s,27.4,19.5,0): ochair(s)
    with at(s,29.55,16.5,-90): shelf(s,2.4,3,.36,3,6)
    ceil(s)
    for x,y in((5.0,4.6),(8.2,3.0),(3.4,8.2),(6.6,7.0),(9.9,6.6)):
        with at(s,x,y): pendant(s,h,1.9,.2)
    with at(s,15.4,5.0): globes(s,h,9,2.4,1.2); ringlamp(s,h,1.3,1.5)
    s.layer='base'; R=s.room
    R('lobby','Vestíbulo',(12.45,1.4,22,14.5),(14.9,2.1,1.65),(17.6,11.5,1.35),'Lobby & concierge'); R('cafe','Café Alcalá',(1.4,1.4,12.45,14.5),(11.6,10.6,1.65),(4.2,4.6,1.1),'Café'); R('cocinac','Cocina del café',(1.4,14.5,12.5,21.65),(11.4,15.4,1.65),(4,20.6,1),'Café kitchen'); R('boutique','Boutique',(22,1.4,29.65,12),(23,2.4,1.65),(28,11,1.0),'Boutique'); R('correo','Paquetería',(18.5,14.5,24.6,21.65),(23.6,15.4,1.65),(20.6,21.4,1.2),'Mail room'); R('admin','Administración',(24.6,14.5,29.65,21.65),(25.4,15.3,1.65),(28.6,19.6,1.0),'Management office')
    return s
def club():
    h=3.4; s=newL(h); shell_typ(s,4,h); D=2.3
    s.layer='shell'; s.extwall(INS,21.65,29.65,21.65,[(4,4,.5,2.9),(21.5,4,.5,2.9),(26,2,.5,2.9)],('wall','stone')); s.extwall(29.65,22,29.65,1.4,[(4,3.4,.5,2.9),(9.5,3,.5,2.9),(17,3.4,.5,2.9)],('wall','stone')); s.layer='base'
    w=s.wall; P=rrect(3.4,3.2,9.0,4.6,.02,2); P=[(4.6,3.2),(12.2,3.2),(12.2,7.6),(3.2,7.6),(3.2,5.2)]
    w(13.4,9.5,13.4,1.4,[(1.6,1.6,0,2.6,'slide')],('stone2','wall')); w(1.4,9.61,29.65,9.61,[(3.2,1.1,0,D,'door'),(13.8,2.6,0,2.8,'open'),(20.3,1.8,0,2.6,'slide')],('stone2','wall'),.36); w(12.5,9.5,12.5,14.5,[(4.1,1.2,0,D,'door')],('wall','stone2')); w(18.5,14.5,18.5,9.5,[(2.5,1.8,0,2.6,'slide')]); w(1.4,15.4,12.5,15.4,[(5,1.2,0,D,'door')],('stone2','wallc')); w(18.5,14.5,18.5,14.501) if False else None; core(s,h)
    s.lmpoly('stone2f',rclip(1.4,1.4,13.4,9.5),0,holes=[P[::-1]]); s.poly('pooltile',[(x,y) for x,y in P],-.75,0); s.ribbon('pooltile',np.array(P+P[:1]),-.75,.75,flip=True); s.poly('water',P,-.06,0); s.tube('brass',[(11.6,7.75,0),(11.6,7.75,.8),(11.6,7.2,.8),(11.6,7.2,-.5)],.02); s.tube('brass',[(11.0,7.75,0),(11.0,7.75,.8),(11.0,7.2,.8),(11.0,7.2,-.5)],.02)
    floors(s,[('floor',13.4,1.4,29.65,9.5),('floor_h',12.5,9.5,18.5,14.5),('stone2f',1.4,9.5,12.5,15.4),('carpet',1.4,15.4,12.5,21.65),('floor',18.5,9.5,29.65,21.65)])
    ceiling(s,[(1.4,1.4,13.4,9.5),(13.4,1.4,29.65,9.5),(12.5,9.5,18.5,14.5),(1.4,9.5,12.5,15.4),(1.4,15.4,12.5,21.65),(18.5,9.5,29.65,21.65),(12.5,14.5,18.5,21.65)],h)
    for x in(4.4,6.2,8.0): 
        with at(s,x,8.5,90 if False else 90): None
    for x in(7.4,9.5,11.6):
        with at(s,x,8.72,-90): lounger(s)
    with at(s,12.7,2.2): plant(s,2.4,2,keep=(9,0.7,0.6,9))
    with at(s,2.2,9.0): plant(s,2.2,0)
    # gym
    for i in range(4):
        with at(s,15.2+i*1.5,3.4,180): treadmill(s)
    for i in range(3):
        with at(s,21.6+i*1.2,3.2,180): bike(s)
    with at(s,16.6,9.4): dumbbells(s,3.0) if False else None
    with at(s,25.8,9.42): dumbbells(s,3.4); mirror(s,6.4,1.6,2.0)
    with at(s,26.6,6.2,0): bench_press(s)
    with at(s,23.6,6.6): s.box('rubberm',-1.6,-1.1,0,3.2,2.2,.012); s.sphere('rubberc',-.9,.4,.33,.33,20); s.sphere('rubberc',.7,-.4,.12,.12,12); [s.sphere('rubber',.1+i*.3,.6,.11,.1,12) for i in range(3)]
    for y in(3.4,5.0,6.6): 
        with at(s,18.0,y+.4,0): s.box('rubberm',-.9,-.35,0,1.8,.7,.014)
    with at(s,28.9,2.2): plant(s,2.0,1)
    with at(s,13.5,6.6,90): shelf(s,1.4,2.2,.34,2,4,False); 
    # hall
    with at(s,15.5,12): rug(s,3,2,'rug2')
    with at(s,12.6,11.0,90): art(s,1.0,1.3,2,1.6) if False else None
    with at(s,18.42,13.7,-90): None
    # hammam
    for x,y,r in((3.0,15.32,0),(10.2,15.32,0)):
        with at(s,x,y,r): s.box('stone2',-1.2,-.6,0,2.4,.6,.45,r=.01); towel(s.P(-.8,-.3,.45)); s.pop(); towel(s.P(.7,-.3,.45)); s.pop()
    s.box('oakp',7.9,9.6,0,4.5,2.6,.06)
    s.box('oakp',7.9,9.6,.4,.6,2.6,.05); s.box('oakp',8.5,11.6,.4,3.9,.6,.05); s.box('oakp',8.5,12.18,0,3.9,.05,2.4) ; [s.box('oakp',8.5+i*.13,12.12,.06,.1,.05,2.3) for i in range(30)]; pane(s,7.9,12.2,.6,2.4); pane(s.P(7.88,9.6,0,90),0,0,2.6,2.4); s.pop(); s.box(BLK,11.7,9.7,.06,.5,.5,.7); s.light(10,10.8,2.2,12,.3,(1,.6,.3))
    s.cyl('stone2',4.4,12.2,0,1.2,.5,40,bev=.02); s.light(4.4,12.2,2.8,14,.4)
    for y in(10.6,13.6):
        with at(s,1.75,y): plant(s,1.7,2,keep=(.25,.95,9,1.6))
    # cine
    with at(s,1.95,18.5,90): s.quad('cinema',(-2.6,-.06,.8),(2.6,-.06,.8),(2.6,-.06,3.1),(-2.6,-.06,3.1)); s.box(BLK,-2.7,-.05,.75,5.4,.04,2.4); s.light(0,-1,1.8,22,1.2,(.55,.68,1))
    for i,x in enumerate((6.0,8.2,10.4)):
        s.box('carpet',x-.9,16.0,0,2.2,5.2,.16*i+.02)
        for y in(16.9,18.0,19.1,20.2):
            with at(s,x,y,-90,.16*i+.02): s.box('leatherc',-.5,-.45,.08,1.0,.9,.3,r=.05,seg=2); s.box('leatherc',-.5,.2,.2,1.0,.25,.85,r=.08,seg=3); s.box('leatherc',-.53,-.45,.1,.18,.9,.5,r=.05,seg=2); s.box('leatherc',.35,-.45,.1,.18,.9,.5,r=.05,seg=2); s.cushion('leatherc',0,-.1,.45,.7,.7,.2,n=8,p=6)
    # blackout drapes in front of all cinema windows
    # full height and lapped at the corner, with a pelmet, so no daylight gets past them
    s.P(1.83,0,0,90); curtain(s,15.42,21.46,-.004,h-.01,'drape'); s.pop(); s.P(0,21.34); curtain(s,1.6,12.46,-.004,h-.01,'drape'); s.pop()
    s.box(BLK,1.5,15.42,h-.16,.42,6.05,.158); s.box(BLK,1.5,21.2,h-.16,10.95,.28,.158)
    # coworking
    with at(s,24.2,14.0): rug(s,7,3.2)
    with at(s,24.2,14.0,0): dtable(s,4.6,1.3); [ (s.P(x,1.0,0,0),ochair(s),s.pop(),s.P(x,-1.0,0,180),ochair(s),s.pop()) for x in(-1.6,-.5,.6,1.7)]; [ (s.box('steel',x-.16,-.4,.75,.32,.22,.012), s.box('steel',x-.16,-.18,.76,.32,.012,.21)) for x in(-1.4,.7)]; mug(s,.2,.3,.75); books(s,-.3,.2,.75,3)
    with at(s,29.55,17.6,-90): shelf(s,4.4,3.1,.36,5,6)
    with at(s,21.4,19.2,20): sofa(s,2.6,.95,2)
    with at(s,21.8,17.2): coffee(s,.45)
    with at(s,24.6,19.4,-60): armchair(s)
    with at(s,26.6,21.0): plant(s,2.2,0)
    with at(s,18.6,17.8,90): art(s,1.6,1.2,15,1.7)
    with at(s,28.8,10.4): plant(s,2.0,1)
    ceil(s)
    with at(s,24.2,14.0): globes(s,h,9,3.6,.9)
    with at(s,15.5,12): ringlamp(s,h,.8,.6)
    s.layer='base'; R=s.room
    R('piscina','Piscina y spa',(1.4,1.4,13.4,9.5),(12.6,8.7,1.6),(4.5,4,.6),'Pool & spa'); R('gimnasio','Gimnasio',(13.4,1.4,29.65,9.5),(14.4,8.6,1.65),(25,4.4,1.0),'Gym'); R('hammam','Hammam y sauna',(1.4,9.5,12.5,15.4),(2.0,10.0,1.6),(9.4,12.8,1.0),'Hammam & sauna'); R('cine','Sala de cine',(1.4,15.4,12.5,21.65),(11.9,16.2,1.9),(2.2,18.9,1.6),'Cinema'); R('cowork','Coworking',(18.5,9.5,29.65,21.65),(19.3,10.3,1.65),(26.6,17.2,1.0),'Coworking lounge'); R('hall','Vestíbulo del club',(12.5,9.5,18.5,14.5),(13.2,14,1.62),(16.6,8,1.2),'Club lobby'); R('terraza','Terraza',(1.4,.1,29.6,1.35),(20.5,.75,1.65),(4,.4,1.2),'Terrace')
    return s
def sotano():
    h=3.4; s=newL(h); w=s.wall; s.layer='base'
    w(29.8,.2,.2,.2,(),('concrete','concrete')); w(.2,.2,.2,21.8,(),('concrete','concrete')); w(.2,21.8,29.8,21.8,(),('concrete','concrete')) ; w(29.8,21.8,29.8,.2,(),('concrete','concrete')); 
    w(20,.2,20,9.5,(),('wallx','concrete')); w(20,9.5,29.8,9.5,[(1.4,1.2,0,2.4,'ddoor')],('wallx','concrete')); core(s,h,ap=True)
    s.slabrect('epoxy',.2,.2,20,21.8,0); s.slabrect('epoxy',20,9.5,29.8,21.8,0); s.slabrect('floor',20,.2,29.8,9.5,.01)
    ceiling(s,[[(.2,.2),(29.8,.2),(29.8,21.8),(.2,21.8)]],h,spots=False)
    for x,y,w_,d_ in((.26,.26,29.48,.22),(.26,21.52,29.48,.22),(.26,.26,.22,21.48),(29.52,.26,.22,21.48)): s.box('concrete',x,y,-.05,w_,d_,.17,r=.02)   # kerb, closes the joint between slab and wall
    for x,y in((6.5,7),(6.5,14.5),(13.2,7),(24.6,14.5)): s.box('concrete',x-.25,y-.25,0,.5,.5,h,r=.02); s.box('paintline',x-.255,y-.255,.3,.51,.51,.5)
    kinds=['suv','sedan','hatch','sedan','suv','hatch']; cols=['#0f1a2b','#8b0f14','#e9e9e6','#23262a','#3d4a3a','#b9bcc0']
    for i in range(6):
        x=1.9+i*2.9; s.box('paintline',x-1.45,.5,.004,.1,5.0,.003); s.P(x,3.1,0,90); s._cc=cols[i]; carin(s,kinds[i],cols[i]); s.pop()
    s.box('paintline',1.9+6*2.9-1.45,.5,.004,.1,5,.003)
    for i in range(4):
        y=9.6+i*2.9
        if i==1: s.P(3.2,y,.0,0); concept(s); s.pop(); s.cyl('paintline',3.2,y,.002,2.5,.002,48)
        elif i!=3: s.P(3.2,y,0,0); carin(s,['hatch','sedan','suv'][i%3],['#c9a227','#ffffff','#50565e'][i%3]); s.pop()
        s.box('paintline',.6,y-1.45,.004,5,.1,.003)
    for i in range(3):
        y=11.6+i*3.0; s.P(26.9,y,0,180); carin(s,['suv','hatch','sedan'][i],['#111214','#d8d9da','#14402f'][i]); s.pop(); s.box('paintline',24.4,y-1.5,.004,5,.1,.003); s.P(29.65,y,0,-90); s.box('ceramic',-.16,-.14,1.1,.32,.14,.5,r=.04,seg=2); s.box('emis',-.05,-.143,1.45,.1,.004,.02); s.tube('black',[(.1,-.1,1.15),(.3,-.25,.4),(.1,-.3,.25),(-.1,-.12,1.2)],.014); s.pop()
    for x in(4.5,10.5,16.5,22.5,27):
        for y in(7.6,13.5,19):
            if 12<x<19 and y>14: continue
            s.layer='ceil'; s.box('emis',x-.7,y-.05,h-.1,1.4,.1,.04); s.box('black',x-.72,y-.07,h-.06,1.44,.14,.05); s.light(x,y,h-.2,27,.8,(1,.95,.88)); s.layer='base'
    s.layer='ceil'; [s.tube('steel',[(.5,y,h-.25),(19.6,y,h-.25)],.09,10) for y in(8.6,8.95)]; s.tube('taxired',[(.28,11.9,h-.16),(29.7,11.9,h-.16)],.035,8)
    for x in(2.2,6.8,11.4,16.0,20.6,25.2):   # sprinkler branches with heads
        y1=17 if x<11 or x>20 else 13.6; y0=6 if x<19 else 10.2; s.tube('taxired',[(x,y0,h-.13),(x,y1,h-.13)],.018,6)
        for y in np.arange(y0+.2,y1,2.4): s.cyl('steel',x,y,h-.21,.016,.08,8); s.cyl('steel',x,y,h-.215,.035,.006,12)
    s.layer='base'
    # bodega
    with at(s,24.9,.3,180): winewall(s,9.2,3.0)
    with at(s,29.7,4.8,-90): winewall(s,7.2,3.0)
    with at(s,20.1,5.0,90): winewall(s,6.0,3.0)
    with at(s,24.8,5.2): rug(s,4.6,3.2,'rug2')
    dining(s,24.8,5.2,0,3,3.0,1.1,'leatherc'); 
    for x in(22.6,27.6):
        with at(s,x,8.9): s.tube('oakp',[(-.45,0,.42),(-.2,0,.42),(.2,0,.42),(.45,0,.42)],[.3,.37,.37,.3],20); [s.tube('black',[(q,0,.42),(q+.05,0,.42)],.372,20) for q in(-.25,.2)]
    with at(s,26.2,9.42): art(s,1.0,.8,4,1.7)
    for x in(23.6,24.8,26.0):
        s.layer='ceil'; pendant(s.P(x,5.2),h,1.3,.16); s.pop(); s.layer='base'
    R=s.room; R('garaje','Garaje',(.2,.2,20,21.8),(17.6,12.6,1.65),(4.5,8.4,.6),'Garage · EV chargers'); R('garaje2','Garaje este',(18.5,9.5,29.8,21.8),(19.8,20.9,1.65),(27,12,.6),'Garage east'); R('bodega','Bodega',(20,.2,29.8,9.5),(20.9,8.7,1.62),(27.4,2.6,1.0),'Wine cellar')
    return s
def carin(s,k,c):
    t=Bucket(); cars.car(t,k)
    for (m,lm),(V,N,uv,cc,F,_) in t.merged().items(): s.add({'carpaint':'carp'}.get(m,m),V,F,N,uv,c if m=='carpaint' else '#ffffff')
def concept(s):
    parts=khr('CarConcept',70000,[('Glass|','carglass'),('Paint','carp'),('Tire','rubber'),('Rim','alloy'),('Wheel','alloy'),('Lights','headl'),('Light','headl'),('','black')])
    for m,V,N,uv,F in parts: V=V[:,[1,0,2]]*[-1,1,1]; N=N[:,[1,0,2]]*[-1,1,1]; s.add(m,V,F,N,uv,'#a33a12' if m=='carp' else '#ffffff')
def azotea():
    h=3.0; s=newL(h); s.layer='shell'; H=1.1
    s.layer='shell'; fas=np.array(outline(0,28)+[(W_,0),(W_,D_),(0,D_),outline(0,28)[0]]); s.ribbon('stone',fas,-.5,.52); f2=np.array(outline(-.14,28)+[(W_,-.14),(W_+.0,D_),(-.14,D_),outline(-.14,28)[0]]); s.ribbon('stone',f2,-.16,.18); s.ribbon('bronze',np.array(outline(.04,28)+[(W_,.04)]),-.54,.05); o=fp(0); oi=fp(-.14)
    s.poly('stone',fp(-.14)[:-1]+[(-.14,D_)],.02,0,holes=[[(10.5,5.2),(22.5,5.2),(22.5,1.6),(10.5,1.6)]]); s.poly('soffit',fp(-.14)[:-1]+[(-.14,D_)],-.5,0) if False else None
    T=triangulate(fp(-.12)); PP=np.array(fp(-.12)); s.add('soffit',np.c_[PP,np.full(len(PP),-.5)],T[:,::-1],np.tile([0,0,-1.],(len(PP),1)))
    railing(s,np.r_[path_sw(.14),[(W_-.14,D_-.14)],[(.14,D_-.14)]],.02); s.layer='base'
    # pool, sunk into the roof slab with raised coping
    X0,Y0,X1,Y1=10.5,1.6,22.5,5.2; hole=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]; inn=fp(.2,.2); inn=inn[:-1]+[(.2,D_-.2)]
    s.lmpoly('deck2',inn,.06,holes=[hole[::-1]]); s.poly('pooltile',hole,-.44,0); s.ribbon('pooltile',np.array(hole+hole[:1]),-.44,.5,flip=True); s.poly('water',hole,-.02,0)
    for a in((X0-.35,Y0-.35,X1-X0+.7,.35),(X0-.35,Y1,X1-X0+.7,.35),(X0-.35,Y0,.35,Y1-Y0),(X1,Y0,.35,Y1-Y0)): s.box('stone2',a[0],a[1],.05,a[2],a[3],.05,r=.01)
    s.tube('brass',[(21.6,Y1+.3,.1),(21.6,Y1+.3,.9),(21.6,Y1-.25,.9),(21.6,Y1-.25,-.3)],.02); s.tube('brass',[(21.0,Y1+.3,.1),(21.0,Y1+.3,.9),(21.0,Y1-.25,.9),(21.0,Y1-.25,-.3)],.02)
    s.P(0,0,.06)
    for x in(11.2,13.4,15.6,17.8,20.0):
        with at(s,x,6.9,0): lounger(s)
    for x in(12.3,16.7):
        with at(s,x,7.2): parasol(s,1.4,2.5)
    # pergola lounge, corner
    with at(s,5.6,7.0): None
    for x,y in((3.4,3.8),(8.6,3.8),(3.4,9.4),(8.6,9.4)): s.box('bronze',x-.06,y-.06,0,.12,.12,2.7)
    for y in(3.8,9.4): s.box('bronze',3.2,y-.05,2.6,5.6,.1,.18)
    for i in range(29): s.box('teak',3.3+i*.19,3.5,2.78,.05,6.2,.14)
    with at(s,6.0,8.7): outsofa(s,4.0)
    with at(s,4.0,6.4,90): outsofa(s,2.4)
    with at(s,8.0,6.0,-70): armchair(s,'fab_b')
    with at(s,6.0,6.6): rug(s,4,3)
    with at(s,6.1,6.6): firepit(s)
    # outdoor kitchen/bar
    with at(s,26.4,7.6): s.box('marble_d',-1.9,-.35,0,3.8,.3,1.05,r=.006); s.box('counter',-2,-.45,1.05,4,.8,.05,r=.006); [bottle(s,-1.5+i*.13,.1,1.1,['#1c2e1a','#5c3a12','#d9d2b8'][i%3]) for i in range(7)]; bowl(s,.6,0,1.1); wineglass(s,1.2,-.1,1.1); wineglass(s,1.35,-.15,1.1)
    for i in range(4):
        with at(s,25.0+i*.95,6.85,180): stool(s,'fab_b',.78)
    dining(s,26.4,3.4,0,3,2.8,1.0,'fab_c')
    with at(s,26.4,3.4): parasol(s,1.9,2.7)
    # string lights over bar and table, low lanterns along the pool deck
    for x,y in((23.7,1.9),(29.4,1.9),(23.7,8.9),(29.4,8.9),(23.7,5.4),(29.4,5.4)): s.cyl('bronze',x,y,0,.028,3.15,10)
    for p_,q_ in(((23.7,1.9),(29.4,1.9)),((23.7,5.4),(29.4,5.4)),((23.7,8.9),(29.4,8.9)),((23.7,1.9),(29.4,5.4)),((23.7,8.9),(29.4,5.4))):
        S_=[(p_[0]+(q_[0]-p_[0])*t,p_[1]+(q_[1]-p_[1])*t,3.12-.42*4*t*(1-t)) for t in np.linspace(0,1,15)]; s.tube('black',S_,.006,5)
        for i_,c_ in enumerate(S_[1:-1]): s.sphere('emis',c_[0],c_[1],c_[2]-.05,.032,8); (s.light(c_[0],c_[1],c_[2]-.12,4.5,.05,(1,.72,.42)) if i_%3==1 else None)
    for x in(10.4,14.5,18.7,22.6): s.box('bronze',x-.07,8.35,0,.14,.14,.42,r=.01); s.box('emis',x-.072,8.348,.3,.144,.144,.05); s.light(x,8.1,.5,5,.06,(1,.72,.42))
    s.pop()
    # core bulkhead, plant room, solar
    s.layer='shell'; s.box('stone',12.3,14.3,.05,6.4,7.4,2.9,r=.02); s.box('stone',12.1,14.1,2.9,6.8,7.6,.16,r=.02); s.box('bronze',14.6,14.24,.08,1.8,.08,2.4,r=.01); s.box('glossy',14.7,14.225,.15,1.6,.02,2.25,col='#0c1013'); s.box('emis',14.6,14.2,2.6,1.8,.05,.04); s.light(15.5,13.8,2.4,14,.4)
    for i in range(3):
        for j in range(3): x,y=20.6+i*2.9,14.4+j*2.4; V=np.array([[(x,y,.35),(x,y+1.6,1.15)],[(x+2.6,y,.35),(x+2.6,y+1.6,1.15)]]); s.sheet('solar',V,two=True); s.box('alloy',x,y+1.5,.06,.05,.05,1.05); s.box('alloy',x+2.55,y+1.5,.06,.05,.05,1.05)
    for x in(2.4,6.6): s.box('alloy',x,18.2,.1,1.8,1.4,1.3,r=.03); [s.box('black',x+.05,18.19,.25+k*.12,1.7,.01,.05) for k in range(9)]; s.tube('black',arc3(x+.9,18.9,1.42,.5,0,360,25)[:-1],.03,6,closed=True)
    s.layer='base'
    for x,y,w_,r,k in((6,12.3,8,0,'box'),(1.0,14.5,5,90,'box'),(24.5,12.3,9,0,'lav'),(24.6,.8,6,0,'lav'),(29.1,5,5,90,'box'),(12.0,11.4,2,90,'box')):
        with at(s,x,y,r,.06): planter(s,w_,.6,.55,kind=k)
    for x,y,k in((9.8,11.0,1),(2.6,11.2,1),(20.6,10.8,2),(23.2,9.8,1),(9.6,2.2,2),(23.6,1.8,2),(28.8,10.8,1)):
        with at(s,x,y,0,.06): plant(s,2.4,k)
    R=s.room; R('piscina','Piscina infinita',(10,1.2,23,8.2),(23.3,9.4,1.75),(9,1.6,.3),'Rooftop pool'); R('pergola','Pérgola',(3,3.2,9.4,10),(9.6,10.4,1.7),(3.6,4,.9),'Pergola lounge'); R('bar','Bar y comedor',(23.4,1.6,29.8,9),(23.6,9.3,1.7),(28,3,1),'Outdoor kitchen & bar'); R('mirador','Mirador',(.2,.2,30,22),(3.0,3.0,1.75),(-6,-7,.4),'Viewpoint')
    return s
ALL=dict(s1=sotano,p0=baja,p1=club,ra=resA,rb=resB,p7=atico,p8=azotea)
