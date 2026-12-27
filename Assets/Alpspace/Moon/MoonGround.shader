// Moon snow: pale and dry, grey dust where nobody rides. The hard low sun draws every little ridge: the grain is lit from the sun's side, so the ground reads at speed.
Shader "Alpspace/MoonGround" {
Properties {
    [NoScaleOffset] _MainTex ("Colour, ice in alpha", 2D) = "white" {}
    [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {}
}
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
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 air : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(MoonReach(o.ws)); o.uv = float4(i.uv, AlpLightUV(i.light)); o.n = TransformObjectToWorldNormal(i.normal); o.air = MoonAir(o.ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy); half3 lit = AlpBakedLight(i.uv.zw), n = normalize(i.n);
            float2 p = n.y > .6 ? i.ws.xz : n.x * n.x > n.z * n.z ? i.ws.zy : i.ws.xy; float2 s = float2(-.0135, .0177); // towards the sun
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .19), d2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .19 + s), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .031 + .31), e2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .031 + .31 + s * .7);
            half sun = saturate(lit.g * 1.6 - .25), away = 1 - saturate(length(_WorldSpaceCameraPos - i.ws) * .011), grain = clamp((d.r - d2.r) * .30 * away + (e.r - e2.r) * .26, -.13, .13); // calm: the ground's own shape has to be read, not its skin. A ridge is bright on the sun's side, dark behind
            half3 v = normalize(_WorldSpaceCameraPos - i.ws); half grey = saturate(1.35 - MoonLum(b.rgb) * 1.6); half ice = smoothstep(.34, .56, b.a + (d.r - .5) * .45);
            half3 a = b.a > .55 ? half3(.90, .94, 1.0) : saturate((b.rgb - half3(.10, .30, .40) * b.a) / (1 - b.a));
            half3 light = MoonKnee(lit * .80, .54, .30); half3 c = a * light * (1 + grain * (.22 + .62 * sun) * (1 + grey) + (d.r - .5) * (.04 + .20 * grey) * away + (e.b - .5) * .35 * grey);
            half glint = frac(d.a * 7 + dot(v, half3(31, 17, 23))); c += half3(1, .97, .92) * (d.a * smoothstep(.88, 1, glint) * saturate(1.2 - length(_WorldSpaceCameraPos - i.ws) * .04) * sun * (1 - grey) * .8);
            UNITY_BRANCH if (ice > .004) {
                half3 m = normalize(n + half3(d.g - .5, 0, e.g - .5) * .12), r = reflect(-v, m); half f = 1 - saturate(dot(m, v)); f *= f; f *= f; half h = saturate(dot(r, MOON_SUN)); h *= h; h *= h; h *= h; h *= h; h *= h;
                half3 k = half3(.05, .24, .32) * (lit + .08) * (.7 + e.g * .8) + MoonMirror(r) * (.10 + .75 * f) + h * h * sun * half3(1, .97, .9); c = lerp(c, k, ice);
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
        #define ALP_META_COLOR(t, c) t.rgb * half3(.84, .86, .90)
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
