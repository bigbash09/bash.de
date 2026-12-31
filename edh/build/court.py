"""Adinkra, part one: a courtyard at the Asante court, Kumasi, 1817.   python court.py [--fast] [--geometry] [--view=in,east]
Rectangular rooms round a court, open fronts on columns, burnished red below, white relief above, steep thatch (see preview notes in README)."""
from outdoor import *
X,Y=12.,11.                                              # the open court: x 0..12, y 0..11; you arrive at the south, facing north (+y)
earth,red,redr,white,relief,wfl,th,odum,cane=[mat(n) for n in('Earth_Yard','Clay_Red','Relief_Red','Clay_White','Relief_White','Floor_Red','Thatch','Wood_Odum','Cane')]
gold=mat('Gold','e2ab3c',.28,1); brass=mat('Brass','c08a3a',.34,1); silver=mat('Blade','b9bcc2',.3,1); dark=mat('Room_Dark','2a1c14',.95); hide_=mat('Drum_Skin','d9c3a0',.7); piv={}
def dyn(name,loc,rz=0): e=empty(loc,rz,'P_'+name); piv[name]=e; return e
box((X/2,Y/2,-.06),(40,40,.12),earth,'Ground',bevel=0)
def wing(x,y,rz,L,seed,cols=4,D=2.5):
    """a room with an open front; its front edge runs along local x at y=0 and it reaches back to y=D"""
    e=empty((x,y,0),rz,'wing'); H=.42
    box((L/2,D/2+.05,H/2),(L,D+.1,H),redr,'plinth',e,bevel=.02); box((L/2,-.20,.1),(1.5,.42,.2),red,'step',e,bevel=.02); box((L/2,D/2,H+.004),(L-.1,D-.1,.012),wfl,'floor',e,bevel=0)
    box((L/2,D+.1,1.75),(L,.24,3.5),white,'back',e,bevel=0); box((L/2,D-.035,H+.45),(L-.2,.05,.9),redr,'dado',e,bevel=.01); box((L/2,D-.03,H+1.75),(L-.2,.03,1.5),relief,'panel',e,bevel=.008)
    for s in(.11,L-.11): box((s,D/2+.1,1.6),(.22,D,3.2),white,'side',e,bevel=0); box((s+(.13 if s<1 else -.13),D/2,H+.45),(.04,D-.3,.9),redr,'dado',e,bevel=.01)
    for i in range(cols):
        cx=.24+(L-.48)*i/(cols-1); box((cx,.2,H+.42),(.46,.42,.84),redr,'col',e,bevel=.03); box((cx,.2,H+1.5),(.36,.33,1.4),relief,'col',e,bevel=.03); box((cx,.2,H+2.27),(.5,.44,.16),white,'cap',e,bevel=.03)
    box((L/2,.2,H+2.45),(L,.36,.24),white,'beam',e,bevel=.02); box((L/2,.0,H+2.45),(L-.06,.05,.13),redr,'beam',e,bevel=.01)
    for i in range(int(L/.7)): box((.4+i*.7,D/2,H+2.62),(.07,D,.07),odum,'rafter',e,bevel=0)
    roof(0,L,-.35,D/2,D+.45,H+2.55,5.6,th,e,seed)
    for s,f in((.0,-1),(L,1)): gable(s,-.35,D/2,D+.45,H+2.5,5.5,th,e,f)
    return e
