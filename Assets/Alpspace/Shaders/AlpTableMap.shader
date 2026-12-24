// The mountains on the hut's map table: one mesh whose corners know their height on both (tools/table_map.py). _TableMap, set for everything by the
// World graph, runs from 0 (the first) to 1 (the second): the change spreads from the middle to the rim, turning and throwing up snow as it passes.
// Picture: left half the first, right half the second, lava in alpha. _NAME: the plate on the rim instead, whose names roll like a drum.
Shader "Alpspace/TableMap" {
Properties {
    [NoScaleOffset] _MainTex ("Picture", 2D) = "white" {}
    [Toggle(_NAME)] _Name ("The name plate", Float) = 0
    _LightUp ("Light from above (linear)", Vector) = (.50,.40,.32,0)
    _LightDown ("Light from below (linear)", Vector) = (.17,.13,.10,0)
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma shader_feature_local _NAME
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); half4 _LightUp, _LightDown; float _TableMap;
        struct In { float4 vertex : POSITION; float3 normal : NORMAL; float4 uv : TEXCOORD0; float2 n2 : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID }; // uv.z: height on the second mountain, n2: its slope there
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 fog : TEXCOORD1; half4 light : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(In i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 p = i.vertex.xyz, n = i.normal; float m = saturate(_TableMap);
            #if defined(_NAME)
            o.uv = float4(i.uv.xy, 0, 0);
            #else
            float r = length(p.xz) / 1.1, w = smoothstep(0, 1, saturate(m * 1.7 - r * .7)), mid = w * (1 - w) * 4, turn = mid * .55 * (1 - r) * (1 - r), s, c;
            sincos(turn, s, c); p.y = lerp(p.y, i.uv.z, w) + mid * .035 * (1 - r * r); p.xz = float2(p.x * c + p.z * s, p.z * c - p.x * s);
            n = normalize(lerp(n, float3(i.n2.x, sqrt(saturate(1 - dot(i.n2, i.n2))), i.n2.y), w)); o.uv = float4(i.uv.xy, w, r);
            #endif
            float3 ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(ws); n = TransformObjectToWorldNormal(n);
            o.light = half4(lerp(_LightDown.rgb, _LightUp.rgb, n.y * .5 + .5) * (1 + .22 * dot(n, float3(.45, 0, .9))), 1); o.fog = AlpFog(ws); return o; // the windows are ahead
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half3 c;
            #if defined(_NAME)
            half m = saturate(_TableMap); // rows are counted from the top
            c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, float2(i.uv.x, (i.uv.y + 1 - m) * .5)).rgb * .9;
            #else
            float2 uv = i.uv.xy * float2(.5, 1); half4 a = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv), b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv + float2(.5, 0));
            half w = i.uv.z, mid = w * (1 - w) * 4; c = lerp(a.rgb, b.rgb, w); c = lerp(c, half3(.92, .95, 1), mid * .8) * i.light.rgb;
            half flow = .72 + .28 * sin(i.uv.w * 46 - _Time.y * 1.6 + sin(i.uv.x * 60 + i.uv.y * 47) * 1.1);
            c += b.a * w * lerp(half3(.75, .07, .005), half3(1.35, .52, .07), b.a * flow) * flow;
            #endif
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }
