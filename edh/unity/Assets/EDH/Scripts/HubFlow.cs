using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>The gallery: welcome, comfort, five small lessons, the globe and pedestals, and the place where finished work is shown.</summary>
    public class HubFlow : Flow
    {
        static readonly string[,] Worlds =
        {
            { "Africa", "adinkra" }, { "MiddleEast", "cuneiform" }, { "Asia", "type" },
            { "WesternEurope", "bauhaus" }, { "EasternEurope", "constructivism" }, { "TheAmericas", "maya" }
        };
        static bool Ready(string id) { return id == "bauhaus" || id == "adinkra"; }
        readonly List<Clickable> doors = new List<Clickable>();
        readonly List<GameObject> rings = new List<GameObject>();
        Transform globe, study, cloth;
        float nextWave = 5;

        protected override IEnumerator Run()
        {
            globe = room.Part("Globe"); TitleLetter.glow = 0; TitleLetter.wave = -100;
            Prepare();
            yield return Rig.I.Ready();
            Sfx.Room("gallery", 0.25f);
            bool back = Session.returning; Session.returning = false;
            if (Session.StudyPlaced && Session.Study != "") study = OnStand(true);
            if (Session.ClothPlaced && Session.Cloth != "") cloth = OnStand(false);
            Rig.I.Place(room.Point(back ? "Return" : "Spawn"));
            yield return Fade.I.To(0, 1.2f);
            if (!back)
            {
                bool skip = false; yield return Welcome(s => skip = s);
                yield return Comfort();
                if (!skip) yield return Tutorial();
            }
            if (Session.Study != "" && !Session.StudyPlaced) { Narrator.Say("back_bauhaus"); yield return SetDown(true); }
            if (Session.Cloth != "" && !Session.ClothPlaced) { Narrator.Say("back_adinkra"); yield return SetDown(false); }
            if (study != null && cloth != null && !Session.Compared) yield return Compare();
            Open(); while (Narrator.I.Talking) yield return null;
            if (!Session.Compared) Narrator.Say("choose");
        }

        void Update() { if (Time.time > nextWave) { nextWave = Time.time + 6.5f; TitleLetter.wave = Time.time; } }

        // ---- the start ----
        IEnumerator Welcome(System.Action<bool> done)
        {
            string hit = null;
            var p = Panel.Open("welcome", room.Point("Welcome").pos, 1.3f, id => hit = id);
            yield return new WaitForSeconds(0.6f); Narrator.Say("welcome");
            while (hit == null) yield return null;
            p.Close(); done(hit == "skip");
        }

        IEnumerator Comfort()
        {
            bool ready = false; Panel p = null;
            p = Panel.Open("comfort", Rig.I.InFront(1.5f, 0, 1.45f), 1.15f, id =>
            {
                switch (id)
                {
                    case "standing": Session.Seated = false; Rig.I.ApplySeat(); break;
                    case "seated": Session.Seated = true; Rig.I.ApplySeat(); break;
                    case "capon": Session.Captions = true; break;
                    case "capoff": Session.Captions = false; break;
                    case "vol1": Session.Volume = 0.4f; break;
                    case "vol2": Session.Volume = 0.8f; break;
                    case "vol3": Session.Volume = 1f; break;
                    case "ready": ready = true; break;
                }
                Narrator.I.Refresh(); Choice(p);
            });
            Choice(p); Narrator.Say("comfort");
            while (!ready) yield return null;
            Session.Save(); p.Close();
        }

        static void Choice(Panel p)
        {
            if (p == null) return;
            p.Set("standing", !Session.Seated); p.Set("seated", Session.Seated);
            p.Set("capon", Session.Captions); p.Set("capoff", !Session.Captions);
            p.Set("vol1", Session.Volume < 0.6f); p.Set("vol2", Session.Volume >= 0.6f && Session.Volume < 0.9f); p.Set("vol3", Session.Volume >= 0.9f);
        }

        IEnumerator Tutorial()
        {
            // 1: point and click
            var cube = Shared("TutorialCube"); cube.SetPositionAndRotation(Rig.I.InFront(1.3f, -0.5f, 1.25f), Quaternion.Euler(15, 30, 0));
            bool done = false; var click = Clickable.Wrap(cube, 1.1f); var turn = cube.gameObject.AddComponent<Floating>(); turn.spin = 40; turn.bob = 0.02f;
            click.Hovered = turn.Hot; click.Clicked = () => done = true;
            var p = Panel.Open("tut_point", Rig.I.InFront(1.4f, 0.45f, 1.4f), 0.9f); Narrator.Say("tut_point");
            while (!done) yield return null;
            Sfx.Play("chime", 0.6f); Destroy(cube.gameObject); p.Close(); yield return new WaitForSeconds(0.5f);

            // 2: step somewhere
            done = false; var from = Rig.I.Feet; System.Action landed = () => done = true; Rig.I.Landed += landed;
            p = Panel.Open("tut_move", Rig.I.InFront(1.5f, 0.5f, 1.4f), 0.9f); Narrator.Say("tut_move");
            while (!done && (Rig.VR || (Rig.I.Feet - from).magnitude < 1f)) yield return null;
            Rig.I.Landed -= landed; Sfx.Play("chime", 0.6f); p.Close(); yield return new WaitForSeconds(0.7f);

            // 3: pick something up and carry it to a ring
            done = false; cube = Shared("TutorialCube"); cube.SetPositionAndRotation(Rig.I.InFront(1.0f, -0.55f, 1.15f), Rig.I.transform.rotation * Quaternion.Euler(0, 25, 0));
            var hold = Carry.On(cube, 1f, 0.1f); var spot = new Spot("cube", Rig.I.InFront(1.05f, 0.1f, 1.1f), cube.rotation, 0.22f).Ring(0.22f, Vector3.zero);
            hold.spots.Add(spot); hold.Dropped = s => { done = true; return true; };
            p = Panel.Open("tut_grab", Rig.I.InFront(1.5f, 0.75f, 1.45f), 0.9f); Narrator.Say("tut_grab");
            while (!done) yield return null;
            Sfx.Play("chime", 0.6f); p.Close(); yield return new WaitForSeconds(0.9f); Destroy(cube.gameObject);

            // 4: the way back
            done = false; System.Action opened = () => done = true; WristMenu.I.Opened += opened;
            p = Panel.Open("tut_wrist", Rig.I.InFront(1.5f, 0.3f, 1.4f), 0.9f); Narrator.Say("tut_wrist");
            while (!done) yield return null;
            WristMenu.I.Opened -= opened; p.Close(); Sfx.Play("chime", 0.6f);
            while (WristMenu.I.IsOpen) yield return null;

            // 5: the passport
            if (!Passport.Open) Passport.Show(); Narrator.Say("passport");
            while (Passport.Open) yield return null;
        }

        // ---- the gallery itself ----
        void Prepare()
        {
            for (int i = 0; i < Worlds.GetLength(0); i++)
            {
                string id = Worlds[i, 1]; var art = room.Part("Artifact_" + Worlds[i, 0]);
                var f = art.gameObject.AddComponent<Floating>(); f.rise = 0.16f; f.phase = i;
                var c = Clickable.Wrap(art, 1.1f, 0.18f); c.tip = "t_" + id; c.tipHeight = 0.36f; c.Hovered = f.Hot; Door(c, id);
            }
            var g = Clickable.Wrap(globe); globe.GetComponent<SphereCollider>().center = Vector3.zero; globe.GetComponent<SphereCollider>().radius = 0.4f;
            g.tip = "globe"; g.tipHeight = 0.62f; globe.gameObject.AddComponent<Globe>();
            foreach (var pt in room.points)
            {
                if (!pt.name.StartsWith("Pin_")) continue;
                string id = pt.name.Substring(4); bool open = Ready(id); var out_ = (pt.pos - globe.position).normalized; var pos = open ? globe.position + out_ * Mathf.Max((pt.pos - globe.position).magnitude, 0.46f) : pt.pos;
                var c = Clickable.Box(globe, pos, Quaternion.identity, Vector3.one * (open ? 0.1f : 0.07f), pt.name); c.tip = "t_" + id; c.tipHeight = 0.13f; Door(c, id);
                Marker.At(pos, open ? 0.13f : 0.07f, globe).colour = open ? new Color(1f, 0.74f, 0.2f, 0.95f) : new Color(1f, 1f, 1f, 0.45f);
            }
            for (int i = 0; ; i++) { var l = transform.Find("Letter_" + i.ToString("00")); if (l == null) break; l.gameObject.AddComponent<TitleLetter>().index = i; }
        }

        void Door(Clickable c, string id) { c.Clicked = () => Card(id, c.transform.position); c.enabled = false; doors.Add(c); }

        void Open()
        {
            foreach (var d in doors) d.enabled = true;
            if (Session.Study == "") rings.Add(Marker.At(room.Point("Pedestal_WesternEurope").pos + Vector3.up * 2.05f, 0.2f).gameObject);
            if (Session.Cloth == "") rings.Add(Marker.At(room.Point("Pedestal_Africa").pos + Vector3.up * 2.05f, 0.2f).gameObject);
        }

        void Card(string id, Vector3 about)
        {
            bool open = Ready(id);
            Show("card_" + id, about, 1.0f, button =>
            {
                Shut(); Narrator.Hush(); if (button != "enter") return;
                if (id == "bauhaus") Travel.To("Bauhaus1", "weimar"); else Travel.To("Kumasi", "kumasi");
            }, open ? "card_" + id : "soon");
        }

        // ---- the visitor's own work ----
        static readonly Vector3 FrameUp = Vector3.up * StudyFrame.Height;
        void Rest(bool isStudy, out Vector3 pos, out Quaternion rot)
        {
            var at = room.Point(isStudy ? "Study" : "Cloth");
            if (isStudy) { pos = at.pos + FrameUp; rot = Quaternion.Euler(0, at.yaw - 90f, 0); }
            else { rot = Hung(at.yaw); pos = at.pos + Vector3.up * 1.14f; }
        }
        /// <summary>How a cloth hangs when its printed side should look towards a direction.</summary>
        public static Quaternion Hung(float yaw) { return Quaternion.Euler(0, yaw + 180f, 0) * Quaternion.Euler(-90, 0, 0); }

        void Stand(bool isStudy) { var at = room.Point(isStudy ? "Study" : "Cloth"); var s = Shared(isStudy ? "StudyStand" : "ClothStand", transform); s.SetPositionAndRotation(at.pos, Quaternion.Euler(0, at.yaw - 90f, 0)); }
        static Transform Build(bool isStudy) { return isStudy ? StudyFrame.Build(Session.Study) : ClothData.Read(Session.Cloth).Build(); }

        Transform OnStand(bool isStudy)
        {
            Stand(isStudy); var t = Build(isStudy); Vector3 p; Quaternion r; Rest(isStudy, out p, out r); t.SetPositionAndRotation(p, r); Name(t, isStudy); return t;
        }
        void Name(Transform t, bool isStudy) { var c = Clickable.Wrap(t, 0.7f); c.tip = isStudy ? "study" : "cloth"; c.tipHeight = 0.5f; }

        IEnumerator SetDown(bool isStudy)
        {
            Stand(isStudy); var t = Build(isStudy); Vector3 p; Quaternion r; Rest(isStudy, out p, out r);
            var start = Rig.I.InFront(1.0f, 0.15f, 1.3f); var face = Ui.Facing(start).eulerAngles.y + 180f; t.SetPositionAndRotation(start, isStudy ? Quaternion.Euler(0, face - 90f, 0) : Hung(face)); t.localScale = Vector3.one * 0.6f;
            bool done = false; var c = Carry.On(t, 0.7f); c.near = 0.5f; var spot = new Spot(isStudy ? "study" : "cloth", p, r, 0.5f).Ring(0.34f, Vector3.zero); c.spots.Add(spot); c.Dropped = s => { done = true; return true; };
            yield return Until(() => done, () => p);
            for (float k = 0; k < 1; k += Time.deltaTime / 0.5f) { t.localScale = Vector3.one * Mathf.Lerp(0.6f, 1, Mathf.SmoothStep(0, 1, k)); yield return null; } t.localScale = Vector3.one;
            Sfx.Play("place", 0.8f); if (isStudy) { Session.StudyPlaced = true; study = t; } else { Session.ClothPlaced = true; cloth = t; } Session.Save();
            yield return Cheer(); yield return Narrator.SayAndWait("placed"); Name(t, isStudy);
        }

        /// <summary>The whole title lights up and pops.</summary>
        IEnumerator Cheer()
        {
            Sfx.Play("rank", 0.7f); StartCoroutine(Shine());
            for (int i = 0; i < 3; i++) { TitleLetter.wave = Time.time; nextWave = Time.time + 6.5f; yield return new WaitForSeconds(0.9f); }
        }
        IEnumerator Shine() { for (float k = 0; k < 1; k += Time.deltaTime / 4.5f) { TitleLetter.glow = 0.9f * Mathf.Sin(k * Mathf.PI); yield return null; } TitleLetter.glow = 0; }

        // ---- two worlds side by side ----
        IEnumerator Compare()
        {
            var at = room.Point("Compare").pos; var table = Shared("CompareTable", transform); table.position = at; const float top = 0.86f;
            Rig.I.StartCoroutine(Rise(table)); yield return Fade.I.To(1, 0.25f); Rig.I.Place(at + new Vector3(1.25f, 0, 0), -90f); yield return Fade.I.To(0, 0.35f);
            foreach (var t in new[] { study, cloth }) { var k = t.GetComponent<Clickable>(); if (k != null) { Tip.Hide(k); Destroy(k); } Destroy(t.GetComponent<SphereCollider>()); }
            var a = at + new Vector3(0.02f, top + 0.27f, 0.47f); var b = at + new Vector3(0.02f, top + 0.29f, -0.45f); var ra = Quaternion.identity; var rb = Hung(90f) * Quaternion.Euler(8, 0, 0);
            StartCoroutine(Glide(study, a, ra, 1.6f, 0.4f)); StartCoroutine(Glide(cloth, b, rb, 1.6f, 0.4f));
            for (float k = 0; k < 1; k += Time.deltaTime / 1.6f) { cloth.localScale = Vector3.one * Mathf.Lerp(1, 0.62f, k); yield return null; }
            Sign("w_study", a + new Vector3(0.12f, -0.33f, 0), 0.34f, -90f); Sign("w_cloth", b + new Vector3(0.12f, -0.35f, 0), 0.24f, -90f);
            var card_ = Panel.Open("both", at + new Vector3(-0.1f, 2.02f, 0), 0.8f); Narrator.Say("both");
            bool s1 = false, s2 = false; var ca = Carry.On(study, 0.6f); var cb = Carry.On(cloth, 0.6f); ca.clickToPlace = cb.clickToPlace = true; ca.near = cb.near = 0.42f; ca.Taken = () => s1 = true; cb.Taken = () => s2 = true;
            yield return Until(() => s1 && s2 && !ca.Held && !cb.Held && !Narrator.I.Talking, () => s1 ? b : a);
            yield return new WaitForSeconds(0.6f); ca.Finish(); cb.Finish(); card_.Close();
            yield return Narrator.SayAndWait("th_intro");
            var names = new[] { "th_contrast", "th_hand", "th_meaning" }; var colours = new[] { new Color(1f, 0.82f, 0.34f), new Color(0.36f, 0.76f, 0.49f), new Color(1f, 0.44f, 0.37f) };
            for (int i = 0; i < 3; i++)
            {
                float y = top + 0.62f + 0.19f * i; var from = new Vector3(at.x + 0.12f, y, at.z + 0.55f); var to = new Vector3(at.x + 0.12f, y, at.z - 0.55f);
                var th = Thread.Pull(colours[i], null, from, to); yield return Until(() => th.Done, () => from);
                Sign(names[i], Vector3.Lerp(from, to, 0.5f) + new Vector3(0.02f, 0, 0), 0.22f, -90f); yield return Narrator.SayAndWait(names[i]);
            }
            Session.Compared = true; Session.Save(); StartCoroutine(Cheer()); yield return Narrator.SayAndWait("both_end");
            bool shut = false; var end = Panel.Open("end", Rig.I.InFront(1.15f, 0.55f, 1.45f), 0.95f, id => { shut = true; if (id == "new") WristMenu.I.Restart(); }); Narrator.Say("end");
            while (!shut) yield return null; end.Close();
        }
        static IEnumerator Rise(Transform t) { var p = t.position; for (float k = 0; k < 1; k += Time.deltaTime / 0.9f) { t.position = p + Vector3.down * 0.9f * (1 - Mathf.SmoothStep(0, 1, k)); yield return null; } t.position = p; }
    }
}
