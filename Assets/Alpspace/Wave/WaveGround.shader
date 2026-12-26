// The snow of The Frozen Wave: AlpSnow's snow in storm light; its ice is green sea ice, and with cracks and trapped bubbles in it.
Shader "Alpspace/WaveGround" {
Properties {
    [NoScaleOffset] _MainTex ("Colour, ice in alpha", 2D) = "white" {}
    [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {}
    [NoScaleOffset] _Face ("Face of a wave", 2D) = "gray" {}
    [NoScaleOffset] _Crack ("Cracks R, bubbles G, flaws B", 2D) = "black" {}
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "WaveKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail); TEXTURE2D(_Face); SAMPLER(sampler_Face); TEXTURE2D(_Crack); SAMPLER(sampler_Crack);
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 fog : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.uv = float4(i.uv, AlpLightUV(i.light)); o.n = TransformObjectToWorldNormal(i.normal); o.fog = WaveFog(o.ws); return o;
        }
        half3 Knee(half3 c, half k, half r) { return min(c, k + r * (1 - exp(-max(c - k, 0) / r))); } // bright light bends over softly instead of burning out
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy); half3 lit = AlpBakedLight(i.uv.zw), n = normalize(i.n);
            float2 p = n.y > .6 ? i.ws.xz : n.x * n.x > n.z * n.z ? i.ws.zy : i.ws.xy;
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31);
            half3 v = normalize(_WorldSpaceCameraPos - i.ws), slit = Knee(WaveSnowLight(lit), .42, .36); half ice01 = smoothstep(.34, .56, b.a + (d.r - .5) * .45); // a clean edge: snow or ice, no dirty in between
            half3 white = b.a > .55 ? half3(.90, .94, .95) : saturate((b.rgb - half3(.030, .125, .135) * b.a) / (1 - b.a)); half lum0 = dot(lit, half3(.3, .5, .2));
            half3 a = white * slit; half lum = dot(a, half3(.3, .5, .2));
            half g = saturate(.62 + ((d.r - .5) * .95 + (e.r - .5) * .30) * (.45 + lum * .6));
            half3 snow = a * lerp(half3(.70, .81, .93), half3(1.10, 1.08, 1.04), g);
            half glint = frac(d.a * 7 + dot(v, half3(31, 17, 23))); snow += half3(1, .90, .70) * (d.a * smoothstep(.86, 1, glint) * saturate(1.3 - length(_WorldSpaceCameraPos - i.ws) * .025) * lum * 2.0);
            half back = saturate(dot(-v, WAVE_SUN)); back *= back; back *= back; snow += half3(1, .74, .42) * back * lum * .14;
            half3 c = snow;
            UNITY_BRANCH if (ice01 > .004) { // black ice one can look into: cracks at its skin, more of them and strings of bubbles further down
                float2 deep = v.xz / max(v.y, .30); half3 k = SAMPLE_TEXTURE2D(_Crack, sampler_Crack, i.ws.xz * .105).rgb, k2 = SAMPLE_TEXTURE2D(_Crack, sampler_Crack, (i.ws.zx - deep.yx * .45) * .15 + .37).rgb, k3 = SAMPLE_TEXTURE2D(_Crack, sampler_Crack, (i.ws.xz - deep * .22) * .23 + .71).rgb;
                half4 low = SAMPLE_TEXTURE2D(_Face, sampler_Face, (i.ws.xz - deep * 1.1) * .021 + .4);
                half3 ice = lerp(half3(.003, .026, .030), half3(.018, .19, .165), smoothstep(.25, .85, low.r)) * (lit * 1.25 + half3(.03, .07, .075));
                ice += lit * (half3(.62, .90, .86) * (k.r * k.r * .85 + k.b * .10) + half3(.12, .52, .45) * (k2.r * .50 + k2.b * .10) + half3(.42, .80, .74) * (k3.g * .55 + k2.g * .22));
                half3 m = normalize(n + half3(d.g - .5, 0, e.g - .5) * .10); half f = 1 - saturate(dot(m, v)); f *= f; f *= f; half3 r = reflect(-v, m); r.y = abs(r.y); half3 above = WaveSkyColour(r); above = lerp(above, dot(above, half3(.3, .5, .2)) * half3(.50, 1.05, 1.02), .75); ice = lerp(ice, above * (.22 + lum0 * 1.1), .04 + .46 * f);
                half s = saturate(dot(r, WAVE_SUN)); s *= s; s *= s; s *= s; s *= s; s *= s; s *= s; ice += (half3(.16, .30, .24) * s + half3(1.0, .95, .80) * s * s * s * s * (.5 + d.a)) * saturate(lit.r * 1.5 - .4); // the sun in the ice: a small bright spot in a green shine
                c = lerp(snow, ice, ice01);
            }
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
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
        #define ALP_META_COLOR(t, c) t.rgb * half3(.86, .90, .92)
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
