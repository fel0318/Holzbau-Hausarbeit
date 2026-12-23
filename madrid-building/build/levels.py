from plan import *
import cars
INS=1.4
def shell_typ(s,H,h,awn=True,**k):
    shell(s,H,**k); s.layer='shell'; glazing(s,INS,29.65,21.65,h); 
    s.layer='base'
def floors(s,rects,z=.0):
    for m,*r in rects:
        if len(r)==1: s.lmpoly(m,r[0],z)
        else: s.lmpoly(m,rclip(*r,i=s.inset),z)
def newL(h,inset=INS): s=L(h); s.inset=inset; return s
# =====================================================================  RESIDENCE A
def resA():
    h=3.1; s=newL(h); shell_typ(s,3.6,h)
    s.layer='shell'; s.extwall(INS,21.65+.0,29.65,21.65,[(2.4,1.8,.9,2.6),(7.9,2.6,1.0,2.6),(20.1,3.4,.4,2.7),(25.7,1.6,1.1,2.6)],('wall','stone')); s.extwall(29.65,22,29.65,1.4,[(3.6,1.6,1.1,2.6),(8.1,2.6,.5,2.7),(17.1,2.8,.5,2.7)],('wall','stone')); s.layer='base'
    D=2.2; w=s.wall
    w(19,1.4,19,9.5,[(4.1,3.0,0,2.6,'slide')],('wall','wall'))
    w(25,9.5,25,1.4,(),('wallx','stone2'))
    w(1.4,9.5,29.65,9.5,[(9.3,1.0,0,D,'door'),(13.7,3.0,0,2.7,'open'),(20.7,1.0,0,D,'door'),(25.1,1.0,0,D,'door')],('wall','wall'))
    w(12.5,9.5,12.5,14.5,[(2.5,1.8,0,2.6,'open')]); w(18.5,14.5,18.5,9.5,[(4.05,1.5,0,2.6,'open')])
    w(9,9.5,9,15.8,[(3.1,1.0,0,D,'door')],('wall','wallx')); w(1.4,15.8,12.5,15.8,[(1.1,1.0,0,D,'door')],('wallx','wall')); w(6,15.8,6,21.65,[(1.7,1.0,0,D,'door')],('tile','wall'))
    w(18.5,11.3,29.65,11.3,[(1.2,.9,0,D,'door'),(3.2,1.2,0,2.6,'open'),(8.4,1.0,0,D,'door')]); w(21,11.3,21,15.2); w(22.4,11.3,22.4,15.2,[(1.5,.9,0,D,'door')],('tile','wall')); w(24.6,11.3,24.6,21.65,(),('wallk','wall')); w(18.5,15.2,24.6,15.2,[(3.2,.9,0,D,'door')],('wall','wallx')); w(24.6,17,29.65,17,[(2.6,.9,0,D,'door')],('wallk','tile'))
    core(s,h)
    floors(s,[('floor',1.4,1.4,19,9.5),('floor_k',19,1.4,25,9.5),('floor',25,1.4,29.65,9.5),('floor_h',12.5,9.5,18.5,14.5),('floor',9,9.5,12.5,15.8),('floor',1.4,9.5,9,15.8),('floor',1.4,15.8,6,21.65),('marble',6,15.8,12.5,21.65),('floor',18.5,9.5,29.65,11.3),('hydraulic',18.5,11.3,21,15.2),('floor',21,11.3,22.4,15.2),('hydraulic',22.4,11.3,24.6,15.2),('floor',24.6,11.3,29.65,17),('hydraulic',24.6,17,29.65,21.65),('floor',18.5,15.2,24.6,21.65)])
    ceiling(s,[(1.4,1.4,12.9,9.5),(12.9,1.4,19,9.5),(19,1.4,25,9.5),(25,1.4,29.65,9.5),(12.5,9.5,18.5,14.5),(9,9.5,12.5,15.8),(1.4,9.5,9,15.8),(1.4,15.8,6,21.65),(6,15.8,12.5,21.65),(18.5,9.5,29.65,11.3),(18.5,11.3,24.6,15.2),(24.6,11.3,29.65,17),(24.6,17,29.65,21.65),(18.5,15.2,24.6,21.65),(12.5,14.5,18.5,21.65)],h)
    # --- salon
    with at(s,7.2,5.2): rug(s,5,3.6)
    with at(s,7.0,7.0,0): sofa(s,3.4,1.0,3,chaise=.75)
    with at(s,7.0,5.0): coffee(s)
    with at(s,10.1,5.6,-68): armchair(s)
    with at(s,10.0,3.6,-112): armchair(s)
    with at(s,4.4,3.7,140): k_glam(s,'fab_c')
    with at(s,12.35,9.42): shelf(s,1.9,2.95,.36,3,6)
    with at(s,5.4,9.42): tvwall(s,4.2,3.05)
    with at(s,2.4,8.4): plant(s,2.3,2,keep=(0.9,9,9,1.0))
    with at(s,9.4,2.3): plant(s,2.0,0)
    with at(s,4.1,7.2,-25): arclamp(s)
    with at(s,8.95,7.1): side(s); tlamp(s.P(0,0,.5)); s.pop()
    curtains_s(s,[(9.0,9.9),(17.9,18.9),(12.4,13.3)],1.72,h); curtains_w(s,[(8.6,9.4),(9.6,10.4),(15.0,15.7),(15.9,16.6),(20.9,21.6)],1.72,h)
    # --- comedor
    with at(s,16,5.0): rug(s,4.4,3.2,'rug2')
    dining(s,16,5.0,90,4,3.2,1.15,'fab_c')
    with at(s,12.9,8.6,0): plant(s,2.0,1,keep=(9,9,9,0.8))
    with at(s,18.9,7.9,-90): console(s,1.8); art(s,1.5,1.1,0,1.85)
    # --- cocina
    with at(s,24.92,5.6,-90): cabrun(s,4.6,True,2.9,hob=None,sink=.6)
    with at(s,21.0,9.42): pass
    with at(s,23.5,9.42): tallunit(s,2.9)
    with at(s,21.9,5.2,-90): island(s,3.0,1.15,4,True)
    with at(s,24.6,4.0,-90,.915): coffee_m(s)
    with at(s,24.55,7.2,-90,.915): jamon(s)
    # --- estudio
    with at(s,27.4,5.0,-90): desk(s,2.0,.85)
    with at(s,28.3,5.0,-90): ochair(s)
    with at(s,25.08,5.4,90): shelf(s,5.2,2.95,.36,6,6)
    with at(s,27.3,5.0): rug(s,3.4,2.6)
    with at(s,28.6,8.4,-40): armchair(s,'leatherc')
    with at(s,28.9,2.4): plant(s,1.8,0)
    # --- hall
    with at(s,15.5,11.9): rug(s,2.4,2.4,'rug2',True); s.cyl('counter',0,0,.7,.55,.04,40,bev=.01); s.lathe('brass',0,0,0,[(.3,0),(.28,.03),(.05,.1),(.05,.6),(.2,.7)],24); vase(s,0,0,.74,.5); books(s,.3,.15,.74,2)
    with at(s,12.6,13.7,90): art(s,.9,1.0,3)
    with at(s,18.4,13.0,-90): console(s,1.5); mirror(s,1.0,1.5,1.75)
    # --- biblioteca
    with at(s,12.42,14.4,-90): shelf(s,2.4,2.95,.36,3,6)
    with at(s,12.42,10.4,-90): shelf(s,1.5,2.95,.36,2,6)
    with at(s,10.4,13.0): rug(s,2.2,3.4,'rug2')
    with at(s,10.1,14.6,30): armchair(s,'leatherc')
    with at(s,11.0,15.1): flamp(s)
    with at(s,10.7,13.9): side(s); books(s,0,0,.5,2)
    with at(s,9.1,11.0,90): art(s,1.1,1.4,5,1.6)
    # --- dormitorio principal
    with at(s,8.92,12.35-.0,-90): pass
    with at(s,5.0,14.62,0): bed(s,1.95,'fab_a',1.2,1.4)
    with at(s,6.75,15.72): nightstand(s)
    with at(s,3.25,15.72): 0 or None
    with at(s,5.0,13.6): rug(s,4.0,3.0)
    with at(s,5.0,12.7,180): bench(s,1.5,'fab_b')
    with at(s,2.5,11.0,130): armchair(s,'fab_c')
    with at(s,2.2,13.3): plant(s,1.9,0)
    with at(s,6.2,9.58,180): s.box('cab',-1.1,-.42,.25,2.2,.4,.4,r=.006); s.box('counter',-1.12,-.44,.65,2.24,.44,.03); mirror(s,.9,.9,1.5,round_=True); vase(s,-.7,-.2,.68,.3); books(s,.7,-.2,.68,3)
    # --- vestidor
    with at(s,5.92,19.6,-90): wardrobe(s,3.9,2.8)
    with at(s,3.6,21.55): pass
    with at(s,3.2,18.6): s.box('cab',-.45,-.8,.0,.9,1.6,.86,r=.006); s.box('counter',-.47,-.82,.86,.94,1.64,.03,r=.004); s.box('leather',-.3,-.6,.89,.5,.32,.12,r=.03,col='#7a4a2a'); towel(s.P(.1,.4,.89),1); s.pop()
    with at(s,2.2,20.9): plant(s,1.6,1)
    with at(s,3.3,15.9,180): mirror(s,.01,.01,.1) if False else None
    with at(s,1.9,16.2,200): None
    # --- bano principal
    with at(s,6.09,19.8,90): vanity(s,2.4,2)
    with at(s,9.4,20.75,0): tub(s,1.8,.82)
    with at(s,11.6,16.9,-90): None
    with at(s,12.42,17.3,-90): shower(s,2.0,1.6)
    with at(s,12.42,19.6,-90): toilet(s)
    with at(s,12.42,20.6,-90): toilet(s,True)
    with at(s,10.0,16.4): plant(s,1.6,2,keep=(9,0.5,2.4,9))
    with at(s,9.0,19.2): rug(s,1.5,.9)
    with at(s,10.7,18.9): pouf(s,'linen',.24)
    with at(s,6.09,16.45,90): art(s,.8,1.1,2,1.6)
    with at(s,10.95,21.1): side(s,'counter',.18,.5); candle(s,0,0,.5,.1); bottle(s,.08,.05,.5,'#5c3a12',.2)
    # --- pasillo
    with at(s,24.2,10.4): rug(s,9.5,1.1,'rug')
    for x,i,w in((23.7,4,1.3),(27.6,9,1.0)):
        with at(s,x,9.58,180): art(s,w,1.1,i,1.6)
    # --- lavanderia
    with at(s,20.93,13.6,-90): washer(s,3)
    with at(s,19.8,13.3): s.light(0,0,2.55,14,.12)
    with at(s,18.6,13.4,90): s.box('cab',-1.3,-.34,1.5,2.6,.32,1.3); [s.box('cab',-1.3+i*.65+.003,-.362,1.5,.644,.022,1.295,r=.003) for i in range(4)]; s.rod('chrome',(-1.2,-.3,1.35),(1.2,-.3,1.35),.012)
    # --- aseo invitados
    with at(s,23.5,15.12): vanity(s,1.2,1)
    with at(s,23.9,11.4,180): toilet(s)
    # --- dormitorio infantil
    with at(s,26.0,16.0,0): kidbed(s)
    with at(s,27.4,13.6): rug(s,2.2,2.2,'rug2',True); toys(s)
    with at(s,28.6,16.1): teepee(s)
    with at(s,24.7,12.8,90): shelf(s,1.8,1.6,.32,3,4,False)
    with at(s,28.9,12.1,-90): s.box('oakp',-.6,-.55,.6,1.2,.55,.03,r=.006); legs(s.P(0,-.27),1.2,.5,.6,.016,'oakp'); s.pop(); tlamp(s.P(.4,-.2,.63,0,.8)); s.pop(); books(s,-.3,-.25,.63,3)
    with at(s,28.1,12.1,90): dchair(s,'fab_b')
    with at(s,24.68,14.3,90): art(s,.8,.8,12,1.55)
    with at(s,29.55,14.6,-90): shelf(s,1.6,1.1,.32,3,3,False); teddy(s.P(-.4,-.15,1.1)); s.pop(); teddy(s.P(.35,-.15,1.1,0,.8),'#d8c7a8'); s.pop()
    # --- bano infantil
    with at(s,27.0,18.9): rug(s,1.4,.9)
    with at(s,28.9,18.7): pouf(s,'linen',.22)
    with at(s,24.95,20.4): plant(s,1.3,0,keep=(0.25,9,9,1.15))
    with at(s,28.6,17.09,180): vanity(s,1.6,1)
    with at(s,26.1,21.0,0): tub(s,1.7,.78)
    with at(s,24.7,19.4,90): toilet(s)
    with at(s,28.75,20.2): towel(s,3)
    # --- dormitorio invitados
    with at(s,23.45,18.4,-90): bed(s,1.7,'fab_c',1.1,1.0,throw='fab_a')
    with at(s,24.5,16.95,-90): nightstand(s)
    with at(s,18.6,18.6,90): wardrobe(s,2.6,2.8)
    with at(s,21.8,18.4): rug(s,3.0,2.8)
    with at(s,21.5,21.0,0): None
    with at(s,20.0,16.0,150): armchair(s,'fab_a')
    with at(s,24.53,18.4,-90): art(s,1.4,.9,8,2.0)
    with at(s,24.5,19.8,-90): nightstand(s); tlamp(s.P(0,-.2,.52)); s.pop()
    with at(s,19.0,21.2): plant(s,1.8,0)
    curtains_s(s,[(19.35,19.95),(23.1,23.7)],21.36,h)
    # --- terraza
    for x in(12.0,17.5,24.0,28): 
        with at(s,x,.62): planter(s,1.5,.36,.45)
    with at(s,4.35,4.35,-45): None
    with at(s,14.6,.72,90): side(s,'counter',.3,.7)
    for x,r in((14.0,90),(15.3,-90)):
        with at(s,x,.75,r): dchair(s,'fab_c','teak')
    with at(s,.72,12.9): plant(s,1.8,1)
    with at(s,.72,16.6): plant(s,1.7,1)
    for y in(17.6,20.3):
        with at(s,.6,y,90): planter(s,1.3,.36,.45)
    ceil(s)
    with at(s,7,5.0): ringlamp(s,h,.75,.75)
    with at(s,16,5.0,90): globes(s,h,7,2.0,.95)
    for y in(4.1,5.2,6.3):
        with at(s,21.9,y): pendant(s,h,.95,.15)
    with at(s,15.5,11.9): globes(s,h,5,.7,.7)
    with at(s,3.55,14.9): pendant(s,h,1.6,.11,pw=6)
    with at(s,27.3,13.6): pendant(s,h,.6,.26,'rattan',12)
    s.layer='base'
    R=s.room
    R('salon','Salón',(1.4,1.4,12.9,9.5),(11.0,8.7,1.6),(5,3.4,1.15),'Living room'); R('comedor','Comedor',(12.9,1.4,19,9.5),(13.3,8.7,1.62),(16.9,3.4,1.0),'Dining room'); R('cocina','Cocina',(19,1.4,25,9.5),(19.7,1.9,1.62),(23.6,7.4,1.05),'Kitchen'); R('estudio','Estudio',(25,1.4,29.65,9.5),(28.9,9.0,1.62),(26.4,3.6,1.15),'Home office'); R('hall','Recibidor',(12.5,9.5,18.5,14.5),(15.0,14.1,1.62),(15.7,8,1.2),'Entrance hall'); R('biblio','Biblioteca',(9,9.5,12.5,15.8),(10.2,10.4,1.62),(11.6,15.0,1.15),'Library')
    R('master','Dormitorio principal',(1.4,9.5,9,15.8),(8.4,10.1,1.62),(3.8,14.6,.8),'Master bedroom'); R('vestidor','Vestidor',(1.4,15.8,6,21.65),(2.0,16.4,1.62),(5.4,20.6,1.1),'Dressing room'); R('bano','Baño principal',(6,15.8,12.5,21.65),(11.9,16.3,1.62) if False else (6.9,16.5,1.62),(10.2,20.8,.9),'Master bathroom'); R('lavanderia','Lavandería',(18.5,11.3,21,15.2),(19.1,14.6,1.62),(20.8,12.6,.75),'Laundry'); R('aseo','Aseo',(22.4,11.3,24.6,15.2),(22.9,11.9,1.62),(23.7,15,1.2),'Guest WC')
    R('ninos','Dormitorio infantil',(24.6,11.3,29.65,17),(29.1,11.8,1.55),(25.9,15.8,.7),"Children's room"); R('banon','Baño infantil',(24.6,17,29.65,21.65),(29.1,20.9,1.6),(26,18.2,.8),"Children's bathroom"); R('invitados','Dormitorio de invitados',(18.5,15.2,24.6,21.65),(19.4,21.1,1.62),(23.4,17.4,.8),'Guest bedroom'); R('terraza','Terraza',(1.4,.1,29.6,1.35),(20.5,.75,1.65),(4,.4,1.2),'Terrace')
    return s
