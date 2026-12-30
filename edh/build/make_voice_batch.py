"""Record many short lines in one request, cut them apart at the pauses, and check each by transcribing it back.   python make_voice_batch.py [lines per request]"""
import json,sys,os,re,base64,subprocess,difflib,numpy as np
from make_voice import C,O,ask,call,norm,MODELS,dead
MODELS[:]=['gemini-3.8-flash-tts','gemini-3.8-flash-lite-tts','gemini-3.1-flash-tts-preview','gemini-2.5-pro-preview-tts','gemini-2.5-flash-preview-tts']
TX=['gemini-3.5-flash-lite','gemini-3.1-flash-lite','gemini-3.6-flash']; J=O+'/done.json'; done=json.load(open(J)) if os.path.exists(J) else {}; SR=24000
def sound(a):
    """quiet stretches between speech, as (start, end) in 20 ms steps"""
    w=SR//50; e=np.sqrt((a[:len(a)//w*w].reshape(-1,w)**2).mean(1)); on=np.r_[True,e>max(np.percentile(e,95)*.04,1e-4),True]; q=[]; i=1
    while i<len(on)-1:
        if on[i]: i+=1; continue
        j=i
        while not on[j]: j+=1
        if j-i>=14: q.append((i-1,j-1))
        i=j
    return q,len(e)
def wav(a): import io,wave; f=io.BytesIO(); w=wave.open(f,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes()); w.close(); return f.getvalue()
def pieces(a):
    """every stretch of speech between two pauses"""
    q,n=sound(a); w=SR//50; e=[0]+[x for p in q for x in p]+[n]; return [(max(e[i]-4,0)*w,min(e[i+1]+8,n)*w) for i in range(0,len(e),2) if e[i+1]-e[i]>6]
def words(t): return re.sub(r'\ba[- ]?din[a-z]*\b','adinkra',' '.join(norm(t)))
def batch(items):
    text='\n\n'.join(t for _,t in items)
    p,m=call(MODELS,{'contents':[{'parts':[{'text':'Read these lines in a warm, calm museum guide voice, with a two second pause after each paragraph:\n\n'+text}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':C['voice']}}}}})
    a=np.frombuffer(base64.b64decode(p['inlineData']['data']),'<i2').astype(np.float32)/32768; cuts=pieces(a); print(m,'%.0fs'%(len(a)/SR),'for',len(items),'in',len(cuts),'pieces',flush=True)
    parts=[{'text':f'Here are {len(cuts)} short recordings. Transcribe each word for word. Answer with a JSON array of exactly {len(cuts)} strings and nothing else.'}]
    for x,y in cuts: parts.append({'inlineData':{'mimeType':'audio/wav','data':base64.b64encode(wav(a[x:y])).decode()}})
    heard=None
    for _ in range(4):
        q,_m=call(TX,{'contents':[{'parts':parts}],'generationConfig':{'responseMimeType':'application/json','responseSchema':{'type':'ARRAY','items':{'type':'STRING'}}}})
        try: heard=json.loads(q['text'],strict=False)
        except ValueError: continue
        if len(heard)==len(cuts): break
        heard=None
    if not heard: print('  could not line up'); return 0
    for n,t in items:
        T=words(t); r=max((difflib.SequenceMatcher(None,T,words(' '.join(heard[i:j])),autojunk=False).ratio(),-(j-i),i,j) for i in range(len(cuts)) for j in range(i+1,min(i+9,len(cuts))+1)); s,_,i,j=r; x,y=cuts[i][0],cuts[j-1][1]; rate=len(t.split())/((y-x)/SR)
        if s<.9 or not 1.1<rate<4.6: print('  redo',n,round(s,2),'%.1f words a second'%rate,' '.join(heard[i:j])[:90],flush=True); continue
        subprocess.run(['ffmpeg','-v','error','-y','-i','-','-af','loudnorm=I=-18:TP=-2','-ar','44100','-ac','1','-c:a','libvorbis','-q:a','5',f'{O}/{n}.ogg'],input=wav(a[x:y]),check=True)
        done[n]=dict(text=t,model=m,match=round(s,3),seconds=round((y-x)/SR,1)); json.dump(done,open(J,'w'),indent=1); print('  ',n,round(s,3),done[n]['seconds'],'' if s>.97 else ' '.join(heard[i:j])[:110],flush=True)
if __name__=='__main__':
    k=int(sys.argv[1]) if len(sys.argv)>1 else 7
    for _ in range(4):
        todo=[(n,t) for n,t in C['lines'].items() if done.get(n,{}).get('text')!=t or not os.path.exists(f'{O}/{n}.ogg')]
        if not todo: break
        print('to record',len(todo),flush=True)
        for i in range(0,len(todo),k): batch(todo[i:i+k])
        k=max(3,k-2)
    print('left',[n for n,t in C['lines'].items() if done.get(n,{}).get('text')!=t])
