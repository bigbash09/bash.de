// RRB Gallery - Unity importer (Editor only)
//
// Put the whole RRB_Gallery folder anywhere under Assets/ (e.g. Assets/RRB_Gallery),
// keep this file inside an "Editor" folder, then run:
//
//     Tools > RRB Gallery > Set Up Everything
//
// which does, in order:
//   1. Configure Textures   - normal maps as Normal Map, data maps linear, repeat wrap
//   2. Build Materials      - one material per entry in rrb_gallery_manifest.json
//                             (URP/Lit if URP is active, otherwise Standard)
//   3. Configure Model      - remaps the FBX's materials to the built ones by name,
//                             generates lightmap UVs, marks it static
//   4. Place In Scene       - instantiates the model, adds spot lights at the LT_* markers
//                             (aimed at their _Aim children) and box reflection probes
//                             from the RP_*_Min / _Max markers
//
// Every step is also available on its own in the same menu. Re-running is safe:
// materials are updated in place.
//
// Units: 1 unit = 1 m. Lighting defaults to Baked (VR friendly): bake with
// Window > Rendering > Lighting > Generate Lighting.

#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace RRBGallery
{
    [Serializable]
    public class MatEntry
    {
        public string name;
        public string baseMap;
        public float[] baseColor;       // sRGB 0..1 + alpha
        public string normalMap;
        public float normalScale = 1f;
        public string metallicSmoothnessMap;
        public float metallic;
        public float smoothness;
        public string emissionMap;
        public float[] emissionColor;   // sRGB 0..1
        public float emissionIntensity;
        public string surface;          // opaque | transparent | cutout
        public float tileMeters;
        public string note;
    }

    [Serializable]
    public class LightEntry
    {
        public string name;
        public string type;
        public float[] color;
        public float intensity;
        public float range;
        public float spotAngle;
        public float innerSpotAngle;
        public float lumens;
    }

    [Serializable]
    public class Manifest
    {
        public string model;
        public string texturesFolder;
        public MatEntry[] materials;
        public LightEntry[] lights;
        public string[] probes;
    }

    public static class RRBGalleryImporter
    {
        const string Menu = "Tools/RRB Gallery/";

        static string Root()
        {
            var guids = AssetDatabase.FindAssets("rrb_gallery_manifest");
            foreach (var g in guids)
            {
                var p = AssetDatabase.GUIDToAssetPath(g);
                if (p.EndsWith(".json")) return Path.GetDirectoryName(p).Replace('\\', '/');
            }
            throw new Exception("rrb_gallery_manifest.json not found under Assets/");
        }

        static Manifest Load(out string root)
        {
            root = Root();
            var json = File.ReadAllText(Path.Combine(root, "rrb_gallery_manifest.json"));
            return JsonUtility.FromJson<Manifest>(json);
        }

        static bool IsURP()
        {
            var rp = GraphicsSettings.currentRenderPipeline;
            return rp != null && rp.GetType().Name.Contains("Universal");
        }

        [MenuItem(Menu + "Set Up Everything", priority = 0)]
        public static void All()
        {
            ConfigureTextures();
            BuildMaterials();
            ConfigureModel();
            PlaceInScene();
        }

        // ------------------------------------------------------------------
        [MenuItem(Menu + "1. Configure Textures", priority = 20)]
        public static void ConfigureTextures()
        {
            var m = Load(out var root);
            var texDir = root + "/" + m.texturesFolder;
            foreach (var g in AssetDatabase.FindAssets("t:Texture2D", new[] { texDir }))
            {
                var p = AssetDatabase.GUIDToAssetPath(g);
                var ti = AssetImporter.GetAtPath(p) as TextureImporter;
                if (ti == null) continue;
                var f = Path.GetFileNameWithoutExtension(p);
                ti.wrapMode = TextureWrapMode.Repeat;
                ti.mipmapEnabled = true;
                ti.anisoLevel = 8;
                ti.maxTextureSize = 2048;
                if (f.EndsWith("_Normal"))
                {
                    ti.textureType = TextureImporterType.NormalMap;
                }
                else if (f.EndsWith("_Roughness") || f.EndsWith("_Metallic") || f.EndsWith("_MetallicSmoothness"))
                {
                    ti.textureType = TextureImporterType.Default;
                    ti.sRGBTexture = false;
                }
                else
                {
                    ti.textureType = TextureImporterType.Default;
                    ti.sRGBTexture = true;
                    ti.alphaIsTransparency = f.StartsWith("Logo_Decal");
                }
                ti.SaveAndReimport();
            }
            Debug.Log("[RRB] textures configured");
        }

        // ------------------------------------------------------------------
        static Texture2D Tex(string root, Manifest m, string file)
        {
            if (string.IsNullOrEmpty(file)) return null;
            return AssetDatabase.LoadAssetAtPath<Texture2D>(root + "/" + m.texturesFolder + "/" + file);
        }

        static Color C(float[] a, float alpha = 1f)
        {
            if (a == null || a.Length < 3) return Color.white;
            return new Color(a[0], a[1], a[2], a.Length > 3 ? a[3] : alpha);
        }

        [MenuItem(Menu + "2. Build Materials", priority = 21)]
        public static void BuildMaterials()
        {
            var m = Load(out var root);
            var matDir = root + "/Materials";
            if (!AssetDatabase.IsValidFolder(matDir)) AssetDatabase.CreateFolder(root, "Materials");
            bool urp = IsURP();
            var shader = Shader.Find(urp ? "Universal Render Pipeline/Lit" : "Standard");
            foreach (var e in m.materials)
            {
                var path = matDir + "/" + e.name + ".mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (mat == null) { mat = new Material(shader); AssetDatabase.CreateAsset(mat, path); }
                mat.shader = shader;
                var baseTex = Tex(root, m, e.baseMap);
                var nrm = Tex(root, m, e.normalMap);
                var ms = Tex(root, m, e.metallicSmoothnessMap);
                var emi = Tex(root, m, e.emissionMap);
                var col = C(e.baseColor);
                if (urp)
                {
                    mat.SetTexture("_BaseMap", baseTex);
                    mat.SetColor("_BaseColor", col);
                    mat.SetFloat("_WorkflowMode", 1f);
                    if (nrm) { mat.SetTexture("_BumpMap", nrm); mat.SetFloat("_BumpScale", e.normalScale); mat.EnableKeyword("_NORMALMAP"); }
                    else { mat.SetTexture("_BumpMap", null); mat.DisableKeyword("_NORMALMAP"); }
                    if (ms)
                    {
                        mat.SetTexture("_MetallicGlossMap", ms);
                        mat.EnableKeyword("_METALLICSPECGLOSSMAP");
                        mat.SetFloat("_Smoothness", 1f);
                        mat.SetFloat("_SmoothnessTextureChannel", 0f);
                    }
                    else
                    {
                        mat.SetTexture("_MetallicGlossMap", null);
                        mat.DisableKeyword("_METALLICSPECGLOSSMAP");
                        mat.SetFloat("_Metallic", e.metallic);
                        mat.SetFloat("_Smoothness", e.smoothness);
                    }
                }
                else
                {
                    mat.SetTexture("_MainTex", baseTex);
                    mat.SetColor("_Color", col);
                    if (nrm) { mat.SetTexture("_BumpMap", nrm); mat.SetFloat("_BumpScale", e.normalScale); mat.EnableKeyword("_NORMALMAP"); }
                    if (ms)
                    {
                        mat.SetTexture("_MetallicGlossMap", ms);
                        mat.EnableKeyword("_METALLICGLOSSMAP");
                        mat.SetFloat("_GlossMapScale", 1f);
                    }
                    else
                    {
                        mat.SetFloat("_Metallic", e.metallic);
                        mat.SetFloat("_Glossiness", e.smoothness);
                    }
                }

                // emission
                if (e.emissionIntensity > 0f)
                {
                    var ec = C(e.emissionColor) * e.emissionIntensity;           // HDR colour
                    mat.SetColor("_EmissionColor", ec);
                    if (emi) mat.SetTexture("_EmissionMap", emi);
                    mat.EnableKeyword("_EMISSION");
                    mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive;
                }
                else
                {
                    mat.SetColor("_EmissionColor", Color.black);
                    mat.DisableKeyword("_EMISSION");
                    mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.EmissiveIsBlack;
                }

                // surface type
                SetSurface(mat, e.surface, urp);
                mat.enableInstancing = true;
                EditorUtility.SetDirty(mat);
            }
            AssetDatabase.SaveAssets();
            Debug.Log($"[RRB] {m.materials.Length} materials built ({(urp ? "URP Lit" : "Standard")}) in {matDir}");
        }

        static void SetSurface(Material mat, string surface, bool urp)
        {
            surface = string.IsNullOrEmpty(surface) ? "opaque" : surface;
            if (urp)
            {
                mat.SetFloat("_Surface", surface == "transparent" ? 1f : 0f);
                mat.SetFloat("_AlphaClip", surface == "cutout" ? 1f : 0f);
                mat.SetFloat("_Cutoff", 0.5f);
                if (surface == "transparent")
                {
                    mat.SetOverrideTag("RenderType", "Transparent");
                    mat.SetFloat("_Blend", 0f);
                    mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                    mat.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                    mat.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
                    mat.SetFloat("_DstBlendAlpha", (float)BlendMode.OneMinusSrcAlpha);
                    mat.SetFloat("_ZWrite", 0f);
                    mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                    mat.DisableKeyword("_ALPHATEST_ON");
                    mat.renderQueue = (int)RenderQueue.Transparent;
                }
                else
                {
                    mat.SetOverrideTag("RenderType", surface == "cutout" ? "TransparentCutout" : "Opaque");
                    mat.SetFloat("_SrcBlend", (float)BlendMode.One);
                    mat.SetFloat("_DstBlend", (float)BlendMode.Zero);
                    mat.SetFloat("_ZWrite", 1f);
                    mat.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
                    if (surface == "cutout") mat.EnableKeyword("_ALPHATEST_ON"); else mat.DisableKeyword("_ALPHATEST_ON");
                    mat.renderQueue = surface == "cutout" ? (int)RenderQueue.AlphaTest : -1;
                }
            }
            else
            {
                float mode = surface == "transparent" ? 3f : surface == "cutout" ? 1f : 0f;
                mat.SetFloat("_Mode", mode);
                if (surface == "transparent")
                {
                    mat.SetOverrideTag("RenderType", "Transparent");
                    mat.SetInt("_SrcBlend", (int)BlendMode.One);
                    mat.SetInt("_DstBlend", (int)BlendMode.OneMinusSrcAlpha);
                    mat.SetInt("_ZWrite", 0);
                    mat.EnableKeyword("_ALPHAPREMULTIPLY_ON");
                    mat.renderQueue = (int)RenderQueue.Transparent;
                }
                else if (surface == "cutout")
                {
                    mat.SetOverrideTag("RenderType", "TransparentCutout");
                    mat.EnableKeyword("_ALPHATEST_ON");
                    mat.renderQueue = (int)RenderQueue.AlphaTest;
                }
            }
        }

        // ------------------------------------------------------------------
        [MenuItem(Menu + "3. Configure Model", priority = 22)]
        public static void ConfigureModel()
        {
            var m = Load(out var root);
            var modelPath = root + "/" + m.model;
            var mi = AssetImporter.GetAtPath(modelPath) as ModelImporter;
            if (mi == null) { Debug.LogError("[RRB] model not found: " + modelPath); return; }
            mi.globalScale = 1f;
            mi.useFileScale = true;
            mi.importCameras = false;
            mi.importLights = false;
            mi.generateSecondaryUV = true;              // lightmap UVs
            mi.secondaryUVHardAngle = 70f;
            mi.secondaryUVPackMargin = 8f;
            mi.importNormals = ModelImporterNormals.Import;
            mi.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            mi.materialLocation = ModelImporterMaterialLocation.InPrefab;
            // remap every embedded material to the asset of the same name
            var matDir = root + "/Materials";
            foreach (var g in AssetDatabase.FindAssets("t:Material", new[] { matDir }))
            {
                var mat = AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(g));
                mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), mat.name), mat);
            }
            mi.SaveAndReimport();
            Debug.Log("[RRB] model configured and materials remapped: " + modelPath);
        }

        // ------------------------------------------------------------------
        [MenuItem(Menu + "4. Place In Scene", priority = 23)]
        public static void PlaceInScene()
        {
            var m = Load(out var root);
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/" + m.model);
            if (prefab == null) { Debug.LogError("[RRB] model not found"); return; }
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            go.name = "RRB_Gallery";
            Undo.RegisterCreatedObjectUndo(go, "Place RRB Gallery");

            var all = go.GetComponentsInChildren<Transform>(true);
            var byName = new Dictionary<string, Transform>();
            foreach (var t in all) byName[t.name] = t;

            foreach (var r in go.GetComponentsInChildren<MeshRenderer>(true))
            {
                GameObjectUtility.SetStaticEditorFlags(r.gameObject,
                    StaticEditorFlags.ContributeGI | StaticEditorFlags.ReflectionProbeStatic |
                    StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic | StaticEditorFlags.BatchingStatic);
                r.shadowCastingMode = ShadowCastingMode.On;
            }

            // lights
            var lightRoot = new GameObject("RRB_Lights").transform;
            lightRoot.SetParent(go.transform, false);
            int n = 0;
            foreach (var le in m.lights)
            {
                if (!byName.TryGetValue(le.name, out var marker)) continue;
                byName.TryGetValue(le.name + "_Aim", out var aim);
                var lg = new GameObject(le.name.Replace("LT_", ""));
                lg.transform.SetParent(lightRoot, true);
                lg.transform.position = marker.position;
                if (aim != null) lg.transform.rotation = Quaternion.LookRotation(aim.position - marker.position, Vector3.up);
                var l = lg.AddComponent<Light>();
                l.type = LightType.Spot;
                l.color = C(le.color);
                l.intensity = le.intensity;
                l.range = le.range;
                l.spotAngle = le.spotAngle;
                l.innerSpotAngle = Mathf.Clamp(le.innerSpotAngle, 1f, le.spotAngle);
                l.shadows = LightShadows.Soft;
                l.lightmapBakeType = LightmapBakeType.Baked;
                n++;
            }

            // reflection probes (box projected)
            foreach (var p in m.probes)
            {
                if (!byName.TryGetValue(p + "_Min", out var a) || !byName.TryGetValue(p + "_Max", out var b)) continue;
                var bounds = new Bounds(a.position, Vector3.zero);
                bounds.Encapsulate(b.position);
                var pg = new GameObject(p);
                pg.transform.SetParent(go.transform, true);
                pg.transform.position = bounds.center + Vector3.up * (-bounds.extents.y + 1.6f);
                var rp = pg.AddComponent<ReflectionProbe>();
                rp.mode = ReflectionProbeMode.Baked;
                rp.boxProjection = true;
                rp.size = bounds.size;
                rp.center = bounds.center - pg.transform.position;
                rp.resolution = 256;
            }

            // marker empties are only placement helpers
            foreach (var t in all)
                if (t != null && (t.name.StartsWith("LT_") || t.name.StartsWith("RP_"))) t.gameObject.SetActive(false);

            Selection.activeGameObject = go;
            Debug.Log($"[RRB] placed model, {n} lights, {m.probes.Length} reflection probes. " +
                      "Bake: Window > Rendering > Lighting > Generate Lighting.");
        }
    }
}
#endif
