"""Adinkra, part two: a printing village near Kumasi, 1924.   python village.py [--fast] [--geometry] [--view=in]
Thatched rectangular houses of wattle and daub round a swept yard; bark dye on the fire; cloth pegged out on the ground; your own cloth on a raised board."""
from outdoor import *
X,Y=13.,11.
earth,mud,red,th,odum,pale,cane,cala,rag,iron=[mat(n) for n in('Earth_Yard','Mud_Wall','Clay_Red','Thatch','Wood_Odum','Wood_Pale','Cane','Calabash','Rag_Pad','Iron_Black')]
dye=mat('Dye','42200f',.12); clay=mat('Pot_Clay','6a3f28',.6); sooty=mat('Pot_Soot','2a1f1a',.8); rope=mat('Rope','a58d62',.95); piv={}; R_=random.Random(5)
def dyn(name,loc,rz=0): e=empty(loc,rz,'P_'+name); piv[name]=e; return e
box((X/2,Y/2,-.06),(44,44,.12),earth,'Ground',bevel=0)
def house(x,y,rz,L,D,seed,door,wins=(),veranda=0.):
    """wattle-and-daub house: front along local x at y=0, a doorway, small shuttered windows, red-washed base"""
    e=empty((x,y,0),rz,'house'); H=2.3; T=.24; xs=sorted({0,L,door-.45,door+.45,*[w+s*.32 for w in wins for s in(-1,1)]})
    for a,b in zip(xs,xs[1:]):
        c=(a+b)/2; dr=abs(c-door)<.45; wn=any(abs(c-w)<.32 for w in wins)
        for z0,z1 in([(2.0,H)] if dr else [(0,1.05),(1.7,H)] if wn else [(0,H)]): box((c,T/2,(z0+z1)/2),(b-a+.002,T,z1-z0),mud,'wall',e,bevel=0)
    box((L/2,D-T/2,H/2),(L,T,H),mud,'wall',e,bevel=0); [box((s,D/2,H/2),(T,D-2*T,H),mud,'wall',e,bevel=0) for s in(T/2,L-T/2)]
    for a,b in((0,door-.45),(door+.45,L)): box(((a+b)/2,-.03,.26),(b-a,.12,.52),red,'base',e,bevel=.025)
    [box((s,D/2,.26),(.12,D+.06,.52),red,'base',e,bevel=.025) for s in(-.03,L+.03)]; box((door,.14,1.0),(.86,.05,1.98),odum,'door',e,rot=(0,0,0)); [box((door+s*.47,.02,1.02),(.09,.3,2.04),odum,'jamb',e) for s in(-1,1)]; box((door,.02,2.06),(1.06,.32,.1),odum,'jamb',e); box((door+.3,.10,1.0),(.03,.04,.14),iron,'latch',e)
    for w in wins: box((w,.12,1.375),(.6,.05,.62),odum,'shutter',e); [box((w+s*.34,.0,1.375),(.06,.2,.74),odum,'jamb',e) for s in(-1,1)]; [box((w,.0,z),(.74,.22,.06),odum,'jamb',e) for z in(1.03,1.73)]
    if veranda:
        for i in range(4): px=.15+(L-.3)*i/3; tube([(px,-veranda+.12,0),(px+.02,-veranda+.12,2.0)],.055,odum,'post',e)
        box((L/2,-veranda+.12,2.02),(L,.1,.1),odum,'plate',e); box((L/2,-veranda/2,.09),(L,veranda,.18),red,'step',e,bevel=.03)
    y0=-veranda-.25; yr=D/2; roof(0,L,y0,yr,D+.4,2.0 if veranda else 2.2,4.75,th,e,seed,12)
    for s,f in((0.02,-1),(L-.02,1)): gable(s,.0,yr,D,H-.05,4.45,mud,e,f)
    return e
house(3.2,Y,0,6.4,3.2,1,1.5,(3.2,5.2),1.5); house(0,2.0,pi/2,5.6,3.0,2,3.9,(1.6,)); house(X,8.8,-pi/2,5.4,3.0,3,1.6,(4.0,),1.3)
# fence and gate to the south, and the way home
for a,b in((-.4,5.3),(7.7,13.4)):
    n=int((b-a)/.115)
    for i in range(n): x=a+(b-a)*(i+.5)/n; h=1.55+R_.uniform(-.12,.12); tube([(x,-.7+R_.uniform(-.02,.02),0),(x+R_.uniform(-.03,.03),-.7,h)],.026,cane,'fence',res=1)
    for z in(.5,1.2): tube([(a,-.66,z),((a+b)/2,-.65,z+.02),(b,-.66,z)],.022,odum,'rail',res=1)
