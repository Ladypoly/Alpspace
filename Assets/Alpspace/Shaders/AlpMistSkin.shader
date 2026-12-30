// The tunnel that hides the change from one cable car to the next: a skin just outside the panes and doors, seen from inside. Nothing lies over the eyes.
// Every pixel looks along its ray onto the walls of a tunnel round the car (nothing of it is built): rock, a lamp every ten metres, and a mouth that runs along the car (_AlpTube).
// What lies before the mouth or behind it stays clear, so the real place outside shows there. All hangs on the car's own axes and on _AlpWay, so all three cars show the very same picture.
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
        #define WIDE 2.6
        #define TOP 3.9
        #define LOW -1.8
        #define LAMP 2.5
        struct V { float4 pos : SV_POSITION; float3 to : TEXCOORD0; float3 eye : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.pos = _AlpTube.w > .001 ? TransformObjectToHClip(i.vertex.xyz) : float4(2, 2, 2, 1); // all corners in one place: no pixel is touched
            o.eye = TransformWorldToObject(_WorldSpaceCameraPos) * _Size; o.to = i.vertex.xyz * _Size - o.eye; return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 e = i.eye, d = normalize(i.to); d = abs(d) > 1e-4 ? d : 1e-4;
            float2 k = ((d.xy > 0 ? float2(WIDE, TOP) : float2(-WIDE, LOW)) - e.xy) / d.xy; float t = min(k.x, k.y); float3 p = e + d * t; bool side = k.x < k.y;
            // the wall
            float along = p.z + _AlpWay; float2 u = float2(along * .1, (side ? p.y : p.x + 5) * .19); half lod = clamp(log2(max(t, 1)) - .6, 0, 5);
            half rock = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, u, lod).r * .62 + SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, u * float2(4, 3.3), lod).g * .38; rock = saturate((rock - .30) * 1.9);
            half rib = smoothstep(.34, .24, abs(frac(along * .2 + .25) - .5) * 5); // a frame of concrete every five metres
            float gone = (frac(along * .1) - .5) * 10; float3 off = float3(WIDE - abs(p.x), p.y - LAMP, gone); half glow = 1 / (1 + dot(off, off) * .85);
            half3 c = lerp(half3(.085, .075, .075) + half3(.10, .092, .088) * rock, half3(.17, .16, .155), rib * .7) * (half3(.55, .52, .55) + half3(5.4, 3.5, 1.75) * glow);
            half lamp = side ? smoothstep(.62, .50, abs(gone)) * smoothstep(.13, .07, abs(p.y - LAMP)) : 0; c = lerp(c, half3(1.35, 1.05, .68), lamp);
            c = lerp(c, half3(.13, .11, .10), 1 - exp(-t * .035)); // dust, further off
            half a = step(_AlpTube.x, p.z) * step(p.z, _AlpTube.y);
            // the mouth: its frame seen from outside, and snow blown in and out of it
            float m = _AlpTube.y < 900 ? _AlpTube.y : _AlpTube.x, reach = (m - e.z) / d.z; bool facing = _AlpTube.y < 900 ? d.z < 0 : d.z > 0; float3 q = e + d * reach; float out_ = max(abs(q.x) - WIDE, max(q.y - TOP, LOW - q.y));
            half ring = reach > 0 && facing && out_ > 0 ? smoothstep(1.5, .35, out_) : 0; half3 frame = half3(.52, .56, .64) * (.8 + .35 * rock); c = lerp(c, frame, ring * (1 - a)); a = max(a, ring);
            half blown = exp2(-abs(p.z - m) * 1.1) * step(abs(m), 900); c = lerp(c, half3(.80, .86, .95), blown * .65); a = max(a, blown * .6);
            return half4(c, a * _AlpTube.w);
        }
        ENDHLSL
    }
} }
