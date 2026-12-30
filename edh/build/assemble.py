"""Put the finished files into the Unity project and zip it.   python assemble.py [--zip]"""
import os, sys, shutil, glob, json, zipfile
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/out'; U=os.path.abspath(H+'/../unity'); A=U+'/Assets/EDH'
def fresh(d): shutil.rmtree(d,ignore_errors=True); os.makedirs(d); return d
def copy(pat,d,need=1): f=sorted(glob.glob(pat)); assert len(f)>=need,pat; [shutil.copy2(x,d) for x in f]; return len(f)
NAME='EDH_Quest_v1.1'; rooms=['Hub','Bauhaus1','Kumasi','Printing','Common']; d=fresh(A+'/Rooms'); [copy(f'{O}/{"rooms" if r=="Common" else "unity"}/{r}.edhroom',d,'--zip' in sys.argv) for r in rooms]
d=fresh(A+'/Light'); n=copy(O+'/unity/*.png',d); copy(O+'/unity/*.edhcube',d); copy(O+'/unity/*_light.json',d)
used=set()
for r in glob.glob(A+'/Rooms/*.edhroom'):
    b=open(r,'rb').read(); j=json.loads(b[12:12+int.from_bytes(b[8:12],'little')]); used|={os.path.splitext(m[k])[0] for m in j['materials'] for k in('base','normal') if m[k]}
    for m in j['meshes']: assert not m['lightmap'] or os.path.exists(f"{A}/Light/{m['lightmap']}.png"),m['lightmap']
d=fresh(A+'/Textures'); have={os.path.splitext(os.path.basename(f))[0]:f for f in glob.glob(O+'/unity/textures/*')}; miss=used-set(have); assert not miss,miss
[shutil.copy2(have[k],d) for k in sorted(used)]
R=A+'/Resources/EDH'; d=fresh(R+'/ui'); copy(O+'/ui/*.png',d); shutil.copy2(O+'/ui.json',d); copy(O+'/voice/*.ogg',fresh(R+'/voice')); copy(O+'/sound/*.ogg',fresh(R+'/sound'))
C=json.load(open(H+'/content.json')); v={os.path.basename(f)[:-4] for f in glob.glob(R+'/voice/*')}; print('textures',len(used),'light maps',n,'| lines without a recording:',sorted(set(C['lines'])-v) or 'none')
tot=0
if '--zip' in sys.argv:
    z=O+'/'+NAME+'.zip'
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as f:
        for p,ds,fs in os.walk(U):
            ds[:]=[x for x in ds if x not in('Library','Temp','Logs','UserSettings','Builds','obj')]
            for x in fs:
                if x=='.gitignore': continue
                q=os.path.join(p,x); f.write(q,NAME+'/'+os.path.relpath(q,U)); tot+=os.path.getsize(q)
    print('zip %.1f MB, unpacked %.1f MB'%(os.path.getsize(z)/1e6,tot/1e6))
