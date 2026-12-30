# Lays the steps out as whiteboard elements (out/*.json).   python board.py
import json,os,shutil,textwrap
from content import *
W=276;GAP=64;els=[];n=0
def add(**k):
    global n;n+=1;i=f'e{n}';els.append((i,k));return i
def lines(t,w,px=8.3):return sum(len(textwrap.wrap(p.replace('*',''),max(4,int(w/px)))) or 1 for p in t.split('\n'))
def words(s):return f"**{s[0]}**\n{s[1]}"+(f"\n*{s[2]}*" if s[2] else '')
def height(s):return round(lines(words(s),W-36)*21.6+30)
box={}
def block(s,x,y,h=None):
    h=h or height(s);i=add(type='shape',kind='rounded',x=x,y=y,w=W,h=h,color=s[3],size='body',textAlign='left',text=words(s));box[i]=(x,y,W,h);return i
def shape(kind,x,y,w,h,t,color='gray',size='body',**k):
    i=add(type='shape',kind=kind,x=x,y=y,w=w,h=h,color=color,size=size,text=t,**k);box[i]=(x,y,w,h);return i
def section(x,y,w,h,t):
    i=add(type='container',x=x,y=y,w=w,h=h,text=t);box[i]=(x,y,w,h);return i
def text(x,y,t,size='body',wrap=None,**k):return add(type='text',x=x,y=y,text=t,size=size,**({'wrap':wrap} if wrap else {}),**k)
def arrow(a,b,label=None,bends=None,**k):
    d=dict(type='arrow',**{'from':a,'to':b})
    if label:d['label']=label
    if bends:d['bends']=bends
    d.update(k);return add(**d)
STEPS=['Immerse','Discover','Understand','Make','Reflect','Earned'];LAB=330;WW=24+LAB+6*W+5*GAP+48+24
def colx(x,i):return x+24+LAB+i*(W+GAP)+(24 if i>=1 else 0)+(24 if i>=2 else 0)
def row(x,y,s):
    """One stage: five steps left to right, then what is earned. Returns first block, last block, bottom."""
    T=124;hs=[sum(height(b) for b in c)+(24 if i==1 else 64)*(len(c)-1) for i,c in enumerate(s['c'])];H=T+max(max(h for i,h in enumerate(hs) if i!=1),hs[1]+24)+24
    section(x,y,WW,H,s['n'])
    text(x+24,y+24,s['t'],'large',LAB-40);k=lines(s['t'],LAB-40,14.5)
    text(x+24,y+34+38*k,f"{s['p']}\n{s['m']}\n{s['b']}",'body',LAB-40)
    text(x+24,y+34+38*k+24*(1+lines(s['p'],LAB-40)+1)+10,f"**The question**\n{s['q']}"+(f"\n\n{s['note']}" if s.get('note') else ''),'body',LAB-50)
    for i,t in enumerate(STEPS):text(colx(x,i),y+20,t,'large')
    sub=section(colx(x,1)-24,y+T-24,W+48,hs[1]+48,s['any'])
    cols=[]
    for i,c in enumerate(s['c']):
        yy=y+T;ids=[]
        for b in c:ids.append(block(b,colx(x,i),yy));yy+=height(b)+(24 if i==1 else 64)
        cols.append(ids)
        if i!=1:
            for a,b in zip(ids,ids[1:]):arrow(a,b,fromSide='bottom',toSide='top')
    ends=[(cols[0][-1],sub),(sub,cols[2][0]),(cols[2][-1],cols[3][0]),(cols[3][-1],cols[4][0]),(cols[4][-1],cols[5][0])]
    for a,b in ends:
        # into and out of the stack: level with the block outside it
        if b==sub:arrow(a,[box[sub][0],box[a][1]+box[a][3]/2],fromSide='right')
        elif a==sub:arrow([box[sub][0]+box[sub][2],box[b][1]+box[b][3]/2],b,toSide='left')
        else:arrow(a,b,fromSide='right',toSide='left')
    return cols,y+H
