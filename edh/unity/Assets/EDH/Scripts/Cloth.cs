using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;

namespace EDH
{
    /// <summary>One printed mark: which sign, where, how it is turned, how much dye was left, and whether it smudged.</summary>
    public struct Mark { public int sign; public float x, z, turn, ink; public bool smear; }

    /// <summary>A printed cloth. It can be written as one line of text, so it can be kept and built again in another room.</summary>
    public class ClothData
    {
        public static readonly string[] Signs = { "akofena", "sankofa", "adinkrahene", "dwennimmen" };
        public const float W = 1.2f, D = 0.9f, CellX = 0.34f, CellZ = 0.28f, Print = 0.232f;
        public string colour = "White"; public int first = -1, second = -1; public readonly float[] lines = new float[4]; public readonly List<Mark> marks = new List<Mark>();     // lines: how far each one has been drawn, 0 to 1

        public string Pair { get { int a = Mathf.Min(first, second), b = Mathf.Max(first, second); return Signs[a] + "_" + Signs[b]; } }

        public string Write()
        {
            var c = CultureInfo.InvariantCulture; var s = new StringBuilder(); s.Append(colour).Append('|').Append(first).Append('|').Append(second).Append('|');
            foreach (var l in lines) s.Append(l > 0.5f ? '1' : '0');
            foreach (var m in marks) s.Append('|').Append(m.sign).Append(',').Append(m.x.ToString("0.###", c)).Append(',').Append(m.z.ToString("0.###", c)).Append(',').Append(m.turn.ToString("0.#", c)).Append(',').Append(m.ink.ToString("0.##", c)).Append(',').Append(m.smear ? 1 : 0);
            return s.ToString();
        }

        public static ClothData Read(string text)
        {
            var c = CultureInfo.InvariantCulture; var d = new ClothData(); var p = text.Split('|');
            try
            {
                d.colour = p[0] == "Russet" ? "Russet" : "White"; d.first = int.Parse(p[1], c); d.second = int.Parse(p[2], c); for (int i = 0; i < 4; i++) d.lines[i] = p[3][i] == '1' ? 1 : 0;
                for (int i = 4; i < p.Length; i++) { var q = p[i].Split(','); d.marks.Add(new Mark { sign = Mathf.Clamp(int.Parse(q[0], c), 0, 3), x = float.Parse(q[1], c), z = float.Parse(q[2], c), turn = float.Parse(q[3], c), ink = float.Parse(q[4], c), smear = q[5] == "1" }); }
            }
            catch (System.Exception e) { Debug.LogWarning("EDH: the saved cloth could not be read in full. " + e.Message); }
            return d;
        }

        /// <summary>The nine squares, in a 3 by 3 grid around the middle.</summary>
        public static int Cell(float x, float z) { int i = Mathf.RoundToInt(x / CellX), k = Mathf.RoundToInt(z / CellZ); return Mathf.Abs(i) > 1 || Mathf.Abs(k) > 1 ? -1 : (k + 1) * 3 + i + 1; }
        public static Vector3 Middle(int cell) { return new Vector3((cell % 3 - 1) * CellX, 0, (cell / 3 - 1) * CellZ); }
        public int Filled { get { int bits = 0, n = 0; foreach (var m in marks) { int c = Cell(m.x, m.z); if (c >= 0) bits |= 1 << c; } for (; bits != 0; bits >>= 1) n += bits & 1; return n; } }
        public bool Used(int sign) { foreach (var m in marks) if (m.sign == sign) return true; return false; }

        /// <summary>The two ends of a comb line. Lines 0 and 1 run away from you, 2 and 3 run across.</summary>
        public static void Ends(int line, out Vector3 a, out Vector3 b)
        {
            float s = line % 2 == 0 ? -0.5f : 0.5f;
            if (line < 2) { a = new Vector3(s * CellX, 0, -0.42f); b = new Vector3(s * CellX, 0, 0.42f); } else { a = new Vector3(-0.51f, 0, s * CellZ); b = new Vector3(0.51f, 0, s * CellZ); }
        }

