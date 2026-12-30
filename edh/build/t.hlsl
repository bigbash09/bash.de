#define STEREO_INSTANCING_ON 1
#define SHADER_API_VULKAN 1
#define EDH_X 1
#define SHADER_STAGE_FRAGMENT 1
#define UNITY_VERSION 202236
#define SHADER_TARGET 30
#define UNITY_COMPILER_DXC 1
#define UNITY_UNIFIED_SHADER_PRECISION_MODEL 1

            
            
            
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST; float4 _BaseColor; float _BakedRange; float _Rough; float _Metal; float _Glow; float _Cutoff;
            CBUFFER_END
            struct A { float4 pos : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i) { V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.pos.xyz); return o; }
            half4 frag(V i) : SV_Target { return 0; }
            