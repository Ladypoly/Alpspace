// The snowstorm that hides the change from one cable car to the next: a skin just outside the panes and doors, seen from inside. Nothing lies over the eyes.
// Every pixel looks along its ray through three sheets of driving snow, each on a wider cylinder round the car's axis, so near flakes rush by and far ones creep: real depth, for each eye its own.
// It comes down on the car as a wall from ahead and blows off to the back (_AlpTube); in between nothing shows through. All hangs on the car's own axes, so all three cars show the very same picture.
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
        struct V { float4 pos : SV_POSITION; float3 to : TEXCOORD0; float3 eye : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.pos = _AlpTube.w > .001 ? TransformObjectToHClip(i.vertex.xyz) : float4(2, 2, 2, 1); // all corners in one place: no pixel is touched
            o.eye = TransformWorldToObject(_WorldSpaceCameraPos) * _Size; o.to = i.vertex.xyz * _Size - o.eye; return o;
        }
        // where the ray meets the sheet of this radius: metres along the car, once round, how far
        float3 Sheet(float2 o, float ez, float3 d, float r) {
            float a = max(dot(d.xy, d.xy), 1e-3), b = dot(o, d.xy), t = (sqrt(max(b * b - a * (dot(o, o) - r * r), 0)) - b) / a; float2 q = o + d.xy * t;
            return float3(ez + d.z * t + -q.y * .45, atan2(q.x, -q.y) * .15915494, t); // it falls while it drives by
        }
        // flakes drawn out along their way: one to a cell, most cells empty
        half Flakes(float3 s, float run, float len, float round_, half size, half few) {
            float2 c = float2((s.x + run) / len, s.y * round_), id = floor(c); id.x = fmod(id.x, 512); half2 luck = frac(id.x * float2(.618034, .7548777) + id.y * float2(.5698403, .3819660) + id.x * id.y * .137);
            half2 at = frac(c) - half2(.3 + .4 * luck.x, .25 + .5 * luck.y); half r = length(at * half2(2.4, size)); return smoothstep(1, .25, r) * step(few, frac(luck.x * 7.3 + luck.y * 3.1));
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 d = normalize(i.to); float2 o = i.eye.xy - float2(0, 1); float run = -(_AlpWay + frac(_Time.y / 600) * 2400); // towards +z: the doors lead
            float3 near = Sheet(o, i.eye.z, d, 2.7), mid = Sheet(o, i.eye.z, d, 5), far_ = Sheet(o, i.eye.z, d, 9);
            // billows: thick and thin in the snow that drives by, two sheets of them
            half v1 = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2((near.x + run) * .05, near.y * 2), clamp(log2(max(near.z, 1)) - 1, 0, 6)).r, v2 = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2((far_.x + run * .5) * .02, far_.y * 2 + .37), clamp(log2(max(far_.z, 1)) - 2, 0, 6)).r;
            half thick = saturate(v1 * .55 + v2 * .85 - .20); half3 c = AlpMist(d) * lerp(.62, 1.10, thick);
            // flakes, far to near; straight ahead they get lost in the white
            half3 white = half3(1.02, 1.04, 1.08);
            c = lerp(c, white, Flakes(far_, run * .5, 1.5, 150, 1.9, .55) * .60 * exp2(-far_.z * .035)); c = lerp(c, white, Flakes(mid, run * .8, 1.7, 90, 2.0, .60) * .85 * exp2(-mid.z * .05)); c = lerp(c, white, Flakes(near, run * 1.25, 2.2, 52, 2.3, .68) * .90 * exp2(-near.z * .06));
            // the wall of snow and its torn edge
            float edge = near.x + (v1 - .5) * 7; half a = smoothstep(_AlpTube.x - 1.5, _AlpTube.x + 3, edge) * smoothstep(_AlpTube.y + 1.5, _AlpTube.y - 3, edge);
            return half4(c, a * _AlpTube.w);
        }
        ENDHLSL
    }
} }
