using System;
using UnityEngine;

namespace EDH
{
    [Serializable] public class RoomPoint { public string name; public Vector3 pos; public float yaw; public float tilt; }
    [Serializable] public struct RoomBox { public Vector3 min, max; }
    [Serializable] public struct RoomDisc { public Vector3 pos; public float r; }

    /// <summary>Named places in a room, and where a visitor may stand. Filled in when the room file is imported.</summary>
    public class RoomInfo : MonoBehaviour
    {
        public static RoomInfo I;
        public RoomPoint[] points = new RoomPoint[0];
        public RoomBox[] floor = new RoomBox[0], blockBoxes = new RoomBox[0];
        public RoomDisc[] block = new RoomDisc[0];

        void Awake() { I = this; }

        public RoomPoint Point(string n)
        {
            foreach (var p in points) if (p.name == n) return p;
            Debug.LogError("EDH: no point called " + n + " in " + name);
            return new RoomPoint { name = n };
        }

        public Transform Part(string n)
        {
            var t = transform.Find(n);
            if (t == null) Debug.LogError("EDH: no part called " + n + " in " + name);
            return t;
        }

        public bool CanStand(Vector3 p)
        {
            bool ok = false;
            foreach (var b in floor) ok |= In(b, p);
            if (!ok) return false;
            foreach (var b in blockBoxes) if (In(b, p)) return false;
            foreach (var d in block) if (new Vector2(p.x - d.pos.x, p.z - d.pos.z).sqrMagnitude < d.r * d.r) return false;
            return true;
        }

        static bool In(RoomBox b, Vector3 p) { return p.x >= b.min.x && p.x <= b.max.x && p.z >= b.min.z && p.z <= b.max.z; }
    }
}