wing(1.6,Y,0,8.8,1,5); wing(0,1.7,pi/2,7.6,2,4); wing(X,9.3,-pi/2,7.6,3,4)
# the south side: a wall with a gateway behind you
for a,b in((-.2,4.6),(7.4,12.2)): box(((a+b)/2,-.55,1.05),(b-a,.34,2.1),white,'wall',bevel=.03); box(((a+b)/2,-.55,.42),(b-a+.02,.42,.84),redr,'wall',bevel=.03); box(((a+b)/2,-.55,2.2),(b-a+.1,.62,.18),th,'cope',bevel=.05)
for x in(4.6,7.4): box((x,-.55,1.4),(.6,.6,2.8),relief,'gatepost',bevel=.04); box((x,-.55,2.88),(.76,.76,.16),white,'gatepost',bevel=.04)
for x,y,sx,sy in((-.2,.6,.34,2.3),(12.2,.6,.34,2.3),(.5,10.9,2.3,.34),(11.4,10.9,2.3,.34)): box((x,y,1.05),(sx,sy,2.1),white,'wall',bevel=.03); box((x,y,.42),(sx+.08,sy+.08,.84),redr,'wall',bevel=.03); box((x,y,2.2),(sx+.28,sy+.28,.18),th,'cope',bevel=.05)
for x,y,h,s in((-4.6,-2.4,7.4,1),(16.4,-1.8,8.2,2),(-5.2,12.6,8.8,3),(17.2,13.6,8.,4),(4.,17.2,9.2,5),(9.4,17.8,8.4,6),(3.4,-6.2,7.,7),(9.6,-7.4,8.4,8)): palm(x,y,h,s,fr=13)
for x,y,h,s in((13.9,-2.6,2.9,1),(-2.1,-2.3,3.,2),(6.0,-6.,2.7,3)): plantain(x,y,h,s)
box((6,-3.4,.02),(2.6,5.4,.02),wfl,'path',bevel=0)
# ---- state umbrellas, turning over the court ----
def umbrella(n,x,y,h,R,img,fin):
    cyl((x,y,h/2),.035,h,odum,'pole',v=12); cyl((x,y,.12),.16,.24,odum,'foot',v=16,bevel=.02); p=dyn(n,(x,y,h)); m=mat(img,img=img+'.jpg',r=.6); k=16
    def F(u,v): a=2*pi*u; f=1+.03*math.cos(a*k/1)*v; r=R*min(v/.72,1)*f; return (r*math.cos(a),r*math.sin(a),(.55*(1-(min(v/.72,1))**1.7)) if v<=.72 else -(v-.72)/.28*.42+.02*math.sin(a*k))
    sheet(F,48,10,m,n,p); lathe((0,0,.52),[(1e-4,.0),(.05,.0),(.02,.06),(.06,.12),(.02,.2),(1e-4,.21)],gold,n,p,16); fin(p)
    for i in range(8): a=2*pi*i/8; tube([(0,0,.42),(R*.98*math.cos(a),R*.98*math.sin(a),.01)],.012,cane,n,p,res=1)
def f_bird(p): ball((0,0,.82),.09,gold,'f',p,(1.5,.8,.9)); tube([(.09,0,.86),(.15,0,.97),(.06,0,1.02)],.028,gold,'f',p); tube([(-.1,0,.82),(-.26,0,.9)],.03,gold,'f',p)
def f_eleph(p): ball((0,0,.84),.1,gold,'f',p,(1.4,.9,1)); [cyl((a,b,.75),.026,.12,gold,'f',p,v=10) for a in(-.08,.08) for b in(-.05,.05)]; tube([(.13,0,.88),(.22,0,.84),(.24,0,.74),(.27,0,.72)],.022,gold,'f',p)
def f_crescent(p): tube([(.13*math.cos(a),0,.88+.13*math.sin(a)) for a in[pi*(1.02+.96*i/14) for i in range(15)]],.028,gold,'f',p,rad=[.3+.9*math.sin(pi*i/14) for i in range(15)])
umbrella('Umbrella_1',2.6,8.7,3.55,1.45,'Silk_A',f_bird); umbrella('Umbrella_2',9.4,8.9,3.7,1.5,'Silk_B',f_eleph); umbrella('Umbrella_3',10.4,2.2,3.35,1.3,'Silk_C',f_crescent)
# ---- drums, stools, gold ----
def drum(x,y,rz,h=1.05,r=.27):
    e=empty((x,y,0),rz,'drum'); e.rotation_euler=(-.22,0,rz); lathe((0,0,0),[(1e-4,0),(.13,0),(.13,.06),(.1,.12),(.1,.34),(.15,.44),(r*.9,h*.62),(r,h*.82),(r*.95,h),(1e-4,h)],odum,'drum',e); lathe((0,0,0),[(1e-4,h+.012),(r*.98,h+.01),(r*1.0,h-.03),(r*.97,h-.05)],hide_,'drum',e)
    for i in range(8): a=2*pi*i/8; tube([(r*math.cos(a),r*math.sin(a),h-.03),((r+.035)*math.cos(a),(r+.035)*math.sin(a),h-.14),((r+.09)*math.cos(a),(r+.09)*math.sin(a),h-.10)],.013,cane,'peg',e,res=1)
    for z in(h*.7,h*.76): lathe((0,0,0),[(r*.985,z),(r*1.03,z+.012),(r*.985,z+.024)],brass,'band',e)
