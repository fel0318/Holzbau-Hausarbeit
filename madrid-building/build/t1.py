import sys; from prev import *; from cars import *; from furn import *
which=sys.argv[1]; SP='preview/'
if which=='cars':
    b=Bucket(); 
    for i,k in enumerate(['sedan','hatch','suv','van']): b.push(0,i*2.6,0,0); car(b,k,taxi=k=='sedan'); b.pop()
    b.push(-3,12,0,0); bus(b); b.pop(); b.push(3.5,-2,0,0); moto(b); b.pop(); shot(b,SP+'cars.png',(9,-6,3.2),(0,3.5,.7),lens=35)
if which=='f1':
    b=B(); b.P(0,2,0,0); sofa(b,chaise=.7); b.pop(); b.P(3,2); armchair(b); b.pop(); b.P(4.4,2); dchair(b); b.pop(); b.P(5.4,2); stool(b); b.pop(); b.P(.3,0); coffee(b); b.pop(); b.P(-3,2); k_leathersofa(b); b.pop(); b.P(3,0); k_sheenchair(b); b.pop(); b.P(4.4,.2); k_plant(b); b.pop(); b.P(5.5,.3); plant(b,1.7,0); b.pop(); b.P(6.6,1.5); plant(b,1.9,1); b.pop(); b.P(7.8,1); plant(b,2,2); b.pop(); b.P(-3,-.2); k_glam(b); b.pop(); b.P(-4.8,1.5); flamp(b); b.pop(); b.P(2,-1); ochair(b); b.pop(); shot(b,SP+'f1.png',(1.5,-6,2.6),(1.5,1.5,.6),lens=26)
if which=='f2':
    b=B(); bed(b); b.P(1.6,1); nightstand(b); b.pop(); b.P(4,1); wardrobe(b,2.4); b.pop(); b.P(-3,1); shelf(b); b.pop(); b.P(-3,-2,0,-90); piano(b); b.pop(); b.P(2.6,-1.5); tub(b); b.pop(); b.P(5,-1.3); toilet(b); b.pop(); b.P(5.7,-1.3); toilet(b,True); b.pop(); b.P(7,1); vanity(b); b.pop(); shot(b,SP+'f2.png',(1.8,-7,3.4),(1.8,0,.7),lens=26)
if which=='f3':
    b=B(); cabrun(b,3.6,sink=-.8,hob=1); b.P(3.2,0); tallunit(b); b.pop(); b.P(.5,-2.3); island(b); b.pop(); b.P(4,-2.5); dtable(b); 
    for x in(-.8,0,.8): b.P(x,.35,.75,180); placeset(b); b.pop(); b.P(x,.75); dchair(b); b.pop(); b.P(x,-.75,0,180); dchair(b); b.pop()
    b.pop(); b.P(-2.6,-.5); jamon(b); b.pop(); b.P(-3.6,0); tvwall(b); b.pop(); b.P(7.4,-1); treadmill(b); b.pop(); b.P(7.4,-3); desk(b); b.pop(); shot(b,SP+'f3.png',(1.8,-8,3.4),(1.8,-.6,.7),lens=26)
