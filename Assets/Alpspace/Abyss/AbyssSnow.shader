// The snow of Black Abyss: Alpspace/Snow, and what the ice's glow adds to it in the caves (a picture seen from above: across the canyon, down the mountain).
Shader "Alpspace/AbyssSnow" {
Properties {
    [NoScaleOffset] _MainTex ("Colour, ice in alpha", 2D) = "white" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {}
    [NoScaleOffset] _Glow ("Glow of the ice, root", 2D) = "black" {} _GlowAt ("Its first metre down the mountain, its length, half its width, where this section begins", Vector) = (44, 4612, 116, 0)
    _Own ("Light in the corners, not in a lightmap: the snow on the bridges", Float) = 0
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail); TEXTURE2D(_Glow); SAMPLER(sampler_Glow);
        #define TEXC(u) half4(.5, .5, .5, .5)
        #define TEXD(u) half4(0, 0, .5, .5)
        #include "AbyssKit.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _GlowAt; float _Own; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float4 light : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 p : TEXCOORD1; half3 n : TEXCOORD2; half4 fog : TEXCOORD3; half3 sky : TEXCOORD4; float4 light : TEXCOORD5; float3 eye : TEXCOORD6; half4 own : TEXCOORD7; half4 mood : TEXCOORD8; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.p = i.vertex.xyz; o.pos = TransformWorldToHClip(ws); o.eye = TransformWorldToObject(_WorldSpaceCameraPos);
            o.uv = i.uv; o.n = i.normal; o.fog = AlpFog(ws); o.light.xy = AlpLightUV(i.light.xy); o.own = half4(i.light.rgb * i.light.rgb * 3, AbyssIn(i.vertex.xyz));
            float t = i.uv.x - .5, a = abs(t), u = sign(t) * (a < .42 ? a / .42 * 74 : 74 + (a - .42) / .078 * 122); // back from the picture's own way across the canyon
            o.light.zw = float2(u / _GlowAt.z * .5 + .5, 1 - (_GlowAt.w + (i.uv.y - .01) * 105.1 - 1.5 - _GlowAt.x) / _GlowAt.y);
            o.own.w *= 1 - smoothstep(60, 84, a < .42 ? a / .42 * 74 : 90); // over the shoulders the banks lie under the sky, above the roof
            o.mood = AbyssMood(i.vertex.xyz, o.own.w); o.mood.a *= .72;
            float3 r = reflect(normalize(ws - _WorldSpaceCameraPos), normalize(o.n)); r.y = abs(r.y) + .05; o.sky = AlpSky(normalize(r)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv); half in_ = i.own.w; b = lerp(b, half4(.93, .95, .98, 0), _Own);
            half3 glow = SAMPLE_TEXTURE2D(_Glow, sampler_Glow, i.light.zw).rgb; glow *= glow * 2 * smoothstep(.40, .75, normalize(i.n).y); // the picture is flat: on a steep bank it would be drawn out into stripes
            half3 sun = AlpBakedLight(i.light.xy); glow *= saturate(1.10 - 1.15 * dot(sun, half3(.35, .45, .20))) / (1 + 1.1 * max(0, max(glow.g, glow.b) - .30)); // where the sun lies on the snow the ice adds nothing, and close to a great wall it doesn't burn out
            half3 lit = lerp(sun + glow, i.own.rgb, _Own), day = lit; half lm = dot(lit, half3(.35, .45, .20)); lit = lerp(lit, lerp(lit, half3(.80, .97, 1.10) * lm, .55) * (1.12 + .45 * smoothstep(.02, .25, lm) * (1 - smoothstep(.5, 1.1, lm))), in_); // the eye gets used to the blue in there
            half3 n = normalize(i.n), v = normalize(i.eye - i.p);
            float2 side = n.x * n.x > n.z * n.z ? i.p.zy : i.p.xy, p = n.y > .6 ? i.p.xz : side; lit = max(lit, lerp(half3(.10, .17, .27), half3(.09, .21, .38), in_)); // snow is never black, and under the ice it is blue, not grey
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31);
            half3 a = b.rgb * lit; half lum = dot(a, half3(.3, .5, .2));
            half g = saturate(.60 + ((d.r - .5) * 1.15 + (e.r - .5) * 1.0) * (.35 + lum * .8));
            half3 snow = a * lerp(half3(.62, .74, 1.0), half3(1.12, 1.07, 1.0), g);
            half glint = frac(d.a * 7.0 + dot(v, half3(31, 17, 23))), spark = d.a * smoothstep(.86, 1, glint) * lum;
            half back = saturate(dot(-v, ALP_SUN)); back *= back; back *= back * back;
            snow += lerp(half3(1, .86, .66), half3(.55, .92, 1), in_) * spark * 2.2 + half3(1, .62, .34) * back * lum * .12 * (1 - in_);
            half3 c = snow;
            UNITY_BRANCH if (b.a > .02) { // bare ice: cracks at two depths, the glow under it, snow blown over it in patches
                half f = 1 - saturate(dot(n, v)); f *= f; float2 deep = v.xz / max(v.y, .35);
                half g1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (p - deep * .5) * .13 + .17).g, g2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (p - deep * 1.8) * .055 + .61).g;
                half veins = smoothstep(.52, .86, d.g) * .55 + smoothstep(.50, .82, g1) * .45 + smoothstep(.50, .80, g2) * .30;
                half3 cold = lerp(day, lit * .75, .6 * in_); half3 ice = lerp(b.rgb, half3(.10, .26, .36), .6 * in_) * cold * (.20 + g2 * .5) + cold * half3(.42, .60, .68) * veins * .66 + AbyssGlow(.05 + g2 * .14) * .35 + lerp(i.sky, AbyssGlow(.45), in_) * (.04 + f * .62) * (.35 + lum * .5);
                ice += half3(1, .70, .40) * pow(saturate(dot(normalize(n + (d.ggg - .5) * half3(.35, 0, .35)), normalize(v + ALP_SUN))), 90) * lum * .8 * (1 - in_);
                half drift = smoothstep(.50, .74, e.r * .75 + d.r * .35 - .02); ice = lerp(ice, lit * half3(.80, .88, .97), drift * .75);
                c = lerp(snow, ice, b.a);
            }
            return half4(AbyssAir(AbyssTint(c, i.mood), in_, i.p, i.eye, i.fog.rgb, i.fog.a), 1);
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
        #define ALP_META_COLOR(t, c) t.rgb * half3(.86, .88, .92)
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
