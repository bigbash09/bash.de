using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>Adinkra, second half: a printing village near Kumasi, 1924. Choose a cloth and two signs, comb the lines, print, and say what the cloth says.</summary>
    public class VillageFlow : Flow
    {
        readonly PrintTable table = new PrintTable(); Transform[] stamps = new Transform[4];

        protected override IEnumerator Run()
        {
            var board = room.Point("Board"); table.centre = board.pos + Vector3.up * 0.008f; table.rot = Quaternion.identity; table.dye = room.Point("Dye").pos;
            Flame.At(room.Point("Fire").pos, 1f); for (int i = 0; i < 4; i++) stamps[i] = room.Part("Stamp_" + ClothData.Signs[i]);
            var pot = Clickable.Box(transform, room.Point("Pot").pos - Vector3.up * 0.45f, Quaternion.identity, new Vector3(0.9f, 1.1f, 0.9f), "Dye pot"); pot.tip = "pot"; pot.tipHeight = 0.8f; pot.Clicked = () => { if (!busy) Narrator.Say("v_pot"); };
            yield return Rig.I.Ready();
            Sfx.Room("village", 0.42f);
            Rig.I.Place(room.Point("Spawn"));
            yield return Fade.I.To(0, 1.4f);
            yield return Narrator.SayAndWait("v_open"); yield return Narrator.SayAndWait("v_pot");
            yield return Choose(); yield return Comb(); yield return Print(); yield return Say(); yield return View(); yield return Done();
        }
        bool busy;

        // ---- one cloth, two signs ----
        IEnumerator Choose()
        {
            var at = room.Point("Board").pos; var show = Panel.Open("v_choose", at + new Vector3(0, 0.78f, 0.55f), 0.8f); Narrator.Say("v_choose"); string colour = null; var folds = new List<Clickable>();
            foreach (var n in new[] { "White", "Russet" })
            {
                var name = n; var t = room.Part("Fold_" + n); var c = Clickable.Wrap(t, 0.85f, 0.18f); c.tip = "c_" + n.ToLower(); c.tipHeight = 0.28f; c.Hovered = on => Glow(t, on ? 0.4f : 0); c.Clicked = () => colour = name; folds.Add(c);
            }
            var ring = Marker.At(room.Point("Cloths").pos + Vector3.up * 0.4f, 0.22f);
            yield return Until(() => colour != null, () => room.Point("Cloths").pos + Vector3.up * 0.4f);
            Destroy(ring.gameObject); foreach (var c in folds) { Tip.Hide(c); Destroy(c.GetComponent<Collider>()); Destroy(c); } var fold = room.Part("Fold_" + colour); Glow(fold, 0); Sfx.Play("cloth", 0.8f);
            yield return Glide(fold, table.centre + Vector3.up * 0.02f, fold.rotation, 1.1f, 0.35f);
            fold.gameObject.SetActive(false); table.data.colour = colour; table.cloth = table.data.Build(); table.view = table.cloth.GetComponent<ClothView>(); table.cloth.SetPositionAndRotation(table.centre, table.rot);
            Sfx.Play("cloth", 0.8f); for (float k = 0; k < 1; k += Time.deltaTime / 0.7f) { float e = Mathf.SmoothStep(0, 1, k); table.cloth.localScale = new Vector3(Mathf.Lerp(0.35f, 1, e), 1, Mathf.Lerp(0.5f, 1, e)); yield return null; } table.cloth.localScale = Vector3.one;

            var picked = new List<int>(); var clicks = new List<Clickable>(); ring = Marker.At(room.Point("Stamps").pos + Vector3.up * 0.25f, 0.22f);
            for (int i = 0; i < 4; i++)
            {
                int n = i; var t = stamps[i]; var c = Clickable.Wrap(t, 0.8f, 0.1f); c.tip = ClothData.Signs[i]; c.tipHeight = 0.2f; c.Hovered = on => Glow(t, on || picked.Contains(n) ? 0.5f : 0); clicks.Add(c);
                c.Clicked = () => { if (picked.Contains(n)) picked.Remove(n); else if (picked.Count < 2) picked.Add(n); Glow(t, picked.Contains(n) ? 0.5f : 0); };
            }
            yield return Until(() => picked.Count == 2, () => room.Point("Stamps").pos + Vector3.up * 0.25f);
            Destroy(ring.gameObject); Sfx.Play("chime", 0.5f); foreach (var c in clicks) { Tip.Hide(c); Destroy(c.GetComponent<Collider>()); Destroy(c); }
            table.data.first = picked[0]; table.data.second = picked[1]; for (int i = 0; i < 4; i++) { Glow(stamps[i], 0); if (!picked.Contains(i)) StartCoroutine(Away(stamps[i])); }
            show.Close(); yield return new WaitForSeconds(0.5f);
        }
        static IEnumerator Away(Transform t) { for (float k = 0; k < 1; k += Time.deltaTime / 0.5f) { t.localScale = Vector3.one * (1 - Mathf.SmoothStep(0, 1, k)); yield return null; } t.gameObject.SetActive(false); }

        // ---- four lines ----
        IEnumerator Comb()
        {
            busy = true; var show = Panel.Open("v_comb", table.centre + new Vector3(0, 0.78f, 0.55f), 0.8f); Narrator.Say("v_comb"); int drawn = 0; float dry = 0;
            var guides = new LineRenderer[4]; for (int i = 0; i < 4; i++) { Vector3 a, b; ClothData.Ends(i, out a, out b); var g = guides[i] = Ui.Line("Guide", transform, 0.012f, Color.white); g.startColor = g.endColor = new Color(1f, 0.72f, 0.2f, 0.8f); g.positionCount = 2; g.SetPosition(0, table.World(a) + Vector3.up * 0.004f); g.SetPosition(1, table.World(b) + Vector3.up * 0.004f); }
            var bowl = Marker.At(table.dye + Vector3.up * 0.2f, 0.16f); table.combing = true; var comb = Tool.On(room.Part("Comb"), table, true, 0);
            table.Dipped = t => { if (bowl != null) Destroy(bowl.gameObject); }; table.Dry = t => { if (Time.time - dry < 4) return; dry = Time.time; if (bowl == null) bowl = Marker.At(table.dye + Vector3.up * 0.2f, 0.16f); };
            table.LineDone = i => { drawn++; Destroy(guides[i].gameObject); if (drawn == 2) comb.dipped = false; };        // one dip draws two lines
            yield return Until(() => drawn == 4, () => comb.InHand ? table.dye + Vector3.up * 0.2f : comb.transform.position + Vector3.up * 0.2f);
            table.combing = false; yield return new WaitForSeconds(0.4f); comb.Retire(); if (bowl != null) Destroy(bowl.gameObject); Sfx.Play("chime", 0.5f); show.Close(); while (Narrator.I.Talking) yield return null;
        }

        // ---- dip, press, lift ----
        IEnumerator Print()
        {
            bool finished = false, full = false; float said = 0; int smudges = 0; var d = table.data; var bowl = Marker.At(table.dye + Vector3.up * 0.2f, 0.16f);
            var show = Panel.Open("v_stamp", table.centre + new Vector3(0, 0.86f, 0.6f), 0.8f, b => { if (d.Filled >= 6 && d.Used(d.first) && d.Used(d.second)) finished = true; else { Sfx.Play("lamp", 0.4f); Narrator.Say("v_more"); } }); Narrator.Say("v_stamp");
            var a = Tool.On(stamps[d.first], table, false, d.first); var c = Tool.On(stamps[d.second], table, false, d.second);
            table.Dipped = t => { if (bowl != null) Destroy(bowl.gameObject); };
            table.Dry = t => { if (Time.time - said < 5) return; said = Time.time; Narrator.Say("v_dry"); if (bowl == null) bowl = Marker.At(table.dye + Vector3.up * 0.2f, 0.16f); };
            table.Printed = smudge =>
            {
                if (smudge && ++smudges <= 2) { said = Time.time; Narrator.Say("v_tilt"); } else if (d.marks.Count == 1 || (d.marks.Count == 5 && !(d.Used(d.first) && d.Used(d.second)))) Narrator.Say("v_more");
                if (!full && d.Filled == 9 && d.Used(d.first) && d.Used(d.second)) { full = true; Sfx.Play("chime", 0.6f); show.Point("done"); }
                if (d.marks.Count >= 40) finished = true;
            };
            yield return Until(() => finished, () => d.marks.Count == 0 ? a.transform.position + Vector3.up * 0.2f : table.centre + Vector3.up * 0.2f);
            a.Retire(); c.Retire(); if (bowl != null) Destroy(bowl.gameObject); show.Close(); Session.Cloth = d.Write(); Session.ClothPlaced = false; Session.Compared = false; Session.Save(); Sfx.Play("rank", 0.6f); yield return new WaitForSeconds(0.8f);
        }

        // ---- what does it say? ----
        IEnumerator Say()
        {
            var pair = table.data.Pair; bool done = false; Panel p = null; int misses = 0; string id = "v_say_" + pair;
            p = Panel.Open(id, table.centre + new Vector3(0, 0.86f, 0.6f), 0.95f, b =>
            {
                if (done) return; if (b == pair) { done = true; Sfx.Play("chime", 0.6f); return; }
                Sfx.Play("lamp", 0.4f); Narrator.Say("v_say_hint"); if (++misses >= 2) p.Point(pair);
            });
            Narrator.Say("v_say"); yield return Until(() => done, () => table.centre + new Vector3(0, 0.5f, 0.6f));
            p.Close(); Session.Reach("a3"); yield return Narrator.SayAndWait("v_m_" + pair);
        }

        IEnumerator View()
        {
            bool done = false; var p = Panel.Open("v_view", table.centre + new Vector3(0, 0.9f, 0.6f), 0.95f, b => { if (b == "close") done = true; else Narrator.Say("v_" + b); });
            Narrator.Say("v_view"); while (!done) yield return null; p.Close(); Narrator.Hush();
        }

        // ---- up on the line to dry, and home ----
        IEnumerator Done()
        {
            var line = room.Point("Line").pos; Sfx.Play("cloth", 0.8f); yield return Glide(table.cloth, line + new Vector3(0, -0.45f, -0.03f), HubFlow.Hung(180f), 1.8f, 0.3f); busy = false;
            Show("v_done", table.centre + new Vector3(0.9f, 0.6f, 0.4f), 0.85f, b => Shut(), "v_done"); Sfx.Play("drum", 0.4f);
            var gate = room.Point("Gate").pos; Marker.At(gate + Vector3.up * 0.4f, 0.34f); var c = Clickable.Box(transform, gate, Quaternion.identity, new Vector3(2.2f, 2.2f, 0.4f), "Gate"); c.tip = "gate"; c.tipHeight = 1.1f; System.Action ask = () => { if (card != null && card.Id == "v_gate") return; Show("v_gate", gate, 0.9f, b => { Shut(); Narrator.Hush(); if (b == "gallery") { Session.returning = true; Travel.To("Hub", "gallery"); } }); }; c.Clicked = ask;
            bool near = false; while (true) { var d = gate - Rig.I.Head.position; d.y = 0; if (d.magnitude < 1.7f) { if (!near) ask(); near = true; } else if (d.magnitude > 2.4f) near = false; yield return null; }
        }
    }
}
