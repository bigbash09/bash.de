using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace EDH
{
    /// <summary>A pulsing ring that says "click me".</summary>
    public class Marker : MonoBehaviour
    {
        Picture pic; float size;
        public Color colour = new Color(1f, 0.74f, 0.2f, 0.95f);

        public static Marker At(Vector3 p, float size, Transform parent = null)
        {
            var t = Ui.Quad("Marker", Ui.Halo, size, size, parent, false, 5).transform.parent; t.position = p;
            var m = t.gameObject.AddComponent<Marker>(); m.pic = t.GetComponent<Picture>(); m.size = size; return m;
        }
        void Update()
        {
            float k = 0.5f + 0.5f * Mathf.Sin(Time.time * 3.2f);
            transform.rotation = Ui.Facing(transform.position, false); transform.localScale = Vector3.one * (0.85f + 0.3f * k) / Mathf.Max(transform.parent != null ? transform.parent.lossyScale.x : 1f, 0.01f);
            var c = colour; c.a *= 0.65f + 0.35f * k; pic.Colour(c);
        }
    }

    /// <summary>Small name label above whatever is being pointed at.</summary>
    public static class Tip
    {
        static Transform label; static Clickable owner;
        public static void Show(Clickable c)
        {
            Clear(); var d = Ui.Label("tip_" + c.tip); if (d == null) return;
            float s = 0.0011f; owner = c;
            label = Ui.Quad("Tip", Ui.Picture("label_tip_" + c.tip), d.w * s, d.h * s, null, true, 25).transform.parent;
            var col = c.GetComponent<Collider>(); var p = col != null ? col.bounds.center : c.transform.position;
            label.position = p + Vector3.up * c.tipHeight; label.rotation = Ui.Facing(label.position);
        }
        public static void Hide(Clickable c) { if (owner == c) Clear(); }
        static void Clear() { if (label != null) Object.Destroy(label.gameObject); label = null; owner = null; }
    }

    /// <summary>Slow turn, gentle float, and a rise when the visitor comes close.</summary>
    public class Floating : MonoBehaviour
    {
        public float spin = 14f, bob = 0.012f, rise, near = 1.9f, phase;
        public bool hot;
        Vector3 home; float up, grow = 1;
        MaterialPropertyBlock block; Renderer[] rends;
        static readonly int GlowId = Shader.PropertyToID("_Glow");

        void Awake() { home = transform.position; rends = GetComponentsInChildren<Renderer>(); block = new MaterialPropertyBlock(); }
        void Update()
        {
            var d = Rig.I.Head.position - home; d.y = 0;
            up = Mathf.Lerp(up, d.magnitude < near ? rise : 0, 1 - Mathf.Exp(-3 * Time.deltaTime));
            grow = Mathf.MoveTowards(grow, hot ? 1.08f : 1f, Time.deltaTime * 0.6f);
            transform.position = home + Vector3.up * (up + bob * Mathf.Sin(Time.time * 1.1f + phase));
            transform.Rotate(0, spin * Time.deltaTime, 0, Space.World); transform.localScale = Vector3.one * grow;
        }
        public void Hot(bool on) { hot = on; Paint(rends, block, on ? 0.6f : 0f); }
        public static void Paint(Renderer[] rends, MaterialPropertyBlock b, float glow)
        {
            foreach (var r in rends) { if (r == null) continue; r.GetPropertyBlock(b); b.SetFloat(GlowId, glow); r.SetPropertyBlock(b); }
        }
    }

    /// <summary>The globe: hold the trigger and turn it; it keeps rolling a little when let go.</summary>
    public class Globe : MonoBehaviour
    {
        Hand hand; float last, speed;
        void Start()
        {
            var c = GetComponent<Clickable>();
            c.Pressed = h => { hand = h; last = Yaw(h); speed = 0; }; c.Released = h => hand = null;
        }
        static float Yaw(Hand h) { return Mathf.Atan2(h.Direction.x, h.Direction.z) * Mathf.Rad2Deg; }
        void Update()
        {
            if (hand != null) { float y = Yaw(hand), d = Mathf.DeltaAngle(last, y); last = y; speed = Mathf.Lerp(speed, -d * 5.5f / Mathf.Max(Time.deltaTime, 0.001f), 0.5f); }
            else speed *= Mathf.Exp(-1.8f * Time.deltaTime);
            transform.Rotate(0, Mathf.Clamp(speed, -260, 260) * Time.deltaTime, 0, Space.World);
        }
    }

    /// <summary>The button on the left wrist and the pause menu.</summary>
    public class WristMenu : MonoBehaviour
    {
        public static WristMenu I;
        public bool IsOpen { get { return panel != null; } }
        public System.Action Opened;
        Panel panel;

        public void Init(Hand left)
        {
            I = this; var d = Ui.Label("tip_wrist"); float s = 0.075f / d.w;
            var q = Ui.Quad("Wrist button", Ui.Picture("label_tip_wrist"), d.w * s, d.h * s, left.transform, false, 4).transform.parent;
            q.localPosition = new Vector3(0, 0.045f, -0.12f); q.localRotation = Quaternion.Euler(60, 0, 0);
            q.gameObject.AddComponent<BoxCollider>().size = new Vector3(0.09f, 0.05f, 0.03f);
            q.gameObject.AddComponent<Clickable>().Clicked = Toggle;
        }

        public void Toggle()
        {
            if (Opened != null) Opened();
            if (panel != null) { Shut(); return; }
            if (Rig.I.Blind) return;
            Narrator.I.Pause(true);
            panel = Panel.Open("menu", Rig.I.InFront(1.15f, 0, Rig.I.Head.position.y - 0.12f), 0.8f, id =>
            {
                if (id == "captions") { Session.Captions = !Session.Captions; Session.Save(); Narrator.I.Refresh(); return; }
                Shut();
                if (id == "recentre") Rig.I.Place(Rig.I.Feet, RoomInfo.I.Point("Spawn").yaw);
                if (id == "gallery") { Session.returning = true; Travel.To("Hub", "gallery"); }
            });
        }
        void Shut() { if (panel != null) panel.Close(); panel = null; Narrator.I.Pause(false); }
    }

    /// <summary>Fade out, show where and when, load the place. The place fades itself in.</summary>
    public static class Travel
    {
        static bool going;
        public static void To(string scene, string title) { if (!going) Rig.I.StartCoroutine(Go(scene, title)); }
        static IEnumerator Go(string scene, string title)
        {
            going = true; Narrator.Hush(); Sfx.Play("travel", 0.7f);
            yield return Fade.I.To(1, 0.9f);
            var load = SceneManager.LoadSceneAsync(scene); load.allowSceneActivation = false;
            yield return Fade.I.Title(title, 3f);
            going = false; load.allowSceneActivation = true;
        }
    }
}

