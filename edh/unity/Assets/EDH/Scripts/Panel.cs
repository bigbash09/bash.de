using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>A card with buttons. Pictures and button positions come from Resources/EDH/ui.</summary>
    public class Panel : MonoBehaviour
    {
        class B { public Picture pic; public Clickable click; public bool hot, on; public Texture2D off, lit; }
        readonly Dictionary<string, B> buttons = new Dictionary<string, B>();
        public Action<string> Pressed;
        public string Id { get; private set; }

        public static Panel Open(string id, Vector3 pos, float width, Action<string> pressed = null, bool sound = true)
        {
            var d = Ui.Panel(id);
            var g = new GameObject("Panel " + id); g.transform.SetPositionAndRotation(pos, Ui.Facing(pos));
            var p = g.AddComponent<Panel>(); p.Id = id; p.Pressed = pressed;
            float s = width / d.w, h = d.h * s;
            var back = Ui.Quad("Edge", null, width + 0.016f, h + 0.016f, g.transform, false, 9); back.material.SetColor("_BaseColor", new Color(0.07f, 0.065f, 0.055f)); back.transform.parent.localPosition = Vector3.forward * 0.004f;
            Ui.Quad("Face", Ui.Picture("panel_" + id), width, h, g.transform, false, 10);
            g.AddComponent<BoxCollider>().size = new Vector3(width, h, 0.01f);
            foreach (var b in d.buttons)
            {
                var e = new B { off = Ui.Picture("btn_" + id + "_" + b.id) }; if (b.toggle) e.lit = Ui.Picture("btn_" + id + "_" + b.id + "_on");
                var q = Ui.Quad(b.id, e.off, b.w * s, b.h * s, g.transform, false, 11).transform.parent;
                q.localPosition = new Vector3((b.x + b.w / 2) * s - width / 2, h / 2 - (b.y + b.h / 2) * s, -0.012f);
                e.pic = q.GetComponent<Picture>();
                q.gameObject.AddComponent<BoxCollider>().size = new Vector3(b.w * s + 0.02f, b.h * s + 0.02f, 0.02f);
                e.click = q.gameObject.AddComponent<Clickable>(); var key = b.id;
                e.click.Hovered = on => e.hot = on; e.click.Clicked = () => { if (p.Pressed != null) p.Pressed(key); };
                p.buttons[key] = e;
            }
            if (sound) Sfx.Play("panel", 0.4f);
            p.StartCoroutine(p.Grow());
            return p;
        }

        public void Set(string id, bool on) { B b; if (buttons.TryGetValue(id, out b) && b.lit != null) { b.on = on; b.pic.shown.material.SetTexture("_BaseMap", on ? b.lit : b.off); } }

        IEnumerator Grow()
        {
            for (float t = 0; t < 1; t += Time.deltaTime / 0.18f) { transform.localScale = Vector3.one * Mathf.Lerp(0.86f, 1f, 1 - (1 - t) * (1 - t)); yield return null; }
            transform.localScale = Vector3.one;
        }

        void Update()
        {
            foreach (var b in buttons.Values)
            {
                var t = b.pic.transform; float want = b.hot ? 1.06f : 1f;
                t.localScale = Vector3.one * Mathf.MoveTowards(t.localScale.x, want, Time.deltaTime * 0.7f);
            }
        }

        public void Close() { if (this != null) Destroy(gameObject); }
    }
}
