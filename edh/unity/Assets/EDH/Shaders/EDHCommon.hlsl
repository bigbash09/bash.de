#ifndef EDH_COMMON
#define EDH_COMMON
// Shared look: light baked in Blender, one reflection cube per room, and the same film curve as the Blender renders (AgX).
TEXTURECUBE(_EDHCube); SAMPLER(sampler_EDHCube);
float _EDHCubeRange;    // brightness that 1.0 in the cube stands for
float _EDHExposure;     // room exposure; the light-and-dark study dims it
float _EDHAmbient;
float4 _EDHLampPos;     // a hand lamp: place, and 1 when it is lit
float4 _EDHLampColour;
float4 _EDHSunDir;      // outdoors: straight sunlight for things that move (the ground and houses have it baked in)
float4 _EDHSunColour;

float3 EdhCube(float3 d, float lod) { return SAMPLE_TEXTURECUBE_LOD(_EDHCube, sampler_EDHCube, d, lod).rgb * _EDHCubeRange; }
float EdhLum(float3 c) { return dot(c, float3(0.2126, 0.7152, 0.0722)); }

float3 EdhLamp(float3 N, float3 w)
{
    float3 d = _EDHLampPos.xyz - w; float r2 = dot(d, d);
    return _EDHLampColour.rgb * (_EDHLampPos.w * saturate(dot(N, d) * rsqrt(max(r2, 1e-6))) / (0.03 + r2));
}

float3 EdhTonemap(float3 c)
{
    c = max(c * _EDHExposure, 0);
    const float3x3 toAgx = float3x3(0.842479, 0.0784336, 0.0792237, 0.0423282, 0.878468, 0.0791661, 0.0423757, 0.0784336, 0.879143);
    const float3x3 fromAgx = float3x3(1.19688, -0.0980209, -0.0990297, -0.0528969, 1.15190, -0.0989612, -0.0529716, -0.0980435, 1.15107);
    float3 x = saturate((log2(max(mul(toAgx, c), 1e-6)) + 12.47393) / 16.5);
    float3 x2 = x * x, x4 = x2 * x2;
    x = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232;
    x = pow(max(x, 0), 1.18);                                   // medium high contrast
    float l = EdhLum(x); x = l + 1.12 * (x - l);
    return pow(saturate(mul(fromAgx, x)), 2.2);                 // back to linear for the headset's sRGB buffer
}

float3 EdhSpecular(float3 N, float3 V, float3 f0, float rough, float occlusion)
{
    float nv = saturate(dot(N, V));
    float4 r = rough * float4(-1, -0.0275, -0.572, 0.022) + float4(1, 0.0425, 1.04, -0.04);
    float a = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y;
    float2 ab = float2(-1.04, 1.04) * a + r.zw;
    return EdhCube(reflect(-V, N), rough * 6.0) * (f0 * ab.x + ab.y) * occlusion;
}
#endif
