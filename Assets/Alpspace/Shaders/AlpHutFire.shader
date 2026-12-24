// Everything in the hut that burns, floats or shines soft, in one draw: flames, sparks, lamp halos, dust in the sun and steam. Cards turn to the
// eye here in the vertex shader. TEXCOORD1: this corner's offset from its card's centre, in metres. Colour r: 0 flame, .25 spark,
// .5 halo, .75 dust, 1 steam; g: phase; b: strength. Not static, not lightmapped, never baked.
Shader "Alpspace/HutFire" {
Properties {
    [NoScaleOffset] _MainTex ("Four flames, on black, cover in alpha", 2D) = "black" {}
    [NoScaleOffset] _Detail ("Hut detail picture, for the flicker", 2D) = "gray" {}
    _Flame ("Flame brightness", Range(0,3)) = 1.1
    _Halo ("Halo brightness", Range(0,2)) = 1
    _Steam ("Steam brightness", Range(0,2)) = 1
    _Dust ("Dust brightness", Range(0,2)) = 1
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+5" "IgnoreProjector"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        CBUFFER_START(UnityPerMaterial) half _Flame, _Halo, _Dust, _Steam; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float kind = round(i.color.r * 4), ph = i.color.g * 6.283, T = _Time.y; float2 q = i.light; half b = i.color.b;
            float3 c = TransformObjectToWorld(i.vertex.xyz - float3(q, 0));
            half3 col = half3(1, .62, .28) * _Halo; // halo
            if (kind == 1) { float l = frac(T * .32 + i.color.g); c.y += l * 1.1 - .45; c.x += sin(l * 9 + ph) * .10 * l; c.z += cos(l * 7 + ph * 2) * .10 * l; q *= 1 - l * .6; col = half3(3, 1.3, .35) * (1 - l) * saturate(l * 12); }
            if (kind == 3) { c += float3(sin(T * .11 + ph), sin(T * .083 + ph * 1.7), sin(T * .097 + ph * 2.3)) * .22; col = half3(1, .8, .52) * _Dust * (.55 + .45 * sin(T * .8 + ph * 5)); }
            if (kind == 4) { float l = frac(T * .21 + i.color.g); c.y += l * .26; c.x += sin(l * 5 + ph) * .03 * l; q *= .55 + l; col = half3(.62, .60, .58) * _Steam * sin(l * 3.1416) * (1 - .4 * l); }
            if (kind == 0) { q.x *= 1 + .05 * sin(T * 5.1 + ph); q.y *= 1 + .07 * sin(T * 6.7 + ph * 2) + .04 * sin(T * 11.3 + ph); col = _Flame; }
            if (kind == 2 && ph < .1) b *= .88 + .08 * sin(T * 7.3) + .05 * sin(T * 12.7); // the fire's own glow
            float3 d = _WorldSpaceCameraPos - c; float l = length(d); if (kind == 0) d.y = 0; d = normalize(d);
            float3 s = normalize(cross(float3(0, 1, 0), d)), u = kind == 0 ? float3(0, 1, 0) : cross(d, s);
            if (kind == 2) c += d * .05;
            o.pos = TransformWorldToHClip(c - s * q.x + u * q.y);
            o.uv = float4(i.uv, sign(i.light.x) * .5 + .5, kind); o.col = half4(col * b * saturate((l - .15) * 2), i.color.g);
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            if (i.uv.w < .5) {
                float2 n = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, float2(i.uv.z * .35 + i.col.a, i.uv.y * .28 - _Time.y * .42)).ab - .5; // rises through the flame and bends it
                float x = saturate(i.uv.z + n.x * .34 * i.uv.y), y = saturate(i.uv.y + n.y * .16 * i.uv.y);
                half4 f = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, float2(i.uv.x + (clamp(x, .02, .98) - i.uv.z) * .25, y));
                return half4(f.rgb * i.col.rgb, f.a);
            }
            half r = saturate(1 - length(i.uv.xy * 2 - 1));
            return half4(i.col.rgb * (i.uv.w > 1.5 && i.uv.w < 2.5 ? r * r : r), 0);
        }
        ENDHLSL
    }
} }