drum(5.35,9.55,.1); drum(6.05,9.55,-.1); drum(6.8,9.7,-.3,.8,.2); [tube([(5.55+i*.14,9.1,.03),(5.6+i*.14,9.22,.3),(5.63+i*.14,9.2,.34)],.012,odum,'stick') for i in range(2)]
def stool(x,y,rz,m=odum,s=1.):
    e=empty((x,y,.43 if y>10 else 0),rz,'stool'); e.scale=(s,s,s); box((0,0,.03),(.5,.26,.06),m,'st',e,bevel=.012)
    def seat(u,v): a=(u-.5)*2; return (.32*a,(v-.5)*.30,.33+.13*a*a)
    sheet(seat,14,2,m,'st',e,fit=False); sheet(lambda u,v:(.32*(u-.5)*2,(v-.5)*.30,.295+.13*((u-.5)*2)**2),14,2,m,'st',e,fit=False)
    for s_ in(-1,1):
        me=bpy.data.meshes.new('e'); P=[(.32*a,s_*.15,z+.13*a*a) for a in[i/7-1 for i in range(15)] for z in(.295,.33)]; me.from_pydata(P,[],[(2*i,2*i+2,2*i+3,2*i+1) if s_<0 else (2*i+1,2*i+3,2*i+2,2*i) for i in range(14)]); new(me,m,'st',(0,0,0),(0,0,0),e)
        tube([(s_*.2,-.0,.05),(s_*.17,0,.18),(s_*.24,0,.36)],.032,m,'st',e)
    cyl((0,0,.19),.055,.3,m,'st',e,v=16); [tube([(sx*.06,0,.06),(sx*.13,0,.17),(sx*.05,0,.30)],.018,m,'st',e) for sx in(-1,1)]
stool(4.0,11.9,0); stool(5.4,12.1,.1); stool(8.0,12.0,-.1); stool(6.7,12.25,0,gold.copy() if 0 else odum)
def table_low(x,y,z): box((x,y,z+.2),(1.1,.5,.05),odum,'lt',bevel=.01); [box((x+a*.48,y+b*.19,z+.09),(.06,.06,.18),odum,'lt') for a in(-1,1) for b in(-1,1)]
table_low(9.35,12.0,.43); random.seed(4); z=.43+.225
for i,(a,b) in enumerate([(-.38,.05),(-.1,-.05),(.2,.06)]): lathe((9.35+a,12.+b,z),[(1e-4,.0),(.05,0),(.1,.05),(.12,.11),(.115,.11),(.09,.05),(1e-4,.02)],brass,'bowl',v=20); [ball((9.35+a+random.uniform(-.06,.06),12.+b+random.uniform(-.06,.06),z+.06+random.uniform(0,.03)),.018,gold,'nug',seg=6) for _ in range(12)]
lathe((9.77,12.,z),[(1e-4,0),(.07,0),(.075,.05),(.055,.08),(.075,.12),(.07,.2),(.02,.24),(.02,.27),(1e-4,.275)],brass,'kuduo',v=20)
for x,y in((1.0,10.2),(10.95,10.1),(-.9,2.6)): pot(x,y,.42 if x<0 else 0,.95,mat('Pot_Clay','6a3f28',.6))
for x,y,rz in((6.,8.9,0),): box((x,y,.006),(2.4,1.7,.012),mat('Raffia_Mat'),'mat',bevel=0,rot=(0,0,rz))
# ---- six signs on low clay plinths, cast like goldweights ----
PL=dict(akofena=(1.9,3.0,0.),sankofa=(1.9,5.4,-.0),rings=(3.0,7.45,-.5),ram=(9.0,7.45,pi+.5),gye=(10.1,5.4,pi),nyame=(10.1,3.4,pi)); PH=1.02
for n,(x,y,f) in PL.items():
    e=empty((x,y,0),f,'pl'); box((0,0,.06),(.62,.62,.12),red,'pl',e,bevel=.02); box((0,0,.52),(.46,.46,.84),redr,'pl',e,bevel=.02); box((0,0,.98),(.56,.56,.08),white,'pl',e,bevel=.02)
