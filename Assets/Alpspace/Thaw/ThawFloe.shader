// Ice floes on the lake, rocking a little; and birds (_Bird 1) circling over the valley with beating wings.
// floe: colour rgb, a own number. bird: vertex in metres round its middle, colour r how far out on the wing, a own number, uv: circle's middle, uv2: height, radius
Shader "Alpspace/ThawFloe" {
Properties { [NoScaleOffset] _Light ("Light", 2D) = "gray" {} [NoScaleOffset] _Height ("Height", 2D) = "black" {} _Bird ("Birds", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Bird; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 uv2 : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half3 col : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float own = i.color.a * 40, t = _Time.y; float3 p = i.vertex.xyz, ws; half3 c;
            if (_Bird > .5) {
                float a = t * (7.5 / i.uv2.y) + own * 1.7, glide = smoothstep(-.2, .5, sin(t * .45 + own)), beat = sin(t * 9 + own) * (1 - glide) * .8 + .18; // beats its wings, then glides
                p.y += abs(p.x) * beat * i.color.r - (1 - glide) * .06 * sin(t * 9 + own); float bank = .35; p.xy = float2(p.x * cos(bank) + p.y * sin(bank), p.y * cos(bank) - p.x * sin(bank));
                float2 f = float2(-sin(a), cos(a)), r = float2(cos(a), sin(a)); // flies round the circle, its right wing outwards
                float2 xz = i.uv + r * i.uv2.y + r * p.x + f * p.z; ws = float3(xz.x, i.uv2.x + sin(t * .3 + own) * 4 + p.y, xz.y) + ThawAt(); c = lerp(half3(.05, .05, .06), half3(.15, .14, .15), i.color.r) * 1.4;
            } else {
                p.y += sin(t * .7 + own) * .035 + sin(t * .9 + own + p.x * .7) * .03; ws = TransformObjectToWorld(p); half3 lit = ThawLightV(p.xz);
                c = i.color.rgb * (lit * (.70 + .35 * i.normal.y) + half3(.05, .09, .10));
            }
            half4 fog = ThawFog(ws); o.col = lerp(c, fog.rgb, fog.a); o.pos = TransformWorldToHClip(ThawReach(ws)); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return half4(i.col, 1); }
        ENDHLSL
    }
} }
