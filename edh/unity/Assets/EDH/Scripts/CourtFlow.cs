using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>Adinkra, first half: Kumasi, 1817. Meet six signs with your hands, follow one shape to its saying, read the messages, and choose cloth for two families.</summary>
    public class CourtFlow : Flow
    {
        class Station { public string id, point; public System.Action begin; public bool told, done; public Marker ring; public Clickable click; }
        readonly List<Station> stations = new List<Station>();
        static readonly string[] Tokens = { "akofena", "sankofa", "adinkrahene", "dwennimmen" };

        protected override IEnumerator Run()
        {
            Prepare();
            yield return Rig.I.Ready();
            Sfx.Room("court", 0.4f);
            Rig.I.Place(room.Point("Spawn"));
            yield return Fade.I.To(0, 1.4f); Sfx.Play("drum", 0.45f);
            yield return Narrator.SayAndWait("a_open"); yield return Narrator.SayAndWait("a_look");
            yield return Look(); yield return Follow(); yield return Read(); yield return Day(); yield return Leave();
        }

        void Prepare()
        {
            for (int i = 1; i <= 3; i++) { var u = room.Part("Umbrella_" + i).gameObject.AddComponent<Turning>(); u.speed = i == 2 ? -11 : 9; u.phase = i * 2; }
            foreach (var n in new[] { "Hang_White", "Hang_Russet" }) room.Part(n).gameObject.SetActive(false);
            Add("a_akofena", "Akofena", Swords); Add("a_sankofa", "Sankofa", Bird); Add("a_rings", "Rings", Rings); Add("a_ram", "Ram", Ram); Add("a_gye", "Gye", () => StartCoroutine(Listen("a_gye", "Sacred_gye"))); Add("a_nyame", "Nyame", () => StartCoroutine(Listen("a_nyame", "Sacred_nyame")));
            // the second sword starts flat on the plinth, in front of the first
            var s = room.Part("Sword_2"); crossed = s.position; crossedTurn = s.rotation; var p = room.Point("Akofena").pos; s.SetPositionAndRotation(p + new Vector3(0.15f, 0.035f, -0.24f), Quaternion.LookRotation(Vector3.right, Vector3.forward));
            ram = room.Part("Ram"); ramTurn = ram.rotation; ram.rotation = Quaternion.Euler(0, 155, 0) * ramTurn;
        }
        void Add(string id, string point, System.Action begin) { stations.Add(new Station { id = id, point = point, begin = begin }); }

        // ---- six signs ----
        Station now;
        IEnumerator Look()
        {
            foreach (var s in stations)
            {
                var st = s; var p = room.Point(s.point).pos; s.ring = Marker.At(p + Vector3.up * 0.85f, 0.2f);
                s.click = Clickable.Box(transform, p + Vector3.up * 0.3f, Quaternion.identity, new Vector3(0.5f, 0.8f, 0.5f), "Look at " + s.point); s.click.Clicked = () => Tell(st);
            }
            float last = Time.time;
            while (!stations.TrueForAll(s => s.done) || card != null || Narrator.I.Talking)
            {
                if (!Narrator.I.Talking && card == null) { var s = stations[0]; foreach (var o in stations) if (Near(o) < Near(s)) s = o; if (!s.told && Near(s) < 1.6f) Tell(s); }
                if (Narrator.I.Talking || Hand.lastUsed > last || WristMenu.I.IsOpen) last = Time.time;
                if (Time.time - last > 25) { last = Time.time + 20; Narrator.Say("nudge"); }
                // a card that has been heard closes by itself when the visitor walks on
                if (card != null && now != null && now.done && !Narrator.I.Talking && Near(now) > 2.4f) Shut();
                yield return null;
            }
            foreach (var s in stations) if (s.click != null) Destroy(s.click.gameObject);
        }
        float Near(Station s) { var d = room.Point(s.point).pos - Rig.I.Head.position; d.y = 0; return d.magnitude; }

        void Tell(Station s)
        {
            if (s.told) { if (s.done) Show(s.id, room.Point(s.point).pos + Vector3.up * 0.3f, 0.8f, b => Shut(), s.id.StartsWith("a_gye") || s.id.StartsWith("a_nyame") ? s.id : s.id + "2"); return; }
            s.told = true; now = s; Shut(); if (s.ring != null) Destroy(s.ring.gameObject); s.click.gameObject.SetActive(false); Narrator.Say(s.id); s.begin();
        }
        void Finish(string id, string line)
        {
            var s = stations.Find(x => x.id == id); s.done = true; now = s; Sfx.Play("chime", 0.5f); s.click.gameObject.SetActive(true);
            Show(id, room.Point(s.point).pos + Vector3.up * 0.3f, 0.8f, b => { Shut(); Narrator.Hush(); }, line);
        }

        Vector3 crossed; Quaternion crossedTurn; Transform ram; Quaternion ramTurn;
        void Swords()
        {
            var c = Carry.On(room.Part("Sword_2"), 0.8f, 0.12f, "akofena"); var spot = new Spot("cross", crossed, crossedTurn, 0.28f).Ring(0.16f, Vector3.up * 0.28f); c.spots.Add(spot);
            c.Dropped = s => { StartCoroutine(After(0.2f, () => { Sfx.Play("clink", 0.8f); Finish("a_akofena", "a_akofena2"); })); return true; };
        }
        void Bird()
        {
            var head = room.Part("Bird_Head"); var c = Clickable.Wrap(head, 1.1f, 0.1f); c.tip = "sankofa"; c.tipHeight = 0.2f; c.Hovered = on => Glow(head, on ? 0.5f : 0); var ring = Marker.At(head.position + Vector3.up * 0.24f, 0.1f);
            c.Clicked = () => { Destroy(ring.gameObject); Glow(head, 0); Destroy(c); Destroy(head.GetComponent<Collider>()); Sfx.Play("rise", 0.5f); StartCoroutine(Glide(head, head.position, Quaternion.Euler(0, 180, 0) * head.rotation, 1.3f)); StartCoroutine(After(1.35f, () => Finish("a_sankofa", "a_sankofa2"))); };
        }
        void Rings()
        {
            int hit = 0;
            for (int i = 1; i <= 3; i++)
            {
                int n = i; var r = room.Part("Ring_" + i); var g = r.gameObject.AddComponent<MeshCollider>(); g.sharedMesh = r.GetComponent<MeshFilter>().sharedMesh; var c = r.gameObject.AddComponent<Clickable>(); c.Hovered = on => Glow(r, on ? 0.5f : 0);
                c.Clicked = () => { Destroy(c); Destroy(g); Glow(r, 0.35f); Sfx.Play("note" + (2 * n - 1), 0.8f); StartCoroutine(Pulse(r)); if (++hit == 3) StartCoroutine(After(0.7f, () => { for (int k = 1; k <= 3; k++) Glow(room.Part("Ring_" + k), 0); Finish("a_rings", "a_rings2"); })); };
            }
        }
        static IEnumerator Pulse(Transform t) { var p = t.position; for (float k = 0; k < 1; k += Time.deltaTime / 0.6f) { t.localScale = Vector3.one * (1 + 0.14f * Mathf.Sin(k * Mathf.PI)); yield return null; } t.localScale = Vector3.one; }
        void Ram()
        {
            var c = Clickable.Wrap(ram, 0.9f, 0.2f); c.tip = "dwennimmen"; c.tipHeight = 0.42f; c.Hovered = on => Glow(ram, on ? 0.4f : 0); Hand h = null; float last = 0, down = 0; bool quick = false;
            c.Pressed = x => { h = x; last = Yaw(x); down = Time.time; }; c.Released = x => { h = null; if (Time.time - down < 0.28f) quick = true; };
            StartCoroutine(TurnRam(c, () => h, () => quick, () => { float y = Yaw(h), d = Mathf.DeltaAngle(last, y); last = y; return d; }));
        }
        static float Yaw(Hand h) { return Mathf.Atan2(h.Direction.x, h.Direction.z) * Mathf.Rad2Deg; }
        IEnumerator TurnRam(Clickable c, System.Func<Hand> hand, System.Func<bool> quick, System.Func<float> moved)
        {
            while (!quick() && Quaternion.Angle(ram.rotation, ramTurn) > 14f) { var h = hand(); if (h != null) { float d = moved(); ram.Rotate(0, -d * 5f, 0, Space.World); if (Mathf.Abs(d) > 0.4f) h.Buzz(0.25f, 0.012f); } yield return null; }
            Glow(ram, 0); Tip.Hide(c); Destroy(c); Destroy(ram.GetComponent<Collider>()); Sfx.Play("place", 0.6f); yield return Glide(ram, ram.position, ramTurn, quick() ? 1.2f : 0.3f); Finish("a_ram", "a_ram2");
        }
        IEnumerator Listen(string id, string part)
        {
            // sacred signs: nothing to press, nothing to win
            var t = room.Part(part); var s = stations.Find(x => x.id == id); Show(id, room.Point(s.point).pos + Vector3.up * 0.3f, 0.8f, b => { Shut(); });
            for (float k = 0; k < 1; k += Time.deltaTime / 1.2f) { Glow(t, 0.3f * k); yield return null; }
            while (Narrator.I.Line == id) yield return null;
            for (float k = 1; k > 0; k -= Time.deltaTime / 1.2f) { Glow(t, 0.3f * k); yield return null; }
            Glow(t, 0); s.done = true; s.click.gameObject.SetActive(true);
        }
        static IEnumerator After(float s, System.Action a) { yield return new WaitForSeconds(s); a(); }

        // ---- one shape, one idea, one saying ----
        IEnumerator Follow()
        {
            var a = ram.position + Vector3.up * 0.46f; var b = new Vector3(8.25f, 1.86f, 7.75f); var c = new Vector3(7.15f, 1.98f, 7.95f);
            Narrator.Say("a_thread"); var s1 = Sign("horns", a + Vector3.up * 0.17f, 0.42f); Transform s2 = null, s3 = null;
            var th = Thread.Pull(new Color(1f, 0.82f, 0.34f), leg => { if (leg == 1) s2 = Sign("idea", b + Vector3.up * 0.17f, 0.55f); else s3 = Sign("saying", c + Vector3.up * 0.2f, 0.72f); }, a, b, c);
            yield return Until(() => th.Done, () => a);
            yield return Narrator.SayAndWait("a_thread2"); yield return new WaitForSeconds(1.2f);
            foreach (var t in new[] { s1, s2, s3, th.transform }) if (t != null) Destroy(t.gameObject);
        }

        // ---- four messages ----
        IEnumerator Read()
        {
            var places = new List<Spot>(); int right = 0; string last = null; var held = new Dictionary<string, Carry>(); Tries tries = null;
            for (int i = 0; i < 4; i++)
            {
                var p = room.Point("Place_" + Tokens[i]).pos; Sign("m" + (i + 1), p + new Vector3(0, 0.62f, 0.05f), 0.78f, 0);
                places.Add(new Spot(Tokens[i], p + Vector3.up * 0.01f, Quaternion.identity, 0.3f).Ring(0.2f, Vector3.up * 0.12f).Clicks());
            }
            tries = new Tries("a_read_hint", () => { Narrator.Say("a_read_show"); var spot = places.Find(x => x.id == last); right++; held[last].Send(spot); });
            foreach (var n in Tokens)
            {
                var name = n; var c = Carry.On(room.Part("Token_" + n), 0.95f, 0.12f, n); held[n] = c; c.spots = places; c.clickToPlace = false; c.near = 0.25f;
                c.Dropped = s => { last = name; if (s.id == name) { right++; tries.Clear(); Sfx.Play("place", 0.8f); Sfx.Play("chime", 0.4f); return true; } tries.Miss(); return false; };
            }
            Narrator.Say("a_read"); yield return Until(() => right == 4, () => room.Point("Tokens").pos + Vector3.up * 0.3f);
            while (Narrator.I.Talking) yield return null;
            Session.Reach("a1"); yield return Narrator.SayAndWait("a_read_done");
        }

        // ---- two families ----
        IEnumerator Day()
        {
            var f = room.Point("Funeral").pos; var j = room.Point("Joy").pos; int hung = 0; string last = null; var held = new Dictionary<string, Carry>();
            Sign("funeral", f + new Vector3(0.45f, 0.42f, 0), 0.46f, -90f); Sign("joy", j + new Vector3(0.45f, 0.42f, 0), 0.6f, -90f);
            var places = new List<Spot> { new Spot("Russet", f + Vector3.right * 0.12f, Quaternion.identity, 0.45f).Ring(0.3f, Vector3.right * 0.1f).Clicks(), new Spot("White", j + Vector3.right * 0.12f, Quaternion.identity, 0.45f).Ring(0.3f, Vector3.right * 0.1f).Clicks() };
            System.Action<string> open = n => { hung++; StartCoroutine(Unfold(n)); };
            var tries = new Tries("a_day_hint", () => { Narrator.Say("a_day_hint"); held[last].Send(places.Find(x => x.id == last)); open(last); });
            foreach (var n in new[] { "White", "Russet" })
            {
                var name = n; var c = Carry.On(room.Part("Cloth_" + n), 0.8f, 0.16f, "c_" + n.ToLower()); held[n] = c; c.spots = places; c.clickToPlace = false; c.near = 0.35f; c.grain = 0.15f;
                c.Dropped = s => { last = name; if (s.id == name) { open(name); tries.Clear(); return true; } tries.Miss(); return false; };
            }
            Narrator.Say("a_day"); yield return Until(() => hung == 2, () => room.Point("Cloths").pos + Vector3.up * 0.35f);
            yield return new WaitForSeconds(1.2f); while (Narrator.I.Talking) yield return null;
            Session.Reach("a2"); yield return Narrator.SayAndWait("a_day_done");
        }
        IEnumerator Unfold(string n)
        {
            yield return new WaitForSeconds(0.75f); Sfx.Play("cloth", 0.8f); room.Part("Cloth_" + n).gameObject.SetActive(false); var t = room.Part("Hang_" + n); t.gameObject.SetActive(true);
            for (float k = 0; k < 1; k += Time.deltaTime / 0.8f) { float e = Mathf.SmoothStep(0, 1, k); t.localScale = new Vector3(1, Mathf.Lerp(0.04f, 1, e), 1); yield return null; } t.localScale = Vector3.one; Sfx.Play("chime", 0.45f);
        }

        IEnumerator Leave()
        {
            Marker again = null; Clickable click = null; var at = room.Point("Travel").pos; System.Action ask = null;
            ask = () =>
            {
                if (again != null) Destroy(again.gameObject); if (click != null) click.enabled = false;
                Show("a_travel", Rig.I.InFront(1.2f, 0, 1.4f), 0.95f, b =>
                {
                    Shut(); if (b == "go") { Travel.To("Printing", "village"); return; }
                    again = Marker.At(at, 0.3f); if (click == null) { click = Clickable.Box(transform, at, Quaternion.identity, Vector3.one * 0.4f, "Travel"); click.Clicked = () => ask(); } click.enabled = true;
                }, "a_travel");
            };
            ask(); yield break;
        }
    }
}
