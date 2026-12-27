// What is picked up on the way down, snowballs and snowmen (tools/snow_items.py): colour in the corners, whose alpha says what it is made of:
// 1 glows by itself, .5 enamel, .25 dull, 0 snow. Lit by the same sun and sky as the boards; turning and hovering happen here.
Shader "Alpspace/Item" {
Properties { _Spin ("Hoop: turns a second; the medal sways", Float) = 0 _Hover ("Hovers, metres", Float) = 0 _Lean ("Leans into the wind (snowmen), metres", Float) = 0 _Lift ("Own light, for the HUD", Range(0,1)) = 0 _Probe ("Lit by the probes round it", Range(0,1)) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/AmbientProbe.hlsl" // SampleSH: the light of the probes
        CBUFFER_START(UnityPerMaterial) half _Spin, _Hover, _Lean, _Lift, _Probe; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half3 lit : TEXCOORD0; half4 shine : TEXCOORD1; half4 fog : TEXCOORD2; float3 at : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p = i.vertex.xyz, n = i.normal, home = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23); half own = frac(dot(home, float3(.13, .07, .17))) * 6.283;
            half hoop = step(.9, i.color.a); // the hoops of light go the other way round, faster
            float a = _Spin > 0 ? sin(_Time.y * 1.7 + own) * .55 : 0, s = sin(a), c = cos(a);
            if (_Spin > 0) { p.xz = float2(c * p.x + s * p.z, c * p.z - s * p.x); n.xz = float2(c * n.x + s * n.z, c * n.z - s * n.x); }
            p.y += sin(_Time.y * 2.1 + own) * _Hover; half up = saturate(p.y * .6); p.x += sin(_Time.y * 1.3 + own) * _Lean * up * up;
            if (_Hover > 0) p *= smoothstep(1.2, 6.5, distance(home, _WorldSpaceCameraPos)); // drawn in just before the eye goes through: a medal over the whole view for one frame is a flash
            float3 ws = TransformObjectToWorld(p); half3 N = TransformObjectToWorldNormal(n), v = normalize(GetCameraPositionWS() - ws), h = normalize(v + ALP_SUN);
            half glow = hoop, shiny = saturate(1 - abs(i.color.a - .5) * 8), snow = step(i.color.a, .1), sun = saturate(dot(N, ALP_SUN) * lerp(.9, .72, snow) + lerp(.1, .28, snow));
            half3 light = half3(1.05, .86, .62) * sun + lerp(half3(.40, .46, .62), half3(.38, .50, .74), N.y * .5 + .5);
            light = lerp(light, SampleSH(N) * 1.3, _Probe * .7); half rim = pow(1 - saturate(dot(N, v)), 3);
            o.lit = i.color.rgb * lerp(light * .95, 1, _Lift) * (1 - glow) + i.color.rgb * glow * (1.15 + .35 * sin(_Time.y * 5 + own + p.y * 4));
            o.shine = half4(shiny * (half3(1, .92, .78) * pow(saturate(dot(N, h)), 60) * 1.6 + rim * half3(.34, .44, .60)) + snow * rim * half3(.10, .15, .24), snow);
            o.fog = AlpFog(ws) * (1 - _Lift); o.at = i.vertex.xyz * 90; o.pos = TransformWorldToHClip(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 c = i.lit + i.shine.rgb;
            float3 cell = floor(i.at); half grain = frac(sin(dot(cell, float3(12.99, 78.23, 37.72))) * 43758.55); c *= 1 - i.shine.a * (.10 * grain - .02); // packed snow, not plastic
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
