// Inside of the fog: slow billows, faint shapes of slopes that come and go, and on both sides the tree tops of two rows of firs that rush by with the car (_AlpWay). UV runs once round and from below to above.
Shader "Alpspace/FogDome" {
Properties { [NoScaleOffset] _Clouds ("Noise", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+20" "DisableBatching"="True" }
    Pass {
        Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half3 mist : TEXCOORD1; float3 d : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 d = normalize(i.vertex.xyz); float t = _Time.y; o.pos = AlpOnlyInside(TransformObjectToHClip(i.vertex.xyz)); o.mist = AlpMist(d);
            float side = sin(i.uv.x * 6.2831853); // the fog streams backwards on both sides
            o.uv = float4(i.uv.x * 3 + cos(i.uv.x * 6.2831853) * .08 - t * .004 - side * frac(_AlpWay / 2200) * 3, i.uv.y * 2.2 + t * .010, i.uv.x * 7 + side * .05 + t * .006, i.uv.y * 5 + t * .022);
            o.d = i.vertex.xyz; return o;
        }
        // a row of firs so many metres to the side, one every few metres: how much of it shows here. Nothing of it is built
        half Firs(float3 d, float away, float every, float top, float turn) {
            float k = away / max(abs(d.x), .02), y = d.y * k, along = (d.z * k - _AlpWay) / every + (d.x > 0 ? turn : turn + 31.4), id = floor(along); half luck = frac(id * .618034 + turn), other = frac(id * .7548777); // the way starts again after 2200 metres: every divides it
            float h = top * (.35 + .65 * luck) - y; half wide = h * .17 * (.55 + .75 * frac(h * .62 + other)), soft = .10 + k * .006;
            return smoothstep(-soft, soft, wide - abs(frac(along) - .5 - (other - .5) * .3) * every) * saturate(exp2(-k * k * .0011)) * smoothstep(-15, -3, y);
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half a = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, i.uv.xy, 3).r, b = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, i.uv.zw, 3).r, g = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2(i.uv.x * .3333, .37), 4).r;
            float3 d = normalize(i.d); half flat_ = 1 - smoothstep(.25, .85, abs(d.y)), slope = smoothstep(.16, -.22, d.y - (g - .5) * .9) * flat_, thick = saturate(a * .65 + b * .45);
            half3 c = i.mist * (1 + ((a - .5) * .20 + (b - .5) * .13) * flat_); c = lerp(c, i.mist * half3(.80, .86, .94), slope * (1 - thick) * .55);
            c = lerp(c, i.mist * half3(.62, .70, .78), Firs(d, 27, 5.5, 7, .3) * .55); c = lerp(c, i.mist * half3(.40, .48, .54), Firs(d, 13, 4.4, 3.6, .7) * .72); // the far row first
            return half4(c, 1);
        }
        ENDHLSL
    }
} }
