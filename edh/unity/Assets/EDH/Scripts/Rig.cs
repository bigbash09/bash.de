using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR;

namespace EDH
{
    /// <summary>
    /// The visitor: head, two hands, teleporting and snap turns.
    /// Without a headset it becomes a desktop preview: right mouse to look, W A S D to walk, left mouse to click, M for the menu.
    /// </summary>
    public class Rig : MonoBehaviour
    {
        public static Rig I;
        public static bool VR { get { return XRSettings.isDeviceActive; } }
        public Camera cam;
        public Hand left, right, mouse;
        public Transform Head { get { return cam.transform; } }
        public bool Blind { get { return Fade.I != null && Fade.I.Level > 0.5f; } }
        public Vector3 Feet { get { var p = Head.position; p.y = 0; return p; } }
        public System.Action Landed;

        Transform space;
        LineRenderer arc;
        Transform ring;
        Hand aiming;
        bool turned, canLand, menuWas;
        Vector3 landing;
        float yaw, pitch;
        float floorOffset;

        void Awake()
        {
            I = this;
            space = new GameObject("Space").transform;
            space.SetParent(transform, false);
            cam.transform.SetParent(space, false);
            cam.nearClipPlane = 0.05f; cam.farClipPlane = 260f;
            var common = Resources.Load<GameObject>("EDH/Common");
            left = MakeHand("Left hand", XRNode.LeftHand, false, common, "Hand_L");
            right = MakeHand("Right hand", XRNode.RightHand, false, common, "Hand_R");
            mouse = MakeHand("Mouse", XRNode.Head, true, null, null);
            arc = Ui.Line("Teleport arc", transform, 0.012f, new Color(1f, 0.78f, 0.25f, 0.9f)); arc.enabled = false;
            ring = Ui.Quad("Teleport ring", Ui.Ring, 0.7f, 0.7f, transform, false).transform.parent; ring.gameObject.SetActive(false);
            gameObject.AddComponent<Fade>().Init(cam.transform);
            gameObject.AddComponent<Narrator>();
            gameObject.AddComponent<Sfx>();
            gameObject.AddComponent<WristMenu>().Init(left);
            Application.onBeforeRender += BeforeRender;
        }

        Hand MakeHand(string n, XRNode node, bool isMouse, GameObject common, string model)
        {
            var g = new GameObject(n); g.transform.SetParent(space, false);
            Transform m = common != null && model != null ? common.transform.Find(model) : null;
            var h = g.AddComponent<Hand>(); h.Init(node, isMouse, m != null ? m.gameObject : null);
            return h;
        }

        void OnDestroy() { Application.onBeforeRender -= BeforeRender; }

        void Start()
        {
            QualitySettings.vSyncCount = 0;
            if (VR)
            {
                XRDevice.DisableAutoXRCameraTracking(cam, true);        // this script moves the camera
                XRSettings.eyeTextureResolutionScale = 1.15f;
                Application.targetFrameRate = -1;
#if UNITY_ANDROID && !UNITY_EDITOR
                Unity.XR.Oculus.Utils.useDynamicFoveatedRendering = true;
                Unity.XR.Oculus.Utils.foveatedRenderingLevel = 2;
#endif
            }
            left.gameObject.SetActive(VR); right.gameObject.SetActive(VR); mouse.gameObject.SetActive(!VR);
        }

        /// <summary>Wait until the headset knows where it is, then use the real floor as the floor.</summary>
        public IEnumerator Ready()
        {
            if (!VR) { space.localPosition = Vector3.zero; cam.transform.localPosition = new Vector3(0, 1.62f, 0); yield break; }
            for (float t = 0; t < 4f; t += Time.unscaledDeltaTime)
            {
                Vector3 p; if (Pose(out p, out _) && p.sqrMagnitude > 1e-6f) break;
                yield return null;
            }
            var subs = new List<XRInputSubsystem>(); SubsystemManager.GetSubsystems(subs);
            bool floor = false;
            foreach (var s in subs) floor |= s.TrySetTrackingOriginMode(TrackingOriginModeFlags.Floor) || s.GetTrackingOriginMode() == TrackingOriginModeFlags.Floor;
            floorOffset = floor ? 0f : 1.6f;
            yield return null; yield return null;
            ApplySeat();
        }

