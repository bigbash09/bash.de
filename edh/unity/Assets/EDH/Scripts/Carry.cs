using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>A place something can be put.</summary>
    public class Spot
    {
        public string id; public Vector3 pos; public Quaternion rot; public float radius = 0.25f; public bool taken; public Marker ring;
        public Spot(string id, Vector3 pos, Quaternion rot, float radius = 0.25f) { this.id = id; this.pos = pos; this.rot = rot; this.radius = radius; }
        public Spot Ring(float size, Vector3 lift) { ring = Marker.At(pos + lift, size); return this; }
        Clickable click;
        /// <summary>A quick way for anyone who cannot hold and carry: click a thing, then click a ring.</summary>
        public Spot Clicks() { click = Clickable.Box(null, pos, Quaternion.identity, Vector3.one * radius * 1.1f, "Ring " + id); click.Clicked = () => { if (Carry.chosen != null && !taken) Carry.chosen.Put(this); }; return this; }
        public void Clear() { if (ring != null) UnityEngine.Object.Destroy(ring.gameObject); ring = null; if (click != null) UnityEngine.Object.Destroy(click.gameObject); click = null; }
    }

    /// <summary>
    /// Hold the trigger to pick a thing up, carry it, and let go over a glowing ring. It leans towards a ring when the hand or the pointer comes close.
    /// A quick click does the same job for anyone who cannot hold: the thing goes to the first free ring by itself.
    /// </summary>
    public class Carry : MonoBehaviour
    {
        public List<Spot> spots = new List<Spot>();
        public Action Taken;
        public Action Quick;                    // a quick click, when it should do something of its own
        public static Carry chosen;
        /// <summary>Called when it is let go over a free ring. Return false to send it back.</summary>
        public Func<Spot, bool> Dropped;
        public bool clickToPlace = true, still;
        public float near = 0.3f;               // how close to the hand it is held
        public float grain;                     // how rough it feels, 0 to 1
        public string tip;
        public Clickable click;
        public bool Held { get { return hand != null; } }

        Hand hand; Quaternion grip, homeRot; Vector3 home, felt; float reach, since; Spot over; Coroutine moving; Renderer[] rends; MaterialPropertyBlock block;

        public static Carry On(Transform part, float padding = 0.85f, float minRadius = 0.08f, string tip = null)
        {
            var click = Clickable.Wrap(part, padding, minRadius); click.tip = tip; click.tipHeight = 0.16f; var c = part.gameObject.AddComponent<Carry>(); c.click = click; c.Bind(); return c;
        }

        void Bind()
        {
            home = transform.position; homeRot = transform.rotation; rends = GetComponentsInChildren<Renderer>(); block = new MaterialPropertyBlock();
            click.Hovered = on => { if (this != null) Floating.Paint(rends, block, on || chosen == this ? 0.5f : 0f); };
            click.Pressed = h => { if (still) return; if (moving != null) StopCoroutine(moving); moving = null; hand = h; since = Time.time; grip = Quaternion.Inverse(h.Rotation) * transform.rotation; reach = Vector3.Distance(h.Origin, transform.position); felt = transform.position; Sfx.Play("hover", 0.5f); if (Taken != null) Taken(); };
            click.Released = h => { if (hand == null) return; hand = null; LetGo(Time.time - since < 0.28f); };
        }

        public void Home(Vector3 p, Quaternion r) { home = p; homeRot = r; }

        void LetGo(bool quick)
        {
            var to = over; over = null;
            if (to == null && quick && clickToPlace) foreach (var s in spots) if (!s.taken) { to = s; break; }
            if (to != null && Dropped != null && Dropped(to)) { to.taken = true; to.Clear(); Finish(); Go(to.pos, to.rot, quick ? 0.6f : 0.18f, quick ? 0.12f : 0); return; }
            if (quick && Quick != null) Quick();
            else if (quick && !clickToPlace) { var was = chosen; chosen = this; if (was != null && was != this && !was.still) { Floating.Paint(was.rends, was.block, 0); was.Back(); } Floating.Paint(rends, block, 0.5f); Go(home + Vector3.up * 0.07f, homeRot, 0.25f, 0); return; }
            Back();
        }

        public void Back() { Go(home, homeRot, 0.5f, 0.06f); }

        /// <summary>Put it at a ring that was clicked.</summary>
        public void Put(Spot to)
        {
            if (chosen == this) chosen = null; if (still) return;
            if (Dropped != null && Dropped(to)) { to.taken = true; to.Clear(); Finish(); Go(to.pos, to.rot, 0.7f, 0.12f); } else { Floating.Paint(rends, block, 0); Back(); }
        }

        /// <summary>Send it to a ring without the visitor's help.</summary>
        public void Send(Spot to) { hand = null; over = null; to.taken = true; to.Clear(); Finish(); Go(to.pos, to.rot, 0.9f, 0.2f); }
        public void Finish() { still = true; if (chosen == this) chosen = null; if (rends != null) Floating.Paint(rends, block, 0); if (click != null) { Tip.Hide(click); click.enabled = false; Destroy(click.GetComponent<SphereCollider>()); Destroy(click); click = null; } }

        void Go(Vector3 p, Quaternion r, float seconds, float arc) { if (moving != null) StopCoroutine(moving); moving = StartCoroutine(Fly(p, r, seconds, arc)); }
        IEnumerator Fly(Vector3 p, Quaternion r, float seconds, float arc)
        {
            var p0 = transform.position; var r0 = transform.rotation;
            for (float k = 0; k < 1; k += Time.deltaTime / seconds) { float e = Mathf.SmoothStep(0, 1, k); transform.position = Vector3.Lerp(p0, p, e) + Vector3.up * (arc * Mathf.Sin(e * Mathf.PI)); transform.rotation = Quaternion.Slerp(r0, r, e); yield return null; }
            transform.SetPositionAndRotation(p, r); moving = null;
        }

        Spot Nearest()
        {
            Spot best = null; float close = 1f;
            foreach (var s in spots)
            {
                if (s.taken) continue; var d = s.pos - hand.Origin; float along = Vector3.Dot(d, hand.Direction), off = along > 0 ? (d - hand.Direction * along).magnitude : 9f;
                float k = Mathf.Min(off / (s.radius + along * 0.03f), Vector3.Distance(transform.position, s.pos) / s.radius); if (s == over) k *= 0.8f; if (k < close) { close = k; best = s; }
            }
            return best;
        }

        void Update()
        {
            if (hand == null) return;
            float k = 1 - Mathf.Exp(-10 * Time.deltaTime); var was = over; if (Time.time - since > 0.28f) over = Nearest();
            if (over != was && over != null) { hand.Buzz(0.6f, 0.05f); Sfx.Play("hover", 0.6f); }
            if (over != null) { transform.position = Vector3.Lerp(transform.position, over.pos, k); transform.rotation = Quaternion.Slerp(transform.rotation, over.rot, k); return; }
            reach = Mathf.Lerp(reach, hand.mouse ? Mathf.Max(near, 0.55f) : near, k * 0.5f);
            var to = hand.Origin + hand.Direction * reach; transform.position = Vector3.Lerp(transform.position, to, 1 - Mathf.Exp(-22 * Time.deltaTime)); transform.rotation = Quaternion.Slerp(transform.rotation, hand.Rotation * grip, 1 - Mathf.Exp(-22 * Time.deltaTime));
            if (grain > 0 && (transform.position - felt).magnitude > Mathf.Lerp(0.05f, 0.012f, grain)) { felt = transform.position; hand.Buzz(0.15f + 0.6f * grain, 0.012f); }
        }
    }

    /// <summary>Counts misses: a hint after the first, and after the second the guide shows the answer. Nobody gets stuck.</summary>
    public class Tries
    {
        int misses; readonly string hint; readonly Action show;
        public Tries(string hintLine, Action showAnswer) { hint = hintLine; show = showAnswer; }
        public void Miss() { misses++; Sfx.Play("lamp", 0.4f); if (misses == 1) Narrator.Say(hint); else { misses = 0; show(); } }
        public void Clear() { misses = 0; }
    }

    /// <summary>A bead of light to pull from one place to the next.</summary>
    public class Thread : MonoBehaviour
    {
        Vector3[] at; Action<int> reached; Action<int> arrived; int leg; float t; Hand hand; bool auto_; LineRenderer line; Transform bead; Clickable click; Color colour;
        public bool Done { get { return leg >= at.Length - 1; } }

        public static Thread Pull(Color colour, Action<int> arrived, params Vector3[] places)
        {
            var g = new GameObject("Thread"); var th = g.AddComponent<Thread>(); th.at = places; th.arrived = arrived; th.colour = colour;
            th.line = Ui.Line("Line", g.transform, 0.012f, colour); th.line.startColor = th.line.endColor = colour; th.line.positionCount = 1; th.line.SetPosition(0, places[0]);
            th.bead = Ui.Quad("Bead", Ui.Dot, 0.07f, 0.07f, g.transform, false, 8).transform.parent; th.bead.GetComponent<Picture>().Colour(colour); th.bead.position = places[0]; Marker.At(places[0], 0.17f, th.bead).colour = colour;
            th.bead.gameObject.AddComponent<SphereCollider>().radius = 0.09f; th.click = th.bead.gameObject.AddComponent<Clickable>(); float down = 0;
            th.click.Pressed = h => { th.hand = h; down = Time.time; }; th.click.Released = h => { th.hand = null; if (Time.time - down < 0.28f) th.auto_ = true; };
            return th;
        }

        void Update()
        {
            bead.rotation = Ui.Facing(bead.position, false); if (Done) return;
            Vector3 a = at[leg], b = at[leg + 1];
            if (hand != null)
            {
                // the point of this leg that is closest to where the hand is pointing
                Vector3 u = b - a, v = hand.Direction, w = a - hand.Origin; float uu = u.sqrMagnitude, uv = Vector3.Dot(u, v), d = uu - uv * uv, to = d < 1e-4f ? t : (uv * Vector3.Dot(v, w) - Vector3.Dot(u, w)) / d;
                float next = Mathf.Lerp(t, Mathf.Clamp01(to), 1 - Mathf.Exp(-14 * Time.deltaTime)); if (Mathf.Abs(next - t) > 0.004f) hand.Buzz(0.2f, 0.01f); t = next;
            }
            else if (auto_) t = Mathf.MoveTowards(t, 1, Time.deltaTime / 0.9f);
            else t = Mathf.MoveTowards(t, 0, Time.deltaTime * 0.6f);
            bead.position = Vector3.Lerp(a, b, t); line.positionCount = leg + 2; for (int i = 0; i <= leg; i++) line.SetPosition(i, at[i]); line.SetPosition(leg + 1, bead.position);
            if (t > 0.94f) { leg++; t = 0; Sfx.Play("thread", 0.6f); if (hand != null) hand.Buzz(0.7f, 0.08f); if (arrived != null) arrived(leg); if (Done) { bead.position = at[leg]; line.SetPosition(leg, at[leg]); click.enabled = false; hand = null; foreach (Transform c in bead) if (c.GetComponent<Marker>() != null) Destroy(c.gameObject); } }
        }
    }

    /// <summary>One letter of the title: it floats, sways, pops now and then, and sometimes turns right round.</summary>
    public class TitleLetter : MonoBehaviour
    {
        public int index; public static float wave = -100f, glow;       // a wave of pops runs along the title from this moment
        Vector3 home; Quaternion still; float pop = 1, speed, spinAt, spin; Renderer[] rends; MaterialPropertyBlock block; float shown = -1; bool hot, struck;
        void Awake() { home = transform.position; still = transform.rotation; rends = GetComponentsInChildren<Renderer>(); block = new MaterialPropertyBlock(); }
        void Start()
        {
            spinAt = Time.time + 4 + UnityEngine.Random.value * 40; var c = gameObject.AddComponent<BoxCollider>(); var b = rends[0].GetComponent<MeshFilter>().sharedMesh.bounds; c.center = b.center; c.size = b.size; var k = gameObject.AddComponent<Clickable>();
            k.Hovered = on => { hot = on; if (on) speed += 1.6f; }; k.Clicked = () => { speed += 3.5f; spin = 360; };
        }
        void Update()
        {
            float t = Time.time, d = Time.deltaTime, p = index * 0.55f;
            float since = t - wave - index * 0.045f; if (since > 0 && since < 0.2f) { if (!struck) { struck = true; speed += 2.4f; } } else struck = false;
            speed += ((hot ? 1.1f : 1f) - pop) * 130f * d; speed *= Mathf.Exp(-7f * d); pop = Mathf.Clamp(pop + speed * d, 0.7f, 1.4f);      // a soft spring
            if (t > spinAt) { spin = 360; spinAt = t + 25 + UnityEngine.Random.value * 45; }
            spin = Mathf.Max(0, spin - Mathf.Max(spin, 40) * 1.7f * d);
            transform.position = home + new Vector3(0.02f * Mathf.Sin(t * 0.7f + p * 1.7f), 0.035f * Mathf.Sin(t * 1.05f + p), 0.012f * Mathf.Sin(t * 0.83f + p * 2.3f));
            transform.rotation = Quaternion.AngleAxis(9f * Mathf.Sin(t * 0.62f + p) + spin, Vector3.up) * Quaternion.AngleAxis(3.5f * Mathf.Sin(t * 0.81f + p * 1.3f), Vector3.right) * still; transform.localScale = Vector3.one * pop;
            float g = Mathf.Max(hot ? 0.5f : 0, glow); if (Mathf.Abs(g - shown) > 0.01f) { shown = g; Floating.Paint(rends, block, g); }
        }
    }

    /// <summary>Slow turning, for the state umbrellas.</summary>
    public class Turning : MonoBehaviour { public float speed = 9, bob = 0.05f, phase; Vector3 home; void Awake() { home = transform.position; } void Update() { transform.Rotate(0, speed * Time.deltaTime, 0, Space.World); transform.position = home + Vector3.up * bob * Mathf.Sin(Time.time * 1.3f + phase); } }

    /// <summary>A small fire made of soft flickering shapes.</summary>
    public class Flame : MonoBehaviour
    {
        Transform[] f = new Transform[6];
        public static void At(Vector3 p, float size) { var g = new GameObject("Fire"); g.transform.position = p; g.transform.localScale = Vector3.one * size; g.AddComponent<Flame>(); }
        void Start() { for (int i = 0; i < f.Length; i++) { var q = Ui.Quad("Flame", Ui.Soft, 0.2f, 0.36f, transform, false, 1).transform.parent; q.GetComponent<Picture>().Colour(i < 3 ? new Color(1f, 0.38f, 0.06f, 0.55f) : new Color(1f, 0.78f, 0.25f, 0.6f)); f[i] = q; } }
        void Update()
        {
            for (int i = 0; i < f.Length; i++)
            {
                float a = i * 2.1f, n = Mathf.PerlinNoise(Time.time * 3.1f, i * 7.3f), r = i < 3 ? 0.11f : 0.05f; float s = (i < 3 ? 1f : 0.6f) * (0.65f + 0.7f * n);
                f[i].localPosition = new Vector3(r * Mathf.Cos(a), 0.13f * s, r * Mathf.Sin(a)); f[i].localScale = new Vector3(0.8f + 0.3f * n, s, 1); f[i].rotation = Ui.Facing(f[i].position);
            }
        }
    }

    /// <summary>The passport: goals reached, rank, and small copies of what has been made.</summary>
    public static class Passport
    {
        static Panel open;
        public static void Show()
        {
            if (open != null) { open.Close(); open = null; }
            var p = open = Panel.Open("passport", Rig.I.InFront(1.25f, 0, Rig.I.Head.position.y - 0.1f), 1.1f, id => { if (open != null) open.Close(); open = null; });
            foreach (var g in Session.Goals) p.Set(g, Session.Goal(g)); p.Set("rank", Session.Apprentice); p.Set("guest", Session.Goal("a1") || Session.Cloth != "");
            if (Session.Study != "") { var s = StudyFrame.Build(Session.Study); s.SetParent(p.transform, false); s.localPosition = new Vector3(-0.27f, 0.50f, -0.01f); s.localRotation = Quaternion.Euler(0, 90, 0); s.localScale = Vector3.one * 0.34f; }
            if (Session.Cloth != "") { var c = ClothData.Read(Session.Cloth).Build(); c.SetParent(p.transform, false); c.localPosition = new Vector3(0.27f, 0.50f, -0.01f); c.localRotation = Quaternion.Euler(-90, 0, 0); c.localScale = Vector3.one * 0.26f; }
        }
        public static bool Open { get { return open != null; } }
    }
}
