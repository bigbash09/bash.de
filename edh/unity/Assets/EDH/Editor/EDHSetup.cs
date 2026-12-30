using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEditor.XR.Management;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.XR.Management;

namespace EDH.EditorTools
{
    /// <summary>Turns the files in this project into finished scenes and a Quest build. Menu: EDH.</summary>
    public static class EDHSetup
    {
        const string Root = "Assets/EDH/", Gen = "Assets/EDH/Generated/", Res = "Assets/EDH/Resources/EDH/", Continue = "EDH.continue";
        public const string Apk = "Builds/ExperientialDesignHistory.apk", Version = "1.1";
        // each place: its file, what to call it while it is being made, and the script that runs it. The gallery comes first.
        static readonly string[] Names = { "Hub", "Bauhaus1", "Kumasi", "Printing" }, Spoken = { "The gallery", "The Weimar studio", "The court in Kumasi", "The printing village" };
        static readonly Type[] Flows = { typeof(HubFlow), typeof(BauhausFlow), typeof(CourtFlow), typeof(VillageFlow) };
        static string ScenePath(string n) { return "Assets/Scenes/" + n + ".unity"; }
        public static bool Done { get { return Names.All(n => File.Exists(ScenePath(n))) && AssetDatabase.LoadAssetAtPath<GameObject>(Res + "Common.prefab") != null; } }
        public static bool HasAndroid { get { return BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android); } }

        [MenuItem("EDH/1  Set up everything", priority = 1)]
        public static void SetUp()
        {
            if (EditorApplication.isPlaying) { EditorUtility.DisplayDialog("Experiential Design History", "Stop Play mode first.", "OK"); return; }
            if (!HasAndroid) { NoAndroid(); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            SessionState.SetBool(Continue, true);
            Player();
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.Android) EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
            Wait();
        }

        static void NoAndroid()
        {
            EditorUtility.DisplayDialog("One thing is missing", "Unity needs its Android tools to build for the Quest.\n\nIn Unity Hub: Installs > the cog beside 2022.3.62f3 > Add modules > tick Android Build Support, and both items under it. Then open this project again.", "OK");
        }

