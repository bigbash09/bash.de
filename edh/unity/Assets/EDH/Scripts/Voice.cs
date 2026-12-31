using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EDH
{
    /// <summary>The guide's voice, with captions that float just below eye level.</summary>
    public class Narrator : MonoBehaviour
    {
        public static Narrator I;
        AudioSource src;
        Transform caption;
        float until;
        public string Line { get; private set; }
        public bool Talking { get { return Line != null; } }
        public bool Paused { get; private set; }

        void Awake() { I = this; src = gameObject.AddComponent<AudioSource>(); src.spatialBlend = 0; src.playOnAwake = false; }

        /// <summary>Start a line; whatever was being said stops.</summary>
        public static void Say(string id) { I.Begin(id); }
        public static void Hush() { I.End(); }

        /// <summary>Say a line and wait until it has finished, or until another line replaces it.</summary>
        public static IEnumerator SayAndWait(string id) { I.Begin(id); while (I != null && I.Line == id) yield return null; }

        void Begin(string id)
        {
            End(); Line = id;
            var clip = Resources.Load<AudioClip>("EDH/voice/" + id); var c = Ui.Caption(id);
            float len = clip != null ? clip.length : 2f + (c != null ? c.h * 0.025f : 0);
            src.volume = Session.Volume; if (clip != null) { src.clip = clip; src.Play(); }
            until = len + 0.35f;
            if (Session.Captions && c != null)
            {
                float w = c.w * 0.00072f;
                caption = Ui.Quad("Caption", Ui.Picture("cap_" + id), w, c.h * 0.00072f, null, true, 30).transform.parent;
                caption.position = Spot(); caption.rotation = Ui.Facing(caption.position, false);
            }
        }

        static Vector3 Spot() { var h = Rig.I.Head; var f = Vector3.ProjectOnPlane(h.forward, Vector3.up); f = f.sqrMagnitude < 0.05f ? h.up : f.normalized; return h.position + f * 1.5f + Vector3.down * 0.52f; }

        public void Pause(bool p) { Paused = p; if (p) src.Pause(); else src.UnPause(); }
        public void Refresh() { src.volume = Session.Volume; if (caption != null) caption.gameObject.SetActive(Session.Captions); }

        void End() { src.Stop(); Line = null; Paused = false; if (caption != null) Destroy(caption.gameObject); caption = null; }

        void Update()
        {
            if (Line == null || Paused) return;
            until -= Time.deltaTime; if (until <= 0) { End(); return; }
            if (caption == null) return;
            var to = Spot(); float far = (caption.position - to).magnitude;
            if (far > 0.35f || follow) { follow = far > 0.04f; caption.position = Vector3.Lerp(caption.position, to, 1 - Mathf.Exp(-4f * Time.deltaTime)); }
            caption.rotation = Ui.Facing(caption.position, false);
        }
        bool follow;
    }

    /// <summary>Short sounds and the room's background sound.</summary>
    public class Sfx : MonoBehaviour
    {
        static Sfx I;
        AudioSource once, room;
        readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();

        void Awake()
        {
            I = this; once = gameObject.AddComponent<AudioSource>(); once.spatialBlend = 0; once.playOnAwake = false;
            room = gameObject.AddComponent<AudioSource>(); room.loop = true; room.spatialBlend = 0; room.volume = 0;
        }

        static AudioClip Clip(string n)
        {
            AudioClip c; if (!I.clips.TryGetValue(n, out c)) I.clips[n] = c = Resources.Load<AudioClip>("EDH/sound/" + n);
            return c;
        }
        public static void Play(string n, float volume = 1f) { if (I == null) return; var c = Clip(n); if (c != null) I.once.PlayOneShot(c, volume); }
        public static void Room(string n, float volume) { I.room.clip = Clip(n); if (I.room.clip != null) I.room.Play(); I.StartCoroutine(I.Rise(volume)); }
        IEnumerator Rise(float v) { for (float t = 0; t < 1; t += Time.deltaTime / 2f) { room.volume = v * t; yield return null; } room.volume = v; }
    }

    /// <summary>Fades to black for steps and journeys, and shows the place and year.</summary>
    public class Fade : MonoBehaviour
    {
        public static Fade I;
        public float Level { get; private set; }
        Picture black, title;
        Transform head;

        public void Init(Transform h)
        {
            I = this; head = h;
            black = Ui.Quad("Fade", null, 3f, 3f, h, true, 100).transform.parent.GetComponent<Picture>(); black.transform.localPosition = Vector3.forward * 0.3f;
            Set(1);
        }

        public void Set(float a) { Level = a; black.gameObject.SetActive(a > 0.001f); black.Colour(new Color(0, 0, 0, a)); }
        public IEnumerator To(float a, float seconds)
        {
            float from = Level; for (float t = 0; t < 1; t += Time.unscaledDeltaTime / Mathf.Max(seconds, 0.01f)) { Set(Mathf.Lerp(from, a, t)); yield return null; }
            Set(a);
        }

        /// <summary>Place and year, on black.</summary>
        public IEnumerator Title(string id, float seconds)
        {
            var d = Ui.Label("title_" + id); float s = 0.0011f;
            title = Ui.Quad("Title", Ui.Picture("label_title_" + id), d.w * s, d.h * s, null, true, 101).transform.parent.GetComponent<Picture>();
            title.transform.position = head.position + Vector3.ProjectOnPlane(head.forward, Vector3.up).normalized * 1.9f; title.transform.rotation = Ui.Facing(title.transform.position);
            for (float t = 0; t < seconds; t += Time.unscaledDeltaTime) { float a = Mathf.Clamp01(t / 0.5f) * Mathf.Clamp01((seconds - t) / 0.5f); title.Colour(new Color(1, 1, 1, a)); yield return null; }
            Destroy(title.gameObject);
        }
    }
}
