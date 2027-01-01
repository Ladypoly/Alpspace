// The standing names on the board TRICK SCHOOL: one mesh of letters out of Anton's own sheet. Each letter knows for which page and which player it is there and when it turns dark on gold.
// UV0: sheet, kind, page; UV1: place, 1 keyboard 0 headset -1 both, gold.
Shader "Alpspace/SchoolWords" {
Properties { [NoScaleOffset] _MainTex ("Letters", 2D) = "black" {} [NoScaleOffset] _Table ("Where things lie", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" "DisableBatching"="True" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off
        HLSLPROGRAM
        #pragma target 4.5
        #pragma multi_compile_instancing
        #pragma vertex vert
        #pragma fragment frag
        #include "AlpSchool.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 vertex : POSITION; float4 uv : TEXCOORD0; float4 q : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 col : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float kind = i.uv.z, page = i.uv.w, slot = i.q.x, keys = i.q.y;
            bool on = (page < -.5 || abs(page - _SchoolPage) < .5) && (keys < -.5 || abs(keys - _SchoolKeys) < .5) && (kind < 5.5 || abs(slot - _SchoolRadio) < .5); if (!on) { o.pos = float4(2, 2, 2, 1); return o; }
            bool tab = abs(kind - 1) < .5, tile = abs(kind - 2.5) < .6, sel = tab ? abs(slot - _SchoolPage) < .5 : tile ? abs(slot - _SchoolPick) < .5 : abs(kind - 4) < .5 ? abs(slot - _SchoolSteer) < .5 : abs(kind - 5) < .5 ? _SchoolSteady > .5 : kind > 5.5 && _SchoolRadio > .5;
            float3 p = i.vertex.xyz; p.z -= sel ? (tab ? .012 : tile ? .014 : 0) : 0; float3 ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(ws); o.uv = i.uv.xy; o.fog = AlpFog(ws);
            o.col = (sel && abs(kind - 3) > .5 ? INK : i.q.z > .5 ? GOLD : CREAM) * SchoolLight(p, float3(0, 0, -1)); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half d = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).a, w = max(fwidth(d) * .7, .02); return half4(lerp(i.col, i.fog.rgb, i.fog.a), smoothstep(.49 - w, .49 + w, d)); }
        ENDHLSL
    }
} }
