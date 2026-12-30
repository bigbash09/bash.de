using UnityEngine;

namespace EDH
{
    /// <summary>Gives the shaders this room's reflections and brightness. Runs in the editor too, so the Scene view looks right.</summary>
    [ExecuteAlways]
    public class SceneLook : MonoBehaviour
    {
        public static SceneLook I;
        public Cubemap cube;
        public float cubeRange = 16f, exposure = 1.27f, ambient = 1f;
        [Range(0.05f, 1.5f)] public float dim = 1f;
        public Vector3 sunDirection; public Color sunColour = Color.black;      // only outdoors, only for things that move

        static readonly int Cube = Shader.PropertyToID("_EDHCube"), Range = Shader.PropertyToID("_EDHCubeRange"),
            Exposure = Shader.PropertyToID("_EDHExposure"), Ambient = Shader.PropertyToID("_EDHAmbient");

        static readonly int LampPos = Shader.PropertyToID("_EDHLampPos"), LampColour = Shader.PropertyToID("_EDHLampColour"), SunDir = Shader.PropertyToID("_EDHSunDir"), SunColour = Shader.PropertyToID("_EDHSunColour");

        void OnEnable() { I = this; Lamp(Vector3.zero, Color.black, 0); Apply(); }
        void OnDisable() { Lamp(Vector3.zero, Color.black, 0); }

        /// <summary>One small moving light, for the hand lamp. Strength 0 switches it off.</summary>
        public static void Lamp(Vector3 at, Color colour, float strength)
        {
            Shader.SetGlobalVector(LampPos, new Vector4(at.x, at.y, at.z, strength > 0 ? 1 : 0)); Shader.SetGlobalVector(LampColour, new Vector4(colour.r, colour.g, colour.b, 0) * strength);
        }

        void Update() { Apply(); }

        void Apply()
        {
            if (cube != null) Shader.SetGlobalTexture(Cube, cube);
            Shader.SetGlobalFloat(Range, cubeRange);
            Shader.SetGlobalFloat(Exposure, exposure * dim);
            Shader.SetGlobalFloat(Ambient, ambient);
            Shader.SetGlobalVector(SunDir, sunDirection); Shader.SetGlobalVector(SunColour, new Vector4(sunColour.r, sunColour.g, sunColour.b, 0));
        }
    }
}
