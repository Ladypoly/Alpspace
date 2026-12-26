// The hollow hill's vault, and the ice in the crevasses: old blue ice that glows from far below and breathes. Colour: r tone (0 deep down), g foot, b ice.
Shader "Alpspace/MoonStone" {
Properties { [NoScaleOffset] _MainTex ("Rock", 2D) = "gray" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "MoonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 air : TEXCOORD2; half3 n : TEXCOORD3; float3 ws : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(MoonReach(o.ws)); o.uv = AlpLightUV(i.light); o.n = TransformObjectToWorldNormal(i.normal); o.col = i.color; o.air = MoonAir(o.ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 g = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws), w = saturate(abs(g) - .28); w *= w; w /= w.x + w.y + w.z; float3 q = i.ws * .143;
            half4 tx = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, q.zy), ty = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, q.xz + .37), tz = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, q.xy + .71), big = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, float2(i.ws.x + i.ws.z, i.ws.y * 1.6 + i.ws.x * .3) * .029);
            half4 t = tx * w.x + ty * w.y + tz * w.z; half wide = smoothstep(30, 100, distance(_WorldSpaceCameraPos, i.ws)); t = lerp(t, big, wide * .85); /* from afar the seven-metre sheet would show as a row of pebbles: a five times bigger one takes over */ half2 ax = tx.xy * 2 - 1, ay = ty.xy * 2 - 1, az = tz.xy * 2 - 1;
            half3 n = normalize(g + (half3(0, ax.y, ax.x) * w.x + half3(ay.x, 0, ay.y) * w.y + half3(az.x, az.y, 0) * w.z) * (1.15 - wide) + ((big.x - .5) * half3(.5, 0, -.5) + half3(0, (big.y - .5) * .5, 0)) * (1 + 1.6 * wide));
            #if defined(LIGHTMAP_ON)
            half3 lit = AlpBakedLight(i.uv), c0 = i.col.rgb;
            #else
            half3 lit = i.col.rgb * ALP_FARLIGHT, c0 = half3(.5, 0, 0);
            #endif
            // the sheet knows only the big shape: the sun is taken out of it and thrown again onto every small face
            half plain = saturate(dot(g, MOON_SUN)), seen = saturate((lit.r - .16) / (max(plain, .12) * .90)), snow = smoothstep(.70, .84, n.y * .75 + g.y * .25 + (t.b - .5) * .30);
            half3 rest = max(lit - MOON_SUNLIGHT * (seen * plain), lit * .10), light = (rest * (.70 + .55 * dot(n, half3(0, .55, 0)) + .45 * saturate(dot(n, v))) + half3(.030, .030, .042)) * t.a + MOON_SUNLIGHT * (saturate(dot(n, MOON_SUN)) * seen * lerp(1, t.a, .6));
            half3 c = lerp(half3(.330, .300, .300) * (.45 + 1.1 * t.b) * lerp(.75, 1.3, c0.r) * (.7 + .6 * big.b), half3(.80, .82, .87), snow) * MoonKnee(light, .60, .30);
            UNITY_BRANCH if (c0.b > .01) {
                half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (abs(g.x) > abs(g.z) ? i.ws.zy : i.ws.xy) * float2(.16, .09)); half f = 1 - saturate(dot(n, v)); f *= f; half3 r = reflect(-v, n);
                half breath = .72 + .28 * sin(_Time.y * .55 + i.ws.z * .03 + i.ws.x * .02), deep = 1 - c0.r;
                half3 ice = half3(.42, .68, .80) * (.55 + d.g * .7) * light + half3(.02, .40, .55) * (smoothstep(.20, .75, deep) * (.25 + 1.1 * t.b * d.g * 2.2) * breath) + MoonMirror(r) * (.08 + .5 * f) * saturate(lit.g * 2 + .15);
                c = lerp(c, ice, c0.b);
            }
            return half4(lerp(c, i.air.rgb, i.air.a), 1);
        }
        ENDHLSL
    }
    Pass {
        Name "META"
        Tags { "LightMode"="Meta" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex metaVert
        #pragma fragment metaFrag
        #define ALP_META_COLOR(t, c) lerp(half3(.36, .33, .35), half3(.40, .64, .74), c.b)
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
