import subprocess,glob,os,sys
U=os.environ.get('UNITY_LIBS','unity_libs')  # folder with an unpacked Unity editor (ed/) and its packages (pk/)
D=U+'/ed/opt/unity/Editor/Data'; B=D+'/Resources/PackageManager/BuiltInPackages'; K=U+'/pk'; O=U+'/cs/out'; P=os.path.abspath(__file__+'/../../../unity/Assets/EDH')
ref=[*glob.glob(D+'/NetStandard/ref/2.1.0/*.dll'),*glob.glob(D+'/NetStandard/compat/2.1.0/shims/*/*.dll')]; eng=glob.glob(D+'/Managed/UnityEngine/*.dll'); eng=[e for e in eng if 'UnityEditor' not in os.path.basename(e)]; ed=glob.glob(D+'/Managed/UnityEngine/UnityEditor*.dll')
fw=glob.glob(D+'/UnityReferenceAssemblies/unity-4.8-api/*.dll')+glob.glob(D+'/UnityReferenceAssemblies/unity-4.8-api/Facades/*.dll')
base='UNITY_2022_3_OR_NEWER;UNITY_2022_3_62;UNITY_2022_3;UNITY_2022;UNITY_2022_2_OR_NEWER;UNITY_2022_1_OR_NEWER;UNITY_2021_3_OR_NEWER;UNITY_2021_2_OR_NEWER;UNITY_2021_1_OR_NEWER;UNITY_2020_3_OR_NEWER;UNITY_2020_2_OR_NEWER;UNITY_2020_1_OR_NEWER;UNITY_2019_4_OR_NEWER;UNITY_2019_3_OR_NEWER;UNITY_2019_2_OR_NEWER;UNITY_2019_1_OR_NEWER;UNITY_2018_3_OR_NEWER;UNITY_2018_1_OR_NEWER;UNITY_2017_1_OR_NEWER;UNITY_5_3_OR_NEWER;ENABLE_VR;ENABLE_XR;ENABLE_LEGACY_INPUT_MANAGER;ENABLE_VR_MODULE;ENABLE_XR_MODULE;USING_ANIMATION_MODULE;XR_MGMT_GTE_320;ENABLE_BURST_1_0_0_OR_NEWER;UNITY_64;CSHARP_7_3_OR_NEWER;ENABLE_PROFILER;NET_STANDARD_2_1;UNITY_ANDROID'
def cs(name,dirs,refs=[],editor=False,extra='',excl=(),out=None):
    src=[f for d in dirs for f in glob.glob(d+'/**/*.cs',recursive=True) if not any(x in f for x in excl)]; out=out or name; full=editor=='full'
    r=(fw if full else ref)+eng+(ed if editor else [])+[f'{O}/{x}.dll' for x in refs]+([U+'/pk/com.unity.burst-1.8.21/Unity.Burst.Unsafe.dll'] if editor else [])
    if name in('Core','URP','Coll'): r+=[]
    a=['-target:library','-nologo','-noconfig','-nostdlib+','-unsafe+','-langversion:9.0','-deterministic','-nowarn:0169,0649,0414,0618,0612,0108,0109,1701,1702,0436,0067,1591,8632,0162,0219,0168,0282,3021,0660,0661',f'-out:{O}/{out}.dll','-define:'+base+(';UNITY_EDITOR;UNITY_EDITOR_64;UNITY_EDITOR_LINUX' if editor else '')+extra]+['-r:'+x for x in r]+src
    open(f'{O}/{out}.rsp','w').write('\n'.join('"%s"'%x if ' ' in x else x for x in a)); p=subprocess.run([D+'/NetCoreRuntime/dotnet',D+'/DotNetSdkRoslyn/csc.dll','@'+f'{O}/{out}.rsp'],capture_output=True,text=True); L=[l for l in p.stdout.split('\n') if 'error' in l or ('/EDH/' in l and 'warning' in l)]
    print(out,len(src),'files','OK' if p.returncode==0 else 'FAILED %d'%len(L)); [print('  ',l.replace(P,'').replace(B,'')[:260]) for l in L[:int(os.environ.get('N','14'))]]; return p.returncode==0
M,Bu,UI,LE,C,CE,UC,UR,X,XE,OC=['Unity.Mathematics', 'Unity.Burst', 'UnityEngine.UI', 'UnityEngine.SpatialTracking', 'Unity.RenderPipelines.Core.Runtime', 'Unity.RenderPipelines.Core.Editor', 'Unity.RenderPipelines.Universal.Config.Runtime', 'Unity.RenderPipelines.Universal.Runtime', 'Unity.XR.Management', 'Unity.XR.Management.Editor', 'Unity.XR.Oculus']
if 'burst' in sys.argv:
    SH='Unity.RenderPipeline.Universal.ShaderLibrary'; cs(SH,[B+'/com.unity.render-pipelines.universal/ShaderLibrary'],[C],editor='full'); BR='Unity.InternalAPIEngineBridge.001'; cs(BR,[B+'/com.unity.render-pipelines.universal/Runtime/2D/InternalBridge'],editor='full'); cs(UR,[B+'/com.unity.render-pipelines.universal/Runtime'],[BR,SH,M,Bu,UI,C,UC,CE],editor='full',excl=('InternalBridge',))
if 'deps' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor as T
    E='full'; ph=';PACKAGE_PHYSICS;PACKAGE_PHYSICS2D;PACKAGE_ANIMATION'; go=lambda *f:list(T(3).map(lambda g:g(),f))
    go(lambda:cs(M,[K+'/com.unity.mathematics-1.2.6/Unity.Mathematics'],editor=E),lambda:cs(UI,[B+'/com.unity.ugui/Runtime'],editor=E,extra=ph),lambda:cs(LE,[K+'/com.unity.xr.legacyinputhelpers-2.1.12/Runtime'],editor=E),lambda:cs(X,[K+'/com.unity.xr.management-4.4.0/Runtime'],editor=E))
    go(lambda:cs(Bu,[K+'/com.unity.burst-1.8.21/Runtime'],[M],editor=E),lambda:cs(C,[B+'/com.unity.render-pipelines.core/Runtime'],[UI],editor=E),lambda:cs(XE,[K+'/com.unity.xr.management-4.4.0/Editor'],[X,LE],editor=E),lambda:cs(OC,[K+'/com.unity.xr.oculus-4.5.1/Runtime'],[X,UI],editor=E))
    go(lambda:cs(CE,[B+'/com.unity.render-pipelines.core/Editor'],[UI,C],editor=E),lambda:cs(UC,[B+'/com.unity.render-pipelines.universal-config/Runtime'],[C],editor=E))
    cs(UR,[B+'/com.unity.render-pipelines.universal/Runtime'],[M,Bu,UI,C,UC,CE],editor=E)
cs('EDHPlayer',[P+'/Scripts'],['OculusP','MgmtP'])
if cs('EDH',[P+'/Scripts'],[OC,X],editor='full'): cs('EDHEditor',[P+'/Editor'],['EDH',C,UR,X,XE,OC],editor='full')
