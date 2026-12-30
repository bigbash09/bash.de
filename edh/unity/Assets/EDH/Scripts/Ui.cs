using System;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    [Serializable] class UiButton { public string id; public float x, y, w, h, wOn; public bool toggle, still; }
    [Serializable] class UiItem { public string name; public float w, h; public UiButton[] buttons; }
    [Serializable] class UiSheet { public UiItem[] panels, captions, labels; }

    /// <summary>Flat pictures in the room: panels, buttons, captions, labels, rings and lines.</summary>
    public static class Ui
    {
        static UiSheet sheet;
        static Mesh quad;
        static Texture2D ring, dot, halo, soft;
        static Material normal, overlay;

        static UiSheet Sheet { get { if (sheet == null) sheet = JsonUtility.FromJson<UiSheet>(Resources.Load<TextAsset>("EDH/ui/ui").text); return sheet; } }
        internal static UiItem Panel(string n) { return Array.Find(Sheet.panels, p => p.name == n); }
        internal static UiItem Caption(string n) { return Array.Find(Sheet.captions, p => p.name == n); }
        internal static UiItem Label(string n) { return Array.Find(Sheet.labels, p => p.name == n); }
        public static Texture2D Picture(string n) { return Resources.Load<Texture2D>("EDH/ui/" + n); }

        public static Texture2D Ring { get { if (ring == null) ring = Draw(256, r => Band(r, 0.80f, 0.94f)); return ring; } }
        public static Texture2D Dot { get { if (dot == null) dot = Draw(64, r => Band(r, -1f, 0.86f)); return dot; } }
        public static Texture2D Halo { get { if (halo == null) halo = Draw(128, r => Mathf.Max(Band(r, 0.52f, 0.66f), Band(r, -1f, 0.24f))); return halo; } }

        public static Texture2D Soft { get { if (soft == null) soft = Draw(64, r => Mathf.Pow(Mathf.Clamp01(1 - r), 1.4f)); return soft; } }

        static float Band(float r, float a, float b) { return Mathf.Clamp01((r - a) * 28f) * Mathf.Clamp01((b - r) * 28f); }
        static Texture2D Draw(int n, Func<float, float> alpha)
        {
            var t = new Texture2D(n, n, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp }; var c = new Color[n * n];
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
                { float r = new Vector2(x + 0.5f - n / 2f, y + 0.5f - n / 2f).magnitude / (n / 2f); c[y * n + x] = new Color(1, 1, 1, alpha(r)); }
            t.SetPixels(c); t.Apply(); return t;
        }

        static Mesh QuadMesh
        {
            get
            {
                if (quad != null) return quad;
                quad = new Mesh { name = "EDH quad" };
                quad.vertices = new[] { new Vector3(-0.5f, -0.5f), new Vector3(0.5f, -0.5f), new Vector3(0.5f, 0.5f), new Vector3(-0.5f, 0.5f) };
                quad.uv = new[] { Vector2.zero, Vector2.right, Vector2.one, Vector2.up };
                quad.colors = new[] { Color.white, Color.white, Color.white, Color.white };
                quad.triangles = new[] { 0, 2, 1, 0, 3, 2 }; quad.RecalculateBounds();
                return quad;
            }
        }

        static Material Mat(bool onTop)
        {
            if (normal == null) normal = Resources.Load<Material>("EDH/Panel");
            if (overlay == null) overlay = Resources.Load<Material>("EDH/PanelOnTop");
            return new Material(onTop ? overlay : normal);
        }

        /// <summary>A picture that reads correctly when you look along its forward axis. onTop draws over everything.</summary>
        public static MeshRenderer Quad(string name, Texture2D tex, float w, float h, Transform parent, bool onTop, int order = 0)
        {
            var g = new GameObject(name); if (parent != null) g.transform.SetParent(parent, false);
            var holder = new GameObject("Picture"); holder.transform.SetParent(g.transform, false); holder.transform.localScale = new Vector3(w, h, 1);
            holder.AddComponent<MeshFilter>().sharedMesh = QuadMesh;
            var r = holder.AddComponent<MeshRenderer>(); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.sortingOrder = order;
            var m = Mat(onTop); if (tex != null) m.SetTexture("_BaseMap", tex); r.material = m;
            var q = g.AddComponent<Picture>(); q.shown = r; return r;
        }

        /// <summary>Material for dye on cloth.</summary>
        public static Material Ink(Texture2D tex, Color c) { var m = Mat(false); if (tex != null) m.SetTexture("_BaseMap", tex); m.SetColor("_BaseColor", c); return m; }

        public static LineRenderer Line(string name, Transform parent, float width, Color c)
        {
            var g = new GameObject(name); g.transform.SetParent(parent, false);
            var l = g.AddComponent<LineRenderer>(); l.useWorldSpace = true; l.material = Mat(false); l.numCapVertices = 4; l.widthMultiplier = width; l.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; l.sortingOrder = 20;
            Tint(l, c); return l;
        }

        public static void Tint(LineRenderer l, Color c)
        {
            var end = c; end.a *= 0.15f; l.startColor = c; l.endColor = end;
        }

        /// <summary>Rotation for something at p that should be read by the visitor.</summary>
        public static Quaternion Facing(Vector3 p, bool upright = true)
        {
            var d = p - Rig.I.Head.position; if (upright) d.y = 0;
            return d.sqrMagnitude < 1e-5f ? Quaternion.identity : Quaternion.LookRotation(d);
        }
    }

    /// <summary>Handle for a picture made by Ui.Quad; the object itself keeps scale 1 so it can be animated.</summary>
    public class Picture : MonoBehaviour
    {
        public MeshRenderer shown;
        public void Colour(Color c) { shown.material.SetColor("_BaseColor", c); }
    }
}
