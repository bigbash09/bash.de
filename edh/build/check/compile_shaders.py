import re,subprocess,sys,glob,os
D=os.path.abspath(__file__+'/../../../unity/Assets/EDH/Shaders'); bad=0
for f in sorted(glob.glob(D+'/*.shader')):
    s=open(f).read(); n=os.path.basename(f)
    for i,b in enumerate(re.findall(r'HLSLPROGRAM(.*?)ENDHLSL',s,re.S)):
        kws=re.findall(r'#pragma shader_feature_local(?:_fragment)? (\w+)',b); b2=re.sub(r'#pragma.*','',b)
        for ks in ([[],kws] if kws else [[]]):
            for st in([],['STEREO_MULTIVIEW_ON'],['STEREO_INSTANCING_ON']):
                for stage,entry in(('vert','vert'),('frag','frag')):
                    pre=''.join(f'#define {k} 1\n' for k in ks+st+['SHADER_API_VULKAN','SHADER_API_MOBILE' if 0 else 'EDH_X','SHADER_STAGE_'+('VERTEX' if stage=='vert' else 'FRAGMENT')])+'#define UNITY_VERSION 202236\n#define SHADER_TARGET 30\n#define UNITY_COMPILER_DXC 1\n#define UNITY_UNIFIED_SHADER_PRECISION_MODEL 1\n'
                    open('t.hlsl','w').write(pre+b2); r=subprocess.run(['glslangValidator','-D','-V','--target-env','vulkan1.1','-S',stage,'-e',entry,'-I.','-I'+D,'-o','/dev/null','t.hlsl'],capture_output=True,text=True)
                    e=[l for l in r.stdout.split('\n') if 'ERROR' in l]
                    if r.returncode or e: bad+=1; print(n,i,ks,st,stage,'\n  '.join(e[:4]))
print('failures',bad)