# =====================================================================  RESIDENCE B
def resB():
    h=3.1; s=newL(h); shell_typ(s,3.6,h)
    s.layer='shell'; s.extwall(INS,21.65,29.65,21.65,[(3.8,3.2,.4,2.7),(9.2,1.4,1.1,2.6),(20.4,2.8,.4,2.7),(25.8,2.6,.9,2.7)],('wall','stone')); s.extwall(29.65,22,29.65,1.4,[(3.4,2.6,.9,2.7),(10.5,1.6,.9,2.6),(17.0,3.0,.4,2.7)],('wall','stone')); s.layer='base'
    D=2.2; w=s.wall
    w(22,1.4,22,9.5,(),('wallx','wall')); w(1.4,9.5,29.65,9.5,[(8.9,1.0,0,D,'door'),(13.8,3.2,0,2.7,'open'),(21.7,1.0,0,D,'door'),(25.6,1.0,0,D,'door')])
    w(12.5,9.5,12.5,14.5,[(2.5,1.8,0,2.6,'open')]); w(18.5,14.5,18.5,9.5,[(4.05,1.5,0,2.6,'open')])
    w(8,9.5,8,15.2,[(2.4,1.0,0,D,'door')],('wall','wallk')); w(1.4,15.2,12.5,15.2,[(7.12,.82,0,D,'door'),(9.3,.9,0,D,'door')],('wallk','wall')); w(9,15.2,9,21.65,(),('tile','wallx'))
    w(24.6,9.5,24.6,21.65,(),('wall','wall')); w(24.6,13.5,29.65,13.5,[(2.4,1.0,0,D,'door')],('wall','tile')); w(18.5,11.3,24.6,11.3,[(.75,1.1,0,2.6,'open'),(3.6,1.0,0,D,'door')],('wall','wallc')); w(19.9,11.3,19.9,16.0,(),('wallc','wall')); w(18.5,16,24.6,16,[(.72,.9,0,D,'door')],('wallc','wall'))
    core(s,h)
    floors(s,[('floor',1.4,1.4,22,9.5),('floor',22,1.4,29.65,9.5),('floor_h',12.5,9.5,18.5,14.5),('floor',8,9.5,12.5,15.2),('floor',1.4,9.5,8,15.2),('floor',1.4,15.2,9,21.65),('hydraulic',9,15.2,12.5,21.65),('floor',18.5,9.5,24.6,11.3),('floor',24.6,9.5,29.65,13.5),('marble',24.6,13.5,29.65,21.65),('floor',18.5,11.3,19.9,16),('carpet',19.9,11.3,24.6,16),('floor',18.5,16,24.6,21.65)])
    ceiling(s,[(1.4,1.4,11,9.5),(11,1.4,22,9.5),(22,1.4,29.65,9.5),(12.5,9.5,18.5,14.5),(8,9.5,12.5,15.2),(1.4,9.5,8,15.2),(1.4,15.2,9,21.65),(9,15.2,12.5,21.65),(18.5,9.5,24.6,11.3),(24.6,9.5,29.65,13.5),(24.6,13.5,29.65,21.65),(18.5,11.3,19.9,16),(19.9,11.3,24.6,16),(18.5,16,24.6,21.65),(12.5,14.5,18.5,21.65)],h)
    # cocina-comedor en la esquina
    with at(s,5.2,9.42): tallunit(s,2.95)
    with at(s,8.0,9.42): None
    with at(s,2.65,9.42): cabrun(s,2.4,False,sink=0)
    with at(s,7.3,7.0,0): island(s,3.2,1.2,4,True)
    dining(s,5.6,3.75,-45,3,2.6,1.1,'fab_b',kh=False)
    with at(s,5.6,3.75,-45): rug(s,4.2,3.0,'rug2',True)
    with at(s,2.5,6.7): plant(s,2.2,1)
    with at(s,2.4,9.12,0,.915): coffee_m(s)
    with at(s,10.6,2.4): plant(s,2.2,2,keep=(9,0.9,0.3,9))
    with at(s,1.95,9.1,0,.915): None
    # salon
    with at(s,16.2,5.2): rug(s,5.6,4.0)
    with at(s,13.6,5.2,90): sofa(s,3.4,1.0,3,chaise=.7)
    with at(s,16.2,2.7,180): sofa(s,2.5,.95,2,m='fab_c',pil=('fab_b','fab_a'))
    with at(s,16.2,5.3): coffee(s)
    with at(s,17.9,7.2,-30): k_sheenchair(s,'fab_b')
    with at(s,16.6,7.5,10): k_sheenchair(s,'fab_b')
    with at(s,21.92,5.3,-90): fireplace(s,3.2,h); art(s.P(0,-.35),1.7,1.1,8,1.9); s.pop()
    with at(s,20.0,8.2,35): piano(s)
    with at(s,12.3,7.9): plant(s,2.2,0)
    with at(s,12.7,2.6): flamp(s)
    with at(s,12.0,9.42): console(s,1.8); art(s,1.4,1.0,9,1.75)
    curtains_s(s,[(9.0,9.9),(21.0,21.8),(22.2,23.0),(28.7,29.5),(15.6,16.4)],1.72,h); curtains_w(s,[(8.4,9.3),(9.7,10.4),(14.4,15.1),(15.4,16.1),(20.9,21.6)],1.72,h)
    # suite principal
    with at(s,23.15,5.2,90): bed(s,2.0,'fab_c',1.25,1.6,throw='fab_a')
    for y in(3.5,6.9):
        with at(s,22.08,y,90): nightstand(s)
    with at(s,24.6,5.2): rug(s,3.6,4.2)
    with at(s,28.2,3.2,-120): armchair(s,'fab_a')
    with at(s,28.7,2.2): plant(s,2.0,0)
    with at(s,27.5,2.3): side(s); mug(s,0,0,.5)
    with at(s,25.5,5.2,-90): None
    with at(s,29.55,7.9,-90): console(s,1.4)
    with at(s,22.1,8.7,90): None
    # vestidor + bano
    with at(s,29.57,11.4,-90): None
    with at(s,24.68,11.6,90): wardrobe(s,3.4,2.8)
    with at(s,28.6,13.42,0): wardrobe(s,1.6,2.8) if False else None
    with at(s,27.9,11.6): s.box('cab',-.45,-.7,0,.9,1.4,.86,r=.006); s.box('counter',-.47,-.72,.86,.94,1.44,.03); s.box('leather',-.2,-.4,.89,.42,.26,.12,r=.03,col='#30261f'); shoe(s,.0,.3,.89)
    with at(s,24.69,17.0,90): vanity(s,2.6,2)
    with at(s,27.4,20.7,0): tub(s,1.9,.85)
    with at(s,29.55,15.0,-90): shower(s,2.0,1.7)
    with at(s,29.55,17.2,-90): toilet(s)
    with at(s,29.55,18.1,-90): toilet(s,True)
    with at(s,25.2,20.9): plant(s,1.9,2,keep=(0.5,9,9,0.65))
    with at(s,27,19.4): rug(s,1.6,.9)
    # hall, galeria
    with at(s,15.5,12.0): rug(s,3,2.2,'rug2'); pouf(s,'fab_b',.45)
    with at(s,12.6,13.7,90): art(s,.9,1.2,10)
    with at(s,18.4,12.8,-90): console(s,1.6); mirror(s,1.1,1.1,1.75,round_=True)
    with at(s,12.42,10.4,-90): shelf(s,1.5,2.95,.36,2,6)
    with at(s,12.42,14.3,-90): shelf(s,1.6,2.95,.36,2,6)
    with at(s,8.1,14.0,90): art(s,1.3,1.6,11,1.6)
    with at(s,10.3,12.2): rug(s,1.8,4)
    with at(s,8.7,13.2,75): k_sheenchair(s,'fab_c')
    # ninos (gemelos)
    for x in(2.6,5.9):
        with at(s,x,14.1): kidbed(s)
    with at(s,4.25,15.1): s.box('oakp',-.35,-.4,0,.7,.38,.5,r=.01); tlamp(s.P(0,-.2,.5)); s.pop(); art(s,1.1,.8,12,1.6)
    with at(s,4.2,11.8): rug(s,2.8,2.0,'rug2'); toys(s)
    with at(s,2.7,10.6,20): teepee(s)
    with at(s,5.2,9.58,180): shelf(s,2.4,1.3,.32,4,3,False)
    # invitados
    with at(s,4.0,16.42,180): bed(s,1.8,'fab_a',1.1,1.2,throw='fab_c')
    for x in(2.55,5.45):
        with at(s,x,15.28,180): nightstand(s)
    with at(s,8.92,19.8,-90): wardrobe(s,2.6,2.8)
    with at(s,4.0,17.4): rug(s,3.4,2.8)
    with at(s,2.4,20.6,140): armchair(s,'fab_b')
    with at(s,6.2,21.0): plant(s,1.8,1)
    # bano 2
    with at(s,12.42,17.3,-90): vanity(s,1.8,1)
    with at(s,9.9,20.9): None
    with at(s,11.5,21.55): shower(s,1.9,1.3)
    with at(s,12.42,19.3,-90): toilet(s)
    with at(s,9.6,21.1): plant(s,1.7,1)
    with at(s,10.4,18.0): rug(s,1.4,.9)
    with at(s,9.09,18.4,90): art(s,.8,1.1,3,1.6)
    with at(s,9.6,16.4): pouf(s,'linen',.24)
    with at(s,21.4,10.4): rug(s,5.2,1.1,'rug')
    with at(s,21.0,9.58,180): art(s,1.6,1.1,1,1.6)
    with at(s,29.55,19.6,-90): towel(s.P(0,0,0),2); s.pop()
    # cine
    with at(s,22.25,15.9): s.quad('cinema',(-1.75,-.06,.75),(1.75,-.06,.75),(1.75,-.06,2.65),(-1.75,-.06,2.65)); s.box(BLK,-1.8,-.055,.7,3.6,.05,2.0); s.box(BLK,-1.5,-.5,0,3,.45,.42,r=.01); s.light(0,-.9,1.7,12,.8,(.55,.68,1))
    for x in(21.0,22.25,23.5):
        with at(s,x,12.7,180): s.box('leatherc',-.55,-.5,.08,1.1,.95,.3,r=.05,seg=2); s.box('leatherc',-.55,.25,.2,1.1,.25,.85,r=.08,seg=3); s.box('leatherc',-.58,-.5,.1,.2,.95,.52,r=.05,seg=2); s.box('leatherc',.38,-.5,.1,.2,.95,.52,r=.05,seg=2); s.cushion('leatherc',0,-.12,.45,.74,.75,.2,n=8,p=6)
    for y in(12.2,13.4,14.6):
        for x,r in((19.98,90),(24.52,-90)):
            with at(s,x,y,r): s.box('fab_a',-.45,-.05,.5,.9,.05,1.9,r=.02); s.box('emis',-.02,-.07,2.5,.04,.02,.12); s.light(0,-.12,2.4,2.5,.06)
    # estudio de musica / despacho
    with at(s,21.6,19.6,180): desk(s,1.8,.8)
    with at(s,21.6,20.5,0): ochair(s)
    with at(s,24.52,18.6,-90): shelf(s,3.6,2.95,.36,4,6)
    with at(s,19.1,18.4,90): sofa(s,2.2,.92,2,m='leatherc',pil=('fab_b','fab_a'))
    with at(s,20.6,18.4): rug(s,3.2,2.4)
    # terraza
    for x in(11.0,16,20,25.0): 
        with at(s,x,.62): planter(s,1.6,.36,.45,kind='lav')
    with at(s,13.4,.72,90): side(s,'counter',.3,.7)
    for x,r in((12.75,90),(14.05,-90)):
        with at(s,x,.75,r): dchair(s,'fab_c','teak')
    for y in(12.6,16.2,20.0):
        with at(s,.62,y): plant(s,1.8,1)
    ceil(s)
    with at(s,5.6,3.75,-45): globes(s,h,7,1.8,.95)
    for x in(6.3,7.3,8.3):
        with at(s,x,7.0): pendant(s,h,.95,.16,BLK)
    with at(s,16.2,5.2): ringlamp(s,h,.85,.7)
    with at(s,15.5,12): globes(s,h,5,.8,.7)
    with at(s,4.2,11.9): pendant(s,h,.6,.26,'rattan',12)
    s.layer='base'
    R=s.room
    R('cocina','Cocina y comedor',(1.4,1.4,11,9.5),(10.6,8.9,1.62),(4.6,4.2,1.0),'Kitchen & dining'); R('salon','Salón con chimenea',(11,1.4,22,9.5),(11.5,8.6,1.62),(19,4.0,1.0),'Living room'); R('master','Suite principal',(22,1.4,29.65,9.5),(29.0,8.7,1.62),(23.6,4,.9),'Master suite'); R('vestidor','Vestidor',(24.6,9.5,29.65,13.5),(29.2,10,1.62),(25,12.6,1.2),'Dressing room'); R('bano','Baño principal',(24.6,13.5,29.65,21.65),(27.6,14.1,1.62) if False else (25.6,14.0,1.62),(27.6,21,.8),'Master bathroom'); R('hall','Recibidor',(12.5,9.5,18.5,14.5),(15,14.1,1.62),(15.8,8,1.2),'Entrance hall'); R('biblio','Galería',(8,9.5,12.5,15.2),(8.6,10.0,1.62),(11.2,14.8,1.2),'Gallery')
    R('ninos','Dormitorio de los niños',(1.4,9.5,8,15.2),(7.4,10.1,1.55),(3.4,14,.7),"Children's room"); R('invitados','Dormitorio de invitados',(1.4,15.2,9,21.65),(8.2,21,1.62),(3.8,16.6,.8),'Guest bedroom'); R('bano2','Baño',(9,15.2,12.5,21.65),(9.6,15.8,1.62),(11.6,20,1.0),'Bathroom'); R('cine','Cine en casa',(19.9,11.3,24.6,16),(23.9,11.75,1.62),(21.8,15.9,1.5),'Home cinema'); R('estudio','Despacho',(18.5,16,24.6,21.65),(19.0,17.0,1.62),(23.4,20.6,.95),'Study'); R('terraza','Terraza',(1.4,.1,29.6,1.35),(20.5,.75,1.65),(4,.4,1.2),'Terrace')
    return s