for x in(5.3,7.7): tube([(x,-.7,0),(x+.02,-.7,2.35)],.085,odum,'gatepost',res=3)
box((6.5,-.7,2.38),(2.9,.12,.12),odum,'lintel'); box((6.5,-3.6,.012),(2.3,5.6,.024),mat('Floor_Red'),'path',bevel=0)
for x,y,h,s in((-3.8,-2.,8.,11),(16.2,-2.2,7.4,12),(-5.4,9.6,8.8,13),(17.6,11.2,9.2,14),(2.2,17.,8.6,15),(8.0,18.2,9.4,16),(11.8,16.4,8.,17),(1.,-6.4,7.,18),(12.,-6.8,8.2,19)): palm(x,y,h,s,fr=13)
for x,y,h,s in((1.2,10.4,3.,21),(2.2,11.6,2.6,22),(11.8,10.7,3.1,23),(14.4,-1.8,2.8,24),(-1.6,-1.9,3.,25),(-2.4,.4,2.5,26),(3.6,-3.2,2.7,27),(9.7,-3.4,3.,28)): plantain(x,y,h,s)
# ---- the raised board, padded, where you print ----
TX_,TY_,TH=6.5,5.0,.84; W_,D_=1.36,1.06
box((TX_,TY_,TH-.045),(W_,D_,.05),odum,'board',bevel=.01); box((TX_,TY_,TH-.012),(W_-.03,D_-.03,.022),rag,'pad',bevel=.01)
for a in(-1,1): [tube([(TX_+a*(W_/2-.12),TY_+b*(D_/2-.1),0),(TX_+a*(W_/2-.16),TY_+b*(D_/2-.16),TH-.07)],.035,odum,'leg') for b in(-1,1)]; box((TX_+a*(W_/2-.14),TY_,.25),(.05,D_-.25,.06),odum,'leg')
def side(x,w,n):
    box((x,TY_+.02,TH-.06),(w,.84,.045),pale,n,bevel=.008); [tube([(x+a*(w/2-.06),TY_+.02+b*.34,0),(x+a*(w/2-.06),TY_+.02+b*.34,TH-.08)],.024,odum,n) for a in(-1,1) for b in(-1,1)]
