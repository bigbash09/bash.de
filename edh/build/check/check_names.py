"""Every line, panel, button, label, sound, point and part the scripts ask for must exist.   python check_names.py"""
import re,json,glob,os
H=os.path.dirname(os.path.abspath(__file__)); B=H+'/..'; S=B+'/../unity/Assets/EDH/Scripts/'; C=json.load(open(B+'/content.json')); ui=json.load(open(B+'/out/ui.json')); bad=0
def room(n):
    for d in('rooms','unity'):
        f=f'{B}/out/{d}/{n}.edhroom'
        if os.path.exists(f): b=open(f,'rb').read(); j=json.loads(b[12:12+int.from_bytes(b[8:12],'little')]); return {m['name'] for m in j['meshes']},{p['name'] for p in j['points']}
    return None
R={k:room(k) for k in('Hub','Bauhaus1','Kumasi','Printing','Common')}; src={os.path.basename(f):open(f).read() for f in glob.glob(S+'*.cs')}; all_=''.join(src.values())
def need(kind,names,have,where=''):
    global bad; m=sorted(set(names)-set(have)); bad+=len(m); print(f'{kind:9}{where:18}{len(set(names)):4} asked for,',f'MISSING {m}' if m else 'all there')
P={p['name']:{b['id'] for b in p['buttons']} for p in ui['panels']}
need('lines',re.findall(r'(?:Say|SayAndWait)\("([a-z0-9_]+)"\)',all_),C['lines']); need('voices',C['lines'],{os.path.basename(f)[:-4] for f in glob.glob(B+'/out/voice/*.ogg')}); need('captions',C['lines'],{c['name'] for c in ui['captions']})
need('panels',re.findall(r'(?:Panel\.Open|Show)\("([a-z0-9_]+[a-z0-9])"[,)]',all_)+[x for x in re.findall(r'"((?:a|s1)_[a-z]+)"',all_) if x in C['panels']],P)
need('sounds',[x for x in re.findall(r'Sfx\.(?:Play|Room)\("([a-z0-9]+)"',all_) if x!='note']+['note%d'%i for i in range(1,6)],{os.path.basename(f)[:-4] for f in glob.glob(B+'/out/sound/*.ogg')})
L={l['name'] for l in ui['labels']}; need('signs',['sign_'+x for x in re.findall(r'\bSign\("([a-z0-9_]+)"[,)]',all_)]+['sign_m%d'%i for i in range(1,5)],L); need('titles',['title_'+x for x in re.findall(r'Travel\.To\("\w+", "(\w+)"',all_)],L)
G=['akofena','sankofa','adinkrahene','dwennimmen']; need('tips',['tip_'+x for x in re.findall(r'\btip = "([a-z_]+)"',all_) if not x.endswith('_')]+['tip_'+x for x in G+['c_white','c_russet','nametag','lamp','m_wood','m_wire','m_glass','m_wool','m_fur']],L)
gen={'Kumasi':(['Token_'+g for g in G]+['Umbrella_1','Umbrella_2','Umbrella_3','Hang_White','Hang_Russet','Cloth_White','Cloth_Russet','Ring_1','Ring_2','Ring_3','Sacred_gye','Sacred_nyame'],['Place_'+g for g in G]+['Akofena','Sankofa','Rings','Ram','Gye','Nyame']),
 'Printing':(['Stamp_'+g for g in G]+['Fold_White','Fold_Russet'],[]),'Bauhaus1':(['Scrap_'+s for s in('Rough','Smooth','Hard','Soft','Light','Dark')]+['Pair_1','Pair_2','Pair_3']+['Step_%d'%i for i in range(1,6)]+['Tone_%d'%i for i in range(1,6)]+['Mat_'+m for m in('Wood','Wire','Glass','Wool','Fur')]+['Shape_Triangle','Shape_Square','Shape_Circle'],['Slot_%d'%i for i in range(1,7)]),'Hub':(['Artifact_'+a for a in('Africa','MiddleEast','Asia','WesternEurope','EasternEurope','TheAmericas')],['Study','Cloth'])}
for r,f in(('Hub','HubFlow'),('Bauhaus1','BauhausFlow'),('Kumasi','CourtFlow'),('Printing','VillageFlow')):
    if not R[r]: print(r,'not made yet'); continue
    t=src[f+'.cs']; need('parts',[x for x in re.findall(r'room\.Part\("(\w+)"\)',t)]+gen[r][0],R[r][0],r); need('points',re.findall(r'room\.Point\("(\w+)"\)',t)+gen[r][1],R[r][1],r)
need('shared',re.findall(r'Shared\("(\w+)"',all_)and[x for x in re.findall(r'Shared\("(\w+)"',all_) if not x.endswith('_')]+['Cloth_White','Cloth_Russet','StudyStand','ClothStand']+['Study_'+s for s in('Rough','Smooth','Hard','Soft','Light','Dark')],R['Common'][0])
used=set(re.findall(r'"([a-z0-9_]+)"',all_)); print('recorded but never asked for:',sorted(x for x in C['lines'] if x not in used and not x.startswith(('v_m_','s1_pair','v_crest','v_sport','v_letter')) and x+'2' not in used)); print('panels never opened:',sorted(p for p in P if p not in used and not p.startswith(('card_','v_say_')))); print('PROBLEMS' if bad else 'OK',bad)
