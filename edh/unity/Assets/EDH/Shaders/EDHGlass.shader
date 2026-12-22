Shader "EDH/Glass"
{
    Properties { _BaseColor ("Tint", Color) = (0.9,0.95,0.94,0.10) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "EDHCommon.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseColor;
            CBUFFER_END
            struct A { float4 pos : POSITION; float3 n : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 pos : SV_POSITION; float3 n : TEXCOORD0; float3 w : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i) { V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.w = TransformObjectToWorld(i.pos.xyz); o.pos = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 frag(V i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 V_ = normalize(GetCameraPositionWS() - i.w), N = normalize(i.n); N = dot(N, V_) < 0 ? -N : N;
                float f = 0.04 + 0.96 * pow(1 - saturate(dot(N, V_)), 5); float a = saturate(_BaseColor.a + f);
                return half4(EdhTonemap(EdhCube(reflect(-V_, N), 1)) * f + _BaseColor.rgb * _BaseColor.a * 0.25, a * 0.8);
            }
            ENDHLSL
        }
    }
}
