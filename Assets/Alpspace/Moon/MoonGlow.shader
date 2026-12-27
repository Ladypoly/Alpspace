// All that shines or drifts, in one draw a section. uv: corner -1 to 1. uv1.x: kind (0 lamp's shine, 1 vapour, 2 geyser, 3 pane of glass, 4 light through a hole) plus a number of its own below 1; uv1.y: size in metres. Colour: hue, alpha: what the kind needs.
Shader "Alpspace/MoonGlow" {
Properties { [NoScaleOffset] _MainTex ("Four puffs R G, shine B", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "MoonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 k : TEXCOORD2; /* x: 0 shine, 1 puff, 2 pane, 3 ray; yzw: */ UNITY_VERTEX_OUTPUT_STEREO };
        float Hash(float a) { return frac(sin(a * 127.1) * 43758.55); }
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float t = _Time.y; float3 cam = _WorldSpaceCameraPos, ws = TransformObjectToWorld(i.vertex.xyz); float kind = floor(i.light.x + .001), own = i.light.x - kind, size = i.light.y; o.uv = i.uv; o.k = 0;
            if (kind > 2.5) {
                float3 v = ws - cam; float l = max(length(v), .01); v /= l; half3 n = normalize(TransformObjectToWorldNormal(i.normal)); o.pos = TransformWorldToHClip(MoonReach(ws)); half face = abs(dot(n, v));
                if (kind > 3.5) { o.k.x = 3; o.col = half4(i.color.rgb * (smoothstep(.05, .5, face) * smoothstep(2, 10, l) * (1 - smoothstep(170, 240, l)) * .34), 0); return o; }
                half f = 1 - face; f *= f; if (dot(n, v) > 0) n = -n; half3 r = reflect(v, n); half s = saturate(dot(r, MOON_SUN)); s *= s; s *= s; s *= s; s *= s; half a = saturate(i.color.a * .55 + f * f * .30);
                o.k.x = 2; o.col = half4(i.color.rgb * a * .30 + MoonMirror(r) * (.05 + f * .35) + s * half3(.26, .25, .24), a * .55); return o;
            }
            half4 col = i.color; float turn = own * 6.28, a = 1, wide = 1, tall = 1;
            if (kind < .5) { // a lamp's shine
                float how = i.color.a; if (how > .62) { float p = frac(own - t * 1.1); a = .45 + .65 * smoothstep(0, .16, p) * exp(-p * 3.2); } else if (how > .37) { float p = frac(t * .75 + own); a = .25 + 1.0 * smoothstep(.0, .20, p) * smoothstep(.55, .20, p); } else if (how > .12) { float s = t * .9 + own * 90, i0 = floor(s), k = smoothstep(0, 1, s - i0); a = lerp(Hash(i0 + own * 7), Hash(i0 + 1 + own * 7), k); a = lerp(.40, 1, smoothstep(.25, .75, a)); /* a tired lamp swells and sinks: nothing on this map may flash */ }
                turn = 0; o.k.x = 0; float l = length(ws - cam); a *= smoothstep(max(size * 1.6, .6), max(size * 7, 2.5), l); /* gone before it could fill the view: one that is only cut off up close flashes over the whole picture as the rider goes through */ ws += normalize(cam - ws) * min(min(size * .35, 2.5), l * .3); size = max(size, l * .004); a *= lerp(1, .6, saturate(l / 900)); col = half4(col.rgb * a, 0);
            } else if (kind < 1.5) { // vapour that rises out of the deep and breathes
                float high = i.color.a * 60, p = frac(t * .055 + own * 7.13), breath = .55 + .45 * sin(t * .55 + ws.z * .03 + ws.x * .02);
                ws.y += p * high; ws.x += sin(t * .23 + own * 40 + p * 3) * size * .5; size *= .65 + 1.15 * p; float l = length(ws - cam); a = smoothstep(0, .22, p) * smoothstep(1, .45, p) * (.10 + .24 * breath) * smoothstep(3, 14, l) * smoothstep(size * .4, size * 1.1, l) * (1 - smoothstep(420, 620, l)); turn += t * .05 * (own > .5 ? 1 : -1);
                half low = 1 - smoothstep(0, .55, p); o.k.x = 1; o.k.yz = half2(step(.5, frac(own * 3.7)), step(.5, frac(own * 7.9))); col = half4(lerp(half3(.46, .48, .62), col.rgb, .25 + .75 * low) * a * (1 + low * .9), a * (.75 - .5 * low));
            } else { // water that freezes as it flies: thrown up, it hangs, it falls as glitter
                float v0 = i.color.a * 40, life = 2 * v0 / 5.4, place = Hash(floor(ws.z * .125) + floor(ws.x * .125) * 7), k = .80 + .20 * sin(t * .5 + place * 6.28), p = frac(t / life + own), s = p * life; v0 *= sqrt(k);
                float2 off = float2(Hash(own * 91.7) - .5, Hash(own * 37.3) - .5); ws.y += max(v0 * s - 2.7 * s * s, 0); ws.xz += off * s * 1.15; size *= .30 + s * .62; float l = length(ws - cam);
                a = smoothstep(0, .04, p) * smoothstep(1, .55, p) * .62 * smoothstep(2, 9, l) * smoothstep(size * .4, size * 1.1, l) * (1 - smoothstep(600, 800, l)); tall = lerp(2.0, 1, smoothstep(0, .3, p)); turn *= smoothstep(0, .3, p); o.k.x = 1; o.k.yz = half2(step(.5, frac(own * 5.3)), step(.5, frac(own * 9.1)));
                half low = 1 - smoothstep(0, .12, p); col = half4(lerp(half3(.86, .90, 1.0), half3(.35, .85, 1.0), low) * a, a * .85);
            }
            float4 c = TransformWorldToHClip(MoonReach(ws)); float far = length(ws - cam); if (far > 1180 * AlpShort() && !AlpLongView()) size *= c.w / far; float sn, cs; sincos(turn, sn, cs); float2 q = i.uv * float2(wide, tall); q = float2(q.x * cs - q.y * sn, q.x * sn + q.y * cs); c.xy += q * float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11) * size; if (a < .003) c = float4(0, 0, -5, 1); o.pos = c; o.col = col; return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            if (i.k.x > 2.5) { half e = 1 - i.uv.y * i.uv.y; return i.col * (e * e * smoothstep(0, .10, i.uv.x) * smoothstep(1, .25, i.uv.x)); }
            if (i.k.x > 1.5) return i.col;
            if (i.k.x > .5) { half2 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, (i.uv * .49 + .5 + i.k.yz) * .5).rg; return half4(i.col.rgb * (t.g * .75 + .35), i.col.a) * t.r; }
            half r = saturate(1 - dot(i.uv, i.uv)); half c = r * r; return half4(i.col.rgb * (c * c * .55 + c * c * c * c * c * c * 1.8), 0);
        }
        ENDHLSL
    }
} }
