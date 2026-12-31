using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>Bauhaus, stage 1, the first course: look around, understand contrast with a lamp, make a contrast study, hang it, look back, and the door to the next stage.</summary>
    public class BauhausFlow : Flow
    {
        class Thing { public string id; public float wide; public Clickable click; public Marker mark; public bool seen; }
        readonly List<Thing> things = new List<Thing>();
        readonly List<Clickable> parts = new List<Clickable>();   // only clickable while their card is open
        string current; bool making, doorOpen;
        System.Action putBack;

        static readonly Color Plaster = new Color(0.914f, 0.894f, 0.847f), Yellow = new Color(0.93f, 0.74f, 0.10f), Red = new Color(0.78f, 0.17f, 0.13f), Blue = new Color(0.10f, 0.28f, 0.60f);

        protected override IEnumerator Run()
        {
            Prepare();
            yield return Rig.I.Ready();
            Sfx.Room("studio", 0.35f);
            Rig.I.Place(room.Point("Spawn"));
            yield return Fade.I.To(0, 1.4f);
            yield return Narrator.SayAndWait("s1_open");
            // the path and three of the other four are enough: leave a little time to open the last one, then move on
            for (float idle = 0, quiet = Time.time; idle < (Seen() == things.Count ? 0.8f : 12f); idle += Time.deltaTime)
            {
                if (Seen() < 4 || !tagged || current != null) idle = 0; if (Hand.lastUsed > quiet || Narrator.I.Talking || current != null) quiet = Time.time;
                if (Time.time - quiet > 20) { quiet = Time.time + 25; Narrator.Say("nudge"); } yield return null;
            }
            foreach (var t in things) { if (t.mark != null) Destroy(t.mark.gameObject); t.click.gameObject.SetActive(false); }
            making = true;
            yield return LampLesson(); yield return Find(); yield return Make(); yield return Hang(); yield return LookBack(); yield return Finish();
        }

        int Seen() { int n = 0; foreach (var t in things) if (t.seen) n++; return n; }

        // ---- the five things ----
        void Prepare()
        {
            Add("s1_programme", "Programme", new Vector3(0.12f, 0.7f, 0.95f), Vector3.right * 0.1f, OpenBooklet);
            Add("s1_timetable", "Timetable", new Vector3(0.12f, 1.0f, 1.4f), Vector3.right * 0.1f, HangTag);
            Add("s1_materials", "MaterialBox", new Vector3(0.6f, 0.3f, 0.45f), Vector3.up * 0.2f, RaiseMaterials);
            var ease = room.Point("Tones"); var e = Add("s1_tones", "Tones", new Vector3(0.75f, 1.0f, 0.16f), Quaternion.Euler(0, ease.yaw, 0) * Vector3.forward * 0.12f, SplitTones); e.click.transform.rotation = Quaternion.Euler(0, ease.yaw, 0);
            Add("s1_shapes", "Shapes", new Vector3(0.3f, 0.6f, 1.75f), Vector3.left * 0.2f + Vector3.up * 0.25f, FreeShapes);
            for (int i = 1; i <= 5; i++) room.Part("Step_" + i).gameObject.SetActive(false);
        }

        Thing Add(string id, string point, Vector3 size, Vector3 mark, System.Action<string> open)
        {
            var p = room.Point(point); var t = new Thing { id = id, wide = Mathf.Max(size.x, size.z) };
            t.click = Clickable.Box(transform, p.pos, Quaternion.identity, size, "Look at " + point);
            t.mark = Marker.At(p.pos + mark, 0.14f);
            t.click.Clicked = () => Look(t, p.pos, open); things.Add(t); return t;
        }

        void Look(Thing t, Vector3 about, System.Action<string> open)
        {
            if (current != null || making) return;
            current = t.id; t.seen = true; if (t.mark != null) Destroy(t.mark.gameObject);
            foreach (var o in things) o.click.gameObject.SetActive(false);
            Show(t.id, about, 0.9f, b => Button(b), t.id, t.wide);
            open(t.id);
        }

        void Button(string b)
        {
            if (b == "answer") { Answer(); return; }
            Shut(); Narrator.Hush();
            foreach (var c in parts) if (c != null) { Tip.Hide(c); var col = c.GetComponent<Collider>(); Destroy(c); Destroy(col); }
            parts.Clear();
            if (putBack != null) putBack(); putBack = null; current = null;
            foreach (var o in things) o.click.gameObject.SetActive(true);
        }

        void OpenBooklet(string id)
        {
            var c = room.Part("Programme"); var shut = c.rotation; Sfx.Play("paper", 0.7f);
            StartCoroutine(Glide(c, c.position, shut * Quaternion.Euler(0, 150, 0), 1.1f));
            putBack = () => { Sfx.Play("paper", 0.5f); StartCoroutine(Glide(c, c.position, shut, 0.8f)); };
        }

        // your name tag goes on the lowest step, and then the path lights up
        bool tagged;
        void HangTag(string id)
        {
            if (tagged) { Path_(); return; }
            var step = room.Part("Step_1").position; var tag = Shared("NameTag", transform); var flat = Quaternion.Euler(0, -90, 0); tag.SetPositionAndRotation(room.Point("Timetable").pos + new Vector3(0.75f, -0.62f, 0.35f), flat); tag.localScale = Vector3.one * 1.5f;
            var c = Carry.On(tag, 1f, 0.09f, "nametag"); c.near = 0.2f; c.spots.Add(new Spot("step", new Vector3(step.x + 0.02f, step.y, step.z), flat, 0.3f).Ring(0.16f, Vector3.right * 0.03f));
            c.Dropped = s => { tagged = true; Sfx.Play("place", 0.7f); Sfx.Play("chime", 0.5f); Path_(); return true; };
        }
        void Path_() { Show("s1_path", room.Point("Timetable").pos, 0.9f, Button, "s1_path"); StartCoroutine(Steps()); }
        IEnumerator Steps()
        {
            yield return new WaitForSeconds(1.2f);
            for (int i = 1; i <= 5; i++) { var s = room.Part("Step_" + i).gameObject; if (!s.activeSelf) { s.SetActive(true); Sfx.Play("note" + i, 0.5f); } yield return new WaitForSeconds(1.0f); }
        }

        static readonly float[] Grain = { 1f, 0.7f, 0f, 0.35f, 0.2f };       // how each one answers in the hand
        static readonly string[] Mats = { "Wood", "Wire", "Glass", "Wool", "Fur" };
        void RaiseMaterials(string id)
        {
            var home = new List<Vector3>(); var turn = new List<Quaternion>(); var held = new List<Transform>();
            for (int i = 0; i < Mats.Length; i++)
            {
                var m = room.Part("Mat_" + Mats[i]); home.Add(m.position); turn.Add(m.rotation); held.Add(m);
                var up = room.Point("MaterialBox").pos + new Vector3((i - 2) * 0.17f, 0.34f + 0.04f * (i % 2), -0.05f);
                var c = Clickable.Wrap(m, 0.9f, 0.06f); c.tip = "m_" + Mats[i].ToLower(); c.tipHeight = 0.12f; parts.Add(c); c.enabled = false;
                var h = m.gameObject.AddComponent<Holdable>(); h.rest = up; h.grain = Grain[i]; h.Bind(c);
                StartCoroutine(Rise(m, up, c, 0.12f * i));
            }
            Sfx.Play("rise", 0.5f);
            putBack = () => { for (int i = 0; i < held.Count; i++) { Destroy(held[i].GetComponent<Holdable>()); Glow(held[i], 0); StartCoroutine(Glide(held[i], home[i], turn[i], 0.7f, 0.05f)); } };
        }
        IEnumerator Rise(Transform m, Vector3 to, Clickable c, float wait)
        {
            yield return new WaitForSeconds(wait); yield return Glide(m, to, m.rotation, 0.8f);
            if (c != null) c.enabled = true;
        }

        void SplitTones(string id)
        {
            var home = new List<Vector3>(); var ts = new List<Transform>();
            for (int i = 1; i <= 5; i++) { var t = room.Part("Tone_" + i); ts.Add(t); home.Add(t.position); }
            Sfx.Play("lamp", 0.7f); StartCoroutine(Dim(0.45f, 1.5f));
            for (int i = 0; i < 5; i++) StartCoroutine(Glide(ts[i], home[i] + ts[i].right * (0.02f + 0.085f * i) + Vector3.up * 0.012f * i, ts[i].rotation, 2.6f));
            putBack = () => { Sfx.Play("lamp", 0.7f); StartCoroutine(Dim(1f, 1f)); for (int i = 0; i < 5; i++) StartCoroutine(Glide(ts[i], home[i], ts[i].rotation, 1f)); };
        }
        static readonly string[] Shapes = { "Shape_Triangle", "Shape_Square", "Shape_Circle" };
        static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
        readonly int[] choice = { 0, 0, 0 };
        void FreeShapes(string id)
        {
            var wheel = new[] { Plaster, Yellow, Red, Blue };
            for (int i = 0; i < 3; i++)
            {
                int n = i; var s = room.Part(Shapes[i]); var c = Clickable.Wrap(s, 0.85f, 0.1f); parts.Add(c);
                c.Hovered = on => Glow(s, on ? 0.5f : 0); c.Clicked = () => { choice[n] = choice[n] % 3 + 1; Paint(s, wheel[choice[n]]); };
            }
            putBack = () => { foreach (var n in Shapes) Glow(room.Part(n), 0); };
        }
        static void Paint(Transform t, Color c) { foreach (var r in t.GetComponentsInChildren<Renderer>()) r.material.SetColor(BaseColor, c); Sfx.Play("paint", 0.6f); }
        void Answer()
        {
            var about = room.Point("Shapes").pos;
            foreach (var c in parts) if (c != null) c.enabled = false;
            Show("s1_shapes_answer", about, 0.9f, Button, "s1_shapes_answer", 1.75f); StartCoroutine(Kandinsky());
        }
        IEnumerator Kandinsky()
        {
            var colours = new[] { Yellow, Red, Blue };
            for (int i = 0; i < 3; i++) { yield return new WaitForSeconds(0.45f); Paint(room.Part(Shapes[i]), colours[i]); }
        }

        // ---- understand: only the light changes ----
        IEnumerator LampLesson()
        {
            var lamp = room.Part("HandLamp"); var cast = room.Point("Cast").pos; var home = lamp.position; float t0 = 0, turned = 0, last = 0, close = 9; bool lit = false, circle = false; var warm = new Color(1f, 0.76f, 0.48f);
            Narrator.Say("s1_lamp"); var show = Panel.Open("s1_lamp", cast + new Vector3(0.75f, 0.32f, 0.1f), 0.75f); var ring = Marker.At(home + Vector3.up * 0.3f, 0.18f); StartCoroutine(Dim(0.12f, 1.6f));
            var c = Carry.On(lamp, 0.9f, 0.13f, "lamp"); c.near = 0.22f; c.clickToPlace = false; c.Quick = () => circle = true;
            c.Taken = () => { if (ring != null) Destroy(ring.gameObject); if (!lit) { lit = true; Sfx.Play("lamp", 0.7f); } };
            System.Action shine = () => { var p = lamp.position + lamp.rotation * new Vector3(0, -0.02f, 0); SceneLook.Lamp(p, warm, lit ? 3.3f : 0); };
            while (turned < 150 || close > 0.6f)
            {
                if (circle)
                {
                    // for anyone who cannot hold the lamp: it goes round the cast once by itself
                    circle = false; float from = Mathf.Atan2(home.x - cast.x, home.z - cast.z);
                    for (float k = 0; k < 1; k += Time.deltaTime / 7f) { float a = from + k * Mathf.PI * 2, r = 0.42f + 0.16f * Mathf.Sin(k * Mathf.PI * 3); lamp.position = Vector3.Lerp(lamp.position, cast + new Vector3(Mathf.Sin(a) * r, 0.16f + 0.1f * Mathf.Sin(k * 9), Mathf.Cos(a) * r), 0.2f); shine(); yield return null; }
                    c.Back(); break;
                }
                var d = lamp.position - cast; if (c.Held) { t0 += Time.deltaTime; float y = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; if (d.magnitude < 1.1f && Mathf.Abs(Mathf.DeltaAngle(last, y)) < 40) turned += Mathf.Abs(Mathf.DeltaAngle(last, y)); last = y; close = Mathf.Min(close, d.magnitude); if (t0 > 22) break; }
                shine(); yield return null;
            }
            Sfx.Play("chime", 0.5f); show.Close(); Narrator.Say("s1_lamp_done"); while (Narrator.I.Talking || c.Held) { shine(); yield return null; }
            c.Finish(); lit = false; SceneLook.Lamp(Vector3.zero, Color.black, 0); Sfx.Play("lamp", 0.7f); yield return Dim(1f, 1.2f);
        }

        // ---- which pair is furthest apart? ----
        IEnumerator Find()
        {
            bool done = false; var at = room.Point("Pairs").pos; var show = Panel.Open("s1_find", at + new Vector3(0.15f, 0.72f, 0), 0.75f); Narrator.Say("s1_find"); var ps = new List<Carry>();
            var tries = new Tries("s1_find_hint", () => { done = true; Narrator.Say("s1_find_show"); var p = room.Part("Pair_2"); Glow(p, 0.6f); StartCoroutine(Glide(p, p.position + Vector3.up * 0.14f, p.rotation, 0.8f)); });
            for (int i = 1; i <= 3; i++)
            {
                int n = i; var c = Carry.On(room.Part("Pair_" + i), 0.85f, 0.14f); ps.Add(c); c.near = 0.3f; bool asked = false;
                c.Taken = () => { if (done || asked) return; if (n == 2) { done = true; Session.Reach("b1"); Sfx.Play("chime", 0.6f); Narrator.Say("s1_find_yes"); } else { asked = true; tries.Miss(); } };
            }
            yield return Until(() => done, () => at + Vector3.up * 0.3f); Session.Reach("b1");
            while (Narrator.I.Talking || ps.Exists(c => c.Held)) yield return null;
            yield return new WaitForSeconds(0.5f); foreach (var c in ps) c.Finish(); Glow(room.Part("Pair_2"), 0); show.Close();
        }

        // ---- make one thing ----
        readonly string[] inSlot = new string[6];
        IEnumerator Make()
        {
            var make = room.Point("Make").pos; var frame = room.Part("Frame"); Narrator.Say("s1_make"); var mark = Marker.At(make + Vector3.up * 0.42f, 0.18f);
            var show = Panel.Open("s1_make", make + new Vector3(0.98f, 0.36f, 0.1f), 0.72f); int asked = 0; var spots = new List<Spot>();
            for (int i = 1; i <= 6; i++) { Vector3 p; Quaternion q; StudyFrame.Slot(room.Point("Slot_" + i), out p, out q); spots.Add(new Spot(i.ToString(), p, q, 0.1f).Ring(0.09f, Vector3.back * 0.02f)); }
            foreach (var n in StudyFrame.Scraps)
            {
                var name = n; var t = room.Part("Scrap_" + n); var c = Carry.On(t, 0.75f, 0.09f); c.spots = spots; c.near = 0.2f; c.grain = n == "Rough" ? 1f : n == "Soft" ? 0.35f : n == "Hard" ? 0.6f : 0.05f;
                c.Taken = () => { if (mark != null) Destroy(mark.gameObject); }; c.Dropped = s => { int k = int.Parse(s.id) - 1; if (inSlot[k] != null) return false; inSlot[k] = name; Sfx.Play("place", 0.8f); return true; };
            }
            var told = new bool[3];
            while (asked < 3)
            {
                yield return Until(() => { for (int i = 0; i < 3; i++) if (!told[i] && inSlot[2 * i] != null && inSlot[2 * i + 1] != null) return true; return false; }, () => make + Vector3.up * 0.42f);
                for (int i = 0; i < 3; i++)
                {
                    if (told[i] || inSlot[2 * i] == null || inSlot[2 * i + 1] == null) continue;
                    told[i] = true; asked++; yield return new WaitForSeconds(0.7f); yield return Why(inSlot[2 * i], inSlot[2 * i + 1]);
                }
            }
            while (Narrator.I.Talking) yield return null;
            show.Close(); foreach (var n in StudyFrame.Scraps) room.Part("Scrap_" + n).SetParent(frame, true);
            Session.Reach("b2"); Session.Reach("b3"); Session.Study = string.Join(",", inSlot); Session.StudyPlaced = false; Session.Compared = false; Session.Save();
        }

        // ---- say why ----
        IEnumerator Why(string a, string b)
        {
            string kind = Pair(a, b); if (kind == "odd") { yield return Narrator.SayAndWait("s1_pair_odd"); yield break; }
            var ta = room.Part("Scrap_" + a); var tb = room.Part("Scrap_" + b); Glow(ta, 0.45f); Glow(tb, 0.45f); bool done = false; int misses = 0; Panel p = null;
            p = Panel.Open("s1_why", room.Point("Make").pos + new Vector3(-0.98f, 0.42f, 0.1f), 0.8f, x => { if (done) return; if (x == kind) { done = true; return; } Sfx.Play("lamp", 0.4f); Narrator.Say("s1_why_hint"); if (++misses >= 2) p.Point(kind); });
            Narrator.Say("s1_why"); yield return Until(() => done); p.Close(); Glow(ta, 0); Glow(tb, 0); Sfx.Play("chime", 0.5f); yield return Narrator.SayAndWait("s1_pair_" + kind);
        }

        static string Pair(string a, string b)
        {
            var s = a + b;
            if (s == "RoughSmooth" || s == "SmoothRough") return "rough";
            if (s == "HardSoft" || s == "SoftHard") return "hard";
            if (s == "LightDark" || s == "DarkLight") return "light";
            return "odd";
        }

        // ---- show it, and look back ----
        IEnumerator Hang()
        {
            var wall = room.Point("Wall").pos; var frame = room.Part("Frame"); bool done = false; Narrator.Say("s1_hang"); var show = Panel.Open("s1_hang", wall + new Vector3(0.12f, 0.18f, -0.85f), 0.7f);
            var c = Carry.On(frame, 0.75f); c.near = 0.55f; c.spots.Add(new Spot("wall", wall + Vector3.right * 0.03f, Quaternion.identity, 0.45f).Ring(0.3f, Vector3.right * 0.06f)); c.Dropped = s => { done = true; return true; };
            yield return Until(() => done, () => wall + Vector3.right * 0.1f); yield return new WaitForSeconds(0.6f); Sfx.Play("place", 0.8f); show.Close();
        }
        IEnumerator LookBack()
        {
            var wall = room.Point("Wall").pos; bool done = false; Narrator.Say("s1_step"); var show = Panel.Open("s1_step", wall + new Vector3(0.12f, 0.18f, -0.85f), 0.7f); var clicks = new List<Clickable>();
            for (int i = 0; i < 3; i++)
            {
                // the three pairs, left to right on the wall
                float z = wall.z + new[] { -0.224f, 0f, 0.224f }[i]; var near = new List<Transform>(); foreach (var n in StudyFrame.Scraps) { var t = room.Part("Frame").Find("Scrap_" + n); if (t != null && Mathf.Abs(t.position.z - z) < 0.08f) near.Add(t); }
                var c = Clickable.Box(transform, new Vector3(wall.x + 0.08f, wall.y, z), Quaternion.identity, new Vector3(0.06f, 0.46f, 0.2f), "Pair"); clicks.Add(c); c.Hovered = on => { if (!done) foreach (var t in near) Glow(t, on ? 0.45f : 0); }; c.Clicked = () => { done = true; foreach (var t in near) Glow(t, 0.55f); };
            }
            yield return Until(() => done, () => wall + Vector3.right * 0.12f); foreach (var c in clicks) Destroy(c.gameObject); Sfx.Play("chime", 0.5f); show.Close();
            yield return Narrator.SayAndWait("s1_surprise"); foreach (var n in StudyFrame.Scraps) { var t = room.Part("Frame").Find("Scrap_" + n); if (t != null) Glow(t, 0); }
            Session.Apprentice = true; Session.Save(); Sfx.Play("rank", 0.8f);
        }

        // ---- the door ----
        IEnumerator Finish()
        {
            var door = room.Part("Door"); var at = room.Point("Door");
            StartCoroutine(Narrate()); bool go = false;
            Show("s1_done", room.Point("Wall").pos, 0.9f, b => { Shut(); go = true; });
            Sfx.Play("door", 0.8f); StartCoroutine(Glide(door, door.position, door.rotation * Quaternion.Euler(0, 96, 0), 2.2f));
            var mark = Marker.At(at.pos + Vector3.right * 0.15f + Vector3.up * 0.35f, 0.26f);
            var c = Clickable.Box(transform, at.pos, Quaternion.identity, new Vector3(0.3f, 2.2f, 1.3f), "Next stage");
            c.Clicked = Next;
            while (!go) yield return null;
        }
        IEnumerator Narrate() { yield return Narrator.SayAndWait("s1_done"); if (!doorOpen) Narrator.Say("s1_next"); }
        void Next()
        {
            if (card != null && card.Id == "s1_door") return; doorOpen = true;
            Show("s1_door", room.Point("Door").pos, 0.9f, b => { Shut(); Narrator.Hush(); if (b == "gallery") { Session.returning = true; Travel.To("Hub", "gallery"); } }, "s1_door");
        }
    }

    /// <summary>Hold the trigger to pick it up; let go and it floats back.</summary>
    public class Holdable : MonoBehaviour
    {
        public Vector3 rest; public float grain;
        Vector3 felt; Hand hand; Quaternion grip; float reach; bool live;
        public void Bind(Clickable c)
        {
            c.Hovered = on => { if (this != null) Floating.Paint(GetComponentsInChildren<Renderer>(), new MaterialPropertyBlock(), on ? 0.45f : 0); };
            c.Pressed = h => { hand = h; live = true; grip = Quaternion.Inverse(h.Rotation) * transform.rotation; reach = Vector3.Distance(h.Origin, transform.position); };
            c.Released = h => hand = null;
        }
        void Update()
        {
            if (!live) return;
            float k = 1 - Mathf.Exp(-9 * Time.deltaTime);
            if (hand != null)
            {
                reach = Mathf.Lerp(reach, hand.mouse ? 0.5f : 0.16f, k * 0.6f);
                transform.position = Vector3.Lerp(transform.position, hand.Origin + hand.Direction * reach, hand.mouse ? k : 1f); transform.rotation = hand.Rotation * grip;
                if (grain > 0 && (transform.position - felt).magnitude > Mathf.Lerp(0.05f, 0.012f, grain)) { felt = transform.position; hand.Buzz(0.15f + 0.6f * grain, 0.012f); }
                if (hand.mouse) grip = Quaternion.Euler(0, 40 * Time.deltaTime, 0) * grip;
            }
            else transform.position = Vector3.Lerp(transform.position, rest, k * 0.6f);
        }
    }
}