side(TX_-1.04,.56,'stampside'); side(TX_+1.02,.52,'dyeside'); TZ=TH-.037
lathe((TX_+1.02,TY_-.08,TZ),[(1e-4,0),(.10,.004),(.155,.03),(.185,.075),(.19,.105),(.182,.107),(.172,.08),(.145,.036),(1e-4,.016)],cala,'bowl',v=40); lathe((TX_+1.02,TY_-.08,TZ),[(1e-4,.072),(.170,.072)],dye,'dye',v=40)
# four carved stamps: a curved piece of calabash, the sign cut proud of it, and a handle of tied sticks. Local -Z is the printing face
carv=mat('Carved','2a160b',.6)
for i,g in enumerate(('akofena','sankofa','adinkrahene','dwennimmen')):
    p=dyn('Stamp_'+g,(TX_-1.04+(-.135 if i%2 else .135),TY_+.12-.37*(i//2),TZ+.119)); p.rotation_euler=(-(pi/2+.52),0,0); R0=.12      # resting on its side, the sign towards you
    pr=[(1e-4,.012)]+[(R0*math.sin(a)/math.sin(1.),.012+R0*.5*(1-math.cos(a))) for a in[.2*k for k in range(1,6)]]; pr+=[(pr[-1][0]-.004,pr[-1][1]+.006)]+[(r*.9,z+.010) for r,z in reversed(pr[1:-1])]+[(1e-4,.022)]
    lathe((0,0,0),pr,cala,'s',p,28); sign(g,.155,.014,carv,'s',p,(0,0,.014),(pi,0,0))
    for k in range(4): a=pi/4+k*pi/2; tube([(.052*math.cos(a),.052*math.sin(a),.036),(.018*math.cos(a),.018*math.sin(a),.105),(.012*math.cos(a),.012*math.sin(a),.20)],.0068,cane,'s',p)
    for z in(.10,.112,.124,.19): lathe((0,0,z),[(.021,-.005),(.0255,0),(.021,.005)],rope,'s',p,16)
# the comb, teeth pointing down (-Z); it draws along local Y
p=dyn('Comb',(TX_+.90,TY_+.24,TZ+.014)); p.rotation_euler=(-pi/2,0,-1.2); box((0,0,.10),(.10,.012,.05),odum,'c',p,bevel=.003); tube([(0,0,.12),(0,0,.25)],.012,odum,'c',p); [tube([(x,0,.08),(x,0,.0)],.0048,odum,'c',p,rad=[1,.6]) for x in(-.036,-.012,.012,.036)]
# ---- the cloth to choose from, on a bench ----
box((TX_-2.3,TY_-1.35,.50),(.55,1.3,.05),odum,'bench',bevel=.012); [box((TX_-2.3+a*.2,TY_-1.35+b*.55,.24),(.06,.06,.48),odum,'bench') for a in(-1,1) for b in(-1,1)]
for i,(n,m) in enumerate((('Fold_White','Cotton_White'),('Fold_Russet','Cotton_Russet'))):
    p=dyn(n,(TX_-2.3,TY_-1.65+i*.6,.527)); [box((0,0,.02+k*.036),(.42-.007*k,.46-.01*k,.034),mat(m),'fold',p,bevel=.013) for k in range(5)]
# ---- the dye: bark, mortar, three stones, fire, big pot ----
FX,FY=10.0,6.4; stone=mat('Hearth_Stone','6b5d50',.95); ash=mat('Ash','8b8178',1.)
lathe((FX,FY,.004),[(1e-4,.02),(.45,.015),(.62,.0)],ash,'ash',v=24); [ball((FX+.36*math.cos(a),FY+.36*math.sin(a),.13),.17,stone,'stone',s=(1,.85,1),seg=10,rot=(0,0,a)) for a in(.5,2.6,4.7)]
pot(FX,FY,.26,1.35,sooty,None,dye); lathe((FX,FY,.26+.5*1.35),[(1e-4,.0),(.29,.004)],dye,'dyepot',v=28); tube([(FX+.1,FY-.05,.93),(FX+.34,FY-.28,1.45)],.016,pale,'paddle')
for a in(1.55,3.65,5.75): [tube([(FX+(.2+.02*k)*math.cos(a+.1*k),FY+(.2+.02*k)*math.sin(a+.1*k),.09),(FX+(.95-.1*k)*math.cos(a+.13*k),FY+(.95-.1*k)*math.sin(a+.13*k),.05)],.034,mat('Palm_Bark'),'log',res=2) for k in(-1,0,1)]
for i in range(9): a=R_.uniform(0,6.3); r=R_.uniform(.02,.2); ball((FX+r*math.cos(a),FY+r*math.sin(a),.07),.035,mat('Embers','ff6a1a',e=4),'EMBER',seg=6)
pot(FX+1.2,FY+1.0,0,1.15,clay); pot(FX+1.75,FY+.35,0,.85,clay); pot(FX-.2,FY+1.75,0,1.0,clay,None,dye)
lathe((FX+1.35,FY-1.25,0),[(1e-4,0),(.2,0),(.2,.08),(.15,.14),(.15,.22),(.24,.36),(.27,.62),(.24,.62),(.2,.4),(1e-4,.34)],odum,'mortar',v=28); tube([(FX+1.3,FY-1.25,.45),(FX+1.62,FY-1.38,1.55)],.035,odum,'pestle',rad=[1.5,.8]); tube([(FX+1.42,FY-1.2,.45),(FX+1.2,FY-.95,1.62)],.035,odum,'pestle',rad=[1.5,.8])
bark=mat('Badie_Bark','6d2f1c',.95)
for i in range(46): a=R_.uniform(0,6.3); r=R_.uniform(0,.42)**1.0; box((FX-1.35+r*math.cos(a),FY-1.0+r*math.sin(a),.04+max(0,.22-r*.5)*R_.random()),(R_.uniform(.1,.24),R_.uniform(.03,.07),.014),bark,'bark',bevel=0,rot=(R_.uniform(-.3,.3),R_.uniform(-.3,.3),R_.uniform(0,6.3)))
def basket(x,y,r,h): lathe((x,y,0),[(1e-4,.01),(r*.8,0),(r,h*.6),(r*1.08,h),(r*1.0,h),(r*.92,h*.55),(r*.75,.03),(1e-4,.03)],mat('Raffia_Mat'),'basket',v=28)
basket(FX-.35,FY-1.75,.27,.26); [box((FX-.35+R_.uniform(-.13,.13),FY-1.75+R_.uniform(-.13,.13),.2+.02*i),(.2,.05,.014),bark,'bark',bevel=0,rot=(R_.uniform(-.4,.4),.2,R_.uniform(0,6))) for i in range(6)]; basket(4.1,9.0,.24,.3)
# ---- other people's cloth, pegged out on the ground, and more on the lines ----
def ground(x,y,rz,w,d,img):
    e=empty((x,y,0),rz,'gc'); m=mat(img,img=img+'.jpg',r=.93); box((0,0,.012),(w+.08,d+.08,.024),rag,'gpad',e,bevel=.008); sheet(lambda u,v:((u-.5)*w,(v-.5)*d,.028+.003*math.sin(u*17+v*9)),24,12,m,'GC',e,both=False)
    for a in range(5): [tube([(w*(a/4-.5)*1.0,b*(d/2+.0),.0),(w*(a/4-.5),b*(d/2+.012),.09)],.009,pale,'peg',e,res=1) for b in(-1,1)]
    return e
ground(3.1,8.35,.06,2.7,1.5,'Adinkra_White'); ground(8.0,8.5,-.05,2.9,1.55,'Adinkra_Russet')
for x,y in((4.75,8.0),): basket(x,y,.0001,.0001)
box((1.95,7.25,.012),(1.5,1.0,.02),mat('Raffia_Mat'),'mat',bevel=0,rot=(0,0,.15)); pot(1.6,7.35,.02,.42,cala,None,dye)
for x in(1.35,1.35): pass
def line(x0,y0,x1,y1,h,items):
    for x,y in((x0,y0),(x1,y1)): tube([(x,y,0),(x+.02,y,h+.12)],.045,odum,'lp',res=3)
    d=Vector((x1-x0,y1-y0,0)); L=d.length; d/=L; sg=lambda t:h-.10*math.sin(pi*t); tube([(x0+(x1-x0)*t,y0+(y1-y0)*t,sg(t)) for t in[i/12 for i in range(13)]],.007,rope,'rope',res=1); n=Vector((-d.y,d.x,0))
    for a,w,l,img in items:
        m=mat(img,img=img+'.jpg',r=.93) if img.startswith('Adinkra') else mat(img); 
        def F(u,v,a=a,w=w,l=l): t=(a+u*w)/L; c=Vector((x0,y0,0))+d*(a+u*w); return tuple(c+n*(.045*math.sin(u*15+a)*(.3+.7*v))+Vector((0,0,sg(t)-l*v)))
        sheet(F,28,8,m,'cloth',uv=(lambda u,v:(u,1-v)) if img.startswith('Adinkra') else (lambda u,v,w=w,l=l:(u*w/.5,-v*l/.5)))
line(1.0,3.0,1.0,7.0,2.05,[(.35,1.5,1.45,'Adinkra_Clay'),(2.15,1.5,1.35,'Cotton_Russet')]); line(11.9,1.6,11.9,4.4,2.05,[(.45,1.8,1.4,'Adinkra_Russet')])
tube([(5.4,6.55,0),(5.4,6.55,2.2)],.045,odum,'lp',res=3); tube([(7.6,6.55,0),(7.6,6.55,2.2)],.045,odum,'lp',res=3); tube([(5.4,6.55,2.1),(6.5,6.55,2.07),(7.6,6.55,2.1)],.009,rope,'rope',res=1)      # an empty line, ready for your cloth
# ---- things of 1924: hurricane lamp, enamel basin, kerosene tin, water jars, stools, hens' basket ----
enam=mat('Enamel','e9e8e2',.25,coat=1); blue=mat('Enamel_Blue','2f4f8a',.25,coat=1)
def lantern(x,y,z): cyl((x,y,z+.03),.075,.06,iron,'lan',bevel=.01); lathe((x,y,z),[(.035,.07),(.055,.12),(.05,.19),(.03,.22)],mat('Lamp_Glass','d8cfae',.08,coat=1),'lan',v=16); cyl((x,y,z+.25),.045,.05,iron,'lan',r2=.03,v=16); [tube([(x+s*.07,y,z+.05),(x+s*.085,y,z+.16),(x+s*.05,y,z+.27)],.006,iron,'lan',res=1) for s in(-1,1)]; tube([(x-.05,y,z+.28),(x-.03,y,z+.37),(x+.03,y,z+.37),(x+.05,y,z+.28)],.004,iron,'lan',res=1)
lantern(TX_-1.2,TY_-.28+.62,TZ) if 0 else None; box((8.6,9.55,.42),(.5,.4,.04),pale,'crate'); box((8.6,9.55,.2),(.46,.36,.4),pale,'crate'); lantern(8.6,9.55,.44)
lathe((9.3,8.95,.0),[(1e-4,0),(.16,0),(.25,.12),(.275,.125),(.275,.133),(.245,.13),(.155,.012),(1e-4,.012)],enam,'basin',v=32); lathe((9.3,8.95,0),[(.272,.124),(.28,.129),(.272,.134)],blue,'basin',v=32)
box((11.2,9.0,.18),(.24,.24,.36),mat('Tin','8f8a7d',.4,.8),'tin',bevel=.012); cyl((11.2,9.0,.37),.03,.03,iron,'tin')
def lowstool(x,y,rz): e=empty((x,y,0),rz,'ls'); box((0,0,.27),(.42,.24,.035),odum,'ls',e,bevel=.012); box((0,0,.02),(.38,.22,.035),odum,'ls',e,bevel=.01); [box((a*.13,0,.145),(.04,.18,.22),odum,'ls',e,bevel=.008) for a in(-1,1)]
lowstool(4.9,7.35,.3); lowstool(9.55,7.75,1.2); lowstool(8.85,5.6,.4); lowstool(5.0,9.75,0)
pot(.75,1.3,0,1.05,clay); pot(1.45,1.0,0,.8,clay); basket(12.2,5.3,.3,.35)
for i in range(7): tube([(12.45+.02*i,.6+.13*i,.05+.0*i),(12.3,.6+.13*i,1.7+R_.uniform(-.2,.2))],.03,mat('Palm_Bark'),'wood',res=1)
pts=dict(Spawn=((6.5,1.4,0),pi/2),Board=((TX_,TY_,TH),-pi/2),Dye=((TX_+1.02,TY_-.08,TZ+.072),-pi/2),Stand=((TX_,TY_-.95,0),pi/2),Cloths=((TX_-2.3,TY_-1.35,.75),0),Pot=((FX,FY,1.05),pi),Fire=((FX,FY,.1),0),Line=((6.5,6.55,2.07),-pi/2),Gate=((6.5,-.7,1.2),pi/2),Stamps=((TX_-1.04,TY_,TZ+.3),-pi/2),Say=((6.5,6.1,1.6),-pi/2))
cams={'in':((6.5,1.3,1.65),(6.5,8,1.35),17),'print':((6.5,3.9,1.65),(6.5,5.1,.9),19),'dye':((7.6,4.2,1.6),(10.2,6.6,.7),24),'west':((8.2,3.2,1.6),(1.5,7.0,1.2),18),'stamps':((5.75,4.2,1.35),(5.46,5.05,.95),30),'gate':((6.5,7.4,1.6),(6.5,-1,1.4),18)}
sky('Sky_Village.jpg',1.15); light(4.0,(1,.90,.74),(.62,-.55,.95),'Sky_Village.jpg',1.25)
def bb(x,y,w,d,p=.2): return dict(min=u3((x-w/2-p,y-d/2-p,0)),max=u3((x+w/2+p,y+d/2+p,2)))
if __name__=='__main__': finish('Printing',piv,[(x,y,z) for x in(.8,2.8,4.8,6.5,8.4,10.4,12.2) for y in(.2,2.2,4.,6.,7.6,9.4) for z in(.5,1.65,2.2)],(6.5,4.0,1.6),pts,cams,('Stamp','Comb'),floor=[dict(min=u3((1.3,.1,0)),max=u3((11.6,9.2,0)))],block=[dict(pos=u3((x,y,0)),r=r) for x,y,r in((FX,FY,1.0),(FX+1.35,FY-1.25,.5),(FX-1.35,FY-1.0,.6),(FX+1.2,FY+1.,.6),(FX-.2,FY+1.75,.55),(4.9,7.35,.4),(9.55,7.75,.4),(8.85,5.6,.4),(FX-.35,FY-1.75,.4))],blockBoxes=[bb(TX_,TY_,W_+1.7,D_),bb(TX_-2.3,TY_-1.35,.55,1.3),bb(3.1,8.35,2.8,1.6),bb(8.,8.5,3.,1.65),bb(1.95,7.25,1.5,1.),bb(6.5,6.55,2.2,.05,.1)],exposure=1.25,ambient=1.15,extra={'Dye':dict(metal=1.)})