# ---- heading and key
X2=WW+140;TOTAL=X2+WW
text(0,0,'Every step in the VR','huge')
text(0,146,'You arrive in the gallery, pick a world, learn by doing, make something, and bring it home. The Bauhaus takes you from newcomer to master in five stages. Adinkra takes you from a royal court to a printing yard. Both follow the same five steps, so visitors learn how to learn once. No sign-in, no quiz, no score.','large',2000)
kx=2300
for i,(c,t,d) in enumerate([(B,'Explore','Pick it up, open it, try it'),(O,'Challenge','Show that you have learnt it'),(Y,'Make','Build something of your own'),(E,'Earned','Saved in your passport'),(G,'Arrive, look, listen','No task, or no wrong answer')]):
    shape('rounded',kx+i*(W+24),150,W,96,f'**{t}**\n{d}',c,textAlign='left')
text(kx,100,'What the colours mean','large')
# ---- gallery
gy=480;text(0,gy-120,'The gallery','title')
gs=section(0,gy,TOTAL,430,'Before you travel: about 2 minutes, or straight to G8 if you have been here before')
ids=[];x=24;cy=gy+225;st=(TOTAL-48-12*W)/11
for s in GALLERY:
    if s[0]=='?':ids.append(shape('diamond',x+18,cy-85,W-36,170,s[1]))
    else:h=height(s);ids.append(block(s,x,cy-h/2))
    x+=W+st
for i,(a,b) in enumerate(zip(ids,ids[1:])):arrow(a,b,{1:'yes',9:'yes'}.get(i),fromSide='right',toSide='left')
arrow(ids[1],ids[8],'no',['v',-150])
arrow(ids[9],ids[8],'no: coming soon',['v',150])
# ---- the two worlds
wy=gy+430+190;HX=24+LAB+W/2
def world(x,t,can):
    h=shape('rounded',x,wy,HX*2,190,t,'gray','title');text(x+HX*2+56,wy-4,'By the end you can','large');text(x+HX*2+56,wy+44,'\n'.join('- '+c for c in can),'large');return h
hb=world(0,'The Bauhaus: earn your place as a master',['Use contrast to make a form visible (1.9)','Explain why simple shapes can be repeated (2.5)','Take away what an object does not need (3.5)','Lay out a page so one thing reads first (4.5)','Tell where the school’s ideas went, and why (5.5)'])
ha=world(X2,'Adinkra: print a cloth that speaks',['Follow a shape to its idea and its saying (A9)','Match four symbols to what they mean (A10)','Tell a mourning cloth from a festive one (A11)','Print a cloth and say its message (A16)'])
off=gy+430+80-cy
arrow(ids[-1],ha,'Adinkra',['v',off]);arrow(ids[-1],hb,'The Bauhaus',['v',off])
y=wy+190+100;prev=None;ry=y
for s in STAGES:
    cols,bot=row(0,y,s)
    if prev:
        b=box[prev[0]];arrow(prev[0],cols[0][0],None,['v',prev[1]+50-(b[1]+b[3]/2)])
    else:arrow(hb,cols[0][0],fromSide='bottom',toSide='top')
    prev=(cols[5][-1],bot);y=bot+120
bend=bot
cols,abot=row(X2,ry,ADINKRA);arrow(ha,cols[0][0],fromSide='bottom',toSide='top')
# ---- the finish
fy=abot+240;text(X2+330,fy-110,'Back in the gallery: the finish','title')
section(X2,fy,WW,560,'3 minutes')
f=[];x=X2+24;st=(WW-48-7*W)/6;cy=fy+170
for s in FINISH:
    if s[0]=='?':f.append(shape('diamond',x+8,cy-85,W-16,170,s[1]))
    else:h=height(s);f.append(block(s,x,cy-h/2))
    x+=W+st
