// The mountains on the hut's map table: one mesh, and a picture that knows every corner's height and slope on all of them (tools/table_map.py). The World graph says for
// everything which one turns into which (_TableA, _TableB) and how far it is (_TableMap, 0 to 1): the change spreads from the middle to the rim, turning
// and throwing up snow as it passes. Picture: five in a row, from the upper left; lava, water or lit windows in alpha. _NAME: the plate on the rim instead, whose names
// roll like a drum, one under the other.
Shader "Alpspace/TableMap" {
Properties {
    [NoScaleOffset] _MainTex ("Picture", 2D) = "white" {}
    [NoScaleOffset] _High ("Heights: 512 wide, corner after corner, mountain after mountain", 2D) = "black" {}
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
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D_FLOAT(_High); half4 _LightUp, _LightDown; float _TableMap, _TableA, _TableB;
        #define MAPS 10
        #define ROWS ((MAPS + 4) / 5)
        float2 Sheet(float2 uv, float k) { int n = (int)(k + .5); return (clamp(uv, .002, .998) + float2(n % 5, ROWS - 1 - n / 5)) / float2(5, ROWS); }
        struct In { float4 vertex : POSITION; float3 normal : NORMAL; float4 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; // uv.z: the corner's number, uv.w: how many there are
        void Stand(float corner, float all, float map, out float high, out float3 slope) { int k = (int)(clamp(floor(map + .5), 0, MAPS - 1) * all + corner + .5); float3 q = LOAD_TEXTURE2D_LOD(_High, int2(k % 512, k / 512), 0).xyz; high = q.x; slope = float3(q.y, sqrt(saturate(1 - dot(q.yz, q.yz))), q.z); }
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 fog : TEXCOORD1; half4 light : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(In i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 p = i.vertex.xyz, n = i.normal; float m = saturate(_TableMap);
            #if defined(_NAME)
            o.uv = float4(i.uv.xy, 0, 0);
            #else
            float r = length(p.xz) / 1.1, w = smoothstep(0, 1, saturate(m * 1.7 - r * .7)), mid = w * (1 - w) * 4, turn = mid * .55 * (1 - r) * (1 - r), s, c;
            sincos(turn, s, c); float h0, h1; float3 n0, n1; Stand(i.uv.z, i.uv.w, _TableA, h0, n0); Stand(i.uv.z, i.uv.w, _TableB, h1, n1);
            p.y = lerp(h0, h1, w) + mid * .035 * (1 - r * r); p.xz = float2(p.x * c + p.z * s, p.z * c - p.x * s);
            n = normalize(lerp(n0, n1, w)); o.uv = float4(i.uv.xy, w, r);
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
            half3 glow = (_TableA > 2.5 ? a.a * (1 - w) * a.rgb * a.rgb : 0) + (_TableB > 2.5 ? b.a * w * b.rgb * b.rgb : 0); // it shines in the colour it is painted in
            half lava = (abs(_TableA - 1) < .5 ? a.a * (1 - w) : 0) + (abs(_TableB - 1) < .5 ? b.a * w : 0), lake = (abs(_TableA - 2) < .5 ? a.a * (1 - w) : 0) + (abs(_TableB - 2) < .5 ? b.a * w : 0);
            c += glow * 1.1;
            c += lava * lerp(half3(.75, .07, .005), half3(1.35, .52, .07), lava * flow) * flow;
            half glint = sin(i.uv.x * 310 + sin(i.uv.y * 173 + _Time.y) * 2.6) * sin(i.uv.y * 390 + sin(i.uv.x * 141 - _Time.y * 1.3) * 2.9); c += lake * (.02 + .4 * smoothstep(.72, 1, glint)) * half3(.9, .95, 1); // sun on the water
            #endif
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }
