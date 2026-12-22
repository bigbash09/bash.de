using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>Bauhaus, stage 1: five things to look into, one thing to make, and the door to the next stage.</summary>
    public class BauhausFlow : Flow
    {
        class Thing { public string id; public Clickable click; public Marker mark; public bool seen; }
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
            // four of the five are enough: leave a little time to open the last one, then move on
            for (float idle = 0; idle < (Seen() == things.Count ? 0.8f : 12f); idle += Time.deltaTime) { if (Seen() < 4 || current != null) idle = 0; yield return null; }
            foreach (var t in things) { if (t.mark != null) Destroy(t.mark.gameObject); t.click.enabled = false; }
            yield return Make();
            yield return Finish();
        }

        int Seen() { int n = 0; foreach (var t in things) if (t.seen) n++; return n; }

        // ---- the five things ----
        void Prepare()
        {
            Add("s1_programme", "Programme", new Vector3(0.12f, 0.7f, 0.95f), Vector3.right * 0.1f, OpenBooklet);
            Add("s1_timetable", "Timetable", new Vector3(0.12f, 1.0f, 1.4f), Vector3.right * 0.1f, LightSteps);
            Add("s1_materials", "MaterialBox", new Vector3(0.6f, 0.3f, 0.45f), Vector3.up * 0.2f, RaiseMaterials);
            var ease = room.Point("Tones"); var e = Add("s1_tones", "Tones", new Vector3(0.75f, 1.0f, 0.16f), Quaternion.Euler(0, ease.yaw, 0) * Vector3.forward * 0.12f, SplitTones); e.click.transform.rotation = Quaternion.Euler(0, ease.yaw, 0);
            Add("s1_shapes", "Shapes", new Vector3(0.3f, 0.6f, 1.75f), Vector3.left * 0.2f + Vector3.up * 0.25f, FreeShapes);
            for (int i = 1; i <= 5; i++) room.Part("Step_" + i).gameObject.SetActive(false);
        }

        Thing Add(string id, string point, Vector3 size, Vector3 mark, System.Action<string> open)
        {
            var p = room.Point(point); var t = new Thing { id = id };
            t.click = Clickable.Box(transform, p.pos, Quaternion.identity, size, "Look at " + point);
            t.mark = Marker.At(p.pos + mark, 0.14f);
            t.click.Clicked = () => Look(t, p.pos, open); things.Add(t); return t;
        }

        void Look(Thing t, Vector3 about, System.Action<string> open)
        {
            if (current != null || making) return;
            current = t.id; t.seen = true; if (t.mark != null) Destroy(t.mark.gameObject);
            foreach (var o in things) o.click.gameObject.SetActive(false);
            Show(t.id, about, 0.85f, b => Button(b), t.id);
            open(t.id);
        }

        void Button(string b)
        {
            if (b == "answer") { Answer(); return; }
            Shut(); if (Narrator.I.Line != null && Narrator.I.Line.StartsWith(current)) Narrator.Hush();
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

        void LightSteps(string id)
        {
            StartCoroutine(Steps());
        }
        IEnumerator Steps()
        {
            yield return new WaitForSeconds(1.2f);
            for (int i = 1; i <= 5; i++) { var s = room.Part("Step_" + i).gameObject; if (!s.activeSelf) { s.SetActive(true); Sfx.Play("note" + i, 0.5f); } yield return new WaitForSeconds(1.0f); }
        }

        static readonly string[] Mats = { "Wood", "Wire", "Glass", "Wool", "Fur" };
        void RaiseMaterials(string id)
        {
            var home = new List<Vector3>(); var turn = new List<Quaternion>(); var held = new List<Transform>();
            for (int i = 0; i < Mats.Length; i++)
            {
                var m = room.Part("Mat_" + Mats[i]); home.Add(m.position); turn.Add(m.rotation); held.Add(m);
                var up = room.Point("MaterialBox").pos + new Vector3((i - 2) * 0.17f, 0.34f + 0.04f * (i % 2), -0.05f);
                var c = Clickable.Wrap(m, 0.9f, 0.06f); c.tip = "m_" + Mats[i].ToLower(); c.tipHeight = 0.12f; parts.Add(c); c.enabled = false;
                var h = m.gameObject.AddComponent<Holdable>(); h.rest = up; h.Bind(c);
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
        IEnumerator Dim(float to, float seconds)
        {
            float from = SceneLook.I.dim; for (float k = 0; k < 1; k += Time.deltaTime / seconds) { SceneLook.I.dim = Mathf.Lerp(from, to, Mathf.SmoothStep(0, 1, k)); yield return null; }
            SceneLook.I.dim = to;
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
            Show("s1_shapes_answer", about, 0.85f, Button, "s1_shapes_answer"); StartCoroutine(Kandinsky());
        }
        IEnumerator Kandinsky()
        {
            var colours = new[] { Yellow, Red, Blue };
            for (int i = 0; i < 3; i++) { yield return new WaitForSeconds(0.45f); Paint(room.Part(Shapes[i]), colours[i]); }
        }

        // ---- make one thing ----
        IEnumerator Make()
        {
            making = true; var make = room.Point("Make");
            Narrator.Say("s1_make"); var mark = Marker.At(make.pos + Vector3.up * 0.42f, 0.18f);
            // the card stands to the right of the frame, over the table
            var show = Panel.Open("s1_make", make.pos + new Vector3(0.95f, 0.38f, 0.1f), 0.7f);
            string first = null; int filled = 0; var used = new List<string>(); string clicked = null;
            var clicks = new Dictionary<string, Clickable>(); var home = new Dictionary<string, Vector3>();
            foreach (var n in StudyFrame.Scraps)
            {
                var name = n; var t = room.Part("Scrap_" + n); home[n] = t.position;
                var c = Clickable.Wrap(t, 0.75f, 0.09f); clicks[n] = c;
                c.Hovered = on => Glow(t, on || first == name ? 0.5f : 0); c.Clicked = () => clicked = name;
            }
            while (filled < 6)
            {
                while (clicked == null) yield return null;
                var pick = clicked; clicked = null;
                if (mark != null) Destroy(mark.gameObject);
                if (pick == first) { first = null; Glow(room.Part("Scrap_" + pick), 0); StartCoroutine(Glide(room.Part("Scrap_" + pick), home[pick], room.Part("Scrap_" + pick).rotation, 0.3f)); continue; }
                if (first == null) { first = pick; var t = room.Part("Scrap_" + pick); Glow(t, 0.5f); StartCoroutine(Glide(t, home[pick] + Vector3.up * 0.1f, t.rotation, 0.3f)); continue; }
                var a = first; first = null;
                foreach (var n in new[] { a, pick })
                {
                    Destroy(clicks[n]); var t = room.Part("Scrap_" + n); Destroy(t.GetComponent<Collider>()); Glow(t, 0); used.Add(n);
                    Vector3 p; Quaternion q; StudyFrame.Slot(room.Point("Slot_" + (++filled)), out p, out q); yield return new WaitForSeconds(0.3f); StartCoroutine(Glide(t, p, q, 0.8f, 0.15f));
                }
                yield return new WaitForSeconds(0.8f); Sfx.Play("place", 0.8f);
                Narrator.Say(Pair(a, pick));
            }
            while (Narrator.I.Talking) yield return null;
            show.Close(); Session.Study = string.Join(",", used); Session.Apprentice = true; Session.Save();
            Sfx.Play("rank", 0.8f);
        }

        static string Pair(string a, string b)
        {
            var s = a + b;
            if (s == "RoughSmooth" || s == "SmoothRough") return "s1_pair_rough";
            if (s == "HardSoft" || s == "SoftHard") return "s1_pair_hard";
            if (s == "LightDark" || s == "DarkLight") return "s1_pair_light";
            return "s1_pair_odd";
        }

        // ---- the door ----
        IEnumerator Finish()
        {
            var door = room.Part("Door"); var at = room.Point("Door");
            StartCoroutine(Narrate()); bool go = false;
            Show("s1_done", room.Point("Make").pos + Vector3.up * 0.4f, 0.85f, b => { Shut(); go = true; });
            Sfx.Play("door", 0.8f); StartCoroutine(Glide(door, door.position, door.rotation * Quaternion.Euler(0, 96, 0), 2.2f));
            var mark = Marker.At(at.pos + Vector3.right * 0.15f + Vector3.up * 0.35f, 0.26f);
            var c = Clickable.Box(transform, at.pos, Quaternion.identity, new Vector3(0.3f, 2.2f, 1.3f), "Next stage");
            c.Clicked = Next;
            while (!go) yield return null;
        }
        IEnumerator Narrate() { yield return Narrator.SayAndWait("s1_done"); if (!doorOpen) Narrator.Say("s1_next"); }
        void Next()
        {
            doorOpen = true;
            Show("s1_door", room.Point("Door").pos, 0.9f, b => { Shut(); Narrator.Hush(); if (b == "gallery") { Session.returning = true; Travel.To("Hub", "gallery"); } }, "s1_door");
        }
    }

    /// <summary>Hold the trigger to pick it up; let go and it floats back.</summary>
    public class Holdable : MonoBehaviour
    {
        public Vector3 rest;
        Hand hand; Quaternion grip; float reach; bool live;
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
                if (hand.mouse) grip = Quaternion.Euler(0, 40 * Time.deltaTime, 0) * grip;
            }
            else transform.position = Vector3.Lerp(transform.position, rest, k * 0.6f);
        }
    }
}
