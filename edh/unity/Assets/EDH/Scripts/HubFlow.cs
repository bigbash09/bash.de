using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>The gallery: welcome, comfort check, three-step tutorial, then the globe and pedestals.</summary>
    public class HubFlow : Flow
    {
        // pedestal, the world it opens, whether it can be entered yet
        static readonly string[,] Worlds =
        {
            { "Africa", "adinkra" }, { "MiddleEast", "cuneiform" }, { "Asia", "type" },
            { "WesternEurope", "bauhaus" }, { "EasternEurope", "constructivism" }, { "TheAmericas", "maya" }
        };
        readonly List<Clickable> doors = new List<Clickable>();
        Transform globe;

        protected override IEnumerator Run()
        {
            globe = room.Part("Globe");
            Prepare();
            yield return Rig.I.Ready();
            Sfx.Room("gallery", 0.25f);
            bool back = Session.returning; Session.returning = false;
            if (Session.Study != "") ShowStudy();
            Rig.I.Place(room.Point(back ? "Return" : "Spawn"));
            yield return Fade.I.To(0, 1.2f);
            if (back) { if (Session.Apprentice && Session.Study != "") yield return Narrator.SayAndWait("back"); }
            else
            {
                bool skip = false; yield return Welcome(s => skip = s);
                yield return Comfort();
                if (!skip) yield return Tutorial();
            }
            Open();
            if (!back || !Session.Apprentice) Narrator.Say("choose");
        }

        IEnumerator Welcome(System.Action<bool> done)
        {
            string hit = null;
            var p = Panel.Open("welcome", room.Point("Welcome").pos, 1.25f, id => hit = id);
            yield return new WaitForSeconds(0.6f); Narrator.Say("welcome");
            while (hit == null) yield return null;
            p.Close(); done(hit == "skip");
        }

        IEnumerator Comfort()
        {
            bool ready = false; Panel p = null;
            p = Panel.Open("comfort", Rig.I.InFront(1.5f, 0, 1.45f), 1.05f, id =>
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
                Narrator.I.Refresh(); Mark(p);
            });
            Mark(p); Narrator.Say("comfort");
            while (!ready) yield return null;
            Session.Save(); p.Close();
        }

        static void Mark(Panel p)
        {
            if (p == null) return;
            p.Set("standing", !Session.Seated); p.Set("seated", Session.Seated);
            p.Set("capon", Session.Captions); p.Set("capoff", !Session.Captions);
            p.Set("vol1", Session.Volume < 0.6f); p.Set("vol2", Session.Volume >= 0.6f && Session.Volume < 0.9f); p.Set("vol3", Session.Volume >= 0.9f);
        }

        IEnumerator Tutorial()
        {
            // 1: point and click
            var common = Resources.Load<GameObject>("EDH/Common").transform.Find("TutorialCube").gameObject;
            var cube = Instantiate(common, Rig.I.InFront(1.3f, -0.5f, 1.25f), Quaternion.Euler(15, 30, 0)); cube.name = "Tutorial cube";
            bool done = false; var click = Clickable.Wrap(cube.transform, 1.1f); var turn = cube.AddComponent<Floating>(); turn.spin = 40; turn.bob = 0.02f;
            click.Hovered = turn.Hot; click.Clicked = () => done = true;
            var p = Panel.Open("tut_point", Rig.I.InFront(1.4f, 0.35f, 1.4f), 0.85f); Narrator.Say("tut_point");
            while (!done) yield return null;
            Sfx.Play("chime", 0.6f); Destroy(cube); p.Close(); yield return new WaitForSeconds(0.5f);

            // 2: step somewhere
            done = false; var from = Rig.I.Feet; System.Action landed = () => done = true; Rig.I.Landed += landed;
            p = Panel.Open("tut_move", Rig.I.InFront(1.5f, 0.5f, 1.4f), 0.85f); Narrator.Say("tut_move");
            while (!done && (Rig.VR || (Rig.I.Feet - from).magnitude < 1f)) yield return null;
            Rig.I.Landed -= landed; Sfx.Play("chime", 0.6f); p.Close(); yield return new WaitForSeconds(0.7f);

            // 3: the way back
            done = false; System.Action opened = () => done = true; WristMenu.I.Opened += opened;
            p = Panel.Open("tut_wrist", Rig.I.InFront(1.5f, 0.3f, 1.4f), 0.85f); Narrator.Say("tut_wrist");
            while (!done) yield return null;
            WristMenu.I.Opened -= opened; p.Close(); Sfx.Play("chime", 0.6f);
            while (WristMenu.I.IsOpen) yield return null;
        }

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
                string id = pt.name.Substring(4);
                var c = Clickable.Box(globe, pt.pos, Quaternion.identity, Vector3.one * (id == "bauhaus" ? 0.1f : 0.07f), pt.name); c.tip = "t_" + id; c.tipHeight = 0.13f; Door(c, id);
                Marker.At(pt.pos, id == "bauhaus" ? 0.13f : 0.07f, globe).colour = id == "bauhaus" ? new Color(1f, 0.74f, 0.2f, 0.95f) : new Color(1f, 1f, 1f, 0.45f);
            }
            for (int i = 0; ; i++)
            {
                var l = transform.Find("Letter_" + i.ToString("00")); if (l == null) break;
                var f = l.gameObject.AddComponent<Floating>(); f.spin = 0; f.bob = 0.035f; f.phase = i * 0.55f;
            }
        }

        void Door(Clickable c, string id) { c.Clicked = () => Card(id, c.transform.position); c.enabled = false; doors.Add(c); }

        void Open()
        {
            foreach (var d in doors) d.enabled = true;
            var b = room.Point("Pedestal_WesternEurope"); Marker.At(b.pos + Vector3.up * 2.05f, 0.2f);
        }

        void Card(string id, Vector3 about)
        {
            bool open = id == "bauhaus";
            Show("card_" + id, about, 0.95f, button =>
            {
                Shut(); Narrator.Hush();
                if (button == "enter") Travel.To("Bauhaus1", "weimar");
            }, open ? "card_bauhaus" : "soon");
        }

        void ShowStudy()
        {
            var t = StudyFrame.Display(room.Point("Study"), Session.Study);
            var c = Clickable.Wrap(t, 0.8f); c.tip = "study"; c.tipHeight = 0.5f;
        }
    }
}
