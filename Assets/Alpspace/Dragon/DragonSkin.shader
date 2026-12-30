// Skin of the wing, frozen stiff: the low sun comes through it, its veins stand dark, its edges are torn. Colour: r sun reaches it, g near a torn edge, b taut, a distance from the heart.
Shader "Alpspace/DragonSkin" {
Properties { [NoScaleOffset] _MainTex ("Tone R, veins G, tears B", 2D) = "gray" {} _Rush ("The dragon breathes", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
    Pass {
        Cull Off
        AlphaToMask On
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "DragonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half _Rush; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 col : TEXCOORD3; half4 fog : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); half3 n = TransformObjectToWorldNormal(i.normal);
            ws += n * (sin(_Time.y * 1.7 + ws.x * .21 + ws.z * .13) * .5 + sin(_Time.y * 3.1 + ws.z * .4) * .15) * (i.color.g * i.color.g * .55); // only the torn ends still stir
            o.ws = ws; o.pos = TransformWorldToHClip(DragonReach(ws)); o.uv = i.uv; o.n = n; o.col = i.color; o.fog = DragonFog(ws); return o;
        }
        half4 frag(V i, half side : VFACE) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv), w = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv * .31 + .2);
            half gone = i.col.g * 1.12 - (t.b * .72 + w.b * .34) + (w.b < .16 ? .10 : 0), a = saturate(.5 - gone / max(fwidth(gone), .01)); clip(a - .1);
            half3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n); n *= dot(n, v) < 0 ? -1 : 1;
            half face = dot(n, DR_SUN), to = saturate(dot(-v, DR_SUN)); half thin = saturate(.35 + t.r * .75 - t.g * .55) * lerp(.65, 1.15, i.col.b), brink = smoothstep(.22, .0, -gone);
            half3 skin = lerp(half3(.17, .095, .085), half3(.46, .33, .27), t.r * .7 + w.r * .3) * (1 - t.g * .45);
            half3 c = skin * (DR_SUNLIGHT * (saturate(face) * i.col.r) + DR_SHADELIGHT * (1.0 + .35 * n.y));
            c += half3(1.25, .40, .13) * (thin * i.col.r * saturate(-face * 1.2 + .12) * (.55 + 1.3 * to * to * to)); // the sun behind it
            half frost = smoothstep(.45, .8, w.r * .6 + t.r * .4 + n.y * .30 + brink * .35 - .10); c = lerp(c, half3(.80, .78, .88) * (DR_SUNLIGHT * (saturate(face) * i.col.r + saturate(-face) * .25 * i.col.r) + DR_SHADELIGHT), frost * .42);
            half near = saturate(1 - i.col.a * 2.4); c += DR_GREEN * (t.g * (near * near * DragonBeat(_Time.y - i.col.a * 3.2) * .5 + _Rush * 1.4));
            return half4(lerp(c, i.fog.rgb, i.fog.a), a);
        }
        ENDHLSL
    }
} }
