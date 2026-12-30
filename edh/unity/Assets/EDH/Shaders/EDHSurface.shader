Shader "EDH/Surface"
{
    // Everything solid. With _BAKED the light comes from a baked map; without it (things that move) from the room's reflection cube.
    Properties
    {
        _BaseMap ("Colour map", 2D) = "white" {}
        _BaseColor ("Colour", Color) = (1,1,1,1)
        [NoScaleOffset] _BumpMap ("Normal map", 2D) = "bump" {}
        [NoScaleOffset] _BakedMap ("Baked light", 2D) = "white" {}
        _BakedRange ("Baked light range", Float) = 4
        _Rough ("Roughness", Range(0,1)) = 0.5
        _Metal ("Metal", Range(0,1)) = 0
        _Glow ("Highlight", Range(0,1)) = 0
        _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
        [Toggle(_BAKED)] _UseBaked ("Use baked light", Float) = 0
        [Toggle(_NORMALMAP)] _UseNormal ("Use normal map", Float) = 0
        [Toggle(_CUTOUT)] _UseCutout ("Cut out by alpha", Float) = 0
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Name "EDH"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma shader_feature_local _BAKED
            #pragma shader_feature_local _NORMALMAP
            #pragma shader_feature_local_fragment _CUTOUT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "EDHCommon.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
            TEXTURE2D(_BakedMap); SAMPLER(sampler_BakedMap);
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST; float4 _BaseColor; float _BakedRange; float _Rough; float _Metal; float _Glow; float _Cutoff;
            CBUFFER_END
            struct A { float4 pos : POSITION; float3 n : NORMAL; float4 t : TANGENT; float2 uv : TEXCOORD0; float2 lm : TEXCOORD1; float4 col : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; float3 n : TEXCOORD1; float4 t : TEXCOORD2; float3 w : TEXCOORD3; float ao : TEXCOORD4; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i)
            {
                V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.w = TransformObjectToWorld(i.pos.xyz); o.pos = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n);
                o.t = float4(TransformObjectToWorldDir(i.t.xyz), i.t.w * GetOddNegativeScale()); o.uv = float4(TRANSFORM_TEX(i.uv, _BaseMap), i.lm); o.ao = i.col.r; return o;
            }
            half4 frag(V i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float4 base = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv.xy) * _BaseColor;
                #if defined(_CUTOUT)
                    clip(base.a - _Cutoff);
                #endif
                float3 G = normalize(i.n), N = G, V_ = normalize(GetCameraPositionWS() - i.w);
                #if defined(_NORMALMAP)
                    float3 m = UnpackNormal(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, i.uv.xy)); float3 B = cross(G, i.t.xyz) * i.t.w;
                    N = normalize(m.x * i.t.xyz + m.y * B + m.z * G);
                #endif
                #if defined(_BAKED)
                    float3 irr = SAMPLE_TEXTURE2D(_BakedMap, sampler_BakedMap, i.uv.zw).rgb * _BakedRange;
                    float occ = saturate(EdhLum(irr) / max(EdhLum(EdhCube(G, 7)), 0.02) * 1.2);
                    #if defined(_NORMALMAP)
                        irr *= clamp(EdhLum(EdhCube(N, 6)) / max(EdhLum(EdhCube(G, 6)), 0.01), 0.5, 1.6);
                    #endif
                #else
                    float3 irr = (EdhCube(N, 7) * _EDHAmbient + _EDHSunColour.rgb * saturate(dot(N, _EDHSunDir.xyz))) * i.ao; float occ = i.ao;
                #endif
                irr += EdhLamp(N, i.w) * i.ao;
                float3 c = base.rgb * (1 - _Metal) * irr + EdhSpecular(N, V_, lerp(0.04, base.rgb, _Metal), _Rough, occ);
                c = EdhTonemap(c);
                float rim = 1 - saturate(dot(G, V_));
                c += _Glow * (0.10 + 0.55 * rim * rim) * float3(1.0, 0.72, 0.25);
                return half4(c, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST; float4 _BaseColor; float _BakedRange; float _Rough; float _Metal; float _Glow; float _Cutoff;
            CBUFFER_END
            struct A { float4 pos : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i) { V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.pos.xyz); return o; }
            half4 frag(V i) : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
