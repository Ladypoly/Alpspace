// The fog that hides the change from the travelling cable car to the one standing in the station: a skin just outside the panes and doors, seen from inside.
// _AlpMist, set for all shaders at once, runs from 0 (not drawn at all) to 1 (nothing but snow-white fog). It comes and goes in drifting banks, thickest low down.
// Everything hangs on the mesh's own UV (metres round the car, height) and the clock, so both cars show the very same picture. At 1 no light of the place comes in.
Shader "Alpspace/MistSkin" {
Properties { [NoScaleOffset] _Clouds ("Noise", 2D) = "gray" {} _Size ("Metres of one mesh unit", Float) = 1 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-5" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Back
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        CBUFFER_START(UnityPerMaterial) float _Size; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; float4 snow : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float t = _Time.y; float2 u = i.uv;
            o.pos = _AlpMist > .001 ? TransformObjectToHClip(i.vertex.xyz) : float4(2, 2, 2, 1); // all corners in one place: no pixel is touched
            o.uv = float4(u.x * .13 + t * .021, u.y * .20 - t * .010, u.x * .31 - t * .034, u.y * .43 + t * .017);
            float3 far = i.vertex.xyz * _Size - TransformWorldToObject(_WorldSpaceCameraPos) * _Size; o.snow = float4(u * 6.5 + float2(t * 1.9, t * 2.6), u * 11 + float2(t * 2.3, t * 3.1) + far.xz * .35); return o;
        }
        half Flakes(float2 p, half size) { float2 c = floor(p); half2 h = frac(sin(float2(dot(c, float2(127.1, 311.7)), dot(c, float2(269.5, 183.3)))) * 437.585); half2 d = frac(p) - .25 - h * .5; d.y *= .62; half r = size * (.4 + .6 * h.x); return smoothstep(r, r * .3, length(d)) * step(.45, h.y); }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half a = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, i.uv.xy, 3).r, b = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, i.uv.zw, 3).r, y = i.snow.y;
            half bank = saturate((a - .5) * 1.1 + (b - .5) * .8 + .5), thick = saturate((_AlpMist * 1.55 - bank * .85 - .15) * 1.9); thick *= thick * (3 - 2 * thick); // clear gaps close last
            half3 c = AlpWhite * (.93 + (bank - .5) * .16); half f = saturate(Flakes(i.snow.xy, .16) + Flakes(i.snow.zw, .17) * .7); c = lerp(c, half3(1.02, 1.03, 1.05), f * .85);
            return half4(c, max(thick, f * saturate(_AlpMist * 3) * .8));
        }
        ENDHLSL
    }
} }
