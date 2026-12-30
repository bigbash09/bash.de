using UnityEditor;
using UnityEngine;

namespace EDH.EditorTools
{
    /// <summary>Import settings for the project's own pictures and sounds, decided by folder.</summary>
    public class TextureRules : AssetPostprocessor
    {
        public override uint GetVersion() { return 4; }

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith("Assets/EDH/")) return;
            var t = (TextureImporter)assetImporter; bool light = assetPath.Contains("/Light/"), ui = assetPath.Contains("/Resources/EDH/ui/"), normal = assetPath.Contains("_Normal");
            t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            t.sRGBTexture = !normal; t.mipmapEnabled = true; t.npotScale = TextureImporterNPOTScale.None;
            t.maxTextureSize = 2048; t.filterMode = FilterMode.Trilinear; t.anisoLevel = light ? 1 : 4;
            t.wrapMode = light || ui ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
            t.alphaIsTransparency = ui; t.textureCompression = TextureImporterCompression.CompressedHQ;
            if (ui) t.mipMapBias = -0.4f;
            var a = t.GetPlatformTextureSettings("Android"); a.overridden = true; a.maxTextureSize = 2048;
            a.format = light || ui ? TextureImporterFormat.ASTC_4x4 : normal ? TextureImporterFormat.ASTC_5x5 : TextureImporterFormat.ASTC_6x6;
            t.SetPlatformTextureSettings(a);
        }

        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/EDH/")) return;
            var i = (AudioImporter)assetImporter; bool shortSound = assetPath.Contains("/sound/") && !System.Array.Exists(new[] { "gallery", "studio", "court", "village" }, n => assetPath.EndsWith(n + ".ogg"));
            var s = i.defaultSampleSettings; s.loadType = shortSound ? AudioClipLoadType.DecompressOnLoad : AudioClipLoadType.CompressedInMemory;
            s.compressionFormat = AudioCompressionFormat.Vorbis; s.quality = 0.7f; i.defaultSampleSettings = s; i.forceToMono = true;
        }
    }
}
