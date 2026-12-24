// The bank of loose snow a moving board pushes up round itself. The lumps belong to the slope, so the board drives through them.
// The object's z scale is the height of the bank; its y scale past 1 says how much sun reaches it (1 shade, 1.1 full sun).
Shader "Alpspace/Plough" {
Properties { [NoScaleOffset] _Noise ("Crumbs: height R, light G, open B", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-15" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite On Cull Back
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_Noise); SAMPLER(sampler_Noise);
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; half2 k : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 up = float3(m._m02, m._m12, m._m22); float tall = length(up);
            float3 flatAt = TransformObjectToWorld(float3(i.vertex.xy, 0));
            half2 big = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, flatAt.xz * .34, 5).rg, lump = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, flatAt.xz * .71, 3).rg; float high = .15 + .9 * big.r + .75 * lump.r;
            o.ws = flatAt + up * (i.vertex.z * high) + (TransformObjectToWorldDir(float3(i.normal.xy, 0), false) * ((lump.r + big.r - .8) * .14)); o.pos = TransformWorldToHClip(o.ws);
            o.n = normalize(mul((float3x3)m, float3(i.normal.xy * max(tall, .05), i.normal.z / max(tall, .05)))); // steeper when it stands higher
            o.k = half2(i.color.r * saturate(tall * 3), saturate((length(float3(m._m01, m._m11, m._m21)) - 1) * 10)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 a = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.ws.xz * .714).rgb, b = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.ws.zx * 1.9 + .37).rgb;
            half3 n = normalize(i.n); half open = a.b * (.6 + .4 * b.b), sun = saturate(dot(n, ALP_SUN) * .55 + .19) * (a.g * 1.35 + b.g * .65) * i.k.y;
            half3 c = half3(1.02, .80, .55) * min(sun, 1) + half3(.19, .26, .45) * (.45 + .6 * open);
            half solid = i.k.x * 1.25 + (a.r - .5) * .9 + (b.r - .5) * .3;
            return half4(c, smoothstep(.38, .52, solid));
        }
        ENDHLSL
    }
} }
