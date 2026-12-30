// A visitor made of code: it points, clicks, carries, dips and prints its way through every room, once well and once badly.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEngine; using UnityEngine.XR; using EDH;
static class Play
{
    static bool vr = true; static Pad R => InputDevices.pads[XRNode.RightHand]; static Pad H => InputDevices.pads[XRNode.CenterEye]; static RoomInfo room => RoomInfo.I; static string said = ""; static float began; static HashSet<string> heard = new HashSet<string>(); static int fails; static Vector3 handAt = new Vector3(0.2f, 1.25f, 0.25f);
    static void Note(string s) => Console.WriteLine($"   {Time.time - began,6:0.0}s  {s}");
    static void Bad(string s) { fails++; Console.WriteLine($"   {Time.time - began,6:0.0}s  FAIL {s}"); }
    static void F(int n = 1) { for (int i = 0; i < n; i++) { World.Frame(); var l = Narrator.I != null ? Narrator.I.Line : null; if (l != null && l != said) { Note("\"" + l + "\""); heard.Add(l); } said = l; Check(); } }
    static void Check() { if (Rig.I == null) return; if (Rig.I.Blind) return; var h = Rig.I.Head.position; if (float.IsNaN(h.x)) World.Problem("the head is lost"); }
    static void Secs(float s) => F((int)(s / Time.deltaTime));
    static bool Wait(Func<bool> c, float max, string what) { for (float t = 0; t < max; t += Time.deltaTime) { if (c()) return true; F(); } Bad("waited " + max + "s for " + what); return false; }
    static Hand hand => vr ? Rig.I.right : Rig.I.mouse; static Vector3 HandWorld => vr ? Rig.I.transform.Find("Space").TransformPoint(R.pos) : Rig.I.Head.position;
    static void Trigger(bool on) { if (vr) R.trigger = on; else Input.trigger = on; }
    static void Aim(Vector3 w)
    {
        if (!vr) { World.pointer = new Ray(Rig.I.Head.position, w - Rig.I.Head.position); return; }
        R.pos = handAt; var sp = Rig.I.transform.Find("Space"); R.rot = Quaternion.Inverse(sp.rotation) * Quaternion.LookRotation(w - HandWorld);
    }
    static GameObject Find(string n) => World.objects.LastOrDefault(g => g.name == n && g.activeInHierarchy);
    static Vector3 Mid(GameObject g) { var c = g.GetComponent<Collider>(); return c != null ? c.bounds.center : g.transform.position; }
    static bool Over(GameObject g, string what)
    {
        for (int i = 0; i < 14; i++) { var c = Mid(g); var up = i == 0 ? Vector3.zero : new Vector3(MathF.Sin(i * 2.4f), MathF.Cos(i * 2.4f), 0) * (0.012f * i); Aim(c + Rig.I.Head.rotation * up * 0.6f); F(2); if (hand.Hover != null && hand.Hover.gameObject == g) return true; }
        var got = hand.AimedAt; Bad("cannot point at " + what + ", something is in the way: " + (got != null ? got.gameObject.name : "nothing hit") + $" (it is at {Mid(g)}, visitor at {Rig.I.Head.position})"); return false;
    }
    static bool Click(GameObject g, string what) { if (g == null) { Bad("not there: " + what); return false; } bool ok = Over(g, what); Trigger(true); F(3); Trigger(false); F(3); return ok; }
    static bool Button(string panel, string id) { if (!Wait(() => Find("Panel " + panel) != null, 60, "panel " + panel)) return false; F(8); var p = Find("Panel " + panel).transform.Find(id); if (p == null) { Bad("no button " + id); return false; } Face(p.position); return Click(p.gameObject, panel + " > " + id); }
    static void Face(Vector3 w) { var d = w - Rig.I.Head.position; float y = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; var h = Rig.I.Head.position; Rig.I.transform.RotateAround(h, Vector3.up, Mathf.DeltaAngle(Rig.I.Head.eulerAngles.y, y)); F(1); }
    /// stand as close to a place as the room allows, on the side given, and look at it
    static void Go(Vector3 w, float far = 1f, float side = 999)
    {
        Vector3 best = Rig.I.Feet; float cost = 1e9f; for (float r = 0.3f; r < 3.4f; r += 0.1f) for (int a = 0; a < 360; a += 10) { var p = new Vector3(w.x + r * Mathf.Sin(a * Mathf.Deg2Rad), 0, w.z + r * Mathf.Cos(a * Mathf.Deg2Rad)); if (!room.CanStand(p)) continue; float c = Mathf.Abs(r - far) * 3 + (p - Rig.I.Feet).magnitude * 0.15f + (side > 900 ? 0 : Mathf.Abs(Mathf.DeltaAngle(side, a)) * 0.03f); if (c < cost) { cost = c; best = p; } }
        if (cost > 1e8f) Bad("nowhere to stand near " + w); var d = w - best; Rig.I.Place(best, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg); F(2);
    }
    static bool Carry(GameObject g, Vector3 to, string what)
    {
        if (g == null) { Bad("not there: " + what); return false; } bool ok = Over(g, what); Trigger(true); F(14); var c = g.GetComponent<EDH.Carry>(); if (c == null || !c.Held) { Trigger(false); F(2); Bad(what + " was not picked up"); return false; }
        for (int i = 0; i < 40; i++) { Aim(to); F(); } Trigger(false); F(3); return ok;
    }
    static GameObject Part(string n) { var t = room.transform.Find(n); return t == null ? Find(n) : t.gameObject; } static Vector3 P(string n) => room.Point(n).pos;

