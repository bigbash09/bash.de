# compile the project's scripts against the stand-in engine and play them.   bash build.sh [arguments for Play.cs]
. ${EDH_WORK:?set EDH_WORK to the folder that holds env.sh}/env.sh; D=$S/u/ed/opt/unity/Editor/Data; O=$S/u/sim; mkdir -p $O; H=$B/check/sim; F=$(ls -d $D/NetCoreRuntime/shared/Microsoft.NETCore.App/*)
{ echo -target:exe; echo -nologo; echo -noconfig; echo -nostdlib+; echo -langversion:9.0; echo -optimize+; echo -unsafe+; echo -nowarn:0169,0649,0414,0618,0108,0109,0436,0067,8632,0162,0219,0168,0282,0114,0660,0661,8600; for f in $F/System*.dll $F/netstandard.dll $F/mscorlib.dll $F/Microsoft.CSharp.dll; do case $f in *Native*|*/System.IO.Compression.Native*) ;; *) echo "-r:$f";; esac; done; echo "-out:$O/sim.dll"; ls $B/../unity/Assets/EDH/Scripts/*.cs $H/*.cs; } > $O/sim.rsp
$D/NetCoreRuntime/dotnet $D/DotNetSdkRoslyn/csc.dll @$O/sim.rsp | sed "s#$B/../unity/Assets/EDH/##" | head -${N:-30}
echo '{"runtimeOptions":{"tfm":"net6.0","framework":{"name":"Microsoft.NETCore.App","version":"6.0.0"},"configProperties":{"System.Globalization.Invariant":true}}}' > $O/sim.runtimeconfig.json
[ -f $S/u/lengths.json ] || python3 - $B/out > $S/u/lengths.json <<'P'
import sys,glob,os,subprocess,json
from concurrent.futures import ThreadPoolExecutor as T
f=glob.glob(sys.argv[1]+'/voice/*.ogg')+glob.glob(sys.argv[1]+'/sound/*.ogg'); L=lambda x:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',x],capture_output=True,text=True).stdout)
print(json.dumps(dict(zip([os.path.basename(x) for x in f],T(4).map(L,f)))))
P
