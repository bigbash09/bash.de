// A very small stand-in for Unity, enough to run the project's own scripts without the editor and play them through.
using System; using System.Collections; using System.Collections.Generic; using System.IO; using System.Linq; using System.Reflection; using System.Text.Json;
namespace UnityEngine
{
    public struct Vector2 { public float x, y; public Vector2(float a, float b) { x = a; y = b; } public static Vector2 zero => new Vector2(); public static Vector2 one => new Vector2(1, 1); public static Vector2 up => new Vector2(0, 1); public static Vector2 right => new Vector2(1, 0); public float magnitude => MathF.Sqrt(x * x + y * y); public float sqrMagnitude => x * x + y * y; }
    public struct Vector3
    {
        public float x, y, z; public Vector3(float a, float b, float c = 0) { x = a; y = b; z = c; }
        public static Vector3 zero => new Vector3(0, 0, 0); public static Vector3 one => new Vector3(1, 1, 1); public static Vector3 up => new Vector3(0, 1, 0); public static Vector3 down => new Vector3(0, -1, 0); public static Vector3 right => new Vector3(1, 0, 0); public static Vector3 left => new Vector3(-1, 0, 0); public static Vector3 forward => new Vector3(0, 0, 1); public static Vector3 back => new Vector3(0, 0, -1);
        public static Vector3 operator +(Vector3 a, Vector3 b) => new Vector3(a.x + b.x, a.y + b.y, a.z + b.z); public static Vector3 operator -(Vector3 a, Vector3 b) => new Vector3(a.x - b.x, a.y - b.y, a.z - b.z); public static Vector3 operator -(Vector3 a) => new Vector3(-a.x, -a.y, -a.z); public static Vector3 operator *(Vector3 a, float k) => new Vector3(a.x * k, a.y * k, a.z * k); public static Vector3 operator *(float k, Vector3 a) => a * k; public static Vector3 operator /(Vector3 a, float k) => a * (1 / k);
        public float sqrMagnitude => x * x + y * y + z * z; public float magnitude => MathF.Sqrt(sqrMagnitude); public Vector3 normalized { get { float m = magnitude; return m > 1e-5f ? this / m : zero; } }
        public static float Dot(Vector3 a, Vector3 b) => a.x * b.x + a.y * b.y + a.z * b.z; public static Vector3 Cross(Vector3 a, Vector3 b) => new Vector3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); public static float Distance(Vector3 a, Vector3 b) => (a - b).magnitude; public static Vector3 Lerp(Vector3 a, Vector3 b, float t) => a + (b - a) * Mathf.Clamp01(t); public static Vector3 ProjectOnPlane(Vector3 v, Vector3 n) => v - n * (Dot(v, n) / n.sqrMagnitude); public static float Angle(Vector3 a, Vector3 b) => MathF.Acos(Mathf.Clamp(Dot(a.normalized, b.normalized), -1, 1)) * Mathf.Rad2Deg;
        public static implicit operator Vector3(Vector2 v) => new Vector3(v.x, v.y, 0); public override string ToString() => $"({x:0.00}, {y:0.00}, {z:0.00})";
    }
    public struct Vector4 { public static implicit operator Vector4(Vector3 v) { return new Vector4(v.x, v.y, v.z, 0); } public float x, y, z, w; public Vector4(float a, float b, float c, float d) { x = a; y = b; z = c; w = d; } public static Vector4 operator *(Vector4 a, float k) => new Vector4(a.x * k, a.y * k, a.z * k, a.w * k); }
    public struct Color { public float r, g, b, a; public Color(float r, float g, float b, float a = 1) { this.r = r; this.g = g; this.b = b; this.a = a; } public static Color white => new Color(1, 1, 1); public static Color black => new Color(0, 0, 0); }
    public struct Quaternion
    {
        public float x, y, z, w; public Quaternion(float a, float b, float c, float d) { x = a; y = b; z = c; w = d; } public static Quaternion identity => new Quaternion(0, 0, 0, 1);
        public static Quaternion operator *(Quaternion a, Quaternion b) => new Quaternion(a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y + a.y * b.w + a.z * b.x - a.x * b.z, a.w * b.z + a.z * b.w + a.x * b.y - a.y * b.x, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z);
        public static Vector3 operator *(Quaternion q, Vector3 v) { var u = new Vector3(q.x, q.y, q.z); return u * (2 * Vector3.Dot(u, v)) + v * (q.w * q.w - Vector3.Dot(u, u)) + Vector3.Cross(u, v) * (2 * q.w); }
        public static Quaternion AngleAxis(float d, Vector3 n) { n = n.normalized; float h = d * Mathf.Deg2Rad / 2, s = MathF.Sin(h); return new Quaternion(n.x * s, n.y * s, n.z * s, MathF.Cos(h)); }
        public static Quaternion Euler(float x, float y, float z) => AngleAxis(y, Vector3.up) * AngleAxis(x, Vector3.right) * AngleAxis(z, Vector3.forward); public static Quaternion Inverse(Quaternion q) => new Quaternion(-q.x, -q.y, -q.z, q.w);
        public static Quaternion LookRotation(Vector3 f, Vector3 up) { f = f.normalized; if (f.sqrMagnitude < .5f) return identity; var r = Vector3.Cross(up, f).normalized; if (r.sqrMagnitude < .5f) r = Vector3.Cross(MathF.Abs(f.y) < .9f ? Vector3.up : Vector3.forward, f).normalized; var u = Vector3.Cross(f, r); return From(r, u, f); } public static Quaternion LookRotation(Vector3 f) => LookRotation(f, Vector3.up);
        static Quaternion From(Vector3 r, Vector3 u, Vector3 f)
        {
            float t = r.x + u.y + f.z; if (t > 0) { float s = MathF.Sqrt(t + 1) * 2; return new Quaternion((u.z - f.y) / s, (f.x - r.z) / s, (r.y - u.x) / s, s / 4); }
            if (r.x > u.y && r.x > f.z) { float s = MathF.Sqrt(1 + r.x - u.y - f.z) * 2; return new Quaternion(s / 4, (u.x + r.y) / s, (f.x + r.z) / s, (u.z - f.y) / s); }
            if (u.y > f.z) { float s = MathF.Sqrt(1 + u.y - r.x - f.z) * 2; return new Quaternion((u.x + r.y) / s, s / 4, (f.y + u.z) / s, (f.x - r.z) / s); }
            { float s = MathF.Sqrt(1 + f.z - r.x - u.y) * 2; return new Quaternion((f.x + r.z) / s, (f.y + u.z) / s, s / 4, (r.y - u.x) / s); }
        }
        static float Dot(Quaternion a, Quaternion b) => a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w; public static float Angle(Quaternion a, Quaternion b) => 2 * MathF.Acos(MathF.Min(1, MathF.Abs(Dot(a, b)))) * Mathf.Rad2Deg;
        public static Quaternion Slerp(Quaternion a, Quaternion b, float t) { t = Mathf.Clamp01(t); float d = Dot(a, b); if (d < 0) { b = new Quaternion(-b.x, -b.y, -b.z, -b.w); d = -d; } float p, q; if (d > .9995f) { p = 1 - t; q = t; } else { float h = MathF.Acos(d), s = MathF.Sin(h); p = MathF.Sin((1 - t) * h) / s; q = MathF.Sin(t * h) / s; } var r = new Quaternion(a.x * p + b.x * q, a.y * p + b.y * q, a.z * p + b.z * q, a.w * p + b.w * q); float m = MathF.Sqrt(Dot(r, r)); return new Quaternion(r.x / m, r.y / m, r.z / m, r.w / m); }
        public static Quaternion FromToRotation(Vector3 a, Vector3 b) { a = a.normalized; b = b.normalized; var c = Vector3.Cross(a, b); return c.magnitude < 1e-6f ? identity : AngleAxis(Vector3.Angle(a, b), c); }
        public Vector3 eulerAngles { get { var f = this * Vector3.forward; var u = this * Vector3.up; float X = MathF.Asin(Mathf.Clamp(-f.y, -1, 1)), Y = MathF.Abs(f.y) > .9999f ? 0 : MathF.Atan2(f.x, f.z); var r = Inverse(Euler(X * Mathf.Rad2Deg, Y * Mathf.Rad2Deg, 0)) * u; return new Vector3(Mod(X * Mathf.Rad2Deg), Mod(Y * Mathf.Rad2Deg), Mod(MathF.Atan2(-r.x, r.y) * Mathf.Rad2Deg)); } } static float Mod(float a) => (a % 360 + 360) % 360;
    }
    public static class Mathf
    {
        public const float PI = MathF.PI, Rad2Deg = 180 / PI, Deg2Rad = PI / 180; public static float Sin(float a) => MathF.Sin(a); public static float Cos(float a) => MathF.Cos(a); public static float Exp(float a) => MathF.Exp(a); public static float Pow(float a, float b) => MathF.Pow(a, b); public static float Abs(float a) => MathF.Abs(a); public static int Abs(int a) => Math.Abs(a); public static float Sign(float a) => a >= 0 ? 1 : -1; public static float Atan2(float a, float b) => MathF.Atan2(a, b);
        public static float Max(float a, float b) => MathF.Max(a, b); public static int Max(int a, int b) => Math.Max(a, b); public static float Min(float a, float b) => MathF.Min(a, b); public static int Min(int a, int b) => Math.Min(a, b); public static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v; public static int Clamp(int v, int a, int b) => v < a ? a : v > b ? b : v; public static float Clamp01(float v) => Clamp(v, 0, 1); public static float Lerp(float a, float b, float t) => a + (b - a) * Clamp01(t); public static float InverseLerp(float a, float b, float v) => a == b ? 0 : Clamp01((v - a) / (b - a));
        public static float SmoothStep(float a, float b, float t) { t = Clamp01(t); t = t * t * (3 - 2 * t); return a + (b - a) * t; } public static float MoveTowards(float a, float b, float d) => MathF.Abs(b - a) <= d ? b : a + Sign(b - a) * d; public static float DeltaAngle(float a, float b) { float d = ((b - a) % 360 + 360) % 360; return d > 180 ? d - 360 : d; } public static int RoundToInt(float a) => (int)MathF.Round(a); public static float PerlinNoise(float a, float b) => .5f + .5f * MathF.Sin(a * 2.1f + b);
    }
    public struct Ray { public Vector3 origin, direction; public Ray(Vector3 o, Vector3 d) { origin = o; direction = d.normalized; } }
    public struct RaycastHit { public float distance; public Collider collider; }
    public struct Rect { public Rect(float a, float b, float c, float d) { } }
    public struct Bounds { public Vector3 min, max; public Bounds(Vector3 c, Vector3 s) { min = c - s / 2; max = c + s / 2; } public Vector3 center => (min + max) / 2; public Vector3 size => max - min; public Vector3 extents => size / 2; public void Encapsulate(Vector3 p) { min = new Vector3(MathF.Min(min.x, p.x), MathF.Min(min.y, p.y), MathF.Min(min.z, p.z)); max = new Vector3(MathF.Max(max.x, p.x), MathF.Max(max.y, p.y), MathF.Max(max.z, p.z)); } public void Encapsulate(Bounds b) { Encapsulate(b.min); Encapsulate(b.max); } }

    public class Object
    {
        public string name = ""; internal bool dead;
        public static implicit operator bool(Object o) => o is object && !o.dead; public static bool operator ==(Object a, Object b) { bool x = a is null || a.dead, y = b is null || b.dead; return x || y ? x == y : ReferenceEquals(a, b); } public static bool operator !=(Object a, Object b) => !(a == b); public override bool Equals(object o) => ReferenceEquals(this, o); public override int GetHashCode() => System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(this);
        public static void Destroy(Object o) { if (o is null) return; World.doomed.Add(o); }
        public static T Instantiate<T>(T o, Transform parent, bool stay) where T : Object => (T)(Object)((GameObject)(Object)o).Copy(parent);
    }
    public class Component : Object
    {
        public GameObject gameObject; public Transform transform => gameObject.transform; public T GetComponent<T>() where T : class => gameObject.GetComponent<T>(); public T[] GetComponentsInChildren<T>() where T : class => gameObject.GetComponentsInChildren<T>();
        public new string name { get => gameObject.name; set => gameObject.name = value; }
    }
    public class Behaviour : Component { bool on = true; public bool enabled { get => on; set { if (on == value) return; on = value; if (!value) World.Call(this, "OnDisable"); else World.Call(this, "OnEnable"); } } public bool isActiveAndEnabled => !dead && on && gameObject.activeInHierarchy; }
    public class Coroutine { internal Stack<IEnumerator> stack = new Stack<IEnumerator>(); internal MonoBehaviour owner; internal float wait; internal Coroutine on; internal bool done; }
    public class WaitForSeconds { internal float s; public WaitForSeconds(float s) { this.s = s; } }
    public class MonoBehaviour : Behaviour
    {
        internal bool started; public Coroutine StartCoroutine(IEnumerator e) { var c = new Coroutine { owner = this }; c.stack.Push(e); World.routines.Add(c); World.Step(c); return c; } public void StopCoroutine(Coroutine c) { if (c != null) c.done = true; }
    }
    public class GameObject : Object
    {
        public Transform transform; internal List<Component> parts = new List<Component>(); bool on = true; public string tag; internal bool prefab;
        public GameObject(string n = "", params Type[] t) { name = n; transform = new Transform { gameObject = this }; parts.Add(transform); World.objects.Add(this); }
        public bool activeSelf => on; public bool activeInHierarchy { get { for (var t = transform; t is object; t = t.parent) if (!t.gameObject.on || t.gameObject.dead || t.gameObject.prefab) return false; return true; } }
        public void SetActive(bool v) { if (on == v) return; on = v; foreach (var g in Tree()) foreach (var c in g.parts.ToArray()) if (c is MonoBehaviour) World.Call(c, v ? "OnEnable" : "OnDisable"); }
        internal IEnumerable<GameObject> Tree() { yield return this; foreach (var c in transform.kids.ToArray()) foreach (var g in c.gameObject.Tree()) yield return g; }
        public Component AddComponent(Type t) { var c = (Component)Activator.CreateInstance(t); c.gameObject = this; parts.Add(c); if (Pending.cam is object && t.Name == "Rig") { t.GetField("cam").SetValue(c, Pending.cam); Pending.cam = null; } if (!prefab) { World.Call(c, "Awake"); World.Call(c, "OnEnable"); } return c; } public T AddComponent<T>() where T : Component => (T)AddComponent(typeof(T));
        public T GetComponent<T>() where T : class { foreach (var c in parts) if (!c.dead && c is T t) return t; return null; } public T[] GetComponentsInChildren<T>() where T : class => Tree().Where(g => g.on || g == this).SelectMany(g => g.parts).Where(c => !c.dead).OfType<T>().ToArray();
        internal GameObject Copy(Transform parent)
        {
            var g = new GameObject(name); g.on = on; g.transform.SetParent(parent, false); g.transform.localPosition = transform.localPosition; g.transform.localRotation = transform.localRotation; g.transform.localScale = transform.localScale;
            foreach (var c in parts) { if (c is MeshFilter f) g.AddComponent<MeshFilter>().sharedMesh = f.sharedMesh; else if (c is MeshRenderer) g.AddComponent<MeshRenderer>(); } foreach (var k in transform.kids) k.gameObject.Copy(g.transform); return g;
        }
    }
    public class Transform : Component, IEnumerable
    {
        internal List<Transform> kids = new List<Transform>(); public Transform parent; public Vector3 localPosition, localScale = Vector3.one; public Quaternion localRotation = Quaternion.identity; public IEnumerator GetEnumerator() => kids.ToArray().GetEnumerator();
        static Vector3 Mul(Vector3 a, Vector3 b) => new Vector3(a.x * b.x, a.y * b.y, a.z * b.z); static Vector3 Div(Vector3 a, Vector3 b) => new Vector3(a.x / b.x, a.y / b.y, a.z / b.z); bool Top => parent is null;
        public Vector3 lossyScale => Top ? localScale : Mul(parent.lossyScale, localScale); public Quaternion rotation { get => Top ? localRotation : parent.rotation * localRotation; set => localRotation = Top ? value : Quaternion.Inverse(parent.rotation) * value; } public Vector3 position { get => Top ? localPosition : parent.TransformPoint(localPosition); set => localPosition = Top ? value : parent.InverseTransformPoint(value); }
        public Vector3 TransformPoint(Vector3 p) => position + rotation * Mul(lossyScale, p); public Vector3 InverseTransformPoint(Vector3 p) => Div(Quaternion.Inverse(rotation) * (p - position), lossyScale); public Vector3 forward => rotation * Vector3.forward; public Vector3 up => rotation * Vector3.up; public Vector3 right => rotation * Vector3.right; public Vector3 localEulerAngles => localRotation.eulerAngles; public Vector3 eulerAngles => rotation.eulerAngles;
        public void SetParent(Transform p, bool stay = true) { var a = position; var b = rotation; var s = lossyScale; if (parent is object) parent.kids.Remove(this); parent = p == null ? null : p; if (parent is object) parent.kids.Add(this); if (stay) { position = a; rotation = b; localScale = Top ? s : Div(s, parent.lossyScale); } }
        public void SetPositionAndRotation(Vector3 p, Quaternion q) { position = p; rotation = q; } public Transform Find(string n) { foreach (var k in kids) if (k.gameObject.name == n && !k.gameObject.dead) return k; return null; } public void Rotate(float x, float y, float z, Space s) { rotation = Quaternion.Euler(x, y, z) * rotation; } public void RotateAround(Vector3 p, Vector3 axis, float a) { var q = Quaternion.AngleAxis(a, axis); position = p + q * (position - p); rotation = q * rotation; }
    }
    public enum Space { World, Self } public enum KeyCode { W, A, S, D, M }
    public class Collider : Component
    {
        public bool enabled = true; internal virtual bool Hit(Ray r, out float d) { d = 0; return false; } public virtual Bounds bounds => new Bounds(transform.position, Vector3.one * .1f);
    }
    public class SphereCollider : Collider { public Vector3 center; public float radius = .5f; float R { get { var s = transform.lossyScale; return radius * MathF.Max(MathF.Abs(s.x), MathF.Max(MathF.Abs(s.y), MathF.Abs(s.z))); } } public override Bounds bounds => new Bounds(transform.TransformPoint(center), Vector3.one * 2 * R); internal override bool Hit(Ray r, out float d) { var o = r.origin - transform.TransformPoint(center); float b = Vector3.Dot(o, r.direction), c = o.sqrMagnitude - R * R, k = b * b - c; d = -b - MathF.Sqrt(MathF.Max(k, 0)); return k > 0 && c > 0 && d > 0; } }
    public class BoxCollider : Collider
    {
        public Vector3 center, size = Vector3.one; public override Bounds bounds { get { var b = new Bounds(transform.TransformPoint(center), Vector3.zero); for (int i = 0; i < 8; i++) b.Encapsulate(transform.TransformPoint(center + new Vector3((i & 1) - .5f, (i >> 1 & 1) - .5f, (i >> 2) - .5f).Times(size))); return b; } }
        internal override bool Hit(Ray r, out float d) { d = 0; var o = transform.InverseTransformPoint(r.origin) - center; var v = transform.InverseTransformPoint(r.origin + r.direction) - center - o; float a = 0, b = 1e9f; foreach (var (p, q, s) in new[] { (o.x, v.x, size.x / 2), (o.y, v.y, size.y / 2), (o.z, v.z, size.z / 2) }) { if (MathF.Abs(q) < 1e-9f) { if (MathF.Abs(p) > s) return false; continue; } float t0 = (-s - p) / q, t1 = (s - p) / q; if (t0 > t1) (t0, t1) = (t1, t0); a = MathF.Max(a, t0); b = MathF.Min(b, t1); if (a > b) return false; } d = a; return a > 0; }
    }
    public static class Pending { public static Camera cam; }
    static class X { public static Vector3 Times(this Vector3 a, Vector3 b) => new Vector3(a.x * b.x, a.y * b.y, a.z * b.z); }
    public class MeshCollider : Collider
    {
        public Mesh sharedMesh; public override Bounds bounds => World.Box(transform, sharedMesh.bounds);
        internal override bool Hit(Ray w, out float best)
        {
            best = 1e9f; var o = transform.InverseTransformPoint(w.origin); var v = transform.InverseTransformPoint(w.origin + w.direction) - o; var p = sharedMesh.vertices; var t = sharedMesh.tris; if (p == null) return false;
            for (int i = 0; i < t.Length; i += 3) { var a = p[t[i]]; var e1 = p[t[i + 1]] - a; var e2 = p[t[i + 2]] - a; var h = Vector3.Cross(v, e2); float det = Vector3.Dot(e1, h); if (det <= 1e-12f) continue; var s = o - a; float u = Vector3.Dot(s, h) / det; if (u < 0 || u > 1) continue; var q = Vector3.Cross(s, e1); float k = Vector3.Dot(v, q) / det; if (k < 0 || u + k > 1) continue; float d = Vector3.Dot(e2, q) / det; if (d > 0 && d < best) best = d; }
            return best < 1e8f;
        }
    }
    public class Mesh : Object { public Vector3[] vertices, normals; public Vector2[] uv, uv2; public Color[] colors; internal int[] tris; public int[] triangles { get => tris; set => tris = value; } public Bounds bounds; public void Clear() { vertices = null; tris = null; } public void SetVertices(List<Vector3> v) { vertices = v.ToArray(); } public void SetUVs(int c, List<Vector2> u) { } public void SetColors(List<Color> c) { } public void SetTriangles(List<int> t, int s) { tris = t.ToArray(); foreach (var i in tris) if (i >= vertices.Length) throw new Exception("bad triangle"); } public void RecalculateBounds() { if (vertices == null || vertices.Length == 0) return; bounds = new Bounds(vertices[0], Vector3.zero); foreach (var v in vertices) bounds.Encapsulate(v); } }
    public class MeshFilter : Component { public Mesh sharedMesh; }
    public class Renderer : Component { public bool enabled = true; public Rendering.ShadowCastingMode shadowCastingMode; public bool receiveShadows; public int sortingOrder; Material m; public Material material { get => m ??= new Material(); set => m = value; } public Material sharedMaterial { get => material; set => m = value; } public void GetPropertyBlock(MaterialPropertyBlock b) { } public void SetPropertyBlock(MaterialPropertyBlock b) { } public virtual Bounds bounds { get { var f = GetComponent<MeshFilter>(); return f == null ? new Bounds(transform.position, Vector3.zero) : World.Box(transform, f.sharedMesh.bounds); } } }
    public class MeshRenderer : Renderer { }
    public class LineRenderer : Renderer { public bool useWorldSpace; public int numCapVertices, positionCount; public float widthMultiplier; public Color startColor, endColor; public void SetPosition(int i, Vector3 p) { if (i >= positionCount) throw new Exception("line point out of range"); } public void SetPositions(Vector3[] p) { } }
    public class MaterialPropertyBlock { public void SetFloat(int i, float f) { } }
    public class Material : Object { public Material() { } public Material(Material m) { } public void SetTexture(string n, Texture t) { } public void SetColor(string n, Color c) { } public void SetColor(int n, Color c) { } }
    public class Texture : Object { public TextureWrapMode wrapMode; } public class Cubemap : Texture { } public enum TextureWrapMode { Clamp, Repeat } public enum TextureFormat { RGBA32 }
    public class Texture2D : Texture { public Texture2D() { } public Texture2D(int w, int h, TextureFormat f, bool m) { } public void SetPixels(Color[] c) { } public void Apply() { } }
    public class TextAsset : Object { public string text; } public class AudioClip : Object { public float length; }
    public class AudioSource : Component { public float spatialBlend, volume; public bool playOnAwake, loop; public AudioClip clip; public void Play() { } public void Stop() { } public void Pause() { } public void UnPause() { } public void PlayOneShot(AudioClip c, float v) { World.Heard(c); } }
    public class Camera : Behaviour { public float nearClipPlane, farClipPlane; public Ray ScreenPointToRay(Vector3 p) => World.pointer; }
    public static class Time { public static float time, deltaTime = 1 / 36f, unscaledDeltaTime = 1 / 36f; }
    public static class Random { static System.Random r = new System.Random(3); public static float value => (float)r.NextDouble(); }
    public static class Input { public static Vector3 mousePosition; public static bool trigger; public static bool GetMouseButton(int b) => b == 0 && trigger; public static bool GetKey(KeyCode k) => false; public static float GetAxis(string a) => 0; }
    public static class Screen { public static int height; } public static class GUI { public static void Label(Rect r, string s) { } }
    public static class Application { public static int targetFrameRate; public static event Action onBeforeRender; } public static class QualitySettings { public static int vSyncCount; }
    public static class Physics { public static Vector3 gravity => new Vector3(0, -9.81f, 0); public static bool Raycast(Ray r, out RaycastHit h, float far) { h = new RaycastHit { distance = far }; bool any = false; foreach (var c in World.Colliders()) { float d; if (c.Hit(r, out d) && d < h.distance) { h.distance = d; h.collider = c; any = true; } } return any; } public static bool SphereCast(Vector3 o, float rad, Vector3 d, out RaycastHit h, float far) => Raycast(new Ray(o, d), out h, far); }
    public static class Shader { public static int PropertyToID(string s) => s.GetHashCode(); public static void SetGlobalTexture(int i, Texture t) { } public static void SetGlobalFloat(int i, float f) { } public static void SetGlobalVector(int i, Vector4 v) { if (i == "_EDHLampPos".GetHashCode()) World.lamp = v; } }
    public static class Debug { public static void Log(object o) => Console.WriteLine("   log " + o); public static void LogWarning(object o) => World.Problem("warning " + o); public static void LogError(object o) => World.Problem("error " + o); }
    public static class PlayerPrefs { public static Dictionary<string, object> d = new Dictionary<string, object>(); public static int GetInt(string k, int v) => d.TryGetValue(k, out var o) ? (int)o : v; public static float GetFloat(string k, float v) => d.TryGetValue(k, out var o) ? (float)o : v; public static string GetString(string k, string v) => d.TryGetValue(k, out var o) ? (string)o : v; public static void SetInt(string k, int v) => d[k] = v; public static void SetFloat(string k, float v) => d[k] = v; public static void SetString(string k, string v) => d[k] = v; public static void DeleteKey(string k) => d.Remove(k); public static void Save() { } }
    public static class JsonUtility { public static T FromJson<T>(string s) => JsonSerializer.Deserialize<T>(s, new JsonSerializerOptions { IncludeFields = true }); }
    public static class Resources
    {
        static Dictionary<string, Object> have = new Dictionary<string, Object>();
        public static T Load<T>(string p) where T : Object
        {
            if (have.TryGetValue(p, out var o)) return (T)o; string f = World.Assets + "/Resources/" + p; Object r = null; var t = typeof(T);
            if (t == typeof(TextAsset)) r = new TextAsset { text = File.ReadAllText(f + ".json") }; else if (t == typeof(Material)) r = new Material(); else if (t == typeof(GameObject)) r = World.LoadRoom("Common", true);
            else if (t == typeof(Texture2D) && File.Exists(f + ".png")) r = new Texture2D(); else if (t == typeof(AudioClip) && File.Exists(f + ".ogg")) r = new AudioClip { name = Path.GetFileName(p), length = World.Length(f + ".ogg") };
            if (r is null) World.Problem("missing file " + p); have[p] = r; return (T)r;
        }
    }
    [AttributeUsage(AttributeTargets.All)] public class ExecuteAlwaysAttribute : Attribute { } [AttributeUsage(AttributeTargets.All)] public class RangeAttribute : Attribute { public RangeAttribute(float a, float b) { } } [AttributeUsage(AttributeTargets.All)] public class BeforeRenderOrderAttribute : Attribute { public BeforeRenderOrderAttribute(int i) { } }

    public static class World
    {
        public static string Assets; public static List<GameObject> objects = new List<GameObject>(); public static List<Object> doomed = new List<Object>(); internal static List<Coroutine> routines = new List<Coroutine>(); public static Ray pointer; public static Vector4 lamp; public static List<string> problems = new List<string>(); public static string nextScene; public static Dictionary<string, float> lengths; public static Action<AudioClip> heard;
        public static void Problem(string s) { if (problems.Contains(s)) return; problems.Add(s); Console.WriteLine("   !! " + s); } public static void Heard(AudioClip c) { heard?.Invoke(c); }
        public static float Length(string f) { lengths ??= JsonSerializer.Deserialize<Dictionary<string, float>>(File.ReadAllText(Environment.GetEnvironmentVariable("LENGTHS"))); return lengths[Path.GetFileName(f)]; }
        static Dictionary<(Type, string), MethodInfo> cache = new Dictionary<(Type, string), MethodInfo>();
        internal static void Call(Component c, string m) { var k = (c.GetType(), m); if (!cache.TryGetValue(k, out var f)) { for (var t = k.Item1; t != null && f == null; t = t.BaseType) f = t.GetMethod(m, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly, null, Type.EmptyTypes, null); cache[k] = f; } if (f == null) return; try { f.Invoke(c, null); } catch (TargetInvocationException e) { Problem("exception in " + k.Item1.Name + "." + m + ": " + e.InnerException.Message + " " + e.InnerException.StackTrace.Split('\n')[0]); } }
        static bool Gone(Coroutine c) => c.done || c.owner.dead || !c.owner.gameObject.activeInHierarchy;
        internal static void Step(Coroutine c)
        {
            if (Gone(c)) { c.done = true; return; } if (c.wait > 0) { c.wait -= Time.deltaTime; if (c.wait > 0) return; } if (c.on != null) { if (!c.on.done) return; c.on = null; }
            for (int guard = 0; guard < 1000; guard++)
            {
                if (c.stack.Count == 0) { c.done = true; return; } var e = c.stack.Peek(); bool more; try { more = e.MoveNext(); } catch (Exception x) { Problem("exception in coroutine " + e.GetType().Name + ": " + x.Message + " " + x.StackTrace.Split('\n')[0]); c.done = true; return; }
                if (Gone(c)) { c.done = true; return; } if (!more) { c.stack.Pop(); continue; } var y = e.Current; if (y is IEnumerator n) { c.stack.Push(n); continue; } if (y is WaitForSeconds w) { c.wait = w.s; return; } if (y is Coroutine o) { c.on = o; return; } return;
            }
            Problem("a coroutine never waits");
        }
        internal static IEnumerable<Collider> Colliders() { foreach (var g in objects) { if (g.dead || g.parts.Count < 2) continue; foreach (var p in g.parts) if (p is Collider c && !c.dead && c.enabled && g.activeInHierarchy) yield return c; } }
        public static Bounds Box(Transform t, Bounds b) { var r = new Bounds(t.TransformPoint(b.center), Vector3.zero); for (int i = 0; i < 8; i++) r.Encapsulate(t.TransformPoint(new Vector3((i & 1) == 0 ? b.min.x : b.max.x, (i & 2) == 0 ? b.min.y : b.max.y, (i & 4) == 0 ? b.min.z : b.max.z))); return r; }
        public static void Frame()
        {
            Time.time += Time.deltaTime; var all = objects.ToArray();
            foreach (var g in all) if (g.parts.Count > 1 && g.activeInHierarchy) foreach (var c in g.parts.ToArray()) if (c is MonoBehaviour m && !m.started && m.isActiveAndEnabled) { m.started = true; Call(m, "Start"); }
            foreach (var g in all) if (g.parts.Count > 1 && g.activeInHierarchy) foreach (var c in g.parts.ToArray()) if (c is MonoBehaviour m && m.started && m.isActiveAndEnabled) Call(m, "Update");
            foreach (var c in routines.ToArray()) if (!c.done) Step(c); routines.RemoveAll(c => c.done);
            foreach (var g in all) if (g.parts.Count > 1 && g.activeInHierarchy) foreach (var c in g.parts.ToArray()) if (c is MonoBehaviour m && m.started && m.isActiveAndEnabled) Call(m, "LateUpdate");
            Bury();
        }
        static void Bury()
        {
            while (doomed.Count > 0)
            {
                var o = doomed[0]; doomed.RemoveAt(0); if (o.dead) continue;
                if (o is GameObject g) { foreach (var x in g.Tree().ToArray()) { foreach (var c in x.parts) { if (c is MonoBehaviour) { Call(c, "OnDisable"); Call(c, "OnDestroy"); } c.dead = true; } x.dead = true; } if (g.transform.parent is object) g.transform.parent.kids.Remove(g.transform); }
                else if (o is Component c) { if (c is MonoBehaviour) { Call(c, "OnDisable"); Call(c, "OnDestroy"); } c.dead = true; c.gameObject.parts.Remove(c); } else o.dead = true;
            }
            objects.RemoveAll(x => x.dead);
        }
        public static void Clear() { foreach (var g in objects.ToArray()) if (!g.prefab && !Inside(g)) Object.Destroy(g); Bury(); routines.Clear(); } static bool Inside(GameObject g) { for (var t = g.transform; t is object; t = t.parent) if (t.gameObject.prefab) return true; return false; }

        public static Dictionary<string, (Vector3, Vector3)> parts; static Vector3 V(JsonElement e) => new Vector3(e[0].GetSingle(), e[1].GetSingle(), e[2].GetSingle());
        public static GameObject LoadRoom(string n, bool prefab)
        {
            var b = File.ReadAllBytes(Assets + "/Rooms/" + n + ".edhroom"); int len = BitConverter.ToInt32(b, 8), st = 12 + len; var d = JsonDocument.Parse(new ReadOnlyMemory<byte>(b, 12, len)).RootElement; var root = new GameObject(n) { prefab = prefab };
            foreach (var m in d.GetProperty("meshes").EnumerateArray())
            {
                int nv = m.GetProperty("verts").GetInt32(), vo = m.GetProperty("vo").GetInt32(); var v = new Vector3[nv]; for (int i = 0; i < nv; i++) { int k = st + vo + i * 44; v[i] = new Vector3(BitConverter.ToSingle(b, k), BitConverter.ToSingle(b, k + 4), BitConverter.ToSingle(b, k + 8)); }
                var ix = new List<int>(); foreach (var s in m.GetProperty("subs").EnumerateArray()) { int c = s.GetProperty("count").GetInt32(), io = s.GetProperty("io").GetInt32(); for (int i = 0; i < c; i++) ix.Add(BitConverter.ToInt32(b, st + io + i * 4)); }
                var mesh = new Mesh { vertices = v, tris = ix.ToArray() }; mesh.RecalculateBounds(); var g = new GameObject(m.GetProperty("name").GetString()); g.transform.SetParent(root.transform, false); g.transform.localPosition = V(m.GetProperty("pos")); var r = m.GetProperty("rot"); g.transform.localRotation = new Quaternion(r[0].GetSingle(), r[1].GetSingle(), r[2].GetSingle(), r[3].GetSingle());
                g.AddComponent<MeshFilter>().sharedMesh = mesh; g.AddComponent<MeshRenderer>(); if (!prefab && (g.name.StartsWith("Static_") || g.name == "Door")) g.AddComponent<MeshCollider>().sharedMesh = mesh;
            }
            var info = root.AddComponent<EDH.RoomInfo>(); info.points = d.GetProperty("points").EnumerateArray().Select(p => new EDH.RoomPoint { name = p.GetProperty("name").GetString(), pos = V(p.GetProperty("pos")), yaw = p.GetProperty("yaw").GetSingle(), tilt = p.TryGetProperty("tilt", out var t) ? t.GetSingle() : 0 }).ToArray();
            Func<string, EDH.RoomBox[]> bx = k => d.TryGetProperty(k, out var a) ? a.EnumerateArray().Select(x => new EDH.RoomBox { min = V(x.GetProperty("min")), max = V(x.GetProperty("max")) }).ToArray() : new EDH.RoomBox[0]; info.floor = bx("floor"); info.blockBoxes = bx("blockBoxes"); info.block = d.TryGetProperty("block", out var bl) ? bl.EnumerateArray().Select(x => new EDH.RoomDisc { pos = V(x.GetProperty("pos")), r = x.GetProperty("r").GetSingle() }).ToArray() : new EDH.RoomDisc[0];
            return root;
        }
    }
}
namespace UnityEngine.Rendering { public enum ShadowCastingMode { Off } }
namespace UnityEngine.SceneManagement { public class AsyncOperation { bool a; string s; public AsyncOperation(string s) { this.s = s; } public bool allowSceneActivation { get => a; set { a = value; if (value) World.nextScene = s; } } } public static class SceneManager { public static AsyncOperation LoadSceneAsync(string s) => new AsyncOperation(s); } }
namespace UnityEngine.XR
{
    public enum XRNode { LeftHand, RightHand, Head, CenterEye } public enum TrackingOriginModeFlags { Floor }
    public static class XRSettings { public static bool isDeviceActive; public static float eyeTextureResolutionScale; } public static class XRDevice { public static void DisableAutoXRCameraTracking(Camera c, bool b) { } } public class XRInputSubsystem { public bool TrySetTrackingOriginMode(TrackingOriginModeFlags f) => true; public TrackingOriginModeFlags GetTrackingOriginMode() => TrackingOriginModeFlags.Floor; } public static class SubsystemManager { public static void GetSubsystems(List<XRInputSubsystem> l) { l.Add(new XRInputSubsystem()); } }
    public class Pad { public Vector3 pos; public Quaternion rot = Quaternion.identity; public bool trigger, menu; public Vector2 stick; public int buzz; }
    public struct Usage<T> { public string n; } public static class CommonUsages { static Usage<T> U<T>(string n) => new Usage<T> { n = n }; public static Usage<Vector3> centerEyePosition = U<Vector3>("p"), devicePosition = U<Vector3>("p"); public static Usage<Quaternion> centerEyeRotation = U<Quaternion>("r"), deviceRotation = U<Quaternion>("r"); public static Usage<bool> triggerButton = U<bool>("t"), menuButton = U<bool>("m"); public static Usage<Vector2> primary2DAxis = U<Vector2>("s"); }
    public struct InputDevice { public Pad p; public bool isValid => p != null; public bool TryGetFeatureValue(Usage<Vector3> u, out Vector3 v) { v = p.pos; return true; } public bool TryGetFeatureValue(Usage<Quaternion> u, out Quaternion v) { v = p.rot; return true; } public bool TryGetFeatureValue(Usage<bool> u, out bool v) { v = u.n == "t" ? p.trigger : p.menu; return true; } public bool TryGetFeatureValue(Usage<Vector2> u, out Vector2 v) { v = p.stick; return true; } public void SendHapticImpulse(uint c, float a, float s) { if (a > 1 || a < 0) World.Problem("buzz strength " + a); p.buzz++; } }
    public static class InputDevices { public static Dictionary<XRNode, Pad> pads = new Dictionary<XRNode, Pad> { { XRNode.LeftHand, new Pad() }, { XRNode.RightHand, new Pad() }, { XRNode.CenterEye, new Pad() }, { XRNode.Head, new Pad() } }; public static InputDevice GetDeviceAtXRNode(XRNode n) => new InputDevice { p = pads[n] }; }
}