    static string Load(string scene, float yaw = 0)
    {
        World.Clear(); heard.Clear(); World.nextScene = null; Console.WriteLine("-- " + scene + (vr ? "" : " (mouse)")); began = Time.time; World.lamp = new Vector4(); SceneLook.I = null; RoomInfo.I = null;
        var r = World.LoadRoom(scene, false); r.AddComponent<SceneLook>(); r.AddComponent(scene == "Hub" ? typeof(HubFlow) : scene == "Bauhaus1" ? typeof(BauhausFlow) : scene == "Kumasi" ? typeof(CourtFlow) : typeof(VillageFlow));
        var rig = new GameObject("Visitor"); var cam = new GameObject("Head"); cam.transform.SetParent(rig.transform, false); cam.transform.localPosition = new Vector3(0, 1.62f, 0); cam.AddComponent<Camera>(); H.pos = new Vector3(0, 1.62f, 0); H.rot = Quaternion.identity; Trigger(false); R.pos = handAt;
        // Rig needs its camera before it wakes, as it has in the scene file
        rig.SetActive(false); Pending.cam = cam.GetComponent<Camera>(); rig.SetActive(true); rig.AddComponent<Rig>(); Wait(() => Rig.I != null && !Rig.I.Blind, 20, "the room to appear"); return scene;
    }
    static void Quiet(float max = 60) => Wait(() => !Narrator.I.Talking, max, "the voice to finish");

    // ---- rooms ----
    static void Gallery(bool tutorial)
    {
        Load("Hub"); Quiet(40); Button("welcome", "begin"); Button("comfort", "seated"); Button("comfort", "standing"); Button("comfort", "ready");
        if (vr) { Wait(() => Find("Tutorial") != null || Find("TutorialCube") != null, 5, "the cube"); Click(Find("TutorialCube"), "tutorial cube"); Wait(() => Find("Panel tut_move") != null, 6, "step lesson"); InputDevices.pads[XRNode.RightHand].stick = new Vector2(0, 1); R.rot = Quaternion.Euler(10, 0, 0); F(6); R.stick = new Vector2(); F(20); }
        else { Click(Find("TutorialCube"), "tutorial cube"); Wait(() => Find("Panel tut_move") != null, 6, "step lesson"); Rig.I.transform.position += Rig.I.transform.forward * 1.2f; F(5); }
        Wait(() => Find("Panel tut_grab") != null, 8, "pick-up lesson"); F(20); var ring = World.objects.LastOrDefault(g => g.name == "Marker" && g.activeInHierarchy && g.transform.parent == null); Carry(Find("TutorialCube"), ring.transform.position, "tutorial cube");
        Wait(() => Find("Panel tut_wrist") != null, 8, "wrist lesson"); F(10); WristMenu.I.Toggle(); F(10); Button("menu", "resume"); Button("passport", "close"); Quiet(); Secs(2);
    }
    static void Doors(string pedestal, string card) { Go(P("Pedestal_" + pedestal), 1.1f); Click(Part("Artifact_" + pedestal), pedestal); Button("card_" + card, "enter"); Wait(() => World.nextScene != null, 12, "the journey"); Note("on to " + World.nextScene); }