def on(n,name,z=0,off=(0,0)): x,y,f=PL[n]; v=Matrix.Rotation(f,4,'Z')@Vector((*off,0)); return dyn(name,(x+v.x,y+v.y,PH+z),f)                    # local +X looks at the middle of the court
def sword(p,s):
    """a curved state sword, hilt at the bottom; the blade leans to one side"""
    def B(u,v): t=v; w=(.028+.05*t-.045*max(t-.8,0)/.2)*(1); c=.10*t*t; return (.0,s*(c+(u-.5)*2*w),.16+.36*t)
    for d in(-1,1):
        def Bd(u,v,d=d): x,y,z=B(u,v); return (d*.006*(1-abs(u-.5)*1.7),y,z)
        sheet(Bd,4,12,silver,'sword',p,fit=False)
    for z in(.02,.13): ball((0,0,z),.038,gold,'sword',p,(.8,1,.9),14)
    cyl((0,0,.075),.016,.09,gold,'sword',p,v=12); lathe((0,0,.15),[(1e-4,0),(.035,0),(.03,.02),(1e-4,.022)],gold,'sword',p,16)
for i,s in((1,1),(2,-1)): p=on('akofena','Sword_%d'%i,.075,(-.02*s,-.13*s)); sword(p,s); p.rotation_euler=(-.52*s,0,PL['akofena'][2])        # crossed; the script lays the second one down first
x,y,f=PL['akofena']; box((x-.02,y,PH+.03),(.14,.42,.06),odum,'rest',bevel=.02,rot=(0,0,f))
p=on('sankofa','Bird_Body',.0); ball((0,0,.24),.13,brass,'b',p,(.72,1.35,.85),24); [tube([(0,s*.05,.15),(.0,s*.055,.03)],.013,brass,'b',p) for s in(-1,1)]; [tube([(-.03,s*.05,.02),(.0,s*.055,.022),(.05,s*.06,.018)],.011,brass,'b',p) for s in(-1,1)]; [tube([(0,-.12,.27),(dx,-.24,.33+dz),(dx*1.4,-.30,.44+dz)],.018,brass,'b',p) for dx,dz in((-.05,0),(0,.04),(.05,0))]
for s in(-1,1): [tube([(s*.088,.06-.05*i,.27-.02*i),(s*.1,-.02-.05*i,.24-.02*i),(s*.075,-.1-.03*i,.25-.02*i)],.012,brass,'b',p) for i in range(3)]
lathe((0,0,.0),[(1e-4,0),(.13,0),(.12,.022),(1e-4,.024)],brass,'b',p)
h=on('sankofa','Bird_Head',.30,(0,.12)); tube([(0,0,-.02),(0,.045,.07),(0,.03,.15),(0,.05,.2)],.03,brass,'h',h,rad=[1.35,1.05,.9,1.]); ball((0,.065,.215),.042,brass,'h',h,(.85,1.15,.95),16); cyl((0,.128,.21),.016,.07,gold,'h',h,rot=(-pi/2,0,0),r2=.002,v=12); [ball((s*.032,.08,.225),.008,mat('Eye','1a120c',.3),'h',h,seg=8) for s in(-1,1)]; [ball((0,.045-.02*i,.262),.011,gold,'h',h,seg=8) for i in range(3)]
for i,(r0,r1) in enumerate([(.0,.055),(.095,.14),(.18,.225)]): p=on('rings','Ring_%d'%(i+1),.27); lathe((0,0,0),[(max(r0,1e-4),-.022),(r1,-.022),(r1+.006,0),(r1,.022),(max(r0,1e-4),.022),(max(r0-.006,1e-4),0),(max(r0,1e-4),-.022)],brass if i%2 else gold,'ring',p,48,rot=(0,pi/2,0))
x,y,f=PL['rings']; box((x-.07*math.cos(f),y-.07*math.sin(f),PH+.02),(.09,.34,.04),odum,'rest',bevel=.01,rot=(0,0,f)); cyl((x-.05*math.cos(f),y-.05*math.sin(f),PH+.15),.012,.26,brass,'rest',v=10)
p=on('ram','Ram',.0); ball((-.04,0,.215),.115,brass,'r',p,(1.45,.84,.88),24); [cyl((a-.03,b_,.075),.015,.15,brass,'r',p,r2=.021,v=12) for a in(-.1,.1) for b_ in(-.045,.045)]; tube([(.05,0,.25),(.12,0,.30),(.165,0,.325)],.05,brass,'r',p,rad=[1.3,1,.85]); ball((.185,0,.325),.05,brass,'r',p,(1.15,.82,.9),18); ball((.238,0,.29),.03,brass,'r',p,(1.25,.85,.8),14); tube([(-.2,0,.25),(-.235,0,.18)],.014,brass,'r',p); [ball((.215,s*.035,.342),.007,mat('Eye','1a120c',.3),'r',p,seg=8) for s in(-1,1)]
for s in(-1,1): tube([(.150+.0035*i,s*(.074+(.058-.0021*i)*math.cos(t)),.352+(.058-.0021*i)*math.sin(t)) for i,t in enumerate([2.45-i*.36 for i in range(22)])],.021,gold,'r',p,res=3,rad=[.7]+[1.1-.042*i for i in range(21)])      # curls you can read from the front, like the sign
random.seed(2); [ball((-.04+.165*math.cos(a_)*math.cos(e_),.095*math.sin(a_)*math.cos(e_),.215+.1*math.sin(e_)),.022,brass,'r',p,seg=8) for a_,e_ in[(random.uniform(.8,5.5),random.uniform(-.3,1.3)) for _ in range(46)]]
lathe((0,0,0),[(1e-4,0),(.2,0),(.19,.022),(1e-4,.024)],brass,'r',p,32)
for n,g in(('gye','gye-nyame'),('nyame','nyame-biribi-wo-soro')):                              # cast plates, only to look at and hear
    p=on(n,'Sacred_'+n,.33); lathe((0,0,0),[(1e-4,-.012),(.27,-.012),(.285,0),(.27,.012),(1e-4,.012)],odum,'s',p,40,rot=(0,pi/2,0)); lathe((0,0,0),[(.262,.012),(.276,.022),(.286,.006)],gold,'s',p,48,rot=(0,pi/2,0)); sign(g,.40,.024,gold,'s',p,(.010,0,0),(pi/2,0,pi/2)); x,y,f=PL[n]; box((x-.0,y,PH+.03),(.1,.3,.06),odum,'rest',bevel=.01,rot=(0,0,f))