namespace EDH
{
    /// <summary>Things both rooms do.</summary>
    public abstract class Flow : MonoBehaviour
    {
        protected RoomInfo room;
        protected Panel card;

        protected virtual void Start() { room = GetComponent<RoomInfo>(); StartCoroutine(Run()); }
        protected abstract System.Collections.IEnumerator Run();

        /// <summary>Open a card beside something, on whichever side has room, and read its line aloud. Only one card is open at a time.</summary>
        protected Panel Show(string id, Vector3 about, float width, System.Action<string> pressed, string line = null)
        {
            Shut();
            card = Panel.Open(id, Beside(about), width, pressed);
            if (line != null) Narrator.Say(line);
            return card;
        }
        protected void Shut() { if (card != null) card.Close(); card = null; }

        Vector3 Beside(Vector3 about)
        {
            var head = Rig.I.Head.position; var d = about - head; d.y = 0;
            float far = Mathf.Clamp(d.magnitude * 0.75f, 0.75f, 1.3f); d = d.sqrMagnitude < 0.01f ? Rig.I.transform.forward : d.normalized;
            foreach (float turn in new[] { 32f, -32f, 0f })
            {
                var dir = Quaternion.Euler(0, turn, 0) * d; var p = head + dir * far; p.y = Mathf.Max(head.y - 0.1f, 1.0f);
                RaycastHit hit;
                if (turn == 0f || !Physics.SphereCast(head, 0.25f, dir, out hit, far)) return p;
            }
            return head + d;
        }

        /// <summary>Glide a part to a place and turn.</summary>
        protected static System.Collections.IEnumerator Glide(Transform t, Vector3 pos, Quaternion rot, float seconds, float arc = 0)
        {
            var p0 = t.position; var r0 = t.rotation;
            for (float k = 0; k < 1; k += Time.deltaTime / seconds)
            {
                float e = Mathf.SmoothStep(0, 1, k);
                t.position = Vector3.Lerp(p0, pos, e) + Vector3.up * (arc * Mathf.Sin(e * Mathf.PI)); t.rotation = Quaternion.Slerp(r0, rot, e); yield return null;
            }
            t.SetPositionAndRotation(pos, rot);
        }

        protected static void Glow(Transform t, float g)
        {
            Floating.Paint(t.GetComponentsInChildren<Renderer>(), new MaterialPropertyBlock(), g);
        }
    }

    /// <summary>The upright frame that holds a contrast study: three pairs of scraps.</summary>
    public static class StudyFrame
    {
        public static readonly string[] Scraps = { "Rough", "Smooth", "Hard", "Soft", "Light", "Dark" };

        /// <summary>Put a copy of a finished study at a point, facing the way the point faces.</summary>
        public static Transform Display(RoomPoint at, string study)
        {
            var common = Resources.Load<GameObject>("EDH/Common"); var info = common.GetComponent<RoomInfo>();
            var root = new GameObject("Your contrast study").transform;
            Copy(common, "StudyFrame", root);
            var names = study.Split(',');
            for (int i = 0; i < names.Length && i < 6; i++)
            {
                var s = Copy(common, "Study_" + names[i], root); var slot = info.Point("Study_" + (i + 1)); if (s == null) continue;
                Vector3 p; Quaternion q; Slot(slot, out p, out q); s.localPosition = p; s.localRotation = q;
            }
            root.SetPositionAndRotation(at.pos, Quaternion.Euler(0, at.yaw - 90f, 0));      // the frame is modelled facing +X
            return root;
        }

        static Transform Copy(GameObject common, string part, Transform to)
        {
            var t = common.transform.Find(part); if (t == null) { Debug.LogError("EDH: no part called " + part); return null; }
            var g = Object.Instantiate(t.gameObject, to, false); g.name = part; g.transform.localPosition = Vector3.zero; g.transform.localRotation = Quaternion.identity; return g.transform;
        }

        /// <summary>Where a scrap lies when it is fixed into a slot: flat side out.</summary>
        public static void Slot(RoomPoint s, out Vector3 pos, out Quaternion rot)
        {
            var face = Quaternion.Euler(-s.tilt, s.yaw, 0); pos = s.pos + face * Vector3.forward * 0.006f;
            rot = Quaternion.LookRotation(face * Vector3.up, face * Vector3.forward);
        }
    }
}