    static void Bauhaus(bool badly)
    {
        Load("Bauhaus1"); Quiet(40);
        Go(P("Programme"), 1.1f); Click(Find("Look at Programme"), "programme"); Quiet(); Button("s1_programme", "close"); Go(P("Timetable"), 1.1f); Click(Find("Look at Timetable"), "timetable"); Secs(1); var tag = Find("NameTag"); if (badly) Click(tag, "name tag"); else Carry(tag, Part("Step_1") != null ? Part("Step_1").transform.position : new Vector3(0.03f, 1.0f, 4.7f), "name tag"); Button("s1_path", "close");
        Go(P("MaterialBox"), 1.0f); Click(Find("Look at MaterialBox"), "materials"); Secs(2); Over(Part("Mat_Wool"), "wool"); Trigger(true); F(30); Trigger(false); Note("buzzes so far " + R.buzz); Button("s1_materials", "close"); Go(P("Tones"), 1.2f); Click(Find("Look at Tones"), "tones"); Secs(3); Button("s1_tones", "close"); Go(P("Shapes"), 1.4f); Click(Find("Look at Shapes"), "shapes"); Secs(1); Click(Part("Shape_Circle"), "circle"); Button("s1_shapes", "answer"); Secs(2); Button("s1_shapes_answer", "close");
        Wait(() => heard.Contains("s1_lamp"), 20, "the lamp lesson"); Go(P("Cast"), 1.1f, 180); Secs(1); var lamp = Part("HandLamp");
        if (badly) { Click(lamp, "lamp"); Secs(2); if (World.lamp.w < 1) Bad("the lamp gives no light"); } else { Over(lamp, "lamp"); Trigger(true); F(10); for (float a = 0; a < 200; a += 1.5f) { var c = P("Cast"); Aim(c + new Vector3(0.45f * Mathf.Sin(a * 0.05f), 0.25f * Mathf.Sin(a * 0.09f), 0)); if (vr) { var w = c + Quaternion.Euler(0, 180 + 80 * Mathf.Sin(a * 0.03f), 0) * new Vector3(0, 0.1f, 0.62f); R.pos = Rig.I.transform.Find("Space").InverseTransformPoint(w); R.rot = Quaternion.Inverse(Rig.I.transform.rotation) * Quaternion.LookRotation(c - w); } F(1); } if (World.lamp.w < 1) Bad("the lamp gives no light"); Trigger(false); }
        Wait(() => heard.Contains("s1_find"), 45, "the pairs"); if (World.lamp.w > 0) Bad("the lamp stayed on"); Go(P("Pairs"), 0.9f); if (badly) { Click(Part("Pair_1"), "pair 1"); Quiet(); Click(Part("Pair_3"), "pair 3"); Quiet(); } else Click(Part("Pair_2"), "pair 2");
        Wait(() => heard.Contains("s1_make"), 25, "the making"); Go(P("Make"), 0.85f, 180); Quiet(); var order = badly ? new[] { "Rough", "Hard", "Soft", "Smooth", "Light", "Dark" } : new[] { "Rough", "Smooth", "Hard", "Soft", "Light", "Dark" }; int done = 0;
        for (int i = 0; i < 6; i++)
        {
            if (badly) Click(Part("Scrap_" + order[i]), "scrap " + order[i]); else Carry(Part("Scrap_" + order[i]), P("Slot_" + (i + 1)), "scrap " + order[i]); Secs(0.5f);
            if (i % 2 == 1) { Secs(1); if (Find("Panel s1_why") != null) { var k = new[] { "rough", "hard", "light" }[i / 2]; if (badly) { Button("s1_why", "rough"); Quiet(); Button("s1_why", "hard"); Quiet(); } Button("s1_why", k); } Quiet(); Secs(0.6f); done++; }
        }
        Wait(() => heard.Contains("s1_hang"), 25, "the hanging"); Note("study " + Session.Study); if (Session.Study.Split(',').Any(string.IsNullOrEmpty)) Bad("the study has gaps"); Secs(1); if (badly) Click(Part("Frame"), "frame"); else { Go(P("Make"), 1.2f); Carry(Part("Frame"), P("Wall"), "frame"); }
        Wait(() => heard.Contains("s1_step"), 20, "looking back"); Go(P("Wall"), 1.3f); Secs(1); Click(Find("Pair"), "the pair on the wall"); Button("s1_done", "close"); Go(P("Door"), 1.5f); Click(Find("Next stage"), "door"); Button("s1_door", "close"); Click(Find("Next stage"), "door again"); Button("s1_door", "gallery"); Wait(() => World.nextScene == "Hub", 12, "the way home"); if (!Session.Apprentice || !Session.Goal("b1") || !Session.Goal("b2") || !Session.Goal("b3")) Bad("passport not filled");
    }
    static void Court(bool badly)
    {
        Load("Kumasi"); Quiet(40); Quiet(40); Wait(() => Find("Look at Akofena") != null, 30, "the six signs");
        foreach (var s in new[] { "Gye", "Nyame", "Ram", "Rings", "Sankofa", "Akofena" })
        {
            Go(P(s), 1.2f); Secs(0.5f); string id = s == "Akofena" ? "a_akofena" : s == "Sankofa" ? "a_sankofa" : s == "Rings" ? "a_rings" : s == "Ram" ? "a_ram" : s == "Gye" ? "a_gye" : "a_nyame"; Wait(() => heard.Contains(id), 16, id); Secs(1);
            if (s == "Akofena") { var spot = World.objects.Last(g => g.name == "Marker" && g.activeInHierarchy && (g.transform.position - P(s)).magnitude < 0.6f).transform.position; if (badly) Click(Part("Sword_2"), "sword"); else Carry(Part("Sword_2"), spot, "sword"); }
            if (s == "Sankofa") Click(Part("Bird_Head"), "bird's head"); if (s == "Rings") foreach (var i in new[] { 3, 2, 1 }) { var r = Part("Ring_" + i); var q = r.transform.position + new Vector3(0, new[] { 0, 0.03f, 0.118f, 0.203f }[i], 0); Aim(q); F(3); if (hand.Hover == null || hand.Hover.gameObject != r) Bad("ring " + i + " is not under the pointer, but " + hand.Hover); Trigger(true); F(3); Trigger(false); F(3); }
            if (s == "Ram") { if (badly) Click(Part("Ram"), "ram"); else { Over(Part("Ram"), "ram"); Trigger(true); var r0 = R.rot; for (int i = 0; i < 160 && Part("Ram").GetComponent<Clickable>() != null; i++) { if (vr) R.rot = Quaternion.Euler(0, 16 * Mathf.Sin(i * 0.05f) * (1), 0) * r0; F(); if (i % 60 == 59) { Trigger(false); F(2); Over(Part("Ram"), "ram again"); Trigger(true); r0 = R.rot; } } Trigger(false); F(2); if (Part("Ram").GetComponent<Clickable>() != null) Click(Part("Ram"), "ram"); } }
            Quiet(30); Secs(1.6f); Button(id, "close"); Quiet(30);
        }
        Wait(() => heard.Contains("a_thread"), 20, "the thread"); Go(P("Ram"), 1.8f, 215); Quiet(); if (badly) { Click(Find("Bead"), "bead"); Secs(1.6f); Click(Find("Bead"), "bead"); } else { Over(Find("Bead"), "bead"); Trigger(true); F(8); for (int i = 0; i < 50; i++) { Aim(Vector3.Lerp(Find("Bead").transform.position, new Vector3(8.25f, 1.86f, 7.75f), 0.6f)); F(); } for (int i = 0; i < 60; i++) { Aim(Vector3.Lerp(Find("Bead").transform.position, new Vector3(7.15f, 1.98f, 7.95f), 0.6f)); F(); } Trigger(false); }
        Wait(() => heard.Contains("a_read"), 40, "the reading"); Go(P("Tokens"), 0.9f, 0); Quiet(); var T = new[] { "akofena", "sankofa", "adinkrahene", "dwennimmen" };
        if (badly) { Click(Part("Token_akofena"), "token"); Click(Find("Ring sankofa"), "wrong ring"); Quiet(); Click(Part("Token_akofena"), "token"); Click(Find("Ring dwennimmen"), "wrong ring"); Quiet(); Secs(1); foreach (var t in T.Skip(1)) { Click(Part("Token_" + t), "token " + t); Click(Find("Ring " + t), "ring " + t); Secs(1); } }
        else foreach (var t in T) { Carry(Part("Token_" + t), P("Place_" + t), "token " + t); Secs(0.5f); }
        Wait(() => heard.Contains("a_day"), 30, "the two families"); Go(P("Cloths"), 1.3f, 90); Quiet(); if (badly) { Click(Part("Cloth_White"), "white cloth"); Click(Find("Ring Russet"), "wrong beam"); Quiet(); Click(Part("Cloth_White"), "white cloth"); Click(Find("Ring Russet"), "wrong beam"); Quiet(); Secs(2); Click(Part("Cloth_Russet"), "russet cloth"); Click(Find("Ring Russet"), "beam"); } else { Carry(Part("Cloth_White"), P("Joy"), "white cloth"); Secs(0.5f); Carry(Part("Cloth_Russet"), P("Funeral"), "russet cloth"); }
        Secs(2); if (Part("Hang_White") == null || !Part("Hang_White").activeInHierarchy || !Part("Hang_Russet").activeInHierarchy) Bad("a cloth did not open"); Button("a_travel", "close"); Secs(1); Click(Find("Travel"), "travel ring"); Button("a_travel", "go"); Wait(() => World.nextScene == "Printing", 12, "the journey"); if (!Session.Goal("a1") || !Session.Goal("a2")) Bad("passport not filled");
    }
    static void Hold(Vector3 face, float pitch, float len) { var sp = Rig.I.transform.Find("Space"); var q = Quaternion.Euler(pitch, 0, 0); var up = q * Quaternion.Euler(-35, 0, 0) * Vector3.up; var o = face + up * len - q * Vector3.forward * 0.03f; R.rot = Quaternion.Inverse(sp.rotation) * q; R.pos = sp.InverseTransformPoint(o); }
    static void Move(Vector3 a, Vector3 b, int n, float pitch, float len) { for (int i = 1; i <= n; i++) { Hold(Vector3.Lerp(a, b, i / (float)n), pitch, len); F(); } }
    static void Village(bool badly)
    {
        Load("Printing"); Quiet(40); Quiet(40); Wait(() => Find("Panel v_choose") != null, 40, "the choosing"); Go(P("Cloths"), 0.9f); Click(Part(badly ? "Fold_Russet" : "Fold_White"), "cloth"); Secs(2.5f); var st = P("Stand"); Rig.I.Place(st, 0); F(2); if (!room.CanStand(st)) Bad("the printing place cannot be stood on"); Click(Part("Stamp_sankofa"), "stamp"); Click(Part("Stamp_" + (badly ? "akofena" : "dwennimmen")), "stamp"); Wait(() => Find("Panel v_comb") != null, 10, "the comb"); Quiet(40);
        var top = P("Board") + Vector3.up * 0.008f; var bowl = P("Dye"); Vector3 a, b;
        if (badly || !vr) { Click(Part("Comb"), "comb"); F(5); for (int i = 0; i < 4; i++) { ClothData.Ends(i, out a, out b); Aim(top + Vector3.Lerp(a, b, 0.3f)); F(4); Trigger(true); F(3); Trigger(false); Secs(3); } }
        else { Over(Part("Comb"), "comb"); Trigger(true); F(12); var up = Vector3.up * 0.12f; for (int i = 0; i < 4; i++) { if (i % 2 == 0) { Move(top + up, bowl + up, 12, 35, 0.2f); Move(bowl + up, bowl, 8, 35, 0.2f); Move(bowl, bowl + up, 8, 35, 0.2f); } ClothData.Ends(i, out a, out b); if (i == 1) (a, b) = (b, a); Move(bowl + up, top + a + up, 10, 35, 0.2f); Move(top + a + up, top + a, 6, 35, 0.2f); Move(top + a, top + b, 34, 35, 0.2f); Move(top + b, top + b + up, 6, 35, 0.2f); } Trigger(false); F(4); }
        Wait(() => heard.Contains("v_stamp") || Find("Panel v_stamp") != null, 20, "the stamps"); Quiet(40); var names = new[] { "Stamp_sankofa", "Stamp_" + (badly ? "akofena" : "dwennimmen") }; int cell = 0;
        if (badly) { Button("v_stamp", "done"); Quiet(); }
        for (int s = 0; s < 2; s++)
        {
            if (badly || !vr) { Click(Part(names[s]), names[s]); F(5); for (int i = 0; i < (s == 0 ? 5 : 4); i++, cell++) { if (i % 3 == 0) { Aim(bowl); F(4); Trigger(true); F(3); Trigger(false); Secs(0.6f); } Aim(top + ClothData.Middle(cell)); F(8); Trigger(true); F(3); Trigger(false); Secs(0.6f); } Aim(Rig.I.Head.position + Rig.I.Head.forward + Vector3.up * 1.4f); F(3); Trigger(true); F(2); Trigger(false); Secs(1.5f); }
            else { Over(Part(names[s]), names[s]); Trigger(true); F(12); var up = Vector3.up * 0.14f; for (int i = 0; i < (s == 0 ? 5 : 4); i++, cell++) { var c = top + ClothData.Middle(cell) + new Vector3(0.02f, 0, -0.015f); if (i % 3 == 0) { Move(c + up, bowl + up, 12, 35, 0.15f); Move(bowl + up, bowl, 8, 35, 0.15f); Move(bowl, bowl + up, 8, 35, 0.15f); } float pitch = cell == 4 ? 78 : 50; Move(bowl + up, c + up, 10, pitch, 0.15f); Move(c + up, c + Vector3.down * 0.01f, 9, pitch, 0.15f); Move(c, c + up, 9, pitch, 0.15f); } Trigger(false); Secs(1.5f); }
        }
        Rig.I.Place(st, 0); R.pos = handAt; F(2); Quiet(); Button("v_stamp", "done"); var pair = badly ? "akofena_sankofa" : "sankofa_dwennimmen"; Note("cloth " + Session.Cloth); var d = ClothData.Read(Session.Cloth); if (d.Filled != 9 || d.Pair != pair || d.Write() != Session.Cloth) Bad("the cloth was not kept properly: " + d.Filled + " squares"); if (!badly && vr && d.marks.Count(m => m.smear) != 1) Bad("smudges: " + d.marks.Count(m => m.smear));
        if (badly) { foreach (var x in new[] { "akofena_adinkrahene", "adinkrahene_dwennimmen" }) { Button("v_say_" + pair, x); Quiet(); } } Button("v_say_" + pair, pair); Quiet(); foreach (var v in new[] { "sport", "letter", "crest" }) { Button("v_view", v); Quiet(); } Button("v_view", "close"); Button("v_done", "close"); Go(P("Gate"), 1.3f); Button("v_gate", "close"); Click(Find("Gate"), "gate"); Button("v_gate", "gallery"); Wait(() => World.nextScene == "Hub", 12, "the way home"); if (!Session.Goal("a3")) Bad("passport not filled");
    }
    static void Home(bool badly, bool study, bool cloth, bool both)
    {
        Load("Hub"); if (Rig.I.Feet.x < 12) Bad("did not come back to the return place");
        foreach (var w in new[] { ("study", study, "Your contrast study", "Study"), ("cloth", cloth, "Printed cloth", "Cloth") }) if (w.Item2) { Secs(3); var g = Find(w.Item3); var ring = World.objects.Last(o => o.name == "Marker" && o.activeInHierarchy && o.transform.parent == null).transform.position; if (badly) Click(g, w.Item1); else Carry(g, ring, w.Item1); Wait(() => w.Item1 == "study" ? Session.StudyPlaced : Session.ClothPlaced, 10, w.Item1 + " on its stand"); Secs(1); var at = P(w.Item4); if ((g.transform.position - at - Vector3.up * 1.17f).magnitude > 0.1f) Bad(w.Item1 + " is not on its stand"); }
        if (!both) { if (!Session.Compared) Wait(() => heard.Contains("choose"), 40, "choose"); else Secs(4); Quiet(); return; }
        Wait(() => Find("Panel both") != null, 60, "the table"); Quiet(); Click(Find("Your contrast study"), "study on the table"); Secs(1); Click(Find("Printed cloth"), "cloth on the table"); Wait(() => heard.Contains("th_intro"), 25, "the threads"); Quiet();
        for (int i = 0; i < 3; i++) { Wait(() => World.objects.Any(o => o.name == "Bead" && o.GetComponent<Clickable>().enabled), 25, "thread " + i); F(5); var bead = World.objects.Last(o => o.name == "Bead" && o.GetComponent<Clickable>().enabled); Click(bead, "bead " + i); Secs(1.5f); }
        Button("end", badly ? "close" : "new"); if (!badly) { Button("new", "yes"); Wait(() => World.nextScene == "Hub", 12, "a new visit"); if (Session.Study != "" || Session.Cloth != "" || Session.Apprentice || Session.Goal("a1")) Bad("the passport was not cleared"); } else { Quiet(); Secs(2); }
    }

    static int Main(string[] a)
    {
        World.Assets = a[0]; string which = a[1]; vr = a[2] != "mouse"; bool badly = a[2] == "badly"; XRSettings.isDeviceActive = vr;
        const string study = "Rough,Smooth,Hard,Soft,Light,Dark", cloth = "White|1|3|1111|1,-0.34,-0.28,2,0.97,0|3,0,0,1,0.8,1";
        if (which == "gallery") { Gallery(true); Doors("WesternEurope", "bauhaus"); if (World.nextScene != "Bauhaus1") Bad("wrong door"); }
        if (which == "bauhaus") Bauhaus(badly); if (which == "court") Court(badly); if (which == "village") Village(badly);
        if (which == "home") { Session.returning = true; Session.Study = study; Session.Apprentice = true; Home(badly, true, false, false); Doors("Africa", "adinkra"); if (World.nextScene != "Kumasi") Bad("wrong door"); Session.returning = true; Session.Cloth = cloth; Home(badly, false, true, true); if (!badly) return End(); Session.returning = true; Home(badly, false, false, false); WristMenu.I.Toggle(); F(10); Button("menu", "passport"); Button("passport", "close"); }
        return End();
    }
    static int End() { int n = fails + World.problems.Count; Console.WriteLine(n == 0 ? "PASSED" : $"NOT PASSED: {fails} fails, {World.problems.Count} problems"); return n; }
}