        /// <summary>The cloth as an object. It lies flat, its top looks up, and its middle is the origin.</summary>
        public Transform Build() { var root = new GameObject("Printed cloth").transform; Flow.Shared("Cloth_" + colour, root); root.gameObject.AddComponent<ClothView>().Init(this); return root; }
    }

    /// <summary>Draws the marks on a cloth: one mesh for each stamp, so a full cloth stays light to draw.</summary>
    public class ClothView : MonoBehaviour
    {
        ClothData data; readonly Dictionary<string, MeshFilter> layers = new Dictionary<string, MeshFilter>();
        public static readonly Color Dye = new Color(0.075f, 0.035f, 0.028f);

        public void Init(ClothData d) { data = d; Draw(); }

        class Sheet { public List<Vector3> v = new List<Vector3>(); public List<Vector2> u = new List<Vector2>(); public List<Color> c = new List<Color>(); public List<int> t = new List<int>(); }

        public void Draw()
        {
            var all = new Dictionary<string, Sheet>();
            for (int i = 0; i < 4; i++)
            {
                if (data.lines[i] <= 0.01f) continue; Vector3 a, b; ClothData.Ends(i, out a, out b); b = Vector3.Lerp(a, b, data.lines[i]); var d = b - a; float len = d.magnitude; if (len < 0.01f) continue; d /= len; var n = new Vector3(-d.z, 0, d.x) * 0.045f;
                Add(all, "comb", a - n, b - n, b + n, a + n, new Vector2(0, 0), new Vector2(len / 0.36f, 1), 0.94f);
            }
            foreach (var m in data.marks)
            {
                var q = Quaternion.Euler(0, m.turn, 0); float h = ClothData.Print / 2; var o = new Vector3(m.x, 0.0006f, m.z);
                Add(all, (m.smear ? "smear_" : "glyph_") + ClothData.Signs[m.sign], o + q * new Vector3(-h, 0, -h), o + q * new Vector3(h, 0, -h), o + q * new Vector3(h, 0, h), o + q * new Vector3(-h, 0, h), Vector2.zero, Vector2.one, m.ink);
            }
            foreach (var p in all)
            {
                MeshFilter f;
                if (!layers.TryGetValue(p.Key, out f))
                {
                    var g = new GameObject(p.Key); g.transform.SetParent(transform, false); g.transform.localPosition = Vector3.up * 0.0025f; f = g.AddComponent<MeshFilter>(); f.sharedMesh = new Mesh { name = p.Key };
                    var r = g.AddComponent<MeshRenderer>(); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.sortingOrder = p.Key == "comb" ? 1 : 2; var pic = Ui.Picture(p.Key); if (p.Key == "comb" && pic != null) pic.wrapMode = TextureWrapMode.Repeat; r.material = Ui.Ink(pic, Dye); layers[p.Key] = f;
                }
                var mesh = f.sharedMesh; mesh.Clear(); mesh.SetVertices(p.Value.v); mesh.SetUVs(0, p.Value.u); mesh.SetColors(p.Value.c); mesh.SetTriangles(p.Value.t, 0); mesh.RecalculateBounds();
            }
        }

        static void Add(Dictionary<string, Sheet> all, string k, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector2 lo, Vector2 hi, float ink)
        {
            Sheet s; if (!all.TryGetValue(k, out s)) all[k] = s = new Sheet(); int n = s.v.Count; var col = new Color(1, 1, 1, ink);
            s.v.AddRange(new[] { a, b, c, d }); s.u.AddRange(new[] { lo, new Vector2(hi.x, lo.y), hi, new Vector2(lo.x, hi.y) }); s.c.AddRange(new[] { col, col, col, col }); s.t.AddRange(new[] { n, n + 2, n + 1, n, n + 3, n + 2 });
        }

        void OnDestroy() { foreach (var f in layers.Values) if (f != null) Destroy(f.sharedMesh); }
    }

    /// <summary>
    /// A stamp or the comb. Hold the trigger and use it with your own hand: dip, press, lift.
    /// Or click it once: it then hovers over the table where you point, and the trigger presses it down.
    /// </summary>
    public class Tool : MonoBehaviour
    {
        public bool comb; public int sign; public PrintTable table; public bool dipped; public int left;
        public bool InHand { get { return hand != null; } }
        public bool Click { get { return sticky; } }
        Hand hand; Clickable click; Vector3 home; Quaternion homeRot; float since; bool sticky, armed = true, busy; Renderer[] rends; MaterialPropertyBlock block; float lift = 1;

        public static Tool On(Transform part, PrintTable table, bool comb, int sign)
        {
            var t = part.gameObject.AddComponent<Tool>(); t.table = table; t.comb = comb; t.sign = sign; t.home = part.position; t.homeRot = part.rotation; t.rends = part.GetComponentsInChildren<Renderer>(); t.block = new MaterialPropertyBlock();
            var c = Clickable.Wrap(part, 0.8f, 0.1f); t.click = c; c.tip = comb ? "comb" : ClothData.Signs[sign]; c.tipHeight = 0.2f;
            c.Hovered = on => { if (t != null) t.Paint(on); };
            c.Pressed = h => { if (t.hand != null) return; t.Take(h); }; c.Released = h => { if (t.hand != h || t.sticky) return; if (Time.time - t.since < 0.28f) t.Stick(); else t.Drop(); };
            return t;
        }

        void Paint(bool on) { Floating.Paint(rends, block, on && hand == null ? 0.5f : 0); }
        void Take(Hand h) { if (table.held != null) table.held.Drop(); hand = h; h.tool = this; table.held = this; since = Time.time; sticky = false; armed = false; lift = 1; Paint(false); Sfx.Play("hover", 0.6f); }
        void Stick() { sticky = true; click.GetComponent<Collider>().enabled = false; }
        public void Drop() { if (hand != null) { hand.tool = null; hand.Buzz(0.2f, 0.03f); } hand = null; sticky = false; if (table.held == this) table.held = null; var c = click != null ? click.GetComponent<Collider>() : null; if (c != null) c.enabled = true; }
        public void Retire() { Drop(); if (click != null) { Tip.Hide(click); var c = click.GetComponent<Collider>(); Destroy(click); Destroy(c); } click = null; }

        void Update()
        {
            float k = 1 - Mathf.Exp(-14 * Time.deltaTime);
            if (hand == null) { transform.position = Vector3.Lerp(transform.position, home, k * 0.6f); transform.rotation = Quaternion.Slerp(transform.rotation, homeRot, k * 0.6f); return; }
            if (busy) return;
            if (sticky || hand.mouse) Point(k); else Hold();
        }

        // ---- with your own hand ----
        void Hold()
        {
            // the hand holds the handle; a controller pointing a little downwards means the stamp is level
            var q = hand.Rotation * Quaternion.Euler(-35, 0, 0); var up = q * Vector3.up; float tilt = Vector3.Angle(up, Vector3.up); float len = comb ? 0.2f : 0.15f;
            var turn = Quaternion.LookRotation(Vector3.ProjectOnPlane(hand.Rotation * Vector3.forward + hand.Rotation * Vector3.up * 0.3f, Vector3.up).normalized + Vector3.forward * 0.001f); var face = hand.Origin + hand.Direction * 0.03f - up * len;
            float high = face.y - table.Top; float level = tilt < 30f ? Mathf.Clamp01(1.3f - high / 0.12f) : 0;                                            // help the last bit of levelling
            var free = Quaternion.FromToRotation(Vector3.up, up) * turn; var want = Quaternion.Slerp(free, turn, level);
            if (table.Over(face, 0.05f) && high < 0) face.y = table.Top + (comb ? 0.001f : 0.002f);                                                      // the table stops it
            transform.SetPositionAndRotation(Vector3.Lerp(transform.position, face, Time.time - since < 0.25f ? 0.25f : 1), Quaternion.Slerp(transform.rotation, want, Time.time - since < 0.25f ? 0.25f : 1));
            if (table.InBowl(face)) { if (!dipped || left < 3) Dip(); armed = true; return; }
            if (high > 0.035f) armed = true;
            if (comb) { if (high < 0.03f && table.Over(face, 0)) table.Draw(this, face, hand); return; }
            if (armed && high < 0.008f && table.Over(face, -0.02f)) { armed = false; Press(face, turn.eulerAngles.y, tilt > 32f); }
        }

        // ---- by pointing ----
        bool wasDown = true;
        void Point(float k)
        {
            var turn = Quaternion.Euler(0, table.Yaw, 0); Vector3 at; bool on = table.Aim(hand, out at); bool press = hand.Trigger && !wasDown; wasDown = hand.Trigger;
            if (hand.mouse && !sticky && Time.time - since < 0.28f) press = false;
            var to = on ? at + Vector3.up * 0.09f : hand.Origin + hand.Direction * (hand.mouse ? 0.7f : 0.35f) + Vector3.down * 0.12f;
            transform.position = Vector3.Lerp(transform.position, to, k); transform.rotation = Quaternion.Slerp(transform.rotation, turn, k);
            if (!press) return;
            if (!on) { Drop(); return; }
            if (table.InBowl(at)) StartCoroutine(Down(at, () => Dip()));
            else if (comb) StartCoroutine(Sweep(table.Nearest(at)));
            else if (table.Over(at, -0.02f)) StartCoroutine(Down(at, () => Press(at, table.Yaw, false)));
        }
        System.Collections.IEnumerator Down(Vector3 at, System.Action act)
        {
            busy = true; var from = at + Vector3.up * 0.09f; at.y += 0.002f; var turn = Quaternion.Euler(0, table.Yaw, 0);
            for (float t = 0; t < 1; t += Time.deltaTime / 0.14f) { transform.SetPositionAndRotation(Vector3.Lerp(from, at, t * t), turn); yield return null; }
            act(); yield return new WaitForSeconds(0.08f);
            for (float t = 0; t < 1; t += Time.deltaTime / 0.16f) { transform.position = Vector3.Lerp(at, from, t); yield return null; }
            busy = false;
        }
        System.Collections.IEnumerator Sweep(int line)
        {
            if (line < 0) yield break; busy = true; Vector3 a, b; ClothData.Ends(line, out a, out b); a = table.World(a); b = table.World(b); var q = Quaternion.LookRotation(b - a);
            if (!dipped) { var bowl = table.Bowl; for (float t = 0; t < 1; t += Time.deltaTime / 0.35f) { transform.position = Vector3.Lerp(transform.position, bowl, t); yield return null; } Dip(); }
            var p0 = transform.position; for (float t = 0; t < 1; t += Time.deltaTime / 0.3f) { transform.position = Vector3.Lerp(p0, a, t) + Vector3.up * 0.1f * Mathf.Sin(t * Mathf.PI); transform.rotation = Quaternion.Slerp(transform.rotation, q, t); yield return null; }
            for (float t = 0; t <= 1; t += Time.deltaTime / 0.9f) { var p = Vector3.Lerp(a, b, t); transform.SetPositionAndRotation(p, q); table.Draw(this, p, hand, line, t); yield return null; }
            table.Draw(this, b, hand, line, 1); busy = false;
        }

        void Dip()
        {
            bool fresh = !dipped || left < 3; dipped = true; left = 3; if (!fresh) return;
            Sfx.Play("dip", 0.7f); if (hand != null) hand.Buzz(0.35f, 0.12f); if (table.Dipped != null) table.Dipped(this);
        }
        void Press(Vector3 at, float yaw, bool smudge)
        {
            if (hand != null) hand.Buzz(0.9f, 0.07f);
            if (!dipped || left <= 0) { Sfx.Play("place", 0.3f); if (table.Dry != null) table.Dry(this); return; }
            float ink = left == 3 ? 0.97f : left == 2 ? 0.86f : 0.70f; left--; if (left == 0) dipped = false;
            Sfx.Play("stamp", 0.9f); table.Print(this, at, yaw, ink, smudge);
        }
        void OnDisable() { if (hand != null) Drop(); }
    }

    /// <summary>The padded board, the cloth on it and the bowl of dye.</summary>
    public class PrintTable
    {
        public ClothData data = new ClothData(); public ClothView view; public Transform cloth; public Tool held; public Vector3 centre, dye; public Quaternion rot; public float Yaw { get { return rot.eulerAngles.y; } }
        public float Top { get { return centre.y; } }
        public Vector3 Bowl { get { return dye; } }
        public System.Action<Tool> Dipped, Dry; public System.Action<bool> Printed; public System.Action<int> LineDone; public bool combing;
        readonly float[] low = new float[4], high = new float[4]; bool any;

        public Vector3 Local(Vector3 w) { return Quaternion.Inverse(rot) * (w - centre); }
        public Vector3 World(Vector3 l) { return centre + rot * l; }
        public bool Over(Vector3 w, float margin) { var l = Local(w); return Mathf.Abs(l.x) < ClothData.W / 2 + margin && Mathf.Abs(l.z) < ClothData.D / 2 + margin; }
        public bool InBowl(Vector3 w) { var d = w - dye; float up = d.y; d.y = 0; return d.magnitude < 0.19f && up < 0.05f; }

        /// <summary>Where a pointer meets the table top or the bowl.</summary>
        public bool Aim(Hand h, out Vector3 at)
        {
            at = Vector3.zero; if (h.Direction.y > -0.02f) return false; float t = (Top - h.Origin.y) / h.Direction.y; at = h.Origin + h.Direction * t; if (Over(at, 0.06f)) return true;
            float b = (dye.y - h.Origin.y) / h.Direction.y; var p = h.Origin + h.Direction * b; if (Vector3.Distance(p, dye) < 0.22f) { at = dye; return true; } return false;
        }

        public void Print(Tool t, Vector3 at, float yaw, float ink, bool smudge)
        {
            var l = Local(at); int cell = ClothData.Cell(l.x, l.z); if (cell >= 0) { var m = ClothData.Middle(cell); l = Vector3.Lerp(l, m, 0.55f); }
            float turn = Mathf.DeltaAngle(0, yaw - Yaw); turn = Mathf.Abs(turn) < 40 ? turn * 0.35f : turn;
            data.marks.Add(new Mark { sign = t.sign, x = l.x, z = l.z, turn = turn, ink = smudge ? ink * 0.85f : ink, smear = smudge }); view.Draw(); if (Printed != null) Printed(smudge);
        }

        public int Nearest(Vector3 w)
        {
            int best = -1; float close = 0.16f; var l = Local(w); for (int i = 0; i < 4; i++) { if (data.lines[i] >= 1) continue; Vector3 a, b; ClothData.Ends(i, out a, out b); float t; float d = Off(l, a, b, out t); if (d < close) { close = d; best = i; } }
            return best;
        }
        static float Off(Vector3 p, Vector3 a, Vector3 b, out float t) { p.y = 0; var d = b - a; t = Mathf.Clamp01(Vector3.Dot(p - a, d) / d.sqrMagnitude); return Vector3.Distance(p, a + d * t); }

        /// <summary>The comb is on the cloth. Near a glowing line it leaves dye behind; a line counts when most of it has been drawn.</summary>
        public void Draw(Tool t, Vector3 w, Hand h, int line = -1, float forced = -1)
        {
            if (!combing) return; if (!t.dipped) { if (Dry != null) Dry(t); return; }
            var l = Local(w); if (line < 0) { float close = 0.075f; for (int i = 0; i < 4; i++) { if (data.lines[i] >= 1) continue; Vector3 a, b; float at; ClothData.Ends(i, out a, out b); float d = Off(l, a, b, out at); if (d < close) { close = d; line = i; forced = at; } } }
            if (line < 0 || data.lines[line] >= 1) return; if (!any) { any = true; for (int i = 0; i < 4; i++) { low[i] = 2; high[i] = -1; } }
            float was = high[line] - low[line]; low[line] = Mathf.Min(low[line], forced); high[line] = Mathf.Max(high[line], forced); float now = high[line] - low[line]; if (now - Mathf.Max(was, 0) > 0.004f && h != null) h.Buzz(0.35f, 0.015f);
            if (now > 0.02f && was <= 0.02f) Sfx.Play("comb", 0.6f);
            // drawn from the near end; coming from the far end fills in when the line is done
            if (low[line] < 0.12f && high[line] < 0.9f) data.lines[line] = Mathf.Max(data.lines[line], Mathf.Min(high[line], 0.98f));
            if (now > 0.78f) { data.lines[line] = 1; Sfx.Play("comb", 0.6f); if (LineDone != null) LineDone(line); }
            view.Draw();
        }
    }
}
