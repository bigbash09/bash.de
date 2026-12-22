"""Surfaces for the Weimar studio, made with the gallery's texture tools."""
import os, sys, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','gallery3d')); import textures as T
from textures import noise,srgb,save_set,blur_wrap,rng
T.OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','studio_tex'); os.makedirs(T.OUT,exist_ok=True)
def planks(name,n,size,cols,seed,wear=.0,N=1024,gap=2,butt=True):
    r=rng(seed); A=np.zeros((N,N,3)); H=np.zeros((N,N)); R=np.zeros((N,N)); e=np.round(np.linspace(0,N,n+1)).astype(int); gA=noise(N,1.6,seed+1,aniso=(14,1)); gB=noise(N,1.0,seed+2,aniso=(40,1)); lo=noise(N,2.3,seed+3); dirt=noise(N,1.9,seed+4)
    for i in range(n):
        a,b=e[i],e[i+1]; cuts=[0,N] if not butt else sorted([r.integers(0,N//2),r.integers(N//2,N)]); 
        for k in range(2 if butt else 1):
            x=np.arange(cuts[0],cuts[1]) if k==0 else np.r_[np.arange(cuts[1],N),np.arange(0,cuts[0])]
            c=srgb(cols[r.integers(len(cols))])*r.uniform(.88,1.1); g=(np.roll(gA,r.integers(N),0)[a:b]*.6+np.roll(gB,r.integers(N),0)[a:b]*.5)[:,x]; A[a:b][:,x]=c*(1+.11*g[...,None]); H[a:b][:,x]=.25*g+r.uniform(-.3,.3)
            if butt: A[a:b,x[0]:x[0]+2]*=.45; H[a:b,x[0]:x[0]+2]-=1.5
        A[a:a+gap]*=.35; H[a:a+gap]-=2.5
    w=np.clip(.5+.5*lo+.25*dirt,0,1)[...,None]*wear; g=A.mean(-1,keepdims=True); A=A*(1-w*.55)+(g*.75+.17)*w*.55; A*=1-.07*np.clip(dirt,0,2)[...,None]
    save_set(name,size,A,np.clip(.62+.1*lo+.05*gB-.1*wear,0,1),blur_wrap(H,.7),1.1)
planks('Studio_Floor',8,1.44,['#8f6b45','#7f5d3a','#9b7750','#86633f'],7,1.0,N=2048,gap=5); planks('Studio_Table',5,1.0,['#a37c4e','#97713f','#ab8455'],17,.5,butt=False); planks('Studio_Beam',3,1.2,['#5d432b','#543b25'],27,.3,butt=False,gap=1); planks('Studio_Pine',4,.8,['#c29a63','#b88f58'],37,.2,butt=False,gap=1)
def plaster(name,hexc,seed,v=.03):
    N=1024; lo=noise(N,2.2,seed); m=noise(N,1.5,seed+1); f=blur_wrap(noise(N,.6,seed+2),1.0); save_set(name,2.0,srgb(hexc)[None,None]*(1+v*lo[...,None]+.015*m[...,None])*np.array([1,1-.004,1-.012])**np.clip(lo,0,3)[...,None],np.clip(.9+.03*m,0,1),.5*m+.35*f,.55)
plaster('Studio_Plaster','#e2dccd',51); plaster('Studio_Dado','#8d9a8b',61,.035)
def cloth(name,hexc,seed,n=96,size=.12,st=1.6):
    N=512; u=np.arange(N)/N*2*np.pi*n; w=np.sin(u)[None]**2*(np.sin(u/2)[:,None]>0)+np.sin(u)[:,None]**2*(np.sin(u/2)[:,None]<=0); lo=noise(N,1.4,seed); save_set(name,size,srgb(hexc)[None,None]*(.72+.3*w+.07*lo)[...,None],np.full((N,N),.95),w+.3*lo,st)
cloth('Wool_Ochre','#c4a15a',71,32); cloth('Felt_Grey','#8b867c',81,64); cloth('Cloth_Black','#2a2825',91,64)
N=1024; b=noise(N,1.5,101,aniso=(1,7)); c=noise(N,1.0,102,aniso=(1,12)); cr=np.abs(noise(N,1.7,103,aniso=(1,6))); k=np.clip(1-cr*3.2,0,1); save_set('Bark',.4,srgb('#6f543b')[None,None]*(1+.18*b+.1*c-.6*k)[...,None],np.full((N,N),.95),b+.5*c-2.4*k,2.2)
f=noise(N,.9,111,aniso=(1,26)); f2=noise(N,1.5,112,aniso=(1,9)); save_set('Fur',.18,srgb('#7d6247')[None,None]*(1+.2*f+.18*f2)[...,None],np.full((N,N),.9),f+f2,2.0)
T.painted_metal('Iron_Black','#2b2a29',.55,121); T.brushed_metal('Steel_Plate','#c4c6c8',.32,131)
