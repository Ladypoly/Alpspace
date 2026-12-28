// A copy of Shaders/AlpActRing.shader in the air of Dragon's Rest.
// Where something can be set off: light on the snow, a low curtain of it, and a spark above that is seen from far away. The same on every mountain. It bursts when a rider goes through, is gone, and grows back.
// uv: round (0 to 1), across or up (0 to 1). uv2 x: 0 on the snow, 1 the curtain, 2 the spark (vertex: its shape; uv2 y: how high its middle floats), 3 a narrow column of light that stands above it all (uv x: -1 to 1 across).
Shader "Alpspace/DragonActRing" {
Properties { _Tint ("Colour", Color) = (1,.55,.03,1) _Core ("Its heart", Color) = (1,.90,.55,1) _T ("Seconds since it went off", Float) = 0 _Back ("Seconds until it is back", Float) = 25 _Wide ("Radius", Float) = 5.6 [HideInInspector] _Lift ("How far it is drawn above the snow (0 only to compare)", Float) = 1 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-3" "DisableBatching"="True" "IgnoreProjector"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off Offset -1, -1
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../DragonKit.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Tint, _Core; float _T, _Back, _Wide, _Lift; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 kind : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 on : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            bool waits = _T < .001; float back = smoothstep(_Back - 1.6, _Back - .1, _T), hit = waits ? 0 : saturate(_T / .7), here = waits ? 1 : max(1 - hit, back); if (!waits && back > 0) hit = 0;
            float3 p = i.vertex.xyz; float k = i.kind.x, gone = 1; half lit = 1;
            if (k > 2.5) {
                float3 mid = TransformObjectToWorld(float3(0, 0, 0)), to = _WorldSpaceCameraPos - mid; float l = max(length(to.xz), .01); float3 side = float3(to.z, 0, -to.x) / l; lit = smoothstep(14, 40, l); // only a sign from afar
                float high = 20 * i.uv.y * (waits ? 1 : back > 0 ? back : 1 + hit * .15); float3 at = mid + side * (i.uv.x * (.22 + min(l, 220) * .0035) * (1 + hit * .5)) + float3(0, high, 0); p = TransformWorldToObject(at);
            } else if (k > 1.5) {
                float3 mid = TransformObjectToWorld(float3(0, i.kind.y * .62 + .2 * sin(_Time.y * 1.7) + hit * 5, 0)), eye = TransformWorldToObjectDir(_WorldSpaceCameraPos - mid, false); float l = length(mid - _WorldSpaceCameraPos);
                float a = atan2(-eye.x, eye.z) + .75 * sin(_Time.y * 1.6) + hit * 9, s = sin(a), c = cos(a), beat = 1 + .07 * sin(_Time.y * 3.1); // turned to the rider, swaying
                float size = .40 * beat * (waits ? 1 : back > 0 ? back : 1 + hit * .5); gone = 1 - smoothstep(90, 150, l); lit = .72 + .28 * abs(i.normal.x * c + i.normal.z * s); p = float3(p.x * c - p.z * s, p.y, p.x * s + p.z * c) * size; p.y += i.kind.y * .62 + .2 * sin(_Time.y * 1.7) + hit * 5;
            } else { if (k < .5 && !waits) here = back; /* the wave that runs out over the snow takes its place at once: two sheets never lie on one another */ p.xz *= 1 + hit * .22; if (k > .5) p.y += i.uv.y * (2.3 + .45 * sin(i.uv.x * 25.13 + _Time.y * 1.4) + hit * .8) * (waits ? 1 : back > 0 ? back : 1); }
            float3 ws = TransformObjectToWorld(p); float d = max(length(ws - _WorldSpaceCameraPos), .01);
            float4 lift = 0; if (k < 1.5) { float3 e = (_WorldSpaceCameraPos - ws) / d; lift = TransformWorldToHClip(ws + e * min(_Lift * (.10 + d * .006) / max(e.y, .05), d * .2)); } // only its depth comes nearer, more so from afar, where the snow is a coarser mesh: the snow never comes through (as in AlpActSoft)
            o.pos = TransformWorldToHClip(ws); if (k < 1.5) o.pos.z = lift.z / lift.w * o.pos.w; o.uv = float4(i.uv, k, 0); o.fog = DragonFog(ws);
            o.on = half4(here * (k > 2.5 ? lit : k > 1.5 ? gone : smoothstep(2, 9, d)), hit, lit, 0); return o; // the curtain opens before the eyes
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half on = i.on.x, a; half3 c; float u = i.uv.x, v = i.uv.y;
            if (i.uv.z > 2.5) { half s = 1 - abs(u); s *= s; a = s * pow(max(1 - v, 0), 1.6) * (.80 + .10 * sin(v * 22 - _Time.y * 2.6)) * on; c = lerp(_Tint.rgb, _Core.rgb, s * .6) * 1.15; }
            else if (i.uv.z > 1.5) { c = lerp(_Tint.rgb, _Core.rgb, saturate(v * v)) * (.70 + .6 * i.on.z); a = on * .96; }
            else if (i.uv.z > .5) { half r = .5 + .5 * sin(u * 150.8 + _Time.y * 1.4) * sin(u * 25.13 - _Time.y * .8); a = (1 - v) * (1 - v) * (.36 + .50 * r * r) * on; c = lerp(_Tint.rgb, _Core.rgb, r * r * .5) * 1.1; }
            else { // rings run inwards, a bright edge, eight strokes that turn
                half edge = smoothstep(.80, .90, v) * (1 - smoothstep(.95, 1, v)), wave = frac(v * 1.5 + _Time.y * .45); wave = wave * wave * wave; half stroke = smoothstep(.40, .47, abs(frac(u * 8 + _Time.y * .06) - .5)) * step(.62, v) * step(v, .77);
                a = saturate(edge + wave * .60 * v + stroke * .95 + v * v * .22) * on; c = lerp(_Tint.rgb, _Core.rgb, edge * .55 + stroke * .4) * (1 + i.on.y); }
            c = lerp(c, i.fog.rgb, i.fog.a * .5); return half4(c * a, a * .86);
        }
        ENDHLSL
    }
} }
