using System;
using UnityEngine;

namespace EDH
{
    /// <summary>Anything a visitor can point at. Needs a collider on the same object.</summary>
    public class Clickable : MonoBehaviour
    {
        public Action Clicked;
        public Action<Hand> Pressed, Released;
        public Action<bool> Hovered;
        public string tip;                  // name of a label to show while pointed at
        public float tipHeight = 0.25f;
        public bool On { get { return isActiveAndEnabled; } }

        public static Clickable Box(Transform parent, Vector3 worldPos, Quaternion rot, Vector3 size, string name)
        {
            var g = new GameObject(name);
            g.transform.SetPositionAndRotation(worldPos, rot);
            if (parent != null) g.transform.SetParent(parent, true);
            g.AddComponent<BoxCollider>().size = size;
            return g.AddComponent<Clickable>();
        }

        /// <summary>Make an existing part clickable, with a round target that fits it.</summary>
        public static Clickable Wrap(Transform part, float padding = 1f, float minRadius = 0.05f)
        {
            var b = new Bounds(part.position, Vector3.zero); bool any = false;
            foreach (var r in part.GetComponentsInChildren<Renderer>()) { if (any) b.Encapsulate(r.bounds); else { b = r.bounds; any = true; } }
            var s = part.gameObject.AddComponent<SphereCollider>();
            s.center = part.InverseTransformPoint(b.center);
            s.radius = Mathf.Max(b.extents.magnitude * 0.75f * padding, minRadius) / Mathf.Max(part.lossyScale.x, 1e-4f);
            return part.gameObject.AddComponent<Clickable>();
        }
    }
}