for i,(a,b) in enumerate(zip(f,f[1:])):arrow(a,b,{2:'yes'}.get(i),fromSide='right',toSide='left')
no=('F3 Choose the next world','Go to step G8, or stop for today. Everything is kept.','',G);d=box[f[2]];nb=block(no,d[0]-8,fy+400);arrow(f[2],nb,'no',fromSide='bottom',toSide='top')
l=cols[5][-1];b=box[l];arrow(l,f[0],None,['v',abot+60-(b[1]+b[3]/2)])
arrow(prev[0],f[0],'The Bauhaus',['h',WW+70-(box[prev[0]][0]+W/2)])
# ---- how a challenge works
ry2=fy+560+190;text(X2,ry2-110,'Inside every orange challenge','title')
section(X2,ry2,WW,400,'Nobody gets stuck, and nothing is timed');cx=X2+24;m=ry2+130;P=W+112
t=shape('rounded',cx,m-50,W,100,'**Try it**\nPick up, place, or choose.','orange',textAlign='left')
q=shape('diamond',cx+P,m-85,W,170,'Right?')
w=shape('rounded',cx+2*P,m-60,W,120,'**It clicks into place**\nA chime. The voice says why it is right.','gray',textAlign='left')
sv=shape('rounded',cx+3*P,m-50,W,100,'**Saved**\nThe goal lights up in your passport.','green',textAlign='left')
hint=shape('rounded',cx,m+130,W,100,'**It floats back**\nThe voice gives a hint.','gray',textAlign='left')
show=shape('rounded',cx+2*P,m+130,W,100,'**The voice shows you**\nThen you do it yourself.','gray',textAlign='left')
arrow(t,q,fromSide='right',toSide='left');arrow(q,w,'yes',fromSide='right',toSide='left');arrow(w,sv,fromSide='right',toSide='left')
arrow(q,hint,'no, first time',fromSide='bottom',toSide='right');arrow(hint,t,fromSide='top',toSide='bottom');arrow(q,show,'no, second time',fromSide='bottom',toSide='left');arrow(show,w,fromSide='top',toSide='bottom')
text(cx+4*P-40,ry2+36,'**On your left wrist, in every room**\n- Keep going\n- Passport\n- Back to the gallery\n- Face forward\n- Captions on or off','body',400)
text(cx+4*P-40,ry2+206,'**If you stop for 20 seconds**\nThe next thing glows and the voice says it again.','body',360)
# ---- game table, build plan, questions
ty=ry2+400+190;text(X2,ty-110,'What makes it feel like a game','title')
rows=[('The game part','In the Bauhaus','In Adinkra'),('A mission','Earn your place as a master','Print a cloth that speaks'),('Things to find','Three to five objects in each room','Six symbols at court'),('Challenges to solve','Sort, strip, fix, follow','Match, pair, read aloud'),('Doors that unlock','Each finished work opens the next workshop','Reading the cloth opens the printing yard'),('A rank','Newcomer, apprentice, journeyman, junior master, master','None. You are a guest in a living tradition'),('Something to keep','A study, a lamp, a chair, a poster','Your own printed cloth'),('Left out on purpose','Points, clocks and leaderboards. Your paper rules them out','The two symbols about God are heard, never played with')]
def table(x,y,cols,rows):
    add(type='table',x=x,y=y,size='body',cols={f'c{i+1}':{'at':i+1,'w':w} for i,w in enumerate(cols)},rows={f'r{j+1}':dict(at=j+1,**{f'c{i+1}':v for i,v in enumerate(r)}) for j,r in enumerate(rows)});box['t']=(x,y,cols,rows)
table(X2,ty,[250,500,500],rows)
px=X2+1400;text(px,ty-110,'What gets built when','title')
table(px,ty,[190,780],[('Build','What you can try'),('Build 1, tested','Gallery, tour, globe and pedestals, Bauhaus stage 1 as a walk-through'),('Build 2, next','New look, passport, pick-up lesson, challenges with hints, Bauhaus stage 1 as a full lesson, all of Adinkra, the finish'),('Build 3','Bauhaus stages 2 to 5, to master')])
qy=ty+330;text(px,qy,'Open questions','large',groups=['q1'])
for i,(a,p) in enumerate([('Is this the right split between Build 2 and Build 3?','Yes, or what to move'),('Keep all five Bauhaus stages?','Yes, or which to drop'),('Who can check the Adinkra lesson and record the Twi?','A name')]):
    text(px,qy+56+i*74,a,'body',900,groups=['q1']);text(px,qy+82+i*74,'','body',900,placeholder=p,groups=['q1'])
# write
shutil.rmtree('out',ignore_errors=True);os.makedirs('out')
order=[i for i,k in els if k['type']=='container']+[i for i,k in els if k['type']!='container']
json.dump(dict(v=1,title='Experiential Design History: VR flow, step by step',order=order),open('out/meta.json','w'))
for i,k in els:json.dump({a:(round(b) if isinstance(b,float) else [round(v) if isinstance(v,float) else v for v in b] if isinstance(b,list) else b) for a,b in k.items()},open(f'out/{i}.json','w'),ensure_ascii=False)
json.dump([dict(id=i,**k) for i,k in els],open('all.json','w'),ensure_ascii=False)
print(len(els),'elements',TOTAL,'x',max(bend,qy+300),'bauhaus bottom',bend,'table',ty)
