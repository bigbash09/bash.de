using UnityEngine;
using UnityEngine.XR;

namespace EDH
{
    /// <summary>One pointer: a controller, or the mouse when there is no headset.</summary>
    public class Hand : MonoBehaviour
    {
        public XRNode node;
        public bool mouse;
        public Vector3 Origin { get { return ray.origin; } }
        public Vector3 Direction { get { return ray.direction; } }
        public Quaternion Rotation { get { return mouse ? Rig.I.cam.transform.rotation : transform.rotation; } }
        public Vector2 Stick { get; private set; }
        public bool Menu { get; private set; }
        public bool Tracked { get; private set; }
        public Clickable Hover { get; private set; }
        public Clickable Held { get; private set; }
        public Tool tool;                       // a stamp or comb in this hand
        public bool Trigger { get; private set; }
        public Vector3 Aim { get; private set; }   // where the pointer lands
        public Collider AimedAt { get; private set; }
        public static float lastUsed;           // when any trigger was last pulled

        Ray ray;
        bool down;
        LineRenderer line;
        Transform dot;
        const float Reach = 12f;

        public void Init(XRNode n, bool isMouse, GameObject model)
        {
            node = n; mouse = isMouse;
            if (model != null) { var m = Instantiate(model, transform, false); m.transform.localPosition = Vector3.zero; m.transform.localRotation = Quaternion.identity; m.SetActive(true); }
            line = Ui.Line("Pointer", transform, 0.0035f, new Color(1f, 0.93f, 0.72f, 0.75f));
            dot = Ui.Quad("Dot", Ui.Dot, 0.022f, 0.022f, transform, true, 40).transform.parent;
            line.enabled = false; dot.gameObject.SetActive(false);
        }

        public void ReadPose()
        {
            if (mouse) { Tracked = true; ray = Rig.I.cam.ScreenPointToRay(Input.mousePosition); return; }
            var d = InputDevices.GetDeviceAtXRNode(node);
            Vector3 p; Quaternion q;
            Tracked = d.isValid && d.TryGetFeatureValue(CommonUsages.devicePosition, out p) && d.TryGetFeatureValue(CommonUsages.deviceRotation, out q) && Place(p, q);
            foreach (Transform c in transform) if (c != dot && c != line.transform) c.gameObject.SetActive(Tracked);
        }

        bool Place(Vector3 p, Quaternion q)
        {
            transform.localPosition = p; transform.localRotation = q;
            ray = new Ray(transform.position, transform.forward);
            return true;
        }

        void Update()
        {
            if (Rig.I == null || line == null) return;
            ReadPose();
            bool trigger = false, menu = false; Vector2 stick = Vector2.zero;
            if (mouse) { trigger = Input.GetMouseButton(0); menu = Input.GetKey(KeyCode.M); }
            else
            {
                var d = InputDevices.GetDeviceAtXRNode(node);
                d.TryGetFeatureValue(CommonUsages.triggerButton, out trigger);
                d.TryGetFeatureValue(CommonUsages.primary2DAxis, out stick);
                d.TryGetFeatureValue(CommonUsages.menuButton, out menu);
            }
            Stick = stick; Menu = menu;

            float dist = 2.5f; Clickable c = null;
            RaycastHit hit = default(RaycastHit);
            bool struck = Tracked && !Rig.I.Blind && Physics.Raycast(ray, out hit, Reach) && Struck(hit, ref dist, ref c); AimedAt = struck ? hit.collider : null; Aim = ray.origin + ray.direction * dist;
            if (Held != null) c = Held;
            if (c != Hover)
            {
                if (Hover != null) { if (Hover.Hovered != null) Hover.Hovered(false); Tip.Hide(Hover); }
                Hover = c;
                if (Hover != null)
                {
                    if (Hover.Hovered != null) Hover.Hovered(true);
                    if (!string.IsNullOrEmpty(Hover.tip)) Tip.Show(Hover);
                    Sfx.Play("hover", 0.35f); Buzz(0.15f, 0.02f);
                }
            }
            Trigger = trigger; if (trigger) lastUsed = Time.time;
            if (trigger && !down && Hover != null)
            {
                Held = Hover; Buzz(0.5f, 0.04f);
                if (Held.Pressed != null) Held.Pressed(this);
            }
            if (!trigger && down && Held != null)
            {
                var h = Held; Held = null;
                if (h != null && h.Released != null) h.Released(this);
                if (h != null && h.On && h.Clicked != null) { Sfx.Play("click", 0.6f); h.Clicked(); }
            }
            if (Held != null && !Held.On) Held = null;
            down = trigger;

            bool show = Tracked && !mouse && (tool == null || tool.Click) && !Rig.I.Aiming(this) && !Rig.I.Blind;
            line.enabled = show;
            if (show) { line.positionCount = 2; line.SetPosition(0, ray.origin + ray.direction * 0.06f); line.SetPosition(1, ray.origin + ray.direction * (struck ? dist : 1.6f)); }
            dot.gameObject.SetActive(struck && (show || mouse));
            if (struck) { dot.position = ray.origin + ray.direction * (dist - 0.006f); dot.rotation = Quaternion.LookRotation(ray.direction); dot.localScale = Vector3.one * Mathf.Clamp(dist * 0.5f, 0.6f, 3f); }
        }

        static bool Struck(RaycastHit hit, ref float dist, ref Clickable c)
        {
            dist = hit.distance;
            c = hit.collider.GetComponent<Clickable>();
            if (c != null && !c.On) c = null;
            return true;
        }

        public void Buzz(float strength, float seconds)
        {
            if (!mouse) InputDevices.GetDeviceAtXRNode(node).SendHapticImpulse(0, strength, seconds);
        }
    }
}