        // Switching to Android restarts Unity's scripts, so the rest of the work waits for that to finish.
        [InitializeOnLoadMethod]
        static void Wait() { if (SessionState.GetBool(Continue, false)) { EditorApplication.update -= Tick; EditorApplication.update += Tick; } }
        static void Tick()
        {
            if (EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            EditorApplication.update -= Tick; if (!SessionState.GetBool(Continue, false)) return;
            SessionState.SetBool(Continue, false);
            try
            {
                BuildContent();
                Debug.Log("EDH: everything is set up. Press Play to preview, or choose EDH > 2  Build and run on the headset.");
                EditorUtility.DisplayDialog("Experiential Design History", "Everything is set up.\n\nPress Play to preview it here, or connect your Quest 3S and choose EDH > 2  Build and run on the headset.", "OK");
            }
            catch (Exception e) { Debug.LogException(e); EditorUtility.DisplayDialog("Setup stopped", e.Message + "\n\nThe red message in the Console window says where. Send it to me and I can fix it.", "OK"); }
            finally { EditorUtility.ClearProgressBar(); }
        }

        static void Say(string s, float k) { EditorUtility.DisplayProgressBar("Setting up Experiential Design History", s, k); }

        static void BuildContent()
        {
            foreach (var d in new[] { "Assets/EDH/Generated", "Assets/Scenes", "Assets/Settings", "Assets/XR", "Assets/XR/Loaders", "Assets/XR/Settings" }) Directory.CreateDirectory(d);
            AssetDatabase.Refresh();
            Say("Graphics settings", 0.05f); Pipeline();
            Say("Headset settings", 0.1f); Headset();
            Say("Interface materials", 0.15f);
            Interface("Panel", CompareFunction.LessEqual, 3000); Interface("PanelOnTop", CompareFunction.Always, 4000);
            Say("Shared models", 0.2f); var common = Room("Common", false); PrefabUtility.SaveAsPrefabAsset(common, Res + "Common.prefab"); UnityEngine.Object.DestroyImmediate(common);
            for (int i = 0; i < Names.Length; i++) { Say(Spoken[i], 0.3f + 0.17f * i); Scene(Names[i], ScenePath(Names[i]), Flows[i]); }
            EditorBuildSettings.scenes = Names.Select(n => new EditorBuildSettingsScene(ScenePath(n), true)).ToArray();
            AssetDatabase.SaveAssets(); EditorSceneManager.OpenScene(ScenePath(Names[0]));
        }

        // ---- project settings ----
        static void Player()
        {
            PlayerSettings.companyName = "Experiential Design History"; PlayerSettings.productName = "Experiential Design History";
            PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Android, "com.edh.gallery"); PlayerSettings.bundleVersion = Version; PlayerSettings.Android.bundleVersionCode = 11;
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel29; PlayerSettings.Android.targetSdkVersion = AndroidSdkVersions.AndroidApiLevelAuto;     // whatever is installed, so nothing extra is downloaded
            PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.Android, false); PlayerSettings.SetGraphicsAPIs(BuildTarget.Android, new[] { GraphicsDeviceType.Vulkan });
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft; PlayerSettings.gpuSkinning = false; PlayerSettings.stripEngineCode = true;
            PlayerSettings.SetMobileMTRendering(BuildTargetGroup.Android, true); PlayerSettings.graphicsJobs = false;
            EditorUserBuildSettings.androidBuildSubtarget = MobileTextureSubtarget.ASTC; EditorUserBuildSettings.androidBuildSystem = AndroidBuildSystem.Gradle;
        }

        static void Pipeline()
        {
            const string r = "Assets/Settings/EDH_Renderer.asset", p = "Assets/Settings/EDH_Pipeline.asset";
            var data = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(r);
            if (data == null) { data = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(data, r); }
            ResourceReloader.ReloadAllNullIn(data, UniversalRenderPipelineAsset.packagePath);
            data.postProcessData = null; data.intermediateTextureMode = IntermediateTextureMode.Auto; EditorUtility.SetDirty(data);
            var a = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(p);
            if (a == null) { a = UniversalRenderPipelineAsset.Create(data); AssetDatabase.CreateAsset(a, p); }
            a.msaaSampleCount = 4; a.supportsHDR = false; a.supportsCameraDepthTexture = false; a.supportsCameraOpaqueTexture = false; a.shadowDistance = 0; a.renderScale = 1; a.useSRPBatcher = true;
            var o = new SerializedObject(a); Off(o, "m_MainLightShadowsSupported"); Off(o, "m_AdditionalLightShadowsSupported"); Off(o, "m_AdditionalLightsRenderingMode"); Off(o, "m_SoftShadowsSupported"); o.ApplyModifiedProperties();
            EditorUtility.SetDirty(a); GraphicsSettings.defaultRenderPipeline = a;
            for (int i = 0, now = QualitySettings.GetQualityLevel(); i <= QualitySettings.names.Length; i++) { QualitySettings.SetQualityLevel(i < QualitySettings.names.Length ? i : now, false); QualitySettings.renderPipeline = a; QualitySettings.vSyncCount = 0; QualitySettings.globalTextureMipmapLimit = 0; QualitySettings.anisotropicFiltering = AnisotropicFiltering.Enable; }
        }
        static void Off(SerializedObject o, string f) { var p = o.FindProperty(f); if (p == null) return; if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = false; else p.intValue = 0; }

        static void Headset()
        {
            XRGeneralSettingsPerBuildTarget all;
            if (!EditorBuildSettings.TryGetConfigObject(XRGeneralSettings.k_SettingsKey, out all) || all == null)
            {
                const string f = "Assets/XR/XRGeneralSettingsPerBuildTarget.asset"; all = AssetDatabase.LoadAssetAtPath<XRGeneralSettingsPerBuildTarget>(f);
                if (all == null) { all = ScriptableObject.CreateInstance<XRGeneralSettingsPerBuildTarget>(); AssetDatabase.CreateAsset(all, f); }
                EditorBuildSettings.AddConfigObject(XRGeneralSettings.k_SettingsKey, all, true);
            }
            if (!all.HasManagerSettingsForBuildTarget(BuildTargetGroup.Android)) all.CreateDefaultManagerSettingsForBuildTarget(BuildTargetGroup.Android);
            all.SettingsForBuildTarget(BuildTargetGroup.Android).InitManagerOnStart = true;
            var manager = all.ManagerSettingsForBuildTarget(BuildTargetGroup.Android); manager.automaticLoading = true; manager.automaticRunning = true;
            var loader = Asset<Unity.XR.Oculus.OculusLoader>("Assets/XR/Loaders/OculusLoader.asset");
            if (!manager.TrySetLoaders(new List<XRLoader> { loader })) throw new Exception("The Oculus XR plug-in could not be switched on.");
            loader.WasAssignedToBuildTarget(BuildTargetGroup.Android);
            Unity.XR.Oculus.OculusSettings s;
            if (!EditorBuildSettings.TryGetConfigObject("Unity.XR.Oculus.Settings", out s) || s == null) { s = Asset<Unity.XR.Oculus.OculusSettings>("Assets/XR/Settings/OculusSettings.asset"); EditorBuildSettings.AddConfigObject("Unity.XR.Oculus.Settings", s, true); }
            s.m_StereoRenderingModeAndroid = Unity.XR.Oculus.OculusSettings.StereoRenderingModeAndroid.Multiview; s.SymmetricProjection = true; s.OptimizeBufferDiscards = true; s.PhaseSync = true; s.DepthSubmission = false; s.LateLatching = false;
            s.TargetQuest2 = true; s.TargetQuest3 = true; s.TargetQuest3S = true; s.TargetQuestPro = false;
            foreach (UnityEngine.Object x in new UnityEngine.Object[] { all, all.SettingsForBuildTarget(BuildTargetGroup.Android), manager, loader, s }) EditorUtility.SetDirty(x);
            AssetDatabase.SaveAssets();
        }

        static T Asset<T>(string path) where T : ScriptableObject
        {
            var found = AssetDatabase.FindAssets("t:" + typeof(T).Name).Select(g => AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g))).FirstOrDefault(x => x != null);
            if (found != null) return found;
            var a = ScriptableObject.CreateInstance<T>(); AssetDatabase.CreateAsset(a, path); return a;
        }

        // ---- content ----
        static Shader Find(string n) { var s = Shader.Find(n); if (s == null) throw new Exception("The shader " + n + " is missing."); return s; }

        static Material Mat(string path, string shader)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null) { m = new Material(Find(shader)); AssetDatabase.CreateAsset(m, path); } else m.shader = Find(shader);
            return m;
        }

        static void Interface(string n, CompareFunction depth, int queue)
        {
            var m = Mat(Res + n + ".mat", "EDH/Panel"); m.SetFloat("_ZTest", (float)depth); m.renderQueue = queue; EditorUtility.SetDirty(m);
        }

        static readonly Dictionary<string, Texture2D> pictures = new Dictionary<string, Texture2D>();
        static Texture2D Picture(string file)
        {
            Texture2D t; string n = Path.GetFileNameWithoutExtension(file);
            if (pictures.TryGetValue(n, out t) && t != null) return t;
            foreach (var e in new[] { ".jpg", ".png" }) { t = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "Textures/" + n + e); if (t != null) break; }
            if (t == null) throw new Exception("The picture " + file + " is missing from " + Root + "Textures.");
            return pictures[n] = t;
        }

        [Serializable] class LightRange { public string name; public float range; }
        [Serializable] class LightInfo { public LightRange[] maps; public float cubeRange; }
        static LightInfo Light(string room) { return JsonUtility.FromJson<LightInfo>(File.ReadAllText(Root + "Light/" + room + "_light.json")); }

        static Material Make(string room, MatData d, string lightmap, LightInfo light)
        {
            string shader = d.kind == "glass" ? "EDH/Glass" : d.kind == "unlit" ? "EDH/Glow" : "EDH/Surface";
            string safe = new string(d.name.Select(c => char.IsLetterOrDigit(c) || c == '_' ? c : '-').ToArray());
            var m = Mat(Gen + room + "_" + safe + (lightmap == "" ? "" : "_" + lightmap.Substring(room.Length + 1)) + ".mat", shader);
            var colour = new Color(d.color[0], d.color[1], d.color[2], d.kind == "glass" ? 0.1f : 1f); m.SetColor("_BaseColor", colour); m.enableInstancing = false;
            if (d.kind != "glass" && !string.IsNullOrEmpty(d.@base)) m.SetTexture("_BaseMap", Picture(d.@base));
            if (d.kind == "unlit") m.SetFloat("_Strength", d.emission);
            if (shader == "EDH/Surface")
            {
                m.SetFloat("_Rough", Mathf.Lerp(d.rough, 0.12f, d.coat)); m.SetFloat("_Metal", d.metal);
                bool bump = !string.IsNullOrEmpty(d.normal); if (bump) m.SetTexture("_BumpMap", Picture(d.normal)); Key(m, "_NORMALMAP", "_UseNormal", bump);
                bool cut = d.kind == "cutout"; Key(m, "_CUTOUT", "_UseCutout", cut); m.renderQueue = cut ? 2450 : 2000;
                Key(m, "_BAKED", "_UseBaked", lightmap != "");
                if (lightmap != "")
                {
                    var t = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "Light/" + lightmap + ".png"); if (t == null) throw new Exception("The baked light " + lightmap + " is missing.");
                    m.SetTexture("_BakedMap", t); m.SetFloat("_BakedRange", light.maps.First(x => x.name == lightmap).range);
                }
            }
            EditorUtility.SetDirty(m); return m;
        }
        static void Key(Material m, string k, string f, bool on) { m.SetFloat(f, on ? 1 : 0); if (on) m.EnableKeyword(k); else m.DisableKeyword(k); }

        /// <summary>Build a room from its file: meshes, materials, named parts and points.</summary>
        static GameObject Room(string n, bool lit)
        {
            var d = RoomData.Read(Root + "Rooms/" + n + ".edhroom"); var light = lit ? Light(n) : null;
            string file = Gen + n + "_Meshes.asset"; AssetDatabase.DeleteAsset(file);
            var root = new GameObject(n); var info = root.AddComponent<RoomInfo>(); var mats = d.materials.ToDictionary(x => x.name); var cache = new Dictionary<string, Material>(); bool first = true;
            foreach (var md in d.meshes)
            {
                var mesh = d.Build(md);
                if (first) AssetDatabase.CreateAsset(mesh, file); else AssetDatabase.AddObjectToAsset(mesh, file); first = false;
                var g = new GameObject(md.name); g.transform.SetParent(root.transform, false); g.transform.localPosition = RoomData.V(md.pos); g.transform.localRotation = new Quaternion(md.rot[0], md.rot[1], md.rot[2], md.rot[3]);
                g.AddComponent<MeshFilter>().sharedMesh = mesh; var r = g.AddComponent<MeshRenderer>();
                r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
                r.sharedMaterials = md.subs.Select(s =>
                {
                    Material m; string key = s.mat + "|" + md.lightmap;
                    if (!cache.TryGetValue(key, out m)) cache[key] = m = Make(n, mats[s.mat], md.lightmap ?? "", light);
                    return m;
                }).ToArray();
                if (md.name.StartsWith("Static_") || md.name == "Door") g.AddComponent<MeshCollider>().sharedMesh = mesh;     // so the pointer stops at walls and furniture
            }
            info.points = d.points.Select(p => new RoomPoint { name = p.name, pos = RoomData.V(p.pos), yaw = p.yaw, tilt = p.tilt }).ToArray();
            info.floor = Boxes(d.floor); info.blockBoxes = Boxes(d.blockBoxes); info.block = (d.block ?? new DiscData[0]).Select(b => new RoomDisc { pos = RoomData.V(b.pos), r = b.r }).ToArray();
            if (lit)
            {
                var look = root.AddComponent<SceneLook>(); look.cube = Cube(n); look.cubeRange = light.cubeRange; look.exposure = d.exposure; look.ambient = d.ambient; if (d.sun != null && d.sun.Length == 6) { look.sunDirection = new Vector3(d.sun[0], d.sun[1], d.sun[2]); look.sunColour = new Color(d.sun[3], d.sun[4], d.sun[5]); }
            }
            return root;
        }
        static RoomBox[] Boxes(BoxData[] b) { return (b ?? new BoxData[0]).Select(x => new RoomBox { min = RoomData.V(x.min), max = RoomData.V(x.max) }).ToArray(); }

        static Cubemap Cube(string n)
        {
            var b = File.ReadAllBytes(Root + "Light/" + n + ".edhcube"); if (Encoding.ASCII.GetString(b, 0, 4) != "EDHC") throw new Exception(n + ".edhcube is damaged.");
            int size = BitConverter.ToInt32(b, 4), mips = BitConverter.ToInt32(b, 8), at = 16;
            var c = new Cubemap(size, TextureFormat.RGBA32, mips) { name = n + " reflections", filterMode = FilterMode.Trilinear, wrapMode = TextureWrapMode.Clamp };
            for (int m = 0; m < mips; m++) for (int f = 0; f < 6; f++) { int len = Mathf.Max(size >> m, 1); len *= len * 4; var part = new byte[len]; Buffer.BlockCopy(b, at, part, 0, len); c.SetPixelData(part, m, (CubemapFace)f); at += len; }
            c.Apply(false, false); string file = Gen + n + "_Reflections.asset"; AssetDatabase.DeleteAsset(file); AssetDatabase.CreateAsset(c, file); return c;
        }

        static void Scene(string n, string path, Type flow)
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            RenderSettings.skybox = null; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.fog = false; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
            Lightmapping.giWorkflowMode = Lightmapping.GIWorkflowMode.OnDemand;
            var room = Room(n, true); room.AddComponent(flow);
            foreach (Transform t in room.transform) if (t.name.StartsWith("Static_") || t.name.StartsWith("Plain") || t.name.StartsWith("Glass")) GameObjectUtility.SetStaticEditorFlags(t.gameObject, StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic);
            var rig = new GameObject("Visitor"); var cam = new GameObject("Head") { tag = "MainCamera" }; cam.transform.SetParent(rig.transform, false); cam.transform.localPosition = new Vector3(0, 1.62f, 0);
            var c = cam.AddComponent<Camera>(); c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = n == "Hub" ? new Color(0.80f, 0.86f, 0.92f) : new Color(0.72f, 0.79f, 0.87f); c.allowHDR = false; c.nearClipPlane = 0.05f; c.farClipPlane = 260; c.fieldOfView = 70; cam.AddComponent<AudioListener>();
            var extra = c.GetUniversalAdditionalCameraData(); extra.renderPostProcessing = false; extra.renderShadows = false;
            rig.AddComponent<Rig>().cam = c; var spawn = room.GetComponent<RoomInfo>().points.First(p => p.name == "Spawn"); rig.transform.SetPositionAndRotation(spawn.pos, Quaternion.Euler(0, spawn.yaw, 0));
            if (!EditorSceneManager.SaveScene(scene, path)) throw new Exception("Could not save " + path);
        }

        // ---- building ----
        [MenuItem("EDH/2  Build and run on the headset", priority = 2)]
        public static void BuildAndRun() { Build(BuildOptions.AutoRunPlayer | BuildOptions.CompressWithLz4HC); }
        [MenuItem("EDH/3  Build the APK file only", priority = 3)]
        public static void BuildOnly() { Build(BuildOptions.CompressWithLz4HC); }

        static void Build(BuildOptions options)
        {
            if (!HasAndroid) { NoAndroid(); return; }
            if (!Done) { EditorUtility.DisplayDialog("Set up first", "Choose EDH > 1  Set up everything, then build.", "OK"); return; }
            Directory.CreateDirectory("Builds");
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = Names.Select(ScenePath).ToArray(), locationPathName = Apk, target = BuildTarget.Android, targetGroup = BuildTargetGroup.Android, options = options });
            if (report.summary.result == BuildResult.Succeeded) { Debug.Log("EDH: built " + Apk + ", " + (report.summary.totalSize / 1048576) + " MB"); EditorUtility.RevealInFinder(Apk); }
            else EditorUtility.DisplayDialog("The build stopped", "The first red message in the Console window says why. If it mentions a device, check the cable and accept the prompt inside the headset, then try again.", "OK");
        }
    }

    /// <summary>Opens by itself the first time, so nobody has to hunt for the menu.</summary>
    public class StartHere : EditorWindow
    {
        [InitializeOnLoadMethod]
        static void First() { EditorApplication.delayCall += () => { if (!EDHSetup.Done && !SessionState.GetBool("EDH.shown", false) && !SessionState.GetBool("EDH.continue", false)) { SessionState.SetBool("EDH.shown", true); Open(); } }; }

        [MenuItem("EDH/Start here", priority = 20)]
        static void Open() { var w = GetWindow<StartHere>(true, "Experiential Design History"); w.minSize = w.maxSize = new Vector2(440, 250); w.Show(); }

        void OnGUI()
        {
            var text = new GUIStyle(EditorStyles.wordWrappedLabel) { fontSize = 13 }; var big = new GUIStyle(EditorStyles.boldLabel) { fontSize = 17 }; var button = new GUIStyle(GUI.skin.button) { fontSize = 13, fixedHeight = 34 };
            GUILayout.Space(12); GUILayout.Label("Version " + EDHSetup.Version + ": the gallery, the Bauhaus and Adinkra", big); GUILayout.Space(8);
            GUILayout.Label(EDHSetup.Done ? "Setup is finished. Connect your Quest 3S with its cable, accept the prompt inside the headset, then build." : "Press the button once. Unity prepares the scenes, the light and the headset settings. This can take several minutes the first time.", text); GUILayout.Space(12);
            if (GUILayout.Button(EDHSetup.Done ? "Set up again" : "Set up everything", button)) { Close(); EDHSetup.SetUp(); GUIUtility.ExitGUI(); }
            GUI.enabled = EDHSetup.Done; if (GUILayout.Button("Build and run on the headset", button)) { Close(); EDHSetup.BuildAndRun(); GUIUtility.ExitGUI(); }
            GUI.enabled = true;
        }
    }
}