# ---- the reading wall: four messages at the north, four signs to set beside them ----
for i in range(4): x=3.55+i*1.63; box((x,10.62,1.02),(.52,.30,.06),odum,'desk',bevel=.012); box((x,10.66,.5),(.12,.12,1.),odum,'desk',bevel=.01); R_=lathe((x,10.6,1.05),[(1e-4,0),(.125,0),(.13,.012),(.118,.014),(1e-4,.008)],mat('Calabash'),'dish',v=28)
for i,g in enumerate(('dwennimmen','akofena','adinkrahene','sankofa')):
    p=dyn('Token_'+g,(4.9+i*.62,7.25,.96)); lathe((0,0,0),[(1e-4,0),(.10,0),(.112,.01),(.10,.022),(1e-4,.024)],mat('Calabash'),'t',p,36); sign(g,.145,.012,mat('Carved','2a160b',.7),'t',p,(0,0,.023),(0,0,0))
box((5.83,7.25,.92),(2.5,.42,.06),odum,'bench',bevel=.015); [box((5.83+a*1.05,7.25+b*.13,.45),(.08,.08,.9),odum,'bench',bevel=.01) for a in(-1,1) for b in(-1,1)]
# ---- two families, two cloths ----
for i,(n,m) in enumerate((('Cloth_White','Cotton_White'),('Cloth_Russet','Cotton_Russet'))):
    p=dyn(n,(.98,4.05-.0+i*.95+3.2-3.2,1.06),0); q=p
    for k in range(5): box((0,0,.02+k*.033),(.36-.006*k,.44-.008*k,.031),mat(m),'fold',p,bevel=.012)
    x_=.98; y_=4.05+i*.95
