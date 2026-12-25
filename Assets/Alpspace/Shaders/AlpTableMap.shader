// The mountains on the hut's map table: one mesh whose corners know their height on all three (tools/table_map.py). The World graph says for
// everything which one turns into which (_TableA, _TableB) and how far it is (_TableMap, 0 to 1): the change spreads from the middle to the rim, turning
// and throwing up snow as it passes. Picture: two and two, from the upper left; lava or water in alpha. _NAME: the plate on the rim instead, whose names
// roll like a drum, one under the other.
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
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); half4 _LightUp, _LightDown; float _TableMap, _TableA, _TableB;
        #define MAPS 3
        float2 Sheet(float2 uv, float k) { return clamp(uv, .002, .998) * .5 + float2(k > .5 && k < 1.5 ? .5 : 0, k < 1.5 ? .5 : 0); }
        struct In { float4 vertex : POSITION; float3 normal : NORMAL; float4 uv : TEXCOORD0; float4 n2 : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID }; // uv.zw: height on the second and the third mountain, n2: their slopes there
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 fog : TEXCOORD1; half4 light : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(In i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 p = i.vertex.xyz, n = i.normal; float m = saturate(_TableMap);
            #if defined(_NAME)
            o.uv = float4(i.uv.xy, 0, 0);
            #else
            float r = length(p.xz) / 1.1, w = smoothstep(0, 1, saturate(m * 1.7 - r * .7)), mid = w * (1 - w) * 4, turn = mid * .55 * (1 - r) * (1 - r), s, c;
            sincos(turn, s, c); float3 high = float3(p.y, i.uv.zw), first = n;
            float3 slope[MAPS] = { first, float3(i.n2.x, sqrt(saturate(1 - dot(i.n2.xy, i.n2.xy))), i.n2.y), float3(i.n2.z, sqrt(saturate(1 - dot(i.n2.zw, i.n2.zw))), i.n2.w) }; int from = clamp((int)(_TableA + .5), 0, MAPS - 1), to = clamp((int)(_TableB + .5), 0, MAPS - 1);
            p.y = lerp(high[from], high[to], w) + mid * .035 * (1 - r * r); p.xz = float2(p.x * c + p.z * s, p.z * c - p.x * s);
            n = normalize(lerp(slope[from], slope[to], w)); o.uv = float4(i.uv.xy, w, r);
            #endif
            float3 ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(ws); n = TransformObjectToWorldNormal(n);
            o.light = half4(lerp(_LightDown.rgb, _LightUp.rgb, n.y * .5 + .5) * (1 + .22 * dot(n, float3(.45, 0, .9))), 1); o.fog = AlpFog(ws); return o; // the windows are ahead
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half3 c;
            #if defined(_NAME)
            float y = i.uv.y - smoothstep(0, 1, saturate(_TableMap)), row = y < 0 ? _TableB : _TableA; y = (clamp(frac(y), .004, .996) + MAPS - 1 - row) / MAPS; // rows are counted from the top
            c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, float2(i.uv.x, y)).rgb * .9;
            #else
            half4 a = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, Sheet(i.uv.xy, _TableA)), b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, Sheet(i.uv.xy, _TableB));
            half w = i.uv.z, mid = w * (1 - w) * 4; c = lerp(a.rgb, b.rgb, w); c = lerp(c, half3(.92, .95, 1), mid * .8) * i.light.rgb;
            half flow = .72 + .28 * sin(i.uv.w * 46 - _Time.y * 1.6 + sin(i.uv.x * 60 + i.uv.y * 47) * 1.1);
            half lava = (abs(_TableA - 1) < .5 ? a.a * (1 - w) : 0) + (abs(_TableB - 1) < .5 ? b.a * w : 0), lake = (_TableA > 1.5 ? a.a * (1 - w) : 0) + (_TableB > 1.5 ? b.a * w : 0);
            c += lava * lerp(half3(.75, .07, .005), half3(1.35, .52, .07), lava * flow) * flow;
            half glint = sin(i.uv.x * 310 + sin(i.uv.y * 173 + _Time.y) * 2.6) * sin(i.uv.y * 390 + sin(i.uv.x * 141 - _Time.y * 1.3) * 2.9); c += lake * (.02 + .4 * smoothstep(.72, 1, glint)) * half3(.9, .95, 1); // sun on the water
            #endif
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }
