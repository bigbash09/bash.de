"""Gather every asset into one folder.   python pack.py kitdir boardsdir roomviews gallery3d_export proposal.pdf fontsdir out/EDH_Assets"""
import sys,os,shutil,glob,json,subprocess,csv,re,html
from concurrent.futures import ThreadPoolExecutor as Pool
KIT,BD,V,G3,PROP,OUT=[os.path.abspath(p) for p in sys.argv[1:7]]
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R=os.path.dirname(E); GAL=R+'/gallery3d'
shutil.rmtree(OUT,ignore_errors=True)
def put(src,dst):
    dst=f'{OUT}/{dst}'; os.makedirs(os.path.dirname(dst),exist_ok=True)
    if os.path.isdir(src): shutil.copytree(src,dst,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.blend1','*.txt','objects.json'))
    else: shutil.copy(src,dst)
def text(p,s): os.makedirs(os.path.dirname(f'{OUT}/{p}'),exist_ok=True); open(f'{OUT}/{p}','w',encoding='utf-8').write(s.strip()+'\n')
def table(p,head,rows):
    os.makedirs(os.path.dirname(f'{OUT}/{p}'),exist_ok=True)
    with open(f'{OUT}/{p}','w',newline='',encoding='utf-8-sig') as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)

# ---- 1 to 4: graphics
g=KIT+'/graphics/'
put(g+'1_Logo','01_Logos')
for a,b in(('2_Adinkra_signs','Adinkra_signs'),('3_Icons','Icons'),('6_Printed_pieces','Printed_pieces'),('7_Colour_and_type','Colour_and_type')): put(g+a,'02_Graphics/'+b)
put(E+'/design/glyph/CREDIT.md','02_Graphics/Adinkra_signs/CREDIT.txt')
put(g+'4_UI_panels','03_UI/Panels'); put(g+'5_UI_small_parts','03_UI/Buttons_labels_captions')
put(g+'8_Flow_charts','04_Flows_and_structure/Flow_charts')
for x in('svg','pdf','ai','eps','png'): put(f'{KIT}/plan/floor_plan.{x}',f'04_Flows_and_structure/Floor_plan/floor_plan.{x}')
C=json.load(open(E+'/build/content.json')); L=C['lines']; U={p['name']:p for p in json.load(open(E+'/build/out/ui.json'))['panels']}
steps=json.loads(subprocess.run(['node','-e',f'console.log(JSON.stringify(require("{E}/export/steps.js")))'],capture_output=True,text=True,check=True).stdout)
table('04_Flows_and_structure/Every_step.csv',['Part','Step','Name','What the visitor does','Panels','Voice files','Words spoken','Sounds'],
  [[a['n'],s[0],s[1],s[3],', '.join(s[2]),', '.join(x+'.mp3' for x in s[4]),' / '.join(L[x] for x in s[4]),s[5]] for a in steps for s in a['s']])

# ---- 5 and 6: models and surfaces
for r in('Gallery_v1.1','Bauhaus_Studio_1922','Kumasi_Court_1817','Printing_Village_1924','Hands_and_Shared_Objects'): put(f'{KIT}/3D/{r}',f'05_3D_models/{r}')
put(KIT+'/3D/textures','05_3D_models/textures'); put(KIT+'/first/textures','05_3D_models/textures')
F='05_3D_models/First_Gallery/'
put(KIT+'/first/RRB_Gallery.blend',F+'Blender/RRB_Gallery.blend')
put(KIT+'/first/RRB_Gallery.fbx',F+'Models/RRB_Gallery.fbx'); put(G3+'/Models/RRB_Gallery.glb',F+'Models/RRB_Gallery.glb')
for x in('blend','glb'): put(f'{GAL}/output/rrb_gallery_structure.{x}',f'{F}Plain_structure/rrb_gallery_structure.{x}')
seen=set(); small=[]
for d in(GAL+'/textures',E+'/build/out/studio_tex',E+'/build/out/africa_tex'):
    for f in sorted(glob.glob(d+'/*.*')):
        n=os.path.basename(f)
        if 'MetallicSmoothness' in n or n in seen: continue
        seen.add(n)
        if n.endswith('_Normal.png'): os.makedirs(OUT+'/06_Textures',exist_ok=True); small.append((f,f'{OUT}/06_Textures/{n[:-3]}jpg'))   # nearly the same pixels, a quarter of the size
        else: put(f,'06_Textures/'+n)

with Pool(3) as p: list(p.map(lambda a: subprocess.run(['convert',a[0],'-sampling-factor','4:4:4','-quality','96',a[1]],check=True),small))

# ---- 7: audio, as .ogg (what the app plays) and .mp3 (opens anywhere)
sec=lambda f: float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def mp3(a):
    s,k=a; n=os.path.basename(s)[:-4]; put(s,f'07_Audio/{k}/ogg/{n}.ogg'); os.makedirs(f'{OUT}/07_Audio/{k}/mp3',exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',s,'-q:a','3',f'{OUT}/07_Audio/{k}/mp3/{n}.mp3'],check=True); return n,sec(s)
os.makedirs(OUT+'/07_Audio/Narration/mp3'); os.makedirs(OUT+'/07_Audio/Sounds/mp3')
with Pool(3) as p:
    vo=dict(p.map(mp3,[(f'{E}/build/out/voice/{k}.ogg','Narration') for k in L])); so=dict(p.map(mp3,[(f,'Sounds') for f in sorted(glob.glob(E+'/build/out/sound/*.ogg'))]))
where={x:(a['n'],s[0]+' '+s[1]) for a in steps for s in a['s'] for x in s[4]}
order=[x for a in steps for s in a['s'] for x in s[4]]; order=list(dict.fromkeys(order))
assert set(order)==set(L),set(L)^set(order)
table('07_Audio/Narration_script.csv',['File','Part','Step','Words','Seconds'],[[x+'.mp3',*where[x],L[x],round(vo[x],1)] for x in order])
used={}
for a in steps:
    for s in a['s']:
        for w in re.findall(r'note\d to note\d|\w+',s[5]):
            for n in([f'note{i}' for i in range(1,6)] if ' to ' in w else [w]): used.setdefault(n,[]).append(s[0])
table('07_Audio/Sounds_list.csv',['File','Seconds','Steps that use it'],[[n+'.mp3',round(t,1),', '.join(dict.fromkeys(used.get(n,['every room']))) ] for n,t in so.items()])
row=lambda k,x,w: f'<li><audio controls preload="none" src="{k}/mp3/{x}.mp3"></audio><div><p>{w}</p><small>{x}.mp3</small></div></li>'
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>EDH narration</title><style>body{font:17px/1.5 Inter,system-ui,sans-serif;color:#1a1714;background:#f5efe6;max-width:860px;margin:48px auto;padding:0 24px}h1{font-size:40px;letter-spacing:-.03em}h2{margin-top:48px}h3{margin:28px 0 6px;font-size:18px}ul{list-style:none;padding:0;margin:0}li{display:flex;gap:18px;align-items:center;padding:10px 0;border-top:1px solid #ddd2c2}audio{width:230px;flex:none;height:36px}p{margin:0}small{color:#6d6258}@media(max-width:600px){li{display:block}}</style><h1>Narration and sounds</h1><p>Every line in the order visitors hear it. Keep this page in the folder 07_Audio.</p>'
for a in steps:
    page+=f"<h2>{html.escape(a['n'])}</h2>"
    for s in a['s']:
        if s[4]: page+=f'<h3>{html.escape(s[0]+" "+s[1])}</h3><ul>'+''.join(row('Narration',x,html.escape(L[x])) for x in s[4])+'</ul>'
text('07_Audio/Listen.html',page+'<h2>Sounds</h2><ul>'+''.join(row('Sounds',n,n) for n in so)+'</ul></html>')

# ---- 8: pictures
for f in sorted(glob.glob(E+'/preview/renders/v1.1_*.jpg')): put(f,'08_Pictures/Rooms_v1.1/'+os.path.basename(f)[5:])
for n,f in dict(gallery_1='h1',gallery_2='h3',pedestals_1='f1',pedestals_2='f2',studio_1='b1',studio_2='b2',studio_3='b5',studio_walls='s2',studio_lamp='l4',court_1='c1',court_2='c2',court_3='c3',court_4='c4',court_5='c5',court_6='c6',village_1='p1',village_2='p2',village_3='p4',finish='g3').items(): put(f'{V}/{f}.jpg',f'08_Pictures/Rooms_v1.1/more_{n}.jpg')
for f in glob.glob(E+'/preview/renders/hub_*.jpg'): put(f,'08_Pictures/Build_1/'+os.path.basename(f))
put(GAL+'/renders','08_Pictures/First_gallery_plain'); put(GAL+'/renders_color','08_Pictures/First_gallery_materials')
for f in glob.glob(KIT+'/thumbs/*.png'): r,n=os.path.basename(f).split('__',1); put(f,f'08_Pictures/Objects/{r}/{n}')
for i in range(1,18): put(f'{BD}/1_story_{i}.png',f'08_Pictures/Story_slides/slide_{i:02d}.png')

# ---- 9: documents, 10: code, 11: fonts
put(KIT+'/Project_story_slides.pdf','09_Documents/Project_story_slides.pdf'); put(PROP,'09_Documents/Proposal_and_first_flow.pdf')
put(GAL+'/unity/README_UNITY.md','09_Documents/Guide_first_gallery_in_Unity.md'); put(E+'/unity/README.txt','09_Documents/Guide_version_1.1_on_the_Quest.txt')
files=subprocess.run(['git','ls-files','-co','--exclude-standard','edh','gallery3d'],cwd=R,capture_output=True,text=True,check=True).stdout.split('\n')
for f in files:
    if re.search(r'\.(py|js|cs|shader|hlsl|sh|md|txt|json|svg|html|gitignore|ttf|woff2)$',f) and not re.search(r'viewer/model\.json|design/urls\.json|manifest\.json$(?<!Packages/manifest\.json)',f): put(f'{R}/{f}','10_Code/'+f)
text('10_Code/Experiential_Design_History.code-workspace',json.dumps({'folders':[{'name':'Start here','path':'.'},{'name':'1 First gallery (Python)','path':'gallery3d'},{'name':'2 Rooms, voice and sound (Python)','path':'edh/build'},{'name':'3 UI and logo (JavaScript)','path':'edh/design'},{'name':'4 Flow chart','path':'edh/flow'},{'name':'5 Unity project (C#)','path':'edh/unity'},{'name':'6 This export','path':'edh/export'}],'settings':{'files.exclude':{'**/__pycache__':True},'editor.wordWrap':'on'},'extensions':{'recommendations':['ms-python.python','ms-dotnettools.csharp']}},indent=2))
put(E+'/export/CODE_GUIDE.md','10_Code/READ_ME_FIRST.md'); put(E+'/export/ZIP_README.md','READ_ME_FIRST.md')
for f in glob.glob('/usr/share/fonts/opentype/inter/Inter-*.otf'):
    if re.search(r'-(Regular|Medium|SemiBold|Bold|Italic)\.otf',f): put(f,'11_Fonts/'+os.path.basename(f))
for f in glob.glob(E+'/preview/fonts/*'):
    if f.endswith(('.ttf','.txt')): put(f,'11_Fonts/'+os.path.basename(f))
# notes that programs hide inside pictures (folder names, dates) are not wanted; the pixels stay as they are
def clean(f):
    b=open(f,'rb').read(); o=b
    if f.endswith('.png'):
        o,i=b[:8],8
        while i<len(b):
            n=int.from_bytes(b[i:i+4],'big')+12
            if b[i+4:i+8] not in(b'tEXt',b'iTXt',b'zTXt',b'eXIf',b'tIME'): o+=b[i:i+n]
            i+=n
    elif b[:2]==b'\xff\xd8':
        o,i=b[:2],2
        while b[i]==255 and b[i+1]!=0xDA:
            n=int.from_bytes(b[i+2:i+4],'big')+2
            if b[i+1] not in(0xFE,0xE1): o+=b[i:i+n]
            i+=n
        o+=b[i:]
    if o!=b: open(f,'wb').write(o)
def nowhere(f):   # an .fbx also notes the full folder it was saved from; blank that out, same length, so only the short path to textures is left
    b=open(f,'rb').read(); o=re.sub(rb'/(?:tmp|home)/[\w./ -]*?/(?=05_3D_models|kit/(?:3D|rel)|3D/|[\w.-]+\.fbx|textures/)',lambda m:b'/EDH'+b'_'*(len(m[0])-5)+b'/',b)
    if o!=b: open(f,'wb').write(o)
for a,_,c in os.walk(OUT):
    for x in c:
        if x.endswith('.fbx'): nowhere(a+'/'+x)
        if x.endswith(('.png','.jpg')): clean(a+'/'+x)
for d in sorted(os.listdir(OUT)):
    n=[os.path.getsize(os.path.join(a,x)) for a,_,c in os.walk(f'{OUT}/{d}') for x in c]; print(f'{d:28}{len(n):6} files {sum(n)/1e6:8.1f} MB')