box((.98,4.52,1.03),(.44,1.5,.05),odum,'shelf',bevel=.012); [box((.98+a*.17,4.52+b*.66,.5),(.06,.06,1.02),odum,'shelf',bevel=.01) for a in(-1,1) for b in(-1,1)]
for n,y in(('Russet',3.12),('White',5.5)):                                                # the same two cloths, open, for the beams of the west room
    p=dyn('Hang_'+n,(-.02,y,2.72)); m_=mat('Adinkra_'+n,img=f'Adinkra_{n}.jpg',r=.92); sheet(lambda u,v:(.035*math.sin(u*19)*(.4+.6*v),(u-.5)*1.72,-1.45*v),36,8,m_,'hang',p,uv=lambda u,v:(u,1-v))
pts=dict(Spawn=((6.,1.2,0),pi/2),Akofena=((1.9,3.0,PH),0),Sankofa=((1.9,5.4,PH),0),Rings=((3.0,7.45,PH),-.5),Ram=((9.0,7.45,PH),pi+.5),Gye=((10.1,5.4,PH),pi),Nyame=((10.1,3.4,PH),pi),Centre=((6.,5.2,0),pi/2),Tokens=((5.83,7.25,1.),-pi/2),Funeral=((-.02,3.12,2.0),0),Joy=((-.02,5.5,2.0),0),Cloths=((.98,4.52,1.05),0),Travel=((6.,6.2,1.5),-pi/2))
for i,g in enumerate(('akofena','sankofa','adinkrahene','dwennimmen')): pts['Place_'+g]=((3.55+i*1.63,10.6,1.065),-pi/2)
cams={'sw':((3.0,2.6,1.55),(1.9,3.0,1.2),30),'rm':((8.15,6.6,1.5),(9.,7.45,1.2),44),'tk':((6.0,6.1,1.6),(6.,8.2,.95),24),'in':((6,.9,1.65),(6,8,1.5),17),'east':((3.6,3.2,1.6),(11,7,1.4),18),'west':((8.5,3.,1.6),(0,5.6,1.5),18),'st':((3.3,4.2,1.5),(1.6,4.3,1.15),24),'ram':((7.9,6.4,1.5),(9.2,7.6,1.2),28),'north':((6,6.9,1.6),(6,11,1.3),18),'back':((6,7,1.6),(6,-3,1.6),18)}
sky('Sky_Kumasi.jpg',1.15); light(4.2,(1,.93,.80),(-.55,-.62,1.05),'Sky_Kumasi.jpg',1.25)
def bb(x,y,w,d,p=.22): return dict(min=u3((x-w/2-p,y-d/2-p,0)),max=u3((x+w/2+p,y+d/2+p,2)))
finish('Kumasi',piv,[(x,y,z) for x in(.6,2.6,4.6,6.,7.6,9.4,11.4) for y in(.3,2.2,4.2,6.2,8.2,10.) for z in(.5,1.65,2.2)],(6,5.4,1.6),pts,cams,('Sword','Bird','Ring','Ram','Sacred'),floor=[dict(min=u3((.5,.3,0)),max=u3((11.5,10.2,0)))],block=[dict(pos=u3((x,y,0)),r=.52) for x,y,_ in PL.values()]+[dict(pos=u3((x,y,0)),r=r) for x,y,r in((2.6,8.7,.3),(9.4,8.9,.3),(10.4,2.2,.3),(5.35,9.55,.5),(6.05,9.55,.5),(6.8,9.7,.4),(1.0,10.2,.5),(10.95,10.1,.5))],blockBoxes=[bb(5.83,7.25,2.5,.42),bb(.98,4.52,.44,1.5),bb(6.,10.6,5.6,.3)],exposure=1.25,ambient=1.15)
