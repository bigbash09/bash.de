"""Every sound in the project, made from scratch with numpy (nothing sampled).   python make_sound.py -> out/sound/*.ogg"""
import numpy as np, os, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','sound'); os.makedirs(O,exist_ok=True); R=np.random.default_rng(7)
T=lambda s:np.arange(int(SR*s))/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def noise(s): return R.standard_normal(int(SR*s))
def env(s,a,d): t=T(s); return np.minimum(t/a,1)*np.exp(-t/d)
def room(x,s=1.2,mix=.25,f=5000):
    ir=lp(noise(s),f)*np.exp(-T(s)/(s/6)); ir/=np.sqrt((ir**2).sum()); x=np.r_[x,np.zeros(int(SR*s*.8))]; return x*(1-mix)+fftconvolve(x,ir)[:len(x)]*mix
def bell(f,s=1.6,d=.45,parts=((1,1),(2.0,.45),(3.01,.22),(4.2,.1))): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*k**.7/d) for k,a in parts)*np.minimum(t/.004,1)
def put(x,y,at): i=int(at*SR); n=max(len(x),i+len(y)); z=np.zeros(n); z[:len(x)]+=x; z[i:i+len(y)]+=y; return z
def loop(x,f=2.0): n=int(SR*f); w=np.sqrt(np.linspace(0,1,n)); y=x[n:].copy(); y[-n:]=y[-n:]*w[::-1]+x[:n]*w; return y      # joins without a click
def save(n,x,peak=.7,q='4'):
    x=np.asarray(x); x=x/np.abs(x).max()*peak
    if n not in('gallery','studio'): k=min(400,len(x)//8); x[-k:]*=np.linspace(1,0,k)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libvorbis','-q:a',q,f'{O}/{n}.ogg'],input=x.astype(np.float32).tobytes(),check=True); print(n,'%.2fs'%(len(x)/SR),end='  ')
save('hover',np.sin(2*np.pi*1500*T(.05))*env(.05,.004,.012),.3)
save('click',put(bp(noise(.05),900,5000)*env(.05,.0008,.008)*.7,np.sin(2*np.pi*520*T(.09))*env(.09,.002,.025),0),.6)
save('panel',room(put(bell(660,.6,.12),bell(990,.7,.14)*.6,.06),.7,.3),.45)
save('chime',room(put(put(bell(659.3),bell(830.6)*.9,.12),bell(987.8)*.9,.24),1.6,.35),.6)
save('rank',room(sum((np.pad(bell(f,2.6,.9),(int(SR*.17*i),int(SR*.17*(4-i)))) for i,f in enumerate((392,493.9,587.3,784,987.8)))),2.4,.4),.7)
[save('note%d'%(i+1),room(bell(f,1.2,.3),1.0,.3),.5) for i,f in enumerate((392,440,523.3,587.3,659.3))]
save('step',lp(noise(.16),500)*env(.16,.01,.04),.5)
t=T(3.2); sw=np.sin(np.pi*np.clip(t/3.2,0,1))**1.6; x=noise(3.2); lo=lp(x,260); mid=bp(x,300,900); hi=bp(x,900,2600); k=t/3.2; save('travel',room((lo*2.2*(1-k*.5)+mid*k*1.5+hi*k**2*.7)*sw+.22*np.sin(2*np.pi*np.cumsum(70+130*k**2)/SR)*sw,2,.35),.7)
g=np.zeros(int(SR*.7)); 
for a,w,b in((0,.16,.7),(.14,.3,1),(.42,.12,.5)): g=put(g,bp(noise(w),1200,7000)*np.sin(np.pi*T(w)/w)**2*b*(1+.6*lp(noise(w),40)*8),a)
save('paper',room(g,.5,.15),.5)
save('rise',room(sum(np.pad(bell(f,1,.25)*.5,(int(SR*.12*i),int(SR*.12*(4-i)))) for i,f in enumerate((523,587,659,784,880))),1.4,.45),.4)
save('lamp',room(put(bp(noise(.03),1800,7000)*env(.03,.0005,.004),bp(noise(.05),500,2500)*env(.05,.0008,.01)*.8,.035),.5,.25),.6)
save('paint',lp(noise(.12),1400)*env(.12,.004,.03)+.7*np.sin(2*np.pi*(300+900*T(.12))*T(.12))*env(.12,.004,.035),.45)
save('place',room(np.sin(2*np.pi*170*T(.2))*env(.2,.001,.03)+.7*bp(noise(.2),300,2200)*env(.2,.0008,.014),.6,.25),.7)
t=T(2.2); st=np.clip(np.sin(2*np.pi*np.cumsum(38+18*np.sin(2*np.pi*.45*t)+6*lp(noise(2.2),6)*10)/SR),.92,1)-.92; cr=bp(st*12,350,2200,2)*np.sin(np.pi*t/2.2)**.8*(.6+.4*np.sin(2*np.pi*1.7*t))
save('door',room(put(cr*.8,np.sin(2*np.pi*85*T(.35))*env(.35,.002,.07)*1.2+.5*bp(noise(.35),200,1500)*env(.35,.001,.03),2.05),1.4,.35),.6)
L=26.; x=lp(noise(L),180)*1.4+bp(noise(L),180,700)*.18; x+=.02*np.sin(2*np.pi*100*T(L)); save('gallery',loop(x),.35,'3')
L=30.; fire=lp(noise(L),240)*(1+.5*lp(noise(L),.8,1)*40)+bp(noise(L),500,1600)*.05
for a in R.uniform(0,L-.2,150): fire=put(fire,bp(noise(.03),900,6500)*env(.03,.0005,.005)*R.uniform(.05,.55)**1.5*2.2,a)
wind=bp(noise(L),200,650)*.10*(1+np.sin(2*np.pi*T(L)/14)); save('studio',loop(fire[:int(SR*L)]*.55+wind),.45,'3'); print()
