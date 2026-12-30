using System;
using System.IO;
using System.Text;
using UnityEngine;

namespace EDH.EditorTools
{
    [Serializable] public class SubData { public string mat; public int count, io; }
    [Serializable] public class MeshData { public string name, lightmap; public float[] pos, rot; public int verts, vo; public SubData[] subs; }
    [Serializable] public class MatData { public string name, @base, normal, kind; public float[] color, emissionColor; public float rough, metal, emission, coat; }
    [Serializable] public class PointData { public string name; public float[] pos; public float yaw, tilt; }
    [Serializable] public class DiscData { public float[] pos; public float r; }
    [Serializable] public class BoxData { public float[] min, max; }
    [Serializable] public class RoomData
    {
        public string name; public MeshData[] meshes; public MatData[] materials; public PointData[] points; public BoxData[] floor, blockBoxes; public DiscData[] block; public float exposure, ambient; public float[] sun;
        [NonSerialized] public byte[] bytes; [NonSerialized] public int start;

        /// <summary>'EDHR', version, JSON length, JSON, then vertex and index buffers.</summary>
        public static RoomData Read(string path)
        {
            var b = File.ReadAllBytes(path);
            if (b.Length < 12 || Encoding.ASCII.GetString(b, 0, 4) != "EDHR" || BitConverter.ToInt32(b, 4) != 1) throw new Exception(path + " is damaged. Unzip the project again.");
            int n = BitConverter.ToInt32(b, 8); var r = JsonUtility.FromJson<RoomData>(Encoding.UTF8.GetString(b, 12, n)); r.bytes = b; r.start = 12 + n; return r;
        }

        public const int Stride = 11;
        public Mesh Build(MeshData m)
        {
            var f = new float[m.verts * Stride]; Buffer.BlockCopy(bytes, start + m.vo, f, 0, f.Length * 4);
            var p = new Vector3[m.verts]; var n = new Vector3[m.verts]; var u = new Vector2[m.verts]; var l = new Vector2[m.verts]; var c = new Color32[m.verts];
            for (int i = 0, k = 0; i < m.verts; i++, k += Stride)
            {
                p[i] = new Vector3(f[k], f[k + 1], f[k + 2]); n[i] = new Vector3(f[k + 3], f[k + 4], f[k + 5]); u[i] = new Vector2(f[k + 6], f[k + 7]); l[i] = new Vector2(f[k + 8], f[k + 9]);
                byte a = (byte)Mathf.Clamp(Mathf.RoundToInt(f[k + 10] * 255), 0, 255); c[i] = new Color32(a, a, a, 255);
            }
            var mesh = new Mesh { name = name + "_" + m.name, indexFormat = m.verts > 65535 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16 };
            mesh.vertices = p; mesh.normals = n; mesh.uv = u; mesh.uv2 = l; mesh.colors32 = c; mesh.subMeshCount = m.subs.Length;
            for (int s = 0; s < m.subs.Length; s++) { var t = new int[m.subs[s].count]; Buffer.BlockCopy(bytes, start + m.subs[s].io, t, 0, t.Length * 4); mesh.SetTriangles(t, s); }
            mesh.RecalculateBounds(); mesh.RecalculateTangents();
            return mesh;
        }

        public static Vector3 V(float[] a) { return new Vector3(a[0], a[1], a[2]); }
    }
}