        /// <summary>Seated visitors are lifted to standing eye height so that tables and panels are where they should be.</summary>
        public void ApplySeat()
        {
            if (!VR) return;
            Vector3 p; float lift = 0;
            if (Session.Seated && Pose(out p, out _)) lift = Mathf.Clamp(1.58f - floorOffset - p.y, 0f, 0.9f);
            space.localPosition = new Vector3(0, floorOffset + lift, 0);
        }

        static bool Pose(out Vector3 p, out Quaternion q)
        {
            var d = InputDevices.GetDeviceAtXRNode(XRNode.CenterEye); p = Vector3.zero; q = Quaternion.identity;
            return d.isValid && d.TryGetFeatureValue(CommonUsages.centerEyePosition, out p) & d.TryGetFeatureValue(CommonUsages.centerEyeRotation, out q);
        }

        void Track()
        {
            Vector3 p; Quaternion q;
            if (VR && Pose(out p, out q)) { cam.transform.localPosition = p; cam.transform.localRotation = q; }
        }

        [BeforeRenderOrder(-30000)]
        void BeforeRender() { Track(); if (VR) { left.ReadPose(); right.ReadPose(); } }

        /// <summary>Stand the visitor on a spot, looking along yaw, whichever way they face in their own room.</summary>
        public void Place(Vector3 feet, float faceYaw)
        {
            Track();
            float headYaw = VR ? cam.transform.localEulerAngles.y : 0;
            transform.rotation = Quaternion.Euler(0, faceYaw - headYaw, 0);
            yaw = 0; pitch = 0; if (!VR) cam.transform.localRotation = Quaternion.identity;
            var off = Head.position - transform.position; off.y = 0;
            transform.position = new Vector3(feet.x, 0, feet.z) - off;
        }

        public void Place(RoomPoint p) { Place(p.pos, p.yaw); }

        /// <summary>A spot in front of the visitor at a comfortable reading height.</summary>
        public Vector3 InFront(float ahead, float side, float height)
        {
            var f = Clear(ahead);
            var p = Head.position + f * ahead + Vector3.Cross(Vector3.up, f) * side; p.y = height; return p;
        }

        /// <summary>Straight ahead, or the nearest direction where a panel would not end up inside a wall.</summary>
        Vector3 Clear(float ahead)
        {
            var f = Vector3.ProjectOnPlane(Head.forward, Vector3.up).normalized; if (f.sqrMagnitude < 0.1f) f = transform.forward;
            foreach (float turn in new[] { 0f, 30f, -30f, 60f, -60f, 90f, -90f, 125f, -125f, 180f }) { var d = Quaternion.Euler(0, turn, 0) * f; if (Free(d, ahead + 0.2f, 0.75f)) return d; }
            return f;
        }

        /// <summary>Is there room for a panel this far away in this direction, without a wall or a table in front of it?</summary>
        public bool Free(Vector3 dir, float far, float half)
        {
            var r = Vector3.Cross(Vector3.up, dir); RaycastHit hit;
            foreach (float side in new[] { -half, 0f, half }) foreach (float up in new[] { -0.42f, 0f, 0.2f })
                { var way = dir * far + r * side + Vector3.up * up; if (Physics.Raycast(new Ray(Head.position, way), out hit, way.magnitude) && hit.collider.GetComponent<Clickable>() == null) return false; }
            return true;
        }

        public bool Aiming(Hand h) { return aiming == h; }

        void Update()
        {
            Track();
            if (Blind) { Aim(null); return; }
            if (VR) { MoveWith(right); MoveWith(left); Turn(); } else Desktop();
            bool menu = left.Menu || right.Menu || mouse.Menu;
            if (menu && !menuWas) WristMenu.I.Toggle();
            menuWas = menu;
        }

