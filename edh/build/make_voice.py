"""Record every line in content.json with a computer voice (Gemini text to speech), then check it by transcribing it back.  python make_voice.py [line ...]"""
import json,os,sys,base64,subprocess,re,wave,time,concurrent.futures as cf,difflib
H=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(H+'/content.json')); O=H+'/out/voice'; os.makedirs(O,exist_ok=True); U='https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent'
MODELS=['gemini-3.8-flash-tts','gemini-3.8-flash-lite-tts','gemini-3.1-flash-tts-preview']; dead=set()
def ask(m,body):
    r=subprocess.run(['curl','-sS','--max-time','120','-H','Content-Type: application/json','-d','@-',U%m],input=json.dumps(body).encode(),capture_output=True)
    try: return json.loads(r.stdout)
    except Exception: return {'error':{'code':0,'message':(r.stdout[:200]+r.stderr[:200]).decode(errors='replace')}}
def call(ms,body):
    """free plan: a few requests a minute and a daily limit per model, so wait politely and move on when a model is used up"""
    for k in range(14):
        m=next((x for x in ms if x not in dead),None)
        if not m: raise SystemExit('daily limit reached: run again later, finished lines are kept')
        d=ask(m,body); c=d.get('candidates',[{}])[0].get('content',{}).get('parts')
        if c: return c[0],m
        e=json.dumps(d.get('error',d))
        if 'PerDay' in e or '"code": 404' in e: print('  used up for today:',m,flush=True); dead.add(m); continue
        w=re.search(r'retryDelay": "(\d+)',e); time.sleep(int(w[1])+1 if w else 15)
    raise SystemExit(e[:400])
norm=lambda s: re.sub(r'[^a-z0-9 ]','',s.lower().replace('-',' ')).split()
def one(kv):
    n,t=kv
    for a in range(3):
        p,m=call(MODELS,{'contents':[{'parts':[{'text':t}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':C['voice']}}}}})
        d=p['inlineData']; raw=base64.b64decode(d['data']); rate=int((re.search(r'rate=(\d+)',d['mimeType']) or [0,24000])[1]); w=f'{O}/{n}.wav'
        with wave.open(w,'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes(raw)
        subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-af','silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,areverse,loudnorm=I=-18:TP=-2','-ar','44100','-ac','1','-c:a','libvorbis','-q:a','5',f'{O}/{n}.ogg'],check=True)
        q,_=call(['gemini-3.5-flash-lite','gemini-3.1-flash-lite','gemini-3.6-flash'],{'contents':[{'parts':[{'text':'Transcribe this recording word for word. Output only the words.'},{'inlineData':{'mimeType':'audio/wav','data':base64.b64encode(open(w,'rb').read()).decode()}}]}]})
        s=difflib.SequenceMatcher(None,norm(t),norm(q['text'])).ratio(); sec=len(raw)/2/rate
        if s>.96: break
    os.remove(w); return n,m,round(s,3),round(sec,1),'' if s>.97 else q['text'].strip()
if __name__=='__main__':
    J=O+'/done.json'; done=json.load(open(J)) if os.path.exists(J) else {}
    for k,t in C['lines'].items():
        if done.get(k,{}).get('text')==t and k not in sys.argv[1:]: continue
        r=one((k,t)); print(*r,flush=True); done[k]=dict(text=t,model=r[1],match=r[2],seconds=r[3]); json.dump(done,open(J,'w'),indent=1)
    print('all',len(done),'lines done')
