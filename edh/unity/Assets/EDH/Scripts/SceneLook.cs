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

        static readonly int Cube = Shader.PropertyToID("_EDHCube"), Range = Shader.PropertyToID("_EDHCubeRange"),
            Exposure = Shader.PropertyToID("_EDHExposure"), Ambient = Shader.PropertyToID("_EDHAmbient");

        void OnEnable() { I = this; Apply(); }
        void Update() { Apply(); }

        void Apply()
        {
            if (cube != null) Shader.SetGlobalTexture(Cube, cube);
            Shader.SetGlobalFloat(Range, cubeRange);
            Shader.SetGlobalFloat(Exposure, exposure * dim);
            Shader.SetGlobalFloat(Ambient, ambient);
        }
    }
}