        void MoveWith(Hand h)
        {
            if (aiming != null && aiming != h) return;
            if (aiming == null) { if (h.Tracked && h.Stick.y > 0.7f && Mathf.Abs(h.Stick.x) < 0.6f) Aim(h); return; }
            Arc(h);
            if (h.Stick.magnitude < 0.3f || !h.Tracked)
            {
                bool go = canLand && h.Tracked; Aim(null);
                if (go) StartCoroutine(Step(landing));
            }
        }

        void Aim(Hand h)
        {
            aiming = h; arc.enabled = h != null; ring.gameObject.SetActive(false); canLand = false;
        }

        void Arc(Hand h)
        {
            var pts = new List<Vector3>(); Vector3 p = h.Origin, v = h.Direction * 6.5f; canLand = false;
            for (int i = 0; i < 70; i++)
            {
                pts.Add(p); var n = p + v * 0.03f; v += Physics.gravity * 0.03f;
                if (n.y <= 0.01f && v.y < 0)
                {
                    landing = Vector3.Lerp(p, n, Mathf.InverseLerp(p.y, n.y, 0.01f)); landing.y = 0; pts.Add(landing);
                    canLand = RoomInfo.I != null && RoomInfo.I.CanStand(landing); break;
                }
                p = n;
            }
            arc.positionCount = pts.Count; arc.SetPositions(pts.ToArray());
            Ui.Tint(arc, canLand ? new Color(1f, 0.78f, 0.25f, 0.9f) : new Color(0.6f, 0.6f, 0.6f, 0.45f));
            ring.gameObject.SetActive(canLand); ring.position = landing + Vector3.up * 0.015f; ring.rotation = Quaternion.Euler(90, 0, 0);
        }

        IEnumerator Step(Vector3 to)
        {
            Sfx.Play("step", 0.5f);
            yield return Fade.I.To(1, 0.09f);
            var d = to - Feet; d.y = 0; transform.position += d;
            yield return Fade.I.To(0, 0.14f);
            if (Landed != null) Landed();
        }

        void Turn()
        {
            float x = Mathf.Abs(right.Stick.x) > Mathf.Abs(left.Stick.x) ? right.Stick.x : left.Stick.x;
            if (aiming != null) return;
            if (Mathf.Abs(x) < 0.4f) turned = false;
            else if (Mathf.Abs(x) > 0.75f && !turned) { turned = true; transform.RotateAround(Head.position, Vector3.up, 30f * Mathf.Sign(x)); }
        }

        void Desktop()
        {
            if (Input.GetMouseButton(1))
            {
                yaw += Input.GetAxis("Mouse X") * 3f; pitch = Mathf.Clamp(pitch - Input.GetAxis("Mouse Y") * 3f, -80, 80);
                cam.transform.localRotation = Quaternion.Euler(pitch, yaw, 0);
            }
            var f = Vector3.ProjectOnPlane(Head.forward, Vector3.up).normalized; var r = Vector3.Cross(Vector3.up, f);
            var m = f * ((Input.GetKey(KeyCode.W) ? 1 : 0) - (Input.GetKey(KeyCode.S) ? 1 : 0)) + r * ((Input.GetKey(KeyCode.D) ? 1 : 0) - (Input.GetKey(KeyCode.A) ? 1 : 0));
            if (m.sqrMagnitude < 0.01f) return;
            m = m.normalized * 2.2f * Time.deltaTime;
            if (RoomInfo.I == null) return;
            if (RoomInfo.I.CanStand(Feet + m)) transform.position += m;
            else if (RoomInfo.I.CanStand(Feet + new Vector3(m.x, 0, 0))) transform.position += new Vector3(m.x, 0, 0);
            else if (RoomInfo.I.CanStand(Feet + new Vector3(0, 0, m.z))) transform.position += new Vector3(0, 0, m.z);
        }

#if UNITY_EDITOR || UNITY_STANDALONE
        void OnGUI()
        {
            if (!VR) GUI.Label(new Rect(12, Screen.height - 26, 900, 24), "Preview without a headset:  right mouse = look   W A S D = walk   left mouse = click   M = menu");
        }
#endif
    }
}
