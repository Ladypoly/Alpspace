// The rest of the sea, frozen as far as one can see. Its light is worked out here. Colour: r how thin the ice is, g foam, b shade, a 1: a flank of our own mountain, which fades like the mountain does.
Shader "Alpspace/WaveSea" {
Properties { [NoScaleOffset] _MainTex ("Face of a wave", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+300" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "WaveKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; half4 col : TEXCOORD2; half4 fog : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(WaveReach(o.ws)); o.n = TransformObjectToWorldNormal(i.normal); o.col = i.color; o.fog = WaveFarFog(o.ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 e = _WorldSpaceCameraPos - i.ws; float l = length(e); half3 v = e / l, n0 = normalize(i.n);
            half4 a = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.ws.xz * .021), b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.ws.zx * .0029 + .3), c2 = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.ws.xz * .00041 + .1);
            half near = saturate(1 - l / 900); half2 g = (a.ba * 2 - 1) * .5 * near + (b.ba * 2 - 1) * .55; half3 n = normalize(n0 + half3(g.x, 0, g.y));
            half sun = saturate(dot(n, WAVE_SUN)) * i.col.b, thin = i.col.r, to = saturate(dot(-v, WAVE_SUN));
            half patch = smoothstep(.40, .70, c2.r * .7 + b.r * .5 - .05); // the hole in the clouds lets the sun reach some of it
            half3 light = WAVE_SHADELIGHT * (.85 + .3 * n.y) + WAVE_SUNLIGHT * sun * (.25 + 1.0 * patch);
            half3 ice = lerp(half3(.012, .075, .090), half3(.10, .50, .42), thin) * (light + WAVE_SUNLIGHT * thin * (.35 + 1.4 * to * to));
            half snow = smoothstep(.50, .78, n0.y * .72 + b.r * .42 + a.r * .18 * near - thin * .6 - .12), foam = smoothstep(.95 - i.col.g, 1.35 - i.col.g, a.g * .55 * near + b.g * .85 + .12);
            half3 c = lerp(ice, half3(.84, .90, .94) * light, max(snow * .92, foam));
            half f = 1 - saturate(dot(n, v)); f *= f; f *= f; half3 r = reflect(-v, n); r.y = abs(r.y); c = lerp(c, WaveSkyColour(r), f * .5 * (1 - max(snow, foam) * .8));
            half s = saturate(dot(r, WAVE_SUN)); s *= s; s *= s; s *= s; s *= s; c += WAVE_SUNLIGHT * s * .7 * (1 - snow * .8);
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }
